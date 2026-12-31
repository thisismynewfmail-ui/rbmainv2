"""What a map of Blackout Relay's rotation has of its own, besides itself.

Every map plays by the same rules (app/game/worlds/blackout_relay.py), and a
map needs nothing here to be a map.  Two things it may have:

**Moments.**  Something that happens on the map a few times a round, to
everybody at once -- the tide turns, the parade comes through, the lights of
the whole city go out.  A map declares them in its own module
(``RelayArea.moment`` in app/game/maps/relay/kit.py) and its rigs put on the
show; the server only keeps the time, so that every screen has it together,
says its name over the round, and tells the bots, who talk about it.  Nothing
about the round changes while one is on.  A map with moments needs no module
here: :class:`RelayRules` does it all.

**Rules.**  A map that wants to do more has a module here named after it, with
a class ``Rules(RelayRules)``.  It is loaded by name the first time a round is
set up on that map, and it is told about the round through the hooks below,
every one of which may be left out and none of which is called before
``start`` has been.  One that throws -- as it is loaded, or in the middle of a
round -- is put aside there and then (and says so on the console, and in the
tests), and the round goes on by the usual rules.
"""
from __future__ import annotations

import importlib
import traceback
from typing import Any, Dict, List, Tuple


class RelayRules:
    """A round on one map, as that map sees it.

    ``self.instance`` is the round (a BlackoutRelay: ``players``, ``flags``,
    ``captures``, ``broadcast``, ``push_event``, ``elapsed()``...) and
    ``self.area`` the map's record (``markers``, ``points``, ``extra``...)."""

    def __init__(self, instance, area: Dict[str, Any]):
        self.instance = instance
        self.area = area
        self.markers = area.get("markers") or {}
        self.schedule: List[Dict[str, Any]] = list(self.markers.get("moments") or [])
        self.moment = 0.0                   # the clock, as of this tick: use it, not time.time()
        self.on: Dict[str, float] = {}      # moment -> how far into it the round is
        self.seen: Dict[str, int] = {}      # moment -> how many times it has come

    # ------------------------------------------------- hooks for a map's own
    def start(self) -> None:
        """The round is under way on this map: a new one, or one that was
        asleep (``self.instance.elapsed()`` says how far in it is)."""

    def tick(self, dt: float, moment: float) -> None:
        """Twenty times a second while the round is live."""

    def state(self) -> Dict[str, Any]:
        """What the map's client script needs to know, sent to everybody once
        a second and to anybody who joins: rigs read it as ``ctx.own()``."""
        return {}

    def event(self, kind: str, data: Dict[str, Any]) -> None:
        """Something happened: ``flag_take``, ``flag_drop``, ``flag_return``,
        ``flag_capture``, ``lockdown``, ``overtime``, ``sudden_death``, with
        what the round said about it."""

    def killed(self, killer, victim) -> None:
        """Somebody went down (``killer`` may be None)."""

    def rode(self, player, ride: Dict[str, Any]) -> None:
        """Somebody got on one of the map's rides."""

    def action(self, player, message: Dict[str, Any]) -> None:
        """The map's client script sent ``{t: 'act', k: ..., ...}`` for this
        player.  It can say anything: check everything."""

    def errand(self, brain) -> bool:
        """A bot with its mind on the objective, and no flag in its hands, is
        about to plan its next few steps: send it somewhere (``brain.go(point,
        key)``) and return True, or leave it to it."""
        return False

    def selftest(self, result: Dict[str, Any]) -> List[Tuple[str, bool, Any]]:
        """(what, ok, detail) after the play test has run a round here."""
        return []

    # --------------------------------------------------------- the round's
    def step(self, dt: float, moment: float) -> None:
        self.moment = moment
        self._moments()
        self.tick(dt, moment)

    def _moments(self) -> None:
        elapsed = self.instance.elapsed()
        for spec in self.schedule:
            name = spec["id"]
            into, turn = when(spec, elapsed)
            if into >= 0.0:
                if name not in self.on:
                    self.seen[name] = self.seen.get(name, 0) + 1
                    self.instance.push_event("moment", m=name, what=spec["title"], line=spec["line"],
                                             lasts=spec["lasts"], n=turn + 1)
                self.on[name] = into
            elif self.on.pop(name, None) is not None:
                self.instance.push_event("moment_end", m=name)

    def moments(self) -> Dict[str, float]:
        """The moments that are on, and how far into each the round is."""
        return {name: round(into, 1) for name, into in self.on.items()}


def when(spec: Dict[str, Any], elapsed: float) -> Tuple[float, int]:
    """(seconds into a moment, which time round it is), or (-1, -1) between."""
    since = elapsed - float(spec["first"])
    if since < 0.0:
        return -1.0, -1
    every = max(float(spec["lasts"]) + 1.0, float(spec["every"]))
    turn = int(since // every)
    into = since - turn * every
    return (into, turn) if into < float(spec["lasts"]) else (-1.0, -1)


def set_aside(instance) -> None:
    """The rules of the map a round is on have thrown: everybody's take over,
    with the moments where they had got to."""
    plain = RelayRules(instance, instance.area)
    plain.on, plain.seen, plain.moment = instance.own.on, instance.own.seen, instance.own.moment
    instance.own = plain


def load(instance, area: Dict[str, Any]) -> RelayRules:
    """The rules of the map a round is on: its own, or everybody's."""
    name = "%s.%s" % (__name__, area.get("id", ""))
    try:
        return importlib.import_module(name).Rules(instance, area)
    except ModuleNotFoundError as exc:
        if exc.name == name:
            return RelayRules(instance, area)
        instance.own_error = repr(exc)
        traceback.print_exc()
    except Exception as exc:
        instance.own_error = repr(exc)
        traceback.print_exc()
    return RelayRules(instance, area)
