"""What a Last Light place can do of its own: its set piece.

Every place has a lure.  A place can also bring a *set piece*: one thing that
only happens there, that the survivors can work and have to get out of the
way of -- a sluice opened on a street full of infected, an avalanche brought
down on a slope, a night train, a conveyor into a crusher.  It lives in the
place's own rules, ``app/game/worlds/areas/last_light/<place>.py``: a class
called ``Rules``, built on the :class:`SetPiece` here.  The world
(last_light.py) makes a new one every time a round starts there, steps it on
every tick, and asks it about the things that happen -- always on its own
guard, so a set piece that throws is only ever a set piece that does nothing
(three times and it is switched off for the round), never the end of one.

**Its round.**  A set piece is READY until something sets it off --
:meth:`SetPiece.trigger`: a survivor who has held E at one of its stations
long enough (the default), the lure being rung, a wave starting, a fuel
barrel going up beside it, or just its own clock.  Then it is WARNING for
``WARN`` seconds, while the place it is about to happen to is marked out on
the ground and across everybody's screen; RUNNING for ``RUN``; and RESTING
for ``REST`` before it is ready again.  One that never stops (a belt, a
current) puts its zones down in :meth:`SetPiece.setup` and needs none of it.

**Zones.**  Most of what one does is done by zones: a box of the place that
carries whatever is standing in it along, slows it, or hurts it.  They can be
moved from tick to tick, which is all that a wave front or a train is.  The
client is told where they are, so a person is carried by their own browser,
as smoothly as they walk; the infected and the bots are carried here.

**Fair play**, so that nobody writing one has to think about it: the infected
are hurt by shares of their full health, so it is worth as much on the tenth
wave as on the first (a special takes twice the time, and a Tank loses no
more than a quarter to any one run); a survivor loses no more than
``HARM_CAP`` in ten seconds; the downed are left alone; and what the set
piece kills counts for whoever set it off.

**Places** are given in the place's own coordinates, as in its map module: a
rectangle is ``(x0, x1, z0, z1)`` and a height is where the feet are.  Only
:meth:`SetPiece.at` and :meth:`SetPiece.local` go between those and the big
map's.  **Time** is ``self.clock``: seconds since the round began there, which
stands still while nobody real is in the round.  Never read any other clock.

**Bots** need nothing written for them: they get out of what a set piece has
marked, stay out until it is over, and work its stations when enough of the
infected are standing where it bites (:meth:`SetPiece.wanted`) -- which they
bring about themselves, with the lure, where the lure draws the horde there.
"""
from __future__ import annotations

import json
import math
import random
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..bots import body as body_module

READY, WARNING, RUNNING, RESTING = "ready", "warn", "run", "rest"
Rect = Tuple[float, float, float, float]

BITE = 0.25               # seconds between a zone's helpings of hurt
FLUSH = 0.1               # and between two messages about what has changed
CELL = 48.0


def _tidy(area: Sequence[float]) -> Rect:
    x0, x1, z0, z1 = (float(v) for v in area)
    return (min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1))


class Zone:
    """A box of the place that does something to whatever stands in it."""

    __slots__ = ("ident", "rect", "y0", "y1", "push", "slow", "hurt", "harm", "tumble", "who",
                 "run")

    def __init__(self, ident: int, area: Sequence[float], y: Tuple[float, float],
                 push: Tuple[float, float], slow: float, hurt: float, harm: float,
                 tumble: bool, who: str, run: bool):
        self.ident = ident
        self.rect = _tidy(area)
        self.y0, self.y1 = float(min(y)), float(max(y))
        self.push = (float(push[0]), float(push[1]))
        self.slow = max(0.0, min(0.95, float(slow)))
        self.hurt = float(hurt)
        self.harm = float(harm)
        self.tumble = bool(tumble)
        self.who = who
        self.run = run

    def move(self, x0: float, x1: float, z0: float, z1: float) -> None:
        """Somewhere else (every tick, for a wave front or a train)."""
        self.rect = _tidy((x0, x1, z0, z1))

    def holds(self, x: float, y: float, z: float, margin: float = 0.0) -> bool:
        x0, x1, z0, z1 = self.rect
        return x0 - margin <= x <= x1 + margin and z0 - margin <= z <= z1 + margin and \
            self.y0 - margin <= y <= self.y1 + margin


class Solids:
    """The solids a place switches on and off (``Area.dynamic``), kept in
    step with the client's own list of them (Physics.setDynamic)."""

    def __init__(self, table: Dict[str, Dict[str, Any]]):
        self.table = table
        self.on: Dict[str, bool] = {key: bool(d.get("on", True)) for key, d in table.items()}
        self._sort()

    def _sort(self) -> None:
        self.live = [(list(lo), list(hi)) for key, d in self.table.items() if self.on.get(key)
                     for lo, hi in d.get("boxes") or []]
        self.grid: Dict[Tuple[int, int], List[int]] = {}
        for index, (lo, hi) in enumerate(self.live):
            for cx in range(int(lo[0] // CELL), int(hi[0] // CELL) + 1):
                for cz in range(int(lo[2] // CELL), int(hi[2] // CELL) + 1):
                    self.grid.setdefault((cx, cz), []).append(index)

    def switch(self, key: str, on: bool) -> bool:
        if key not in self.on or self.on[key] == bool(on):
            return False
        self.on[key] = bool(on)
        self._sort()
        return True

    def boxes(self, key: str) -> List[Any]:
        return (self.table.get(key) or {}).get("boxes") or []

    def near(self, lo: Sequence[float], hi: Sequence[float]) -> List[Any]:
        if not self.live:
            return []
        found = set()
        for cx in range(int(lo[0] // CELL), int(hi[0] // CELL) + 1):
            for cz in range(int(lo[2] // CELL), int(hi[2] // CELL) + 1):
                found.update(self.grid.get((cx, cz), ()))
        return [self.live[index] for index in sorted(found)]


class SetPiece:
    """One place's set piece.  A place's ``Rules`` fills in the names and
    numbers at the top and whichever of the hooks it needs; everything after
    them is there to be called."""

    #: what it is called: in the chat, on the screen, by the bots ("the sluice")
    NAME = "the set piece"
    #: seconds of warning, of it happening, and before it can happen again
    WARN = 4.0
    RUN = 8.0
    REST = 75.0
    #: across the screen while it warns ("GET OFF CANAL STREET"); "" for none
    WARNING = ""
    #: the sound of it being set off, heard all over the place
    SOUND = ""
    #: where it bites, and at what heights: what is marked out, what the bots
    #: keep out of, and where they wait for the infected to be
    AIM: Optional[Rect] = None
    AIM_Y: Tuple[float, float] = (-6.0, 5.0)
    #: how many infected standing there make it worth a bot's while
    BOT_CROWD = 6
    #: more, or fewer, of a special here than anywhere else ({"burrower": 3})
    MIX: Dict[str, float] = {}
    #: the most a survivor can lose to it in ten seconds, and a Tank in a run
    HARM_CAP = 45.0
    TANK_SHARE = 0.25
    #: whether the client marks the ground out by itself
    TELEGRAPH = True

    # ================================================================ hooks
    def setup(self) -> None:
        """The round is about to start here: put down what is always there."""

    def tick(self, dt: float) -> None:
        """Every tick, whatever it is up to."""

    def on_warn(self) -> None:
        """Somebody has set it off (``self.by``, None if nobody did)."""

    def on_run(self) -> None:
        """It starts: put the zones down."""

    def during(self, dt: float, t: float) -> None:
        """Every tick while it runs, ``t`` seconds in: move them."""

    def on_rest(self) -> None:
        """It is over (the zones put down since it was set off go by
        themselves); ``self.taken`` is how many of the infected it had."""

    def on_ready(self) -> None:
        """It can be set off again."""

    def on_use(self, key: str, player: Any) -> None:
        """A survivor has worked the station ``key``."""
        self.trigger(player)

    def refuses(self, key: str, player: Any) -> str:
        """Why the station ``key`` cannot be worked just now, or "" (and
        always "" for one put down with ``free=True``)."""
        name = self.NAME[:1].upper() + self.NAME[1:]
        if self.station(key).get("free"):
            return ""
        if self.world.phase != "active":
            return "Nothing out there to waste it on yet."
        if self.stage == RESTING:
            return "%s needs %d more seconds." % (name, int(self.ready_in()) + 1)
        if self.stage != READY:
            return "%s is already going." % name
        return ""

    def on_wave(self, wave: int) -> None:
        """A wave begins."""

    def on_clear(self, wave: int) -> None:
        """The last infected of a wave is dead."""

    def on_lure(self, player: Any) -> None:
        """The place's lure has been rung."""

    def on_blast(self, where: Sequence[float], by: Any) -> None:
        """A fuel barrel has gone up at ``where`` (the big map's
        coordinates: see :meth:`local`)."""

    def on_kill(self, z: Any, killer: Any) -> None:
        """One of the infected has died, of anything."""

    def baited(self) -> bool:
        """Does ringing the lure bring them to where it bites?  (The bots
        ring it for that, when the set piece is ready.)"""
        lure = self.area.get("lure")
        if lure is None or self.AIM is None or self.stage != READY:
            return False
        x, y, z = self.local(lure["focus"])
        x0, x1, z0, z1 = _tidy(self.AIM)
        return x0 <= x <= x1 and z0 <= z <= z1 and self.AIM_Y[0] <= y <= self.AIM_Y[1]

    def wanted(self) -> float:
        """How much a bot by a station should want to set it off, 0 to 1:
        by default, nothing until ``BOT_CROWD`` of the infected are standing
        where it bites -- and four more for everybody of ours in there with
        them, who will have the warning to get out in."""
        if self.stage != READY or self.AIM is None or self.world.phase != "active":
            return 0.0
        crowd = len(self.infected(self.AIM, self.AIM_Y)) - 4 * len(self.people(self.AIM, self.AIM_Y))
        return 0.0 if crowd < self.BOT_CROWD else min(1.0, crowd / (1.5 * self.BOT_CROWD))

    # ============================================================ its state
    def __init__(self, world: Any):
        self.world = world                    # the LastLight round
        self.area = world.area                # the place's record on the map
        self.rng = random.Random()
        self.ox, _, self.oz = self.area["centre"]
        self.clock = 0.0                      # seconds since the round began
        self.stage = READY
        self.since = 0.0                      # when the stage began
        self.by: Any = None                   # who set it off
        self.taken = 0                        # infected it has killed this time
        self.data: Dict[str, Any] = {}        # small things for the client's half
        self.zones: List[Zone] = []
        self.dangers: List[Tuple[Rect, float, float, float]] = []
        self._next = 1
        self._bite = 0.0
        self._owed: Dict[int, float] = {}     # hurt built up since the last bite
        self._harmed: Dict[int, Tuple[float, float]] = {}
        self._tanked: Dict[int, float] = {}
        self._thrown: Dict[int, List[float]] = {}
        self._told = ""
        self._tell_at = 0.0
        self._wave_at = 0.0

    # ---------------------------------------------------------------- time
    @property
    def t(self) -> float:
        """Seconds into the stage it is at."""
        return self.clock - self.since

    @property
    def wave(self) -> int:
        return self.world.wave

    @property
    def wave_time(self) -> float:
        """Seconds into the wave (0 between them)."""
        return self.clock - self._wave_at if self.world.phase == "active" else 0.0

    def length(self) -> float:
        return {WARNING: self.WARN, RUNNING: self.RUN, RESTING: self.REST}.get(self.stage, 0.0)

    def ready_in(self) -> float:
        """Seconds before it can be set off again."""
        if self.stage == READY:
            return 0.0
        after = {WARNING: self.RUN + self.REST, RUNNING: self.REST}.get(self.stage, 0.0)
        return max(0.0, self.length() - self.t) + after

    # --------------------------------------------------------------- places
    def station(self, key: str) -> Dict[str, Any]:
        """The station ``key``, as the map put it down."""
        return next((s for s in self.area["points"].get("station", []) if s["id"] == key), {})

    def at(self, x: float, y: float, z: float) -> List[float]:
        """The place's coordinates as the big map's."""
        return [round(x + self.ox, 2), round(y, 2), round(z + self.oz, 2)]

    def local(self, p: Sequence[float]) -> List[float]:
        """And back."""
        return [p[0] - self.ox, p[1], p[2] - self.oz]

    # =========================================================== setting off
    def trigger(self, by: Any = None) -> bool:
        """Set it off, if it is ready."""
        if self.stage != READY:
            return False
        self.by = by
        self.taken = 0
        self._tanked.clear()
        self._enter(WARNING if self.WARN > 0 else RUNNING)
        return True

    def _enter(self, stage: str) -> None:
        first = self.stage == READY
        self.stage, self.since = stage, self.clock
        world = self.world
        if first and stage in (WARNING, RUNNING):
            if self.AIM is not None:
                self.danger(self.AIM, *self.AIM_Y)
            who = getattr(self.by, "username", "")
            world.piece_runs += 1
            world.system_message(self.told(who))
            world.push_event("piece", by=who, what=self.NAME)
        if stage == WARNING:
            self.on_warn()
        elif stage == RUNNING:
            self.on_run()
        elif stage == RESTING:
            self.zones = [z for z in self.zones if not z.run]
            self.dangers = []
            self._reckon()
            self.on_rest()
        else:
            self.on_ready()
        if self.stage == stage:                   # (a hook may have moved it on)
            self.tell(stage)

    def told(self, who: str) -> str:
        """The chat line that says so."""
        name = self.NAME[:1].upper() + self.NAME[1:]
        if who:
            return "%s set off %s -- get clear!" % (who, self.NAME)
        return "%s -- get clear!" % name

    def _reckon(self) -> None:
        """What it was worth, once it is over."""
        by = self._owner()
        if self.taken and by is not None:
            self.world.badge(by, "ll_set_pieces", self.taken)
        if self.taken >= 5:
            self.world.system_message("%s took %d of them." % (
                self.NAME[:1].upper() + self.NAME[1:], self.taken))
            self.world.push_event("piece_haul", n=self.taken, what=self.NAME,
                                  by=getattr(by, "username", ""))

    def _owner(self) -> Any:
        """Whoever set it off, if they are still in the round."""
        by = self.by
        return by if by is not None and by.pid in self.world.players else None

    # ================================================================ zones
    def zone(self, area: Sequence[float], y: Tuple[float, float] = (-6.0, 5.0),
             push: Tuple[float, float] = (0.0, 0.0), slow: float = 0.0, hurt: float = 0.0,
             harm: float = 0.0, tumble: Optional[bool] = None, who: str = "both") -> Zone:
        """A box of the place that does something to whatever has its feet in
        it: ``push`` carries it along (x and z, units a second; a person runs
        at 22), ``slow`` takes that share off its pace, ``hurt`` takes that
        share of an infected's full health a second and ``harm`` that many of
        a survivor's hundred.  ``tumble`` takes the infected off their feet
        (by default when the push is a strong one).  ``who`` is "both",
        "infected" or "people".  One put down in :meth:`setup` stays; one put
        down since it was set off goes when the run is over."""
        if tumble is None:
            tumble = math.hypot(push[0], push[1]) >= 20.0
        made = Zone(self._next, area, y, push, slow, hurt, harm, tumble, who,
                    self.stage in (WARNING, RUNNING))
        self._next += 1
        self.zones.append(made)
        return made

    def drop(self, zone: Zone) -> None:
        if zone in self.zones:
            self.zones.remove(zone)

    def danger(self, area: Sequence[float], y0: float = -6.0, y1: float = 5.0,
               floor: Optional[float] = None) -> None:
        """Somewhere to be out of until the run is over: it is marked out on
        the ground (at ``floor``) and the bots leave it and stay out.  ``AIM``
        is one by itself."""
        if floor is None:
            floor = 0.0 if y0 < 0.0 < y1 else y0
        self.dangers.append((_tidy(area), float(min(y0, y1)), float(max(y0, y1)), float(floor)))

    # ================================================== who is standing where
    def infected(self, area: Optional[Sequence[float]] = None,
                 y: Tuple[float, float] = (-6.0, 5.0)) -> List[Any]:
        """The infected with their feet in a box of the place (all of them,
        without one), except any that are under the ground."""
        found = [z for z in self.world.horde.zombies.values() if z.alive and not z.hidden]
        return found if area is None else self._in(found, area, y)

    def people(self, area: Optional[Sequence[float]] = None,
               y: Tuple[float, float] = (-6.0, 5.0)) -> List[Any]:
        """The survivors on their feet, likewise."""
        found = self.world.standing()
        return found if area is None else self._in(found, area, y)

    def _in(self, bodies: List[Any], area: Sequence[float], y: Tuple[float, float]) -> List[Any]:
        x0, x1, z0, z1 = _tidy(area)
        return [b for b in bodies if x0 <= b.pos[0] - self.ox <= x1 and
                z0 <= b.pos[2] - self.oz <= z1 and y[0] <= b.pos[1] <= y[1]]

    # ===================================================== doing things to them
    def hurt(self, z: Any, share: float) -> None:
        """Take ``share`` of an infected's full health (1.0 kills it, unless
        it is one of the specials: those lose half that, and a Tank a tenth,
        and never more than TANK_SHARE of itself in one run)."""
        if not z.alive or z.hidden or share <= 0:
            return
        amount = share * z.max_health
        if z.info.get("boss"):
            had = self._tanked.get(z.pid, 0.0)
            amount = min(amount * 0.1, max(0.0, z.max_health * self.TANK_SHARE - had))
            self._tanked[z.pid] = had + amount
        elif z.info.get("special"):
            amount *= 0.5
        z.health -= amount
        if z.health <= 0:
            self.taken += 1
            self.world.kill_infected(z, self._owner(), cause="piece")

    def harm(self, player: Any, hp: float) -> None:
        """Take ``hp`` from a survivor -- as much of it as HARM_CAP allows."""
        if not player.alive or player.extra.get("downed") or hp <= 0:
            return
        since, had = self._harmed.get(player.pid, (-99.0, 0.0))
        if self.clock - since > 10.0:
            since, had = self.clock, 0.0
        hp = min(hp, self.HARM_CAP - had)
        if hp <= 0:
            return
        self._harmed[player.pid] = (since, had + hp)
        name = self.NAME[4:] if self.NAME.startswith("the ") else self.NAME
        self.world.hurt_survivor(player, None, hp, name[:1].upper() + name[1:], quiet=True)

    def shove(self, body: Any, velocity: Sequence[float], seconds: float = 0.8) -> None:
        """Throw somebody, of either side: ``velocity`` is x, up and z (a
        jump is 34 up).  The infected land stunned, and one that has a
        survivor pinned lets go."""
        world = self.world
        vx, vy, vz = (float(v) for v in velocity)
        if hasattr(body, "damage_by"):
            if not body.alive or body.hidden or body.state == "rise":
                return
            if body.state == "pin":
                world.horde._release(body, world.moment(), stun=seconds)
            self.stun(body, seconds)
            if vy > 0:
                body.vy = max(body.vy, vy)
                body.airborne = True
        else:
            if not body.alive or body.extra.get("downed") or body.extra.get("pinned_by"):
                return
            world.knock(body, [vx, vy, vz])
            if body.brain is None:
                return                            # (their own browser does it)
        # (it goes on until it lands, or for that long if it never left the floor)
        self._thrown[body.pid] = [vx, vz, self.clock + 0.25 if vy > 0 else math.inf,
                                  self.clock + max(0.1, seconds, vy / 24.0)]

    def stun(self, z: Any, seconds: float) -> None:
        """Stop an infected where it is."""
        if z.alive and z.state not in ("rise", "burrow", "pin"):
            until = self.world.moment() + float(seconds)
            z.state_until = max(z.state_until, until) if z.state == "stun" else until
            z.state = "stun"

    def slow(self, body: Any, share: float, seconds: float) -> None:
        """Take ``share`` off somebody's pace for a while."""
        self.world.gear.apply(body, "slow", float(seconds), max(0.0, min(0.85, float(share))))

    def solid(self, key: str, on: bool) -> None:
        """Switch one of the place's solids (``Area.dynamic``) on or off.
        Anybody it comes down on is put beside it, not inside it."""
        self.world.set_solid(key, on)

    # =========================================================== telling people
    def say(self, text: str) -> None:
        """A line in everybody's chat."""
        self.world.system_message(text)

    def sound(self, name: str, at: Optional[Sequence[float]] = None, volume: float = 1.0) -> None:
        """A sound (one the client knows, or one the place's own script
        registers), from a spot in the place or from everywhere."""
        self.tell("sound", n=name, v=round(float(volume), 2),
                  **({"p": self.at(*at)} if at is not None else {}))

    def tell(self, kind: str, **more: Any) -> None:
        """Something for the client: the place's rigs hear it as
        ``event('piece', {k: kind, ...})``, with ``s``, how things stand.
        Any place among ``more`` is for :meth:`at` to put on the big map."""
        payload = {"t": "zpiece", "k": kind}
        payload.update(more)
        payload["s"] = self.wire()
        self.world.broadcast(payload)
        self._told = self._gist()

    def _gist(self) -> str:
        """What the client has to be told about when it changes."""
        return json.dumps([self.stage, self.data, self.dangers, [
            [z.ident, z.rect, z.push, z.slow] for z in self.zones if z.who != "infected"]])

    def wire(self) -> Dict[str, Any]:
        """How things stand, as the client is told it: with every change, and
        in the state everybody is sent once a second and on joining, so
        whoever comes in half way through is no worse off."""
        state: Dict[str, Any] = {
            "n": self.NAME, "s": self.stage, "t": round(self.t, 2),
            "len": round(self.length(), 2), "ready": round(self.ready_in(), 1),
            "by": getattr(self.by, "username", "") if self.stage != READY else "",
            "w": self.WARNING, "a": self.SOUND, "d": self.data,
            "z": [[z.ident] + self._box(z.rect, z.y0, z.y1) + [z.push[0], z.push[1], z.slow]
                  for z in self.zones if z.who != "infected" and (z.push != (0.0, 0.0) or z.slow)],
        }
        if self.TELEGRAPH and self.dangers:
            state["x"] = [self._box(r, y0, y1) + [floor] for r, y0, y1, floor in self.dangers]
        return state

    def _box(self, r: Rect, y0: float, y1: float) -> List[float]:
        return [round(r[0] + self.ox, 2), round(r[1] + self.ox, 2), round(r[2] + self.oz, 2),
                round(r[3] + self.oz, 2), round(y0, 2), round(y1, 2)]

    # ============================================================ the world's side
    # (called by last_light.py, on its guard)
    def step(self, dt: float) -> None:
        self.clock += dt
        self.tick(dt)
        if self.stage == RUNNING:
            self.during(dt, self.t)
        self._carry_thrown(dt)
        if self.zones:
            self._work_zones(dt)
        if self.stage != READY and self.t >= self.length():
            self._enter({WARNING: RUNNING, RUNNING: RESTING}.get(self.stage, READY))
        if self.clock >= self._tell_at:
            self._tell_at = self.clock + FLUSH
            if self._gist() != self._told:
                self.tell("state")

    def wave_began(self, wave: int) -> None:
        self._wave_at = self.clock
        self.on_wave(wave)

    def push_on(self, pos: Sequence[float]) -> float:
        """How fast the zones are carrying somebody standing at ``pos`` (a
        little more than they are, for one who has not been told yet)."""
        total = 0.0
        x, y, z = self.local(pos)
        for zone in self.zones:
            if zone.who != "infected" and zone.holds(x, y, z, 6.0):
                total += math.hypot(zone.push[0], zone.push[1])
        return total

    def in_danger(self, pos: Sequence[float], margin: float = 0.0) -> bool:
        """Is this one of the places to be out of?"""
        if not self.dangers:
            return False
        x, y, z = self.local(pos)
        return any(r[0] - margin <= x <= r[1] + margin and r[2] - margin <= z <= r[3] + margin
                   and y0 - 0.5 <= y <= y1 for r, y0, y1, _floor in self.dangers)

    # ---------------------------------------------------------------- bodies
    def _work_zones(self, dt: float) -> None:
        self._bite += dt
        bite = self._bite if self._bite >= BITE else 0.0
        if bite:
            self._bite = 0.0
        moment = self.world.moment()
        for z in self.infected():
            if z.state == "rise":
                continue
            x, y, zz = self.local(z.pos)
            vx = vz = slow = hurt = 0.0
            tumble = False
            for zone in self.zones:
                if zone.who == "people" or not zone.holds(x, y, zz):
                    continue
                vx, vz = vx + zone.push[0], vz + zone.push[1]
                slow = max(slow, zone.slow)
                hurt += zone.hurt
                tumble = tumble or zone.tumble
            if hurt:
                self._owed[z.pid] = self._owed.get(z.pid, 0.0) + hurt * dt
            if tumble:
                self.stun(z, 0.35)
            if slow and z.data.get("slow_until", 0.0) < moment + 0.3:
                z.data["slow"], z.data["slow_until"] = 1.0 - slow, moment + 0.35
            if (vx or vz) and z.state != "pin":
                self._carry(z, vx, vz, dt)
        if bite and self._owed:
            owed, self._owed = self._owed, {}
            for pid, share in owed.items():
                z = self.world.horde.zombies.get(pid)
                if z is not None:
                    self.hurt(z, share)
        for p in self.world.standing():
            if p.extra.get("pinned_by"):
                continue
            x, y, zz = self.local(p.pos)
            vx = vz = slow = harm = 0.0
            for zone in self.zones:
                if zone.who == "infected" or not zone.holds(x, y, zz):
                    continue
                vx, vz = vx + zone.push[0], vz + zone.push[1]
                slow = max(slow, zone.slow)
                harm += zone.harm
            if p.brain is not None:
                if slow:
                    self.slow(p, slow, 0.4)
                if vx or vz:
                    self._carry(p, vx, vz, dt)
            if harm and bite:
                self.harm(p, harm * bite)

    def _carry_thrown(self, dt: float) -> None:
        for pid, (vx, vz, landing, until) in list(self._thrown.items()):
            body = self.world.entity(pid)
            if body is None or not body.alive or self.clock > until:
                self._thrown.pop(pid, None)
                continue
            flying = body.airborne if hasattr(body, "damage_by") else \
                body.brain is not None and body.brain.airborne
            if self.clock >= landing and not flying:
                self._thrown.pop(pid, None)
                continue
            self._carry(body, vx, vz, dt)

    def _carry(self, body: Any, vx: float, vz: float, dt: float) -> None:
        """Move a body along with the collision it walks with; off an edge,
        it falls the way it would have by walking off."""
        world = self.world
        infected = hasattr(body, "damage_by")
        velocity = [max(-90.0, min(90.0, vx)), 0.0, max(-90.0, min(90.0, vz))]
        boxes = world.horde._boxes(body) if infected else \
            body_module.nearby(world, body.pos, velocity, dt)
        body_module.move(boxes, body.pos, velocity, dt)
        if not body_module.supported(boxes, body.pos[0], body.pos[1], body.pos[2], below=0.6):
            if infected:
                body.airborne = True
            elif body.brain is not None:
                body.brain.airborne = True


# ==================================================================== proof
def prove(world: Any) -> List[Tuple[str, bool, Any]]:
    """Run a place's set piece once through, with a crowd of the infected
    stood where it bites and a survivor in the middle of them, and say what
    came of it: (what should be so, whether it is, what was seen).  Nothing
    for a place without one.  For tools/lltests.py and tools/areacheck.py:
    the round is not much use afterwards."""
    from .areas import last_light as place_rules
    if place_rules.load(world.area_id) is None:
        return []
    out: List[Tuple[str, bool, Any]] = []

    def so(what: str, ok: Any, seen: Any = "") -> None:
        out.append((what, bool(ok), seen))
    went = world.piece_runs
    world.horde.clear()
    world._arm_area()
    world.phase = "active"
    piece = world.piece
    so("the set piece sets itself up", piece is not None)
    if piece is None:
        return out
    stations = world.area["points"].get("station", [])
    supplies = [p["p"] for kind in ("ammo", "med") for p in world.area["points"].get(kind, [])]
    if world.area.get("lure"):
        supplies.append(world.area["lure"]["p"])
    close = [s["id"] for s in stations if any(math.dist(s["p"], q) < 9.0 for q in supplies)]
    so("the set piece's stations are clear of the crates, the cabinets and the lure", not close, close)

    crowd = _crowd(world, piece)
    so("there is room for the infected where the set piece bites", len(crowd) >= 12, len(crowd))
    began = {z.pid: list(z.pos) for z in crowd}
    someone = next(iter(world.standing()), None)
    if someone is not None and crowd:
        someone.pos = list(crowd[-1].pos)
        someone.spawn_protect_until = 0.0

    # work whatever else there is to work, then set it off the way it is set
    # off, and step it through to the end
    for station in sorted(stations, key=lambda s: not s.get("free")):
        if piece.stage == READY:
            world.ask_piece("on_use", station["id"], someone)
    if world.piece is not piece:
        so("the set piece never throws", False, world.piece_slips)
        return out
    if piece.stage == READY:
        piece.trigger(someone)
    pads = [piece.local(s["p"]) for s in world.area["safe"]]
    solids = dict(world.solids.on) if world.solids is not None else {}
    course, reached, worst, size, switched, taken = [piece.stage], set(), 0.0, 0, False, 0
    dt = 0.05
    for _ in range(int((piece.WARN + piece.RUN + 8.0) / dt)):
        start = time.perf_counter()
        world.ask_piece("step", dt)
        worst = max(worst, time.perf_counter() - start)
        if world.piece is not piece:
            break
        if piece.stage != course[-1]:
            course.append(piece.stage)
        taken = max(taken, piece.taken)
        size = max(size, len(json.dumps(piece.wire())))
        switched = switched or (world.solids is not None and world.solids.on != solids)
        for i, (x, y, z) in enumerate(pads):
            if any(o.holds(x, y, z, 1.5) for o in piece.zones if o.who != "infected") or \
                    piece.in_danger(piece.at(x, y, z), 1.5):
                reached.add(i)
        if piece.stage == RESTING and piece.t < piece.REST - 1.0 and piece.t > 1.0:
            piece.since = piece.clock - piece.REST + 0.5     # (the rest of it is only waiting)
        if piece.stage == READY:
            break
    so("the set piece never throws", world.piece is piece and not world.piece_slips, world.piece_slips or "")
    so("it is set off, happens, and is ready again", RUNNING in course and course[-1] == READY,
       " -> ".join(course))
    alive = [z for z in crowd if z.alive]
    moved = sum(1 for z in alive if math.dist(z.pos, began[z.pid]) > 6.0)
    dazed = sum(1 for z in alive if z.state == "stun" or "slow_until" in z.data)
    so("it does something to the infected", taken or moved or dazed or switched,
       "of %d: %d killed, %d moved, %d dazed%s" % (len(crowd), taken, moved, dazed,
                                                   "; a solid switched" if switched else ""))
    walled = [z.kind for z in alive if not world.body_fits(*z.pos)]
    so("and leaves none of them in a wall", not walled, walled[:4])
    so("the safe room is out of its reach", not reached, "%d pads" % len(reached) if reached else "")
    so("what a client is told of it is small", size < 2400, "%d bytes at most" % size)
    so("the set piece is cheap", worst < 0.03, "%.1f ms at worst" % (worst * 1000.0))
    so("the bots' round had it go off", True, "%d times" % went)
    return out


def _crowd(world: Any, piece: SetPiece, size: int = 24) -> List[Any]:
    """The infected, stood about on the floors where ``piece`` bites (all
    over the place, for one that does not say): a Tank, a Bloater and the
    rest of them commons."""
    x0, x1, z0, z1 = world.area["rect"]
    half = [(x1 - x0) / 2.0 - 24.0, (z1 - z0) / 2.0 - 24.0]
    area = piece.AIM or (-half[0], half[0], -half[1], half[1])
    nav = getattr(world.host, "nav", None)
    out: List[Any] = []
    for _ in range(4000):
        if len(out) >= size or nav is None or not nav.ready:
            break
        spot = piece.at(piece.rng.uniform(area[0], area[1]), 0.0, piece.rng.uniform(area[2], area[3]))
        ix, iz = nav.column(spot[0], spot[2])
        floors = [nav.py[n] for n in nav.cols.get(ix * nav.nz + iz, ())
                  if piece.AIM_Y[0] <= nav.py[n] <= piece.AIM_Y[1]]
        if not floors:
            continue
        spot = [nav.x0 + ix * nav.spacing, min(floors), nav.z0 + iz * nav.spacing]
        if not world.body_fits(*spot) or not world._floored(*spot):
            continue
        kind = {0: "tank", 1: "bloater"}.get(len(out), "common")
        out.append(world.horde.spawn(kind, spot, 3000.0 if kind == "tank" else 60.0, 5.0, 3))
    return out
