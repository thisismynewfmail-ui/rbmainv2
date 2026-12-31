"""Sky Sprint's machine shop: how a course brings an obstacle of its own.

The machinery every course can be built from -- hammers, belts, cannons, tides
and the rest -- is in sky_sprint.py and sky_obstacles.py.  A course built since
brings what only it has: a big wheel whose cars you ride, a drum whose beat
sends a ring across the deck, a bubble that carries you off.  Each new kind is
a **machine**, and it is three things, all of them the course's own files::

    app/game/worlds/areas/sky_sprint/<course>.py   MACHINES = [Drum(), ...]: how it
                                                   moves and what it does to a body
    static/js/worlds/sky_sprint/<course>.js        SkySprint.machine('drum', {...}):
                                                   the same formulas, and the look
    app/game/maps/events/sky_sprint/<course>.py    c.machine("drum", x, y, z, ...):
                                                   one of them, put on the course

**A machine is two formulas of the clock** (:class:`Machine`):

``boxes``  what of it is *solid* at a moment: any number of boxes on the move.
           Stand on one and it carries you; leave it and you go with the speed
           it had; meet its side and it shoves you; get pinned between it and a
           wall and you are squashed back to your checkpoint.
``touch``  what it *does* to a body that is where it is: a dictionary of
           effects (below), or nothing.

and there are two more for the ones that need them: ``tiles`` (switchable
solids it turns on and off) and ``ride`` (a path it carries you along, hands
off).  They are pure: the clock, the machine's own numbers (the ``spec`` the
map wrote) and the :class:`View` go in, and the same comes out on the server,
in every browser and in the route runner.

Nothing else has to be written for it to be played.  The server does it to the
bots and the browsers to the people.  **A bot reads any machine there is** by
running the leg ahead in its head (:class:`Walker`: its own legs, the machines
as they will be) and going when that comes good; ``tools/mapcheck.py`` proves
the course by the same run from every moment of the machine's cycle.  The marks
say where the machines come in (common.py)::

    c.node(x, y, z, JUMP, haz=drum)         wait here until the way to the next
                                            mark is clear of the drum
    c.node(x, y, z, JUMP)                   wait here for a car to come by, and
    c.aboard(wheel, how=WALK)               stand on it until the next mark can
    c.node(x2, y2, z2)                      be reached from it
    c.node(x, y, z, WALK, ride=bubble)      wait for a bubble that ends its ride
                                            by the next mark, and step into it
    c.node(x, y, z, WALK, use=lever)        press E here (its ``b.use``) if the
                                            way on is not clear, and wait for it

**Effects.**  What ``touch`` may hand back, any of them together:

``knock``   [vx, vy, vz]: thrown, as a hammer throws you (a bubble power-up
            shrugs it off, and nobody is hit twice in a moment)
``back``    True: back to the last checkpoint (the bubble saves you here too);
            the words are the script's
``launch``  [vx, vy, vz]: thrown up and on, as a pad does it -- no shield, no
            harm; ``for`` says for how many seconds it carries you (1.5)
``lift``    at least this fast upward (an updraft, a net to climb)
``push``    [vx, vz]: carried along this fast while you are in it
``slow``    your legs' speed times this (mud, 0.5; glue, 0.0)
``pull``    gravity times this (a float, 0.4; a heavy zone, 1.6)
``grip``    ice underfoot, this grippy (sky_obstacles.ICE_GRIP is slippery)
``to``      [x, y, z]: put there (``yaw`` turns you)
``ride``    a dictionary: taken along ``ride``'s path; it is handed that
            dictionary back at every step (what it has to remember)
``fire``    True: set the machine off -- its state becomes the clock's time now
            (``w.state(s)``), on every screen -- or a value to put there: a
            number, or a short list that begins with the time (which way it was
            tipped, how many have been through)
"""
from __future__ import annotations

import importlib
import math
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from ..bots import body as body_module
from . import sky_obstacles as obs

Vec = List[float]
Box = Tuple[Sequence[float], Sequence[float]]
Spec = Dict[str, Any]

CLOCKS = ("hazard", "hammer", "laser", "beat")
TICK = 0.05                  # the server's step (instance.TICK_DT)
RUN = 22.0                   # a body's own pace, jump and weight (instance.py)
JUMP = 34.0
GRAVITY = 62.0
HALF_W, HALF_D = body_module.HALF_W, body_module.HALF_D
HEIGHT = body_module.HEIGHT
STEP = body_module.STEP_HEIGHT
FEET = 0.3                   # this near a solid's top, a body is standing on it
LEAP = 120.0                 # a solid that moves faster than this has gone, and come back elsewhere
NUDGE = 0.6                  # a solid's top this little over your feet is stepped onto wherever it meets you
SPOT = 0.65                  # as near as a body gets to a mark it is waiting on
LOOK = 0.1                   # how finely (seconds) the moments of a cycle are told apart
DROP = 7.0                   # nobody boards a deck further below them than this (a mark's ``drop`` says otherwise)
AGAIN = 15.0                 # stood at a mark this long, a bot goes back to do again what was to open the way
LOOKS = 4                    # how many legs a race runs ahead through in one tick, at most


def plain(value: Any) -> Any:
    """A machine's state as a person's browser sent it, if it is one: a number,
    a short word, or a short list of them (None if it is anything else)."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return value if abs(value) < 1e7 else None           # (nor is it a nan)
    if isinstance(value, str):
        return value if len(value) <= 24 else None
    if isinstance(value, list) and 0 < len(value) <= 12:
        out = [plain(v) for v in value]
        return None if any(v is None or isinstance(v, list) for v in out) else out
    return None


# =================================================================== the kit
# What the formulas are written with.  static/js/worlds/sky_sprint.js has every
# one of these under the same name (SkySprint.kit), to the last decimal.
clamp01 = obs.clamp01
smooth = obs.smooth
in_rect = obs.in_rect


def phase(t: float, period: float, ph: float = 0.0) -> float:
    """Where in its cycle something is, 0 to 1 (``ph`` in seconds)."""
    x = ((t + ph) % period) / period
    return x + 1.0 if x < 0.0 else x


def cycle(t: float, period: float, ph: float = 0.0) -> int:
    """Which time round it is on."""
    return int(math.floor((t + ph) / period))


def lerp(a: Sequence[float], b: Sequence[float], f: float) -> Vec:
    return [a[i] + (b[i] - a[i]) * f for i in range(len(a))]


def pick(seed: int, k: int, n: int) -> int:
    """One of ``n``, as good as at random, the same everywhere for the same
    seed and the same turn ``k`` -- what a formula uses for a dice."""
    h = (k * 1103515245 + seed * 12345 + 1013904223) % 2147483648
    return (h // 256) % n


def chance(seed: int, k: int) -> float:
    """The same, as a number from 0 to 1."""
    return pick(seed, k, 65536) / 65536.0


def slab(x: float, top: float, z: float, w: float, d: float, h: float = 1.2) -> Box:
    """A solid to stand on: its top's middle at (x, top, z), ``h`` thick."""
    return ([x - w / 2.0, top - h, z - d / 2.0], [x + w / 2.0, top, z + d / 2.0])


def block(x: float, y: float, z: float, w: float, h: float, d: float) -> Box:
    """A solid by its middle and its size."""
    return ([x - w / 2.0, y - h / 2.0, z - d / 2.0], [x + w / 2.0, y + h / 2.0, z + d / 2.0])


_LENGTHS: Dict[int, Tuple[Any, bool, float]] = {}


def path_length(points: Sequence[Sequence[float]], closed: bool = False) -> float:
    known = _LENGTHS.get(id(points))
    if known is not None and known[0] is points and known[1] == closed:
        return known[2]
    total = 0.0
    for p, q in zip(points, list(points[1:]) + ([points[0]] if closed else [])):
        total += math.dist(p, q)
    if len(_LENGTHS) > 500:
        _LENGTHS.clear()
    _LENGTHS[id(points)] = (points, closed, total)
    return total


def path_at(points: Sequence[Sequence[float]], s: float, closed: bool = False) -> Tuple[Vec, Vec]:
    """The point ``s`` along a line of points, and the way the line runs
    there.  A ``closed`` one comes round again; an open one stops at its ends."""
    legs = len(points) - (0 if closed else 1)
    if closed:
        s = s % path_length(points, True)
    s = max(0.0, s)
    for n in range(legs):
        p, q = points[n], points[(n + 1) % len(points)]
        d = math.dist(p, q)
        if s <= d or n == legs - 1:
            f = min(1.0, s / d) if d > 1e-9 else 0.0
            return lerp(p, q, f), [(q[i] - p[i]) / (d or 1.0) for i in range(3)]
        s -= d
    return list(points[0]), [0.0, 0.0, 1.0]


def timetable(length: float, stops: Sequence[float], speed: float, dwell: float, t: float) -> float:
    """How far round a closed line of ``length`` something is at ``t`` that
    calls at ``stops`` (distances along it, in order), ``dwell`` seconds at
    each, and runs at ``speed`` between them, easing out and in."""
    if not stops:
        return speed * t
    runs = []
    for k, at in enumerate(stops):
        nxt = stops[k + 1] if k + 1 < len(stops) else stops[0] + length
        runs.append((at, nxt - at, dwell + (nxt - at) / speed * 1.5))
    whole = sum(r[2] for r in runs)
    x = t % whole
    for at, far, takes in runs:
        if x < takes:
            return at + (0.0 if x < dwell else far * smooth((x - dwell) / (takes - dwell)))
        x -= takes
    return stops[0]


def timetable_length(length: float, stops: Sequence[float], speed: float, dwell: float) -> float:
    """How long once round takes on that timetable."""
    return len(stops) * dwell + length / speed * 1.5 if stops else length / speed


# ============================================================== what it is told
class View:
    """What a machine may ask about the race besides its own clock.

    ``w.twist`` is the course's twist while it is on ("" while it is not),
    ``w.state(s)`` what this machine was last set off at (or to), None if it
    has not been, and ``w.clock("beat")`` one of the other clocks: hazard,
    hammer, laser and beat, each of which a twist may be hurrying."""

    __slots__ = ("clocks", "rates", "twist", "states")

    def __init__(self, clocks: Optional[Dict[str, float]] = None, rates: Optional[Dict[str, float]] = None,
                 twist: str = "", states: Optional[Dict[int, Any]] = None):
        self.clocks = {name: 0.0 for name in CLOCKS}
        self.clocks.update(clocks or {})
        self.rates = {name: 1.0 for name in CLOCKS}
        self.rates.update(rates or {})
        self.twist = twist
        self.states: Dict[int, Any] = states if states is not None else {}

    def clock(self, name: str = "hammer") -> float:
        return self.clocks[name]

    def state(self, s: Spec) -> Any:
        return self.states.get(int(s["id"]))

    # --- for whoever runs it ahead
    def later(self, seconds: float = 0.0) -> "View":
        """The race ``seconds`` from now, to be run on by itself."""
        return View({k: v + seconds * self.rates[k] for k, v in self.clocks.items()}, self.rates, self.twist,
                    dict(self.states))

    def tick(self, dt: float) -> None:
        for name in CLOCKS:
            self.clocks[name] += dt * self.rates[name]


class Body:
    """A body as a machine sees it: its feet ``p``, its velocity ``v``, whether
    it is on the ``ground``, which of this machine's boxes it stands ``on``
    (None: none of them), which way its legs are trying to go (``want``, a unit
    [x, z], or [0, 0] standing still), and whether it has pressed E this very
    moment (``use``: a lever, a bell, a call button)."""

    __slots__ = ("p", "v", "ground", "on", "want", "use")

    def __init__(self, p: Sequence[float], v: Sequence[float] = (0.0, 0.0, 0.0), ground: bool = True,
                 on: Optional[int] = None, want: Sequence[float] = (0.0, 0.0), use: bool = False):
        self.p, self.v, self.ground, self.on, self.want, self.use = p, v, ground, on, want, use


# ================================================================== a machine
class Machine:
    """One kind of obstacle.  A course's module lists its own in MACHINES.

    Only ``kind`` has to be there, and one of ``boxes``, ``touch``, ``tiles``
    or ``ride``; everything has the same name and the same arguments in the
    course's script.  ``s`` is always the spec the map wrote (positions where
    the course stands in the world), ``t`` the time on this kind's ``clock``
    (or the one ``s["clock"]`` names) and ``w`` the :class:`View`."""

    kind = ""                # what the map and the script call it
    label = ""               # what the bots and the tests call it ("the big wheel")
    clock = "hammer"         # which of the race's clocks turns it

    # ------------------------------------------------------------ the formulas
    def boxes(self, s: Spec, t: float, w: View) -> Sequence[Optional[Box]]:
        """What of it is solid: ``(lo, hi)`` boxes, always the same number in
        the same order (None for one that is not there just now)."""
        return ()

    def touch(self, s: Spec, t: float, b: Body, w: View) -> Optional[Dict[str, Any]]:
        """What it does to a body where it is now: effects, or None."""
        return None

    def tiles(self, s: Spec, t: float, w: View) -> Optional[Dict[str, bool]]:
        """The course's switchable solids it works (Course.tile), and whether
        each is there now."""
        return None

    def ride(self, s: Spec, r: Dict[str, Any], age: float, t: float, w: View) -> Tuple[Vec, Vec, bool]:
        """Where it has carried a rider's feet ``age`` seconds after it took
        them, how fast they are going, and whether it lets them go now.  ``r``
        is what ``touch`` put under "ride", with ``from`` (where they were) and
        ``t0`` (the clock) added."""
        raise NotImplementedError

    # -------------------------------------------------------------- about them
    def period(self, s: Spec) -> float:
        """Its cycle on its clock: after this long every part of it is back
        where it was (0: it never repeats)."""
        return float(s.get("period") or 0.0)

    def repeat(self, s: Spec) -> float:
        """How long until it looks the same again, if that is sooner -- the
        next car along where this one was."""
        return self.period(s)

    def bounds(self, s: Spec) -> Optional[Sequence[float]]:
        """[x0, x1, y0, y1, z0, z1]: nothing it does reaches past this.  It is
        worked out for a machine that is only ``boxes``; one with a ``touch``
        ought to say (None is everywhere: right, but every bot then thinks
        about it wherever it is)."""
        return None

    # ------------------------------------------------- the server's side of it
    def setup(self, world, s: Spec) -> None:
        """A round is being set up with this machine on the course."""

    def tick(self, world, s: Spec, dt: float, moment: float) -> None:
        """Every tick of the race (for a machine with something to decide:
        world.set_machine(s, value) puts it on every screen)."""

    def caught(self, world, s: Spec, player, effect: str) -> None:
        """It just did ``effect`` to somebody, a bot or a person."""


# ----------------------------------------------------------- the stock movers
class Wheel(Machine):
    """A big wheel standing in the air, its cars hanging level: they come down
    past one deck and go up past another.  The spec: ``p`` the hub, ``r``,
    ``n`` cars, ``car`` [w, h, d], ``drop`` (how far a car's floor hangs under
    its place on the rim), ``axis`` the way the wheel lies ('x' or 'z'),
    ``period`` once round, ``dir`` (1: up on the far side of its axis), and
    ``dwell``: the part of each car's step for which the wheel stands still,
    so there is time to get on (0: it never stops)."""

    kind = "wheel"
    label = "the wheel"

    def angle(self, s: Spec, t: float) -> float:
        n = int(s["n"])
        turn = (t + float(s.get("ph", 0.0))) / float(s["period"]) * n
        rest = float(s.get("dwell", 0.0))
        if rest:
            whole = math.floor(turn)
            turn = whole + smooth((turn - whole - rest) / (1.0 - rest))
        return 2.0 * math.pi * turn / n * float(s.get("dir", 1))

    def boxes(self, s, t, w):
        out = []
        a0, n, r = self.angle(s, t), int(s["n"]), float(s["r"])
        x, y, z = s["p"]
        cw, ch, cd = s["car"]
        for k in range(n):
            a = a0 + 2.0 * math.pi * k / n
            along, up = math.cos(a) * r, math.sin(a) * r - float(s.get("drop", 0.0))
            if s.get("axis", "x") == "x":
                out.append(slab(x + along, y + up, z, cw, cd, ch))
            else:
                out.append(slab(x, y + up, z + along, cw, cd, ch))
        return out

    def repeat(self, s):
        return float(s["period"]) / int(s["n"])


class Track(Machine):
    """Decks running along a line: a train, a conveyor of plates, logs on a
    river, a paternoster.  The spec: ``path_ps`` the middle of a deck's top
    along the way, ``closed`` (it comes round; an open one's decks go in at the
    far end and come out again at the near one), ``n`` decks ``gap`` apart (all
    evenly spread over the line if it is not said), ``car`` [w, h, d], ``speed``
    and -- for a train that calls at stations -- ``stops`` (distances along
    the line) and ``dwell`` (seconds at each).  ``bob`` [how far, how often]
    floats them."""

    kind = "track"
    label = "the moving decks"

    def length(self, s: Spec) -> float:
        return path_length(s["path_ps"], bool(s.get("closed")))

    def along(self, s: Spec, t: float, k: int) -> float:
        """How far along the line deck ``k`` is."""
        whole, n = self.length(s), int(s["n"])
        t += float(s.get("ph", 0.0))
        if s.get("stops"):
            lead = timetable(whole, s["stops"], float(s["speed"]), float(s.get("dwell", 2.0)), t)
        else:
            lead = float(s["speed"]) * t
        return (lead - k * float(s.get("gap") or whole / n)) % whole

    def boxes(self, s, t, w):
        cw, ch, cd = s["car"]
        out = []
        for k in range(int(s["n"])):
            p, _ = path_at(s["path_ps"], self.along(s, t, k), bool(s.get("closed")))
            bob = s.get("bob")
            up = float(bob[0]) * math.sin(2.0 * math.pi * (t / float(bob[1]) + k * 0.37)) if bob else 0.0
            out.append(slab(p[0], p[1] + up, p[2], cw, cd, ch))
        return out

    def period(self, s):
        whole = self.length(s)
        if s.get("stops"):
            return timetable_length(whole, s["stops"], float(s["speed"]), float(s.get("dwell", 2.0)))
        return whole / float(s["speed"])

    def repeat(self, s):
        return self.period(s) / (1 if s.get("stops") or s.get("gap") or s.get("bob") else int(s["n"]))


STOCK: Dict[str, Machine] = {m.kind: m for m in (Wheel(), Track())}


# ============================================================ a course's rules
class CourseRules:
    """What else a course's module may do, besides its machines: put one of
    these in RULES.  Every method is told the world (app/game/worlds/
    sky_sprint.py) and has nothing to do unless it is written."""

    def setup(self, world) -> None:
        """A round is being set up on the course."""

    def tick(self, world, dt: float, moment: float) -> None:
        """Every tick of the race."""

    def twist(self, world, on: bool) -> None:
        """The course's twist has begun, or is over."""

    def checkpoint(self, world, player, index: int, first: bool, finish: bool) -> None:
        """Somebody got to a checkpoint (or home)."""

    def fell(self, world, player) -> None:
        """Somebody fell off, or was sent back."""

    def action(self, world, player, message: Dict[str, Any]) -> bool:
        """Something the course's script sent (SkySprint's ``send``): True when
        it was the course's to deal with."""
        return False

    def use(self, world, player) -> bool:
        """E, before it lights anybody's rocket: True if it was for something of
        the course's own (a lever they are standing at)."""
        return False

    def bot(self, world, player, mind: Dict[str, Any], moment: float) -> bool:
        """A bot's legs, before anything else has them: True if the course has
        dealt with them this tick (player.brain.waypoints)."""
        return False

    def selftest(self, world) -> List[Tuple[str, bool, Any]]:
        """More for the tests to ask about a race on the course."""
        return []


# ================================================================ moving solids
def standing_on(pos: Sequence[float], car: Optional[Box]) -> bool:
    """Is a body at ``pos`` on top of this solid (any part of its feet)?"""
    if car is None:
        return False
    lo, hi = car
    return abs(pos[1] - hi[1]) <= FEET and hi[0] > pos[0] - HALF_W and lo[0] < pos[0] + HALF_W and \
        hi[2] > pos[2] - HALF_D and lo[2] < pos[2] + HALF_D


def over(pos: Sequence[float], car: Box) -> bool:
    """Is the middle of a body over (or in) this solid?"""
    lo, hi = car
    return lo[0] <= pos[0] <= hi[0] and lo[2] <= pos[2] <= hi[2]


def shifted(old: Optional[Box], new: Optional[Box], dt: float) -> Optional[Vec]:
    """How far a solid carried whoever is on it between two moments, or None:
    it went (or came round to its beginning again) from under them."""
    if old is None or new is None:
        return None
    d = [(new[0][0] + new[1][0] - old[0][0] - old[1][0]) / 2.0, new[1][1] - old[1][1],
         (new[0][2] + new[1][2] - old[0][2] - old[1][2]) / 2.0]
    return d if math.hypot(d[0], d[1], d[2]) <= LEAP * dt + 1.0 else None


def _inside(pos: Sequence[float], car: Box, skin: float = 0.02) -> bool:
    lo, hi = car
    return hi[0] > pos[0] - HALF_W + skin and lo[0] < pos[0] + HALF_W - skin and hi[1] > pos[1] + 0.05 + skin and \
        lo[1] < pos[1] + HEIGHT - skin and hi[2] > pos[2] - HALF_D + skin and lo[2] < pos[2] + HALF_D - skin


def shove(pos: Vec, air: bool, car: Box, speed: Sequence[float], fixed: List[Box], dt: float) -> str:
    """A solid on the move has come into a body: which way does it give?

    Onto it, if it came up from under the middle of them (or is no higher than
    a kerb); under it, if it came down on somebody in the air; otherwise out of
    its way, off whichever side is nearest.  "squash" if there is a wall there,
    or a floor under somebody it came down on.  Moves ``pos``."""
    if not _inside(pos, car):
        return ""
    lo, hi = car
    up, down = hi[1] - pos[1], pos[1] + HEIGHT - lo[1]
    middle = over(pos, car)
    rising = speed[1] > 1.0
    # (over their head a moment ago, and coming down: however far it got)
    falling = speed[1] < -1.0 and lo[1] - speed[1] * dt > pos[1] + HEIGHT / 2.0
    if falling:
        pass
    elif (middle and up <= STEP + 0.5) or (up <= NUDGE and not (rising and not middle)):
        if not body_module.blocked(fixed, pos[0], hi[1] + 0.02, pos[2]):
            pos[1] = hi[1]
            return "up"
        return "squash"
    ways = sorted(((pos[0] + HALF_W - lo[0], -1.0, 0.0), (hi[0] - pos[0] + HALF_W, 1.0, 0.0),
                   (pos[2] + HALF_D - lo[2], 0.0, -1.0), (hi[2] - pos[2] + HALF_D, 0.0, 1.0)))
    if falling or down < ways[0][0]:
        if not air or body_module.blocked(fixed, pos[0], pos[1] - down - 0.02, pos[2]):
            return "squash"
        pos[1] -= down + 0.02
        return "down"
    depth, wx, wz = ways[0]
    body_module.move(fixed, pos, [wx * (depth + 0.01) / dt, 0.0, wz * (depth + 0.01) / dt], dt)
    return "squash" if _inside(pos, car, 0.1) else "side"


def draw_in(pos: Vec, car: Box, fixed: List[Box]) -> bool:
    """Somebody on a deck that is going up has their head under the edge of
    something: they step in toward the middle of it, if that is clear."""
    cx, cz = (car[0][0] + car[1][0]) / 2.0, (car[0][2] + car[1][2]) / 2.0
    far = math.hypot(cx - pos[0], cz - pos[2])
    for step in range(1, 11):
        f = min(1.0, step * 0.2 / far) if far > 1e-6 else 1.0
        x, z = pos[0] + (cx - pos[0]) * f, pos[2] + (cz - pos[2]) * f
        if not body_module.blocked(fixed, x, car[1][1], z):
            pos[0], pos[2] = x, z
            return True
        if f >= 1.0:
            break
    return False


# ===================================================================== the shop
def machines_of(area_id: str) -> Tuple[Dict[str, Machine], Optional[CourseRules]]:
    """The kinds a course has to draw on -- the stock movers and its own -- and
    the rest of its rules.  Its module is found by name, when its first round
    is set up."""
    from .areas import sky_sprint as areas
    module = areas.load(area_id)
    kinds = dict(STOCK)
    for machine in getattr(module, "MACHINES", None) or []:
        kinds[machine.kind] = machine
    return kinds, getattr(module, "RULES", None)


class Shop:
    """The machines standing on one course, and everything that is done with
    all of them at once: where their solids are, what is under a body's feet,
    how a leg of the course would go if you set off now."""

    def __init__(self, area_id: str, extra: Dict[str, Any], marks: Sequence[Dict[str, Any]],
                 fixed: Callable[[Sequence[float], Sequence[float]], List[Box]],
                 dynamic: Optional[Dict[str, Any]] = None, fall_y: float = -60.0):
        kinds, self.rules = machines_of(area_id)
        self.items: List[Tuple[Machine, Spec]] = []
        for s in extra.get("machines") or []:
            if s["kind"] not in kinds:
                raise KeyError("the course has no machine called %r (its MACHINES: %s)" % (
                    s["kind"], ", ".join(sorted(kinds))))
            self.items.append((kinds[s["kind"]], s))
        self.by_id = {int(s["id"]): (m, s) for m, s in self.items}
        self.marks = list(marks)
        self.fixed = fixed                      # the solids that stay where they are, near a box
        self.fall_y = fall_y
        self.belts = extra.get("belts") or []
        self.lowg = extra.get("lowg") or []
        self.view = View()
        self.solid = [(m, s) for m, s in self.items if type(m).boxes is not Machine.boxes]
        self.active = [(m, s) for m, s in self.items if type(m).touch is not Machine.touch]
        self.tiled = [(m, s) for m, s in self.items if type(m).tiles is not Machine.tiles]
        # the switchable solids the machines work, wherever they are now
        self.tile_boxes: Dict[str, List[Box]] = {}
        for m, s in self.tiled:
            for key in m.tiles(s, 0.0, self.view) or {}:
                self.tile_boxes[key] = [(b[0], b[1]) for b in ((dynamic or {}).get(key) or {}).get("boxes") or []]
        self.reach = {int(s["id"]): self._bounds(m, s) for m, s in self.items}
        self.boxes: Dict[int, List[Optional[Box]]] = {}
        self._flat: List[Box] = []
        self._ready: Dict[Any, Tuple[bool, Optional[int], str]] = {}
        # how many legs may still be run through this tick (None: as many as it
        # takes, for the route runner; a race spreads its bots' looking out)
        self.looks: Optional[int] = None
        self._parties: Dict[int, List[int]] = {}
        self._needs: Dict[int, Dict[int, Any]] = {}
        self.walked: Optional["Walker"] = None              # whoever _chain last ran
        self.move_to({}, {}, "")

    # ------------------------------------------------------------- the motion
    def move_to(self, clocks: Dict[str, float], rates: Dict[str, float], twist: str) -> None:
        """The race has moved on: so has every solid of the machines'."""
        view = self.view
        view.clocks.update(clocks)
        view.rates.update(rates)
        view.twist = twist
        if self.looks is not None:
            self.looks = LOOKS
        self.boxes = self.boxes_at(view)
        self._flat = [car for cars in self.boxes.values() for car in cars if car is not None]

    def near(self, lo: Sequence[float], hi: Sequence[float]) -> List[Box]:
        """The machines' solids that a box could touch just now."""
        return [b for b in self._flat if b[1][0] > lo[0] and b[0][0] < hi[0] and b[1][1] > lo[1] and
                b[0][1] < hi[1] and b[1][2] > lo[2] and b[0][2] < hi[2]]

    def close(self, pos: Sequence[float]) -> bool:
        """Is a body near enough to one of them to be moved by it?"""
        return any(self.within(r, pos, 8.0) for r in self.reach.values())

    def touches_at(self, pos: Sequence[float]) -> bool:
        """Does any of them ever do anything to a body standing here, or come
        through it?  (Asked about places to stand and wait: a look at each all
        round its cycle.)"""
        view = View()
        for m, s in self.items:
            if not self.within(self.reach[int(s["id"])], pos, 1.0):
                continue
            whole = min(30.0, float(m.repeat(s) or 10.0))
            for step in range(24):
                t = whole * step / 24.0
                if any(car is not None and (_inside(pos, car, -0.5) or standing_on(pos, car))
                       for car in m.boxes(s, t, view)):
                    return True
                for dx, dz in ((0.0, 0.0), (1.2, 0.0), (-1.2, 0.0), (0.0, 1.2), (0.0, -1.2)):
                    if m.touch(s, t, Body([pos[0] + dx, pos[1], pos[2] + dz]), view):
                        return True
        return False

    @staticmethod
    def time(m: Machine, s: Spec, view: View) -> float:
        return view.clocks[s.get("clock") or m.clock]

    @staticmethod
    def live(s: Spec, view: View) -> bool:
        """(A machine marked ``tw`` is only there while the twist is on.)"""
        return not s.get("tw") or bool(view.twist)

    def boxes_at(self, view: View, only: Optional[Iterable[int]] = None) -> Dict[int, List[Optional[Box]]]:
        """Every machine's solids at a moment, by its id."""
        out: Dict[int, List[Optional[Box]]] = {}
        for m, s in self.solid:
            ident = int(s["id"])
            if only is not None and ident not in only:
                continue
            out[ident] = list(m.boxes(s, self.time(m, s, view), view)) if self.live(s, view) else []
        return out

    def _bounds(self, m: Machine, s: Spec) -> Optional[List[float]]:
        said = m.bounds(s)
        if said is not None:
            return list(said)
        if type(m).boxes is Machine.boxes or type(m).touch is not Machine.touch:
            return None
        view = View()
        whole = float(m.period(s) or 30.0)
        out = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]
        for step in range(161):
            for car in m.boxes(s, whole * step / 160.0, view):
                if car is not None:
                    for a in range(3):
                        out[a * 2] = min(out[a * 2], car[0][a])
                        out[a * 2 + 1] = max(out[a * 2 + 1], car[1][a])
        return [out[0] - 2.0, out[1] + 2.0, out[2] - 3.0, out[3] + 8.0, out[4] - 2.0, out[5] + 2.0] \
            if out[0] < 1e9 else None

    @staticmethod
    def within(bounds: Optional[Sequence[float]], pos: Sequence[float], pad: float = 0.0) -> bool:
        return bounds is None or (bounds[0] - pad <= pos[0] <= bounds[1] + pad and
                                  bounds[2] - pad <= pos[1] <= bounds[3] + pad and
                                  bounds[4] - pad <= pos[2] <= bounds[5] + pad)

    # ----------------------------------------------------- underfoot and aboard
    def standing(self, pos: Sequence[float], boxes: Dict[int, List[Optional[Box]]],
                 fixed: Optional[List[Box]] = None) -> Optional[Tuple[int, int]]:
        """The solid that has a body at ``pos``: (whose, which).  The one under
        the middle of it, or -- a foot on the edge of one and nothing else to
        stand on -- the nearest."""
        best, rank = None, None
        for ident, cars in boxes.items():
            for k, car in enumerate(cars):
                if not standing_on(pos, car):
                    continue
                far = math.hypot((car[0][0] + car[1][0]) / 2.0 - pos[0], (car[0][2] + car[1][2]) / 2.0 - pos[2])
                mine = (not over(pos, car), far)
                if rank is None or mine < rank:
                    best, rank = (ident, k), mine
        if best is not None and rank[0]:
            if fixed is None:
                fixed = self.fixed([pos[0] - 2.0, pos[1] - 1.0, pos[2] - 2.0], [pos[0] + 2.0, pos[1] + 1.0, pos[2] + 2.0])
            if any(standing_on(pos, b) for b in fixed):
                return None
        return best

    def spot(self, mark: Dict[str, Any], car: Box, spread: float = 0.0) -> Vec:
        """Where on a deck a mark aboard it is (and a rider among several
        stands, ``spread`` -1 to 1 across it)."""
        off = mark.get("off") or [0.0, 0.0]
        w, d = car[1][0] - car[0][0], car[1][2] - car[0][2]
        room = max(0.0, min(1.6, (max(w, d) - 3.4) / 2.0)) * spread
        return [(car[0][0] + car[1][0]) / 2.0 + off[0] + (room if w >= d else 0.0), car[1][1],
                (car[0][2] + car[1][2]) / 2.0 + off[1] + (0.0 if w >= d else room)]

    # ---------------------------------------------------------- reading a leg
    def ids(self, value: Any) -> List[int]:
        """The machines among a mark's ``haz`` (which may name others too)."""
        if value is None:
            return []
        return [int(v) for v in (value if isinstance(value, (list, tuple)) else [value]) if int(v) in self.by_id]

    def mine(self, i: int) -> bool:
        """Do the machines have a part in the leg from mark ``i``?"""
        if not 0 <= i < len(self.marks) - 1:
            return False
        a, b = self.marks[i], self.marks[i + 1]
        return a.get("on") is not None or b.get("on") is not None or a.get("ride") is not None or \
            a.get("use") is not None or bool(self.ids(a.get("haz")))

    def leg(self, i: int, view: View, k: Optional[int] = None, speed: float = RUN
            ) -> Tuple[bool, Optional[int], str, float]:
        """Set off on the leg from mark ``i`` at the moment ``view`` is, stood
        on the mark (or on its machine's box ``k``): does it get there?  Which
        box it ends on, what went wrong, and how long it took."""
        a, b = self.marks[i], self.marks[i + 1]
        party = set(self._party(i))
        cars = self.boxes_at(view, party)
        if a.get("on") is not None:
            mid = int(a["on"])
            car = cars[mid][k] if k is not None and k < len(cars.get(mid) or []) else None
            if car is None:
                return False, None, "there is nothing to stand on", 0.0
            start, on = self.spot(a, car), (mid, k)
        else:
            start, on = list(a["p"]), None
        goals: List[Optional[int]] = [None]
        if b.get("on") is not None:
            mid = int(b["on"])
            goals = [int(b["car"])] if b.get("car") is not None else self._near(start, cars.get(mid) or [], on, mid)
            if not goals:
                return False, None, "nothing comes near enough", 0.0
        said = ""
        for goal in goals:
            walker = Walker(self, view.later(), start, on, speed, party)
            ok, why = walker.run(a, b, goal)
            if ok:
                return True, goal, "", walker.age
            said = said or why
        return False, None, said, 0.0

    def _near(self, start: Sequence[float], cars: Sequence[Optional[Box]], on: Optional[Tuple[int, int]],
              mid: int) -> List[Optional[int]]:
        """The boxes worth trying for: the nearest few."""
        far = []
        for k, car in enumerate(cars):
            if car is None or on == (mid, k):
                continue
            c = self.spot({}, car)
            gap = math.hypot(c[0] - start[0], c[2] - start[2])
            if gap < 34.0 and -24.0 < c[1] - start[1] < 14.0:
                far.append((gap + abs(c[1] - start[1]), k))
        return [k for _, k in sorted(far)[:3]]

    def ready(self, i: int, view: View, k: Optional[int] = None) -> Tuple[bool, Optional[int], str]:
        """Would the leg from mark ``i`` go well, set off on now?  And a moment
        from now: a bot that goes in the last instant of a gap is a bot that is
        hit.  Every moment of a cycle is only ever run through once."""
        now = self._look(i, view, k)
        if not now[0]:
            return now
        soon = self._look(i, view.later(LOOK), k)
        return now if soon[0] else (False, None, soon[2])

    def _look(self, i: int, view: View, k: Optional[int]) -> Tuple[bool, Optional[int], str]:
        key: List[Any] = [i, k, view.twist, tuple(view.rates.values())]
        lead, into = self._lead(i), 0.0
        for ident in self._party(i):
            m, s = self.by_id[ident]
            t, whole = self.time(m, s, view), float(m.period(s) or 0.0)
            tick = (t % whole if whole else t) / LOOK + 1e-6
            key.append(int(tick))
            if ident == lead:
                into = (tick - int(tick)) * LOOK / max(0.1, view.rates[s.get("clock") or m.clock])
            state = view.state(s)
            if state is not None:
                key.append(int((t - state) / LOOK + 1e-6) if isinstance(state, (int, float)) else repr(state))
        where = tuple(key)
        found = self._ready.get(where)
        if found is None:
            if self.looks is not None:
                if self.looks <= 0:
                    return False, None, "it has not looked yet"
                self.looks -= 1
            if len(self._ready) > 20000:
                self._ready.clear()
            # what is remembered is how it goes from the very beginning of the
            # moment: ready() asks about the next one too, and a body that goes
            # between the two goes between two runs that both came good
            if into > 1e-3:
                view = view.later(-into)
            ok, goal, why, _ = self.leg(i, view, k)
            if ok and self.ids(self.marks[i].get("haz")) and self.marks[i].get("on") is None and \
                    self.marks[i + 1].get("on") is None:
                # held up a little on the way, it still has to be clear
                ok, _, why, _ = self.leg(i, view, k, RUN * 0.8)
            found = self._ready[where] = (ok, goal, why)
        return found

    def _lead(self, i: int) -> int:
        """The machine a leg is timed by."""
        a, b = self.marks[i], self.marks[i + 1]
        for mark, key in ((b, "on"), (a, "on"), (a, "ride"), (a, "use")):
            if mark.get(key) is not None:
                return int(mark[key])
        return next(iter(self.ids(a.get("haz"))), -1)

    def _party(self, i: int) -> List[int]:
        """The machines a leg could meet: the ones its marks name, and whatever
        else reaches as far as it."""
        cached = self._parties.get(i)
        if cached is not None:
            return cached
        a, b = self.marks[i], self.marks[i + 1]
        named = set(self.ids(a.get("haz")))
        named.update(int(m[key]) for m, key in ((a, "on"), (b, "on"), (a, "ride"), (a, "use")) if m.get(key) is not None)
        spans = [[p[0] - 5.0, p[0] + 5.0, p[1] - 3.0, p[1] + 12.0, p[2] - 5.0, p[2] + 5.0]
                 for p in (a["p"], b["p"])]
        spans += [self.reach[n] for n in named if self.reach.get(n)]
        box = [min(s[0] for s in spans), max(s[1] for s in spans), min(s[2] for s in spans),
               max(s[3] for s in spans), min(s[4] for s in spans), max(s[5] for s in spans)]
        for ident, r in self.reach.items():
            if r is not None and r[0] < box[1] and r[1] > box[0] and r[2] < box[3] and r[3] > box[2] and \
                    r[4] < box[5] and r[5] > box[4]:
                named.add(ident)
        self._parties[i] = out = sorted(named)
        return out

    def dodge(self, pos: Sequence[float], vel: Sequence[float], view: View,
              active: Optional[Sequence[Tuple[Machine, Spec]]] = None) -> bool:
        """Is one of them about to catch a body on the ground that would be
        clear of it if it jumped now?"""
        caught = False
        for m, s in self.active if active is None else active:
            if not self.live(s, view) or not self.within(self.reach[int(s["id"])], pos, 6.0):
                continue
            t, rate = self.time(m, s, view), view.rates[s.get("clock") or m.clock]
            for tau in (0.07, 0.14, 0.21, 0.28):
                p = [pos[0] + vel[0] * tau, pos[1], pos[2] + vel[2] * tau]
                fx = m.touch(s, t + tau * rate, Body(p, [vel[0], 0.0, vel[2]]), view)
                caught = caught or bool(fx and (fx.get("knock") or fx.get("back")))
                p[1] += JUMP * tau - GRAVITY / 2.0 * tau * tau
                fx = m.touch(s, t + tau * rate, Body(p, [vel[0], JUMP - GRAVITY * tau, vel[2]], False), view)
                if fx and (fx.get("knock") or fx.get("back")):
                    return False
        return caught

    # ----------------------------------------------------- a bot, leg by leg
    def act(self, mind: Dict[str, Any], i: int, pos: Sequence[float], air: bool, on: Optional[Tuple[int, int]],
            view: View, moment: float, patience: float = 6.0, clear: Optional[Callable[[], bool]] = None,
            spread: float = 0.0, boxes: Optional[Dict[int, List[Optional[Box]]]] = None) -> Optional["Move"]:
        """What a body whose next mark is ``i`` does about the machines this
        tick: where to, whether to jump, what it is up to -- or None, when it is
        none of the machines' business.  ``mind`` is its own, kept between
        ticks; the same for a bot in a race and for the route runner."""
        cars = boxes if boxes is not None else self.boxes
        note = mind.setdefault("machine", {})
        a = self.marks[i]
        # on the way to mark i already
        if note.get("go") is not None and note["go"] == i - 1:
            before = self.marks[i - 1]
            if a.get("on") is not None:
                if on is not None and on[0] == int(a["on"]) and (a.get("car") is None or on[1] == int(a["car"])):
                    note.update(go=None, since=moment)
                elif moment - note["at"] > note["for"]:
                    note.update(go=None)
                    return self._missed(i, pos, None if air else on)
                else:
                    car = (cars.get(int(a["on"])) or [None])[note["k"]] if note.get("k") is not None and \
                        note["k"] < len(cars.get(int(a["on"])) or []) else None
                    if car is None:
                        note.update(go=None)
                        return self._missed(i, pos, None if air else on)
                    return Move(i, self.aim(a, int(note["k"]), pos, air, note.get("vy", 0.0), view, spread), False,
                                "getting on %s" % self.name(int(a["on"])))
            elif math.hypot(a["p"][0] - pos[0], a["p"][2] - pos[2]) < 1.2 and abs(a["p"][1] - pos[1]) < 2.6 and not air:
                note.update(go=None)
            elif moment - note["at"] > note["for"]:
                note.update(go=None)
                return None
            else:
                zone = self._zone(before) if before.get("ride") is not None and not note.get("rode") else None
                return Move(i, zone or list(a["p"]), False, "going for it")
        if on is not None and not air and a.get("on") is None and i > 0 and \
                self.marks[i - 1].get("on") is not None and int(self.marks[i - 1]["on"]) == on[0] and \
                (math.hypot(a["p"][0] - pos[0], a["p"][2] - pos[2]) > 2.4 or abs(a["p"][1] - pos[1]) > 2.6):
            # come down on another of its decks, or never off it at all
            return Move(i - 1, None, False, "riding %s" % self.name(on[0]))
        if i + 1 >= len(self.marks):
            return None
        if a.get("on") is not None:
            if on is None or on[0] != int(a["on"]):
                return self._missed(i, pos, on) if not air else Move(i, None, False, "in the air")
            car = (cars.get(on[0]) or [None] * (on[1] + 1))[on[1]]
            stand = self.spot(a, car, spread) if car is not None else list(pos)
            k = on[1]
            text = "riding %s" % self.name(on[0])
        elif not self.mine(i) or air:
            return None
        else:
            stand, k = list(a["p"]), None
            if math.hypot(stand[0] - pos[0], stand[2] - pos[2]) > 2.4 or abs(stand[1] - pos[1]) > 2.6:
                return None                           # still on its way here
            b = self.marks[i + 1]
            what = next((v for v in (b.get("on"), a.get("ride"), a.get("use")) if v is not None), None)
            text = "waiting for %s" % self.name(int(what)) if what is not None else "waiting for a gap"
        if note.get("wait") != i:
            note.update(wait=i, since=moment)
        there = math.hypot(stand[0] - pos[0], stand[2] - pos[2]) <= SPOT
        ok, goal, _ = self.ready(i, view, k) if there else (False, None, "")
        if ok and clear is not None and not clear():
            ok = False
        if not ok and there and moment - note["since"] > patience:
            ok, goal = True, note.get("k") if self.marks[i + 1].get("on") is None else \
                (self._near(pos, cars.get(int(self.marks[i + 1]["on"])) or [], on, int(self.marks[i + 1]["on"])) or [None])[0]
            if self.marks[i + 1].get("on") is not None and goal is None:
                ok = False
        if not ok and there and k is None and moment - note["since"] > AGAIN and a.get("use") is None and \
                a.get("ride") is None and self.marks[i + 1].get("on") is None:
            # whatever was to open the way has shut it again: back, and do it again
            j = self._walk_back(i)
            if j < i:
                note.update(wait=None)
                return Move(j, list(self.marks[j]["p"]), False, "going back to do it again")
        if not ok:
            # a lever here, and nobody has had it lately: pull it
            pull = there and a.get("use") is not None and moment - note.get("pulled", -9.0) > 1.2
            if pull:
                note["pulled"] = moment
            return Move(i, None if there else stand, False, text, pull)
        note.update(go=i, at=moment, k=goal, wait=None, rode=False)
        note["for"] = 9.0 if a.get("ride") is not None else 4.0
        b = self.marks[i + 1]
        jump = int(a.get("how", 0)) == 1
        if b.get("on") is not None:
            target = self.aim(b, int(goal), pos, jump, JUMP if jump else 0.0, view, spread)
        else:
            target = (self._zone(a) if a.get("ride") is not None else None) or list(b["p"])
        return Move(i + 1, target, jump, "going for it")

    def _missed(self, i: int, pos: Sequence[float], on: Optional[Tuple[int, int]] = None) -> Optional["Move"]:
        """Not aboard after all: on from whichever of the others it has come
        down on, or back to the last mark on firm ground, if that is where it
        is, and try again."""
        seg = self.marks[i].get("seg")
        for j in range(i - 1, -1, -1):
            mark = self.marks[j]
            if mark.get("seg") != seg:
                break
            if mark.get("on") is not None:
                if on is not None and int(mark["on"]) == on[0]:
                    return Move(j, None, False, "having another go")
                continue
            if math.hypot(mark["p"][0] - pos[0], mark["p"][2] - pos[2]) < 16.0 and abs(mark["p"][1] - pos[1]) < 3.0:
                return Move(j, list(mark["p"]), False, "having another go")
            break
        return None

    def _walk_back(self, i: int) -> int:
        """The furthest mark back along the line that can be walked to."""
        j = i
        while j > 0:
            a, b = self.marks[j - 1], self.marks[j]
            if a.get("seg") != b.get("seg") or a.get("on") is not None or a.get("ride") is not None or \
                    int(a.get("how", 0)) != 0 or abs(a["p"][1] - b["p"][1]) > STEP:
                break
            j -= 1
        return j

    def _zone(self, mark: Dict[str, Any]) -> Optional[Vec]:
        """Where to walk to be taken by the ride a mark waits at."""
        found = self.by_id.get(int(mark["ride"]))
        zone = found[1].get("zone") if found else None
        if not zone:
            return None
        return [(zone[0] + zone[1]) / 2.0, mark["p"][1], (zone[2] + zone[3]) / 2.0]

    def aim(self, mark: Dict[str, Any], k: int, pos: Sequence[float], air: bool, vy: float, view: View,
            spread: float = 0.0) -> Vec:
        """Where to steer to come down on a deck that is on the move: where it
        will be when you get there."""
        m, s = self.by_id[int(mark["on"])]
        clock = s.get("clock") or m.clock
        t, rate = view.clocks[clock], view.rates[clock]
        target, eta = list(pos), 0.0
        for _ in range(3):
            car = (list(m.boxes(s, t + eta * rate, view)) or [None])[k]
            if car is None:
                return target
            target = self.spot(mark, car, spread)
            eta = math.hypot(target[0] - pos[0], target[2] - pos[2]) / RUN
            if air:
                # in the air there is no arriving before you come down
                fall = vy * vy + 2.0 * GRAVITY * (pos[1] - target[1])
                eta = max(0.0, (vy + math.sqrt(fall)) / GRAVITY) if fall > 0.0 else eta
        return target

    def name(self, ident: int) -> str:
        m, s = self.by_id[ident]
        return str(s.get("label") or m.label or "the %s" % m.kind)

    # ------------------------------------------------------------ the proof
    def prove(self, twist: str = "", rates: Optional[Dict[str, float]] = None) -> List[str]:
        """Run the machines' part of the course the way a bot does, from
        moments all round their cycles, and say what cannot be done (or, asked
        with a ``twist``, what cannot be done while that is on)."""
        out = []
        for mark in self.marks:
            for name in ("on", "ride", "use"):
                if mark.get(name) is not None and int(mark[name]) not in self.by_id:
                    return ["route %d: there is no machine %s on the course" % (mark["i"], mark[name])]
        for i in range(len(self.marks) - 1):
            a = self.marks[i]
            if not self.mine(i) or a.get("on") is not None:
                continue                      # (aboard already: proved from where it got on)
            end = i + 1
            while end < len(self.marks) - 1 and self.marks[end].get("on") is not None:
                end += 1
            party = [self.by_id[n] for n in self._party(i)]
            again = max([float(m.repeat(s) or 0.0) for m, s in party] + [2.0])
            whole = max([float(m.period(s) or 0.0) for m, s in party] + [2.0])
            where = "route %d -> %d (%s)" % (a["i"], self.marks[end]["i"], ",".join("%.1f" % v for v in a["p"]))
            seen = set()
            first = self._run_up(i)
            for start in range(6):
                view = View({c: again * start / 6.0 + start * 0.37 for c in CLOCKS}, rates, twist)
                limit = min(90.0, whole * 2.0) + 14.0
                said, _ = self._chain(i, end, view.later(), limit)
                if said and first < i:
                    # not by itself; but what a racer does on the way here may
                    # be what opens it (two plates, and the door they work)
                    said, _ = self._chain(first, end, view, limit * 2.0)
                if said and said not in seen:
                    seen.add(said)
                    out.append("%s: %s" % (where, said))
            gap = self.window(i) if not twist else None
            if not seen and gap is not None and gap < 0.3:
                out.append("%s: the longest gap to go in is %.1f s: nobody could hit it" % (where, gap))
        return out if twist else out + self.sweeps()

    def _chain(self, i: int, end: int, view: View, limit: float) -> Tuple[str, float]:
        """One body from mark ``i`` to mark ``end`` by way of whatever carries
        it, waiting wherever a bot would: what stopped it, and how long it took."""
        walker = self.walked = Walker(self, view, self.marks[i]["p"], None)
        walker.safe = 0.5
        mind: Dict[str, Any] = {}
        at = i
        floor = min([m["p"][1] for m in self.marks[i:end + 1]] +
                    [self.reach[int(m["on"])][2] for m in self.marks[i:end + 1]
                     if m.get("on") is not None and self.reach.get(int(m["on"]))]) - 9.0
        while walker.age < limit:
            if walker.pos[1] < max(floor, self.fall_y) and not walker.riding:
                return "it falls, at %.1f,%.1f,%.1f" % tuple(walker.pos), walker.age
            note = mind.setdefault("machine", {})
            if at == end and walker.settled(self.marks[end], 1.25):
                return "", walker.age
            note["vy"] = walker.vy
            if walker.rode:
                note["rode"], walker.rode = True, False
            walker.use = False
            move = self.act(mind, at, walker.pos, walker.air, walker.on, walker.view, walker.age, 1e9,
                            boxes=walker.cars)
            if move is None and at < end and not self.mine(at) and walker.settled(self.marks[at], 1.25):
                # a plain leg between two of theirs
                move = Move(at + 1, list(self.marks[at + 1]["p"]), int(self.marks[at].get("how", 0)) == 1, "")
            if move is None:
                # none of the machines' business: on to the mark it is making for
                move = Move(at, list(self.marks[at]["p"]), False, "")
            at = move.i
            walker.use = move.use
            why = walker.step(None if walker.riding else move.target, move.jump or walker.hop())
            if why:
                return "%s (at %.1f,%.1f,%.1f)" % ((why,) + tuple(walker.pos)), walker.age
        # say what the last leg it waited at has against it
        _, _, why = self._look(at if at < len(self.marks) - 1 else at - 1, walker.view, walker.on[1] if walker.on else None)
        return "still waiting at mark %d after %.0f s (%s)" % (
            self.marks[at]["i"], limit, why or "nothing it can see is wrong"), walker.age

    def window(self, i: int) -> Optional[float]:
        """The longest stretch of the cycle in which the leg from mark ``i``
        can be set off on, in seconds (None: the mark is aboard something, or
        the machines never repeat)."""
        a = self.marks[i]
        wholes = [float(self.by_id[n][0].repeat(self.by_id[n][1]) or 0.0) for n in self._party(i)]
        states = self.set_off(i)
        if a.get("on") is not None or not wholes or not (all(wholes) or states):
            return None
        span = 20.0 if states else min(60.0, max(wholes) * 3.0)
        best = run = 0.0
        for step in range(int(span / LOOK)):
            ok, _, _ = self._look(i, View({c: step * LOOK for c in CLOCKS}, states=dict(states)), None)
            run = run + LOOK if ok else 0.0
            best = max(best, run)
        return best

    def _run_up(self, i: int) -> int:
        """The first mark on firm ground of the stretch mark ``i`` is on: where
        whoever falls off it starts again."""
        j = i
        while j > 0 and self.marks[j - 1].get("seg") == self.marks[i].get("seg"):
            j -= 1
        while j < i and self.marks[j].get("on") is not None:
            j += 1
        return j

    def set_off(self, i: int, t: float = 0.0) -> Dict[int, Any]:
        """What a racer at mark ``i`` finds set off at ``t`` (on every clock)
        that the way on needs, by machine: the lever they have just pulled
        there, or -- if the leg never comes good by itself -- whatever they
        trod on on the way.  {} where it needs nothing."""
        a = self.marks[i]
        if a.get("use") is not None:
            m, s = self.by_id[int(a["use"])]
            fx = m.touch(s, t, Body(a["p"], use=True), View({c: t for c in CLOCKS})) or {}
            value = fx.get("fire")
            return {} if value is None or value is False else {int(s["id"]): t if value is True else value}
        first = self._run_up(i)
        if first >= i:
            return {}
        found = self._needs.get(i)
        if found is None:
            whole = max([float(self.by_id[n][0].period(self.by_id[n][1]) or 0.0) for n in self._party(i)] + [4.0])
            alone = any(self._look(i, View({c: k * 0.2 for c in CLOCKS}), None)[0] for k in range(int(min(60.0, whole) / 0.2)))
            found = {}
            if not alone and not self._chain(first, i, View(), 90.0)[0]:
                for ident, value in self.walked.view.states.items():
                    m, s = self.by_id[ident]
                    began, rest = (value[0], value[1:]) if isinstance(value, list) else (value, None)
                    if isinstance(began, (int, float)):
                        found[ident] = (began - self.time(m, s, self.walked.view), rest)
            self._needs[i] = found
        return {ident: t + ago if rest is None else [t + ago] + rest for ident, (ago, rest) in found.items()}

    def sweeps(self) -> List[str]:
        """Solids on the move that go through solids that are not."""
        out = []
        for m, s in self.solid:
            if s.get("through"):
                continue
            whole = float(m.period(s) or 30.0)
            hit = None
            steps = max(120, min(900, int(whole / 0.05)))
            for step in range(steps):
                view = View({c: whole * step / steps for c in CLOCKS}, twist="on" if s.get("tw") else "")
                for k, car in enumerate(m.boxes(s, whole * step / steps, view)):
                    if car is None:
                        continue
                    lo, hi = car
                    for b_lo, b_hi in self.fixed(lo, hi):
                        if all(b_hi[a] > lo[a] + 0.06 and b_lo[a] < hi[a] - 0.06 for a in range(3)):
                            hit = (k, [(b_lo[a] + b_hi[a]) / 2.0 for a in range(3)], whole * step / steps)
                            break
                    if hit:
                        break
                if hit:
                    out.append("%s (machine %d): its box %d goes through the solid at %.1f,%.1f,%.1f (%.1f s into "
                               "its cycle)" % ((self.name(int(s["id"])), s["id"], hit[0]) + tuple(hit[1]) + (hit[2],)))
                    break
        return out


class Move:
    """What :meth:`Shop.act` has a body do: its next mark, where to steer (None:
    stand still), whether to jump now, what it would say it was doing, and
    whether to press E."""

    __slots__ = ("i", "target", "jump", "doing", "use")

    def __init__(self, i: int, target: Optional[Vec], jump: bool, doing: str, use: bool = False):
        self.i, self.target, self.jump, self.doing, self.use = i, target, jump, doing, use


# ==================================================== a run in a bot's own head
class Walker:
    """A body run ahead of itself: a bot's legs (brain.step, tick for tick) and
    the machines as they will be.  A bot looks before it goes with one, and the
    route runner takes one through every machine on a course."""

    def __init__(self, shop: Shop, view: View, pos: Sequence[float], on: Optional[Tuple[int, int]],
                 speed: float = RUN, party: Optional[set] = None):
        self.shop, self.view, self.speed = shop, view, speed
        # (only the machines the leg could meet are worked out, if it says which)
        self.party = party
        self.active = [(m, s) for m, s in shop.active if party is None or int(s["id"]) in party]
        self.pos = [float(v) for v in pos]
        self.on = on
        self.vy = 0.0
        self.v = [0.0, 0.0, 0.0]
        self.air = False
        self.age = 0.0
        self.safe = 0.0                    # until then nothing catches it (it was never set down in front of it)
        self.drift = [0.0, 0.0]            # the speed of what it last stood on
        self.thrown: Optional[List[float]] = None       # [vx, vz, until]
        self.push = [0.0, 0.0]
        self.slow = self.pull = 1.0
        self.want = [0.0, 0.0]
        self.use = False                   # its hand is on the lever, this tick
        self.riding: Optional[Dict[str, Any]] = None
        self.rode = False                  # taken by a ride, or put somewhere, since anybody asked
        self.cars = shop.boxes_at(view, party)
        self._near: Tuple[Vec, List[Box]] = ([1e9, 0.0, 0.0], [])

    def fixed(self) -> List[Box]:
        """The solids that stay where they are round about, asked for again
        only when it has got some way from where it last asked."""
        at, found = self._near
        if abs(at[0] - self.pos[0]) > 6.0 or abs(at[2] - self.pos[2]) > 6.0 or abs(at[1] - self.pos[1]) > 6.0:
            p = self.pos
            found = self.shop.fixed([p[0] - 12.0, p[1] - 14.0, p[2] - 12.0], [p[0] + 12.0, p[1] + 20.0, p[2] + 12.0])
            self._near = (list(p), found)
        if not self.shop.tiled:
            return found
        out = list(found)
        for m, s in self.shop.tiled:
            for key, there in (m.tiles(s, self.shop.time(m, s, self.view), self.view) or {}).items():
                if there:
                    out += self.shop.tile_boxes.get(key) or []
        return out

    def solids(self) -> List[Box]:
        out = list(self.fixed())
        for cars in self.cars.values():
            out += [car for car in cars if car is not None]
        return out

    def settled(self, mark: Dict[str, Any], near: float = 1.0) -> bool:
        return not self.air and math.hypot(mark["p"][0] - self.pos[0], mark["p"][2] - self.pos[2]) < near and \
            abs(mark["p"][1] - self.pos[1]) < 1.2

    def hop(self) -> bool:
        """Would it jump now, over something about to catch it?"""
        return not self.air and not self.riding and self.shop.dodge(self.pos, self.v, self.view, self.active)

    def run(self, a: Dict[str, Any], b: Dict[str, Any], goal: Optional[int]) -> Tuple[bool, str]:
        """From ``a`` to ``b`` (aboard box ``goal`` of its machine), set off on
        now: does it get there, and if not why not."""
        shop = self.shop
        jump = int(a.get("how", 0)) == 1
        zone = shop._zone(a) if a.get("ride") is not None else None
        self.rode = False
        there = None if b.get("on") is not None else b["p"]
        top = self.pos[1]
        far = math.dist(self.pos, there) if there is not None else 24.0
        limit = far / 22.0 * 2.0 + 2.2 + (12.0 if zone else 0.0)
        floor = min(self.pos[1], (there or shop.aim(b, int(goal), self.pos, jump, JUMP, self.view))[1]) - 9.0
        while self.age < limit:
            if self.riding:
                target = None
            elif zone is not None and not self.rode:
                target = zone
            elif there is None:
                target = shop.aim(b, int(goal), self.pos, self.air or (jump and self.age == 0.0),
                                  JUMP if jump and self.age == 0.0 else self.vy, self.view)
            else:
                target = there
            why = self.step(target, (jump and self.age == 0.0) or self.hop())
            if why:
                return False, why
            if self.pos[1] < max(floor, shop.fall_y) and not self.riding:
                return False, "it falls short, at %.1f,%.1f,%.1f" % tuple(self.pos)
            if there is None:
                if self.on == (int(b["on"]), goal):
                    # (aboard -- but not by falling onto it on its way back underneath)
                    down = top - self.pos[1]
                    return (True, "") if down <= float(b.get("drop", DROP)) else \
                        (False, "it would be a drop of %.0f onto it" % down)
            elif (zone is None or self.rode) and self.settled(b):
                return True, ""
            elif jump and self.on is not None and self.age > 0.15 and zone is None:
                return False, "it comes down on %s" % shop.name(self.on[0])
        return False, "it never gets there (at %.1f,%.1f,%.1f)" % tuple(self.pos)

    # ------------------------------------------------------------- one tick
    def step(self, target: Optional[Sequence[float]], jump: bool = False) -> str:
        """The legs toward ``target``, then the machines' part.  What did it
        in, if anything did."""
        dt = TICK
        self.age += dt
        if self.riding:
            return self._carried(dt)
        if jump and not self.air:
            self.air, self.vy = True, JUMP
        vx = vz = 0.0
        moving = False
        self.want = [0.0, 0.0]
        if target is not None:
            dx, dz = target[0] - self.pos[0], target[2] - self.pos[2]
            dist = math.hypot(dx, dz)
            if dist >= 0.6:
                if not self.air and target[1] - self.pos[1] > STEP + 0.1 and dist < 7.0:
                    self.air, self.vy = True, JUMP
                pace = min(self.speed * self.slow, dist / dt)
                self.want = [dx / dist, dz / dist]
                vx, vz = dx / dist * pace, dz / dist * pace
                moving = True
        px, pz = self.push
        if self.air:
            px, pz = px + self.drift[0], pz + self.drift[1]
        if self.thrown is not None:
            if self.age <= self.thrown[2]:
                px, pz = px + self.thrown[0], pz + self.thrown[1]
            else:
                self.thrown = None
        if px or pz:
            vx, vz, moving = vx + px, vz + pz, True
        if moving or self.air or self.vy:
            self.vy -= GRAVITY * self.pull * self._gravity() * dt
            vel = [vx, self.vy, vz]
            reach = [abs(vx * dt) + HALF_W + 2.5, abs(self.vy * dt) + STEP + 1.0, abs(vz * dt) + HALF_D + 2.5]
            p = self.pos
            near = [b for b in self.solids() if b[1][0] > p[0] - reach[0] and b[0][0] < p[0] + reach[0] and
                    b[1][2] > p[2] - reach[2] and b[0][2] < p[2] + reach[2] and b[1][1] > p[1] - reach[1] and
                    b[0][1] < p[1] + HEIGHT + reach[1]]
            if moving and not self.air:
                vel[0], vel[2] = self._edge(near, vel[0], vel[2], target, dt)
            result = body_module.move(near, self.pos, vel, dt)
            if result.grounded and vel[1] <= 0.0:
                self.air, self.vy = False, 0.0
            else:
                self.air, self.vy = True, vel[1]
            vx, vz = vel[0], vel[2]
        self.v = [vx, self.vy, vz]
        return self._machines(dt)

    def _gravity(self) -> float:
        for z in self.shop.lowg:
            if in_rect(z["rect"], self.pos) and z["y0"] <= self.pos[1] <= z["y1"]:
                return float(z["g"])
        return 1.0

    def _edge(self, near: List[Box], vx: float, vz: float, target, dt: float) -> Tuple[float, float]:
        """A bot does not walk off an edge its line does not drop from
        (brain._edge_guard)."""
        x, y, z = self.pos
        if target is not None and target[1] < y - STEP - 0.2:
            return vx, vz
        if body_module.supported(near, x + vx * dt, y, z + vz * dt):
            return vx, vz
        if vx and body_module.supported(near, x + vx * dt, y, z):
            return vx, 0.0
        if vz and body_module.supported(near, x, y, z + vz * dt):
            return 0.0, vz
        return 0.0, 0.0

    def _machines(self, dt: float) -> str:
        """The world's own tick, as far as this body goes: the clocks, the
        solids that move (and it with them), and what else they do to it."""
        shop = self.shop
        was = self.cars
        self.on = None if self.air else shop.standing(self.pos, was, self.fixed())
        self.view.tick(dt)
        self.cars = shop.boxes_at(self.view, self.party)
        said = shop_carry(shop, self, was, self.cars, dt)
        if said:
            return said
        if shop.tiled and not self.air and self.on is None and \
                not any(standing_on(self.pos, b) for b in self.fixed()):
            self.air = True                       # the floor it was on has been switched off
        # belts, and whatever the machines do besides
        self.push, self.slow, self.pull = [0.0, 0.0], 1.0, 1.0
        if not self.air:
            for belt in shop.belts:
                if in_rect(belt["rect"], self.pos) and abs(self.pos[1] - belt["y"]) < 0.5:
                    self.push[0] += belt["v"][0]
                    self.push[1] += belt["v"][1]
        body = Body(self.pos, self.v, not self.air, None, self.want, self.use)
        for m, s in self.active:
            ident = int(s["id"])
            if not shop.live(s, self.view) or not shop.within(shop.reach[ident], self.pos):
                continue
            t = shop.time(m, s, self.view)
            body.on = self.on[1] if self.on is not None and self.on[0] == ident else None
            fx = m.touch(s, t, body, self.view)
            if not fx:
                continue
            if (fx.get("knock") or fx.get("back")) and self.age > self.safe:
                return "%s gets it" % shop.name(ident)
            if fx.get("fire") is not None and fx["fire"] is not False:
                self.view.states[ident] = t if fx["fire"] is True else fx["fire"]
            if fx.get("launch"):
                v = fx["launch"]
                self.air, self.vy = True, max(self.vy, float(v[1]))
                self.thrown = [float(v[0]), float(v[2]), self.age + float(fx.get("for", 1.5))]
            if fx.get("lift"):
                self.air, self.vy = True, max(self.vy, float(fx["lift"]))
            if fx.get("push"):
                self.push[0] += float(fx["push"][0])
                self.push[1] += float(fx["push"][1])
            if fx.get("slow") is not None:
                self.slow *= float(fx["slow"])
            if fx.get("pull") is not None:
                self.pull *= float(fx["pull"])
            if fx.get("to"):
                self.pos[:] = [float(v) for v in fx["to"]]
                self.air, self.vy, self.on, self.rode = False, 0.0, None, True
            if fx.get("ride") is not None:
                r = dict(fx["ride"])
                r.update({"from": list(self.pos), "t0": t})
                self.riding, self.rode = {"m": m, "s": s, "r": r, "age": 0.0}, True
                break
        return ""

    def _carried(self, dt: float) -> str:
        """A tick of a ride."""
        shop, ride = self.shop, self.riding
        self.view.tick(dt)
        self.cars = shop.boxes_at(self.view, self.party)
        ride["age"] += dt
        m, s = ride["m"], ride["s"]
        pos, vel, done = m.ride(s, ride["r"], ride["age"], shop.time(m, s, self.view), self.view)
        self.pos[:] = [float(v) for v in pos]
        if ride["age"] > 0.3 and body_module.blocked(self.fixed(), self.pos[0], self.pos[1] + 0.5, self.pos[2]):
            return "%s carries you through something" % shop.name(int(s["id"]))
        if done or ride["age"] > 14.0:
            self.riding = None
            self.air, self.vy, self.on = True, float(vel[1]), None
            self.thrown = [float(vel[0]), float(vel[2]), self.age + 0.35]
            self.drift = [0.0, 0.0]
        return ""


def shop_carry(shop: Shop, who, was: Dict[int, List[Optional[Box]]], now: Dict[int, List[Optional[Box]]],
               dt: float) -> str:
    """Take a body along with the solid under it (``who.on``), and out of the
    way of the ones that have come into it.  ``who`` has ``pos``, ``air``,
    ``vy``, ``on``, ``drift`` and ``fixed()``: a Walker, or a bot's stand-in in
    the race."""
    pos = who.pos
    fixed: Optional[List[Box]] = None
    if who.on is not None:
        ident, k = who.on
        old = was[ident][k]
        new = now[ident][k] if k < len(now.get(ident) or []) else None
        d = shifted(old, new, dt)
        if d is None:
            who.on, who.air, who.drift = None, True, [0.0, 0.0]
        else:
            who.drift = [d[0] / dt, d[2] / dt]
            fixed = who.fixed()
            if d[1] < 0.0 and body_module.blocked(fixed, pos[0], new[1][1], pos[2]):
                # a foot on the edge of something that stays where it is: the
                # deck goes down without them
                who.on, who.drift = None, [0.0, 0.0]
                who.air = not any(standing_on(pos, b) for b in fixed)
            else:
                pos[1] = new[1][1]
                if d[1] > 0.0 and body_module.blocked(fixed, pos[0], pos[1], pos[2]) and not draw_in(pos, new, fixed):
                    return "squashed"
                if d[0] or d[2]:
                    body_module.move(fixed, pos, [d[0] / dt, 0.0, d[2] / dt], dt)
                if not standing_on(pos, new):
                    who.on, who.air = None, True
    elif not who.air:
        who.drift = [0.0, 0.0]
    for ident, cars in now.items():
        old_cars = was.get(ident) or []
        for k, car in enumerate(cars):
            if car is None or (ident, k) == who.on or not _inside(pos, car):
                continue
            old = old_cars[k] if k < len(old_cars) else None
            d = shifted(old, car, dt) or [0.0, 0.0, 0.0]
            if fixed is None:
                fixed = who.fixed()
            said = shove(pos, who.air, car, [v / dt for v in d], fixed, dt)
            if said == "squash":
                return "squashed"
            if said == "up":
                who.on, who.air, who.vy = (ident, k), False, 0.0
                who.drift = [d[0] / dt, d[2] / dt]
            elif said == "down":
                who.vy = min(who.vy, d[1] / dt)
    return ""
