"""The twists of Plunder Bay's newer islands (app/game/worlds/plunder_bay.py).

The first twelve islands keep their twists in the world itself (the tide,
the kraken, the redcoats, the eruption, the maelstrom, the storm, the
geysers, the ghosts).  Every island built since that brings a mechanic of
its own names it in ``extra["twist"]``, and the world makes the matching
:class:`Twist` at the start of each haul and hands it the haul wherever a
twist can matter:

``setup``        read the island (its ``extra`` and ``points``), reset
``on`` / ``off`` the twist starts (after the warning) and ends
``run``          every tick while it is on; ``tick`` every tick of the haul
``npc_tick``     one of its own creatures (``npc_kinds``) takes a step
``npc_hurt``     one of them is hit: how much it takes (and what it does)
``npc_down``     one of them is cut down: what it leaves behind
``after_blast``  a ring of its own came down (``self.w.hazards``)
``bot_tick``     the bots react to it, every bot tick
``bot_job``      an errand worth running for this bot right now (True: done)
``bot_urgent``   a bot is busy with it and should not wander off to fight
``haul_weight``  how much a hauler should still want treasure at a spot
``move_scale``   how fast a bot can go through it
``snapshot``     what the clients draw of it (rides the snapshots as "tw")
``hud``          what the HUD says of it (rides the state as pb["tw"])
``join``         what somebody joining in the middle of it is told
``TESTS``        what the headless tests check once it has come round

A twist's numbers are its own; what it shares with the old ones is the
vocabulary: rings that are about to come down are ``hazards`` of the world
(so every bot steps out of them), creatures are the world's :class:`Npc`
(so everybody can shoot them and the bots see them), treasure is the
world's (``_new_item``, ``_launch``, ``_drop``), a feat counts for Old Salt
(``_feat``), and what happens goes out as ``pbx`` messages whose ``k``
starts ``tw_`` (static/js/worlds/plunder_bay_twists.js draws them).
"""
from __future__ import annotations

import math
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .. import instance as engine

# what each creature of the newer twists looks like to the rules: its body's
# half width, its height, where its head starts, what it is called in the
# kill feed, and where a bot aims on it.  (kind -> spec)
NPC_SHAPES: Dict[str, Dict[str, Any]] = {}
# the number each creature goes out as in the snapshots (the old three are
# 0, 1 and 2: the tentacle, the redcoat, the skeleton)
NPC_CODES: Dict[str, int] = {}
# what the twist is called in a bot's picture of the round
NAMES: Dict[str, str] = {}
# the checks the headless tests make once a twist has come round:
# kind -> [(name, ok(counts), detail(counts))]
TESTS: Dict[str, List[Tuple[str, Callable[[Dict[str, int]], bool],
                            Callable[[Dict[str, int]], Any]]]] = {}
# the creature states in which a creature is fighting (seen, shot, chased)
FIGHTING = ("idle", "wind", "walk", "aim", "run", "hunt", "sing", "grab")

KINDS: Dict[str, type] = {}


def flat(a: Sequence[float], b: Sequence[float]) -> float:
    return math.hypot(a[0] - b[0], a[2] - b[2])


def r2(values: Sequence[float], places: int = 2) -> List[float]:
    return [round(v, places) for v in values]


def creature(kind: str, code: int, half: float, height: float, head: float, name: str,
             aim: Tuple[float, float]) -> None:
    """Make a creature of a newer twist known to the rules."""
    NPC_SHAPES[kind] = {"half": half, "height": height, "head": head, "name": name, "aim": aim}
    NPC_CODES[kind] = code


def register(cls: type) -> type:
    KINDS[cls.kind] = cls
    if cls.title:
        NAMES[cls.kind] = cls.title
    if cls.tests:
        TESTS[cls.kind] = list(cls.tests)
    return cls


def make(world, kind: str) -> Optional["Twist"]:
    cls = KINDS.get(kind)
    return cls(world) if cls is not None else None


class Twist:
    """The do-nothing twist every real one starts from."""

    kind = ""
    title = ""                       # "the T-Rex": how a bot names it
    npc_kinds: Tuple[str, ...] = ()
    tests: Tuple[Any, ...] = ()

    def __init__(self, world):
        self.w = world
        self.extra: Dict[str, Any] = {}
        self.points: Dict[str, List[Dict[str, Any]]] = {}

    # ------------------------------------------------------------- helpers
    @property
    def on_now(self) -> bool:
        return bool(self.w.twist.get("on"))

    def count(self, key: str, amount: int = 1) -> None:
        self.w.counts[key] = self.w.counts.get(key, 0) + amount

    def marks(self, kind: str) -> List[List[float]]:
        return [list(m["p"]) for m in self.points.get(kind) or []]

    def say(self, k: str, **data: Any) -> None:
        msg = {"t": "pbx", "k": "tw_" + k}
        msg.update(data)
        self.w.broadcast(msg)

    def bots(self):
        if self.w.bots is None:
            return []
        return [b for b in self.w.bots.brains.values() if self.w.in_play(b.p)]

    # --------------------------------------------------------------- round
    def setup(self, area: Dict[str, Any], extra: Dict[str, Any],
              points: Dict[str, List[Dict[str, Any]]]) -> None:
        self.extra = extra
        self.points = points

    def on(self, moment: float) -> None:
        pass

    def run(self, dt: float, moment: float) -> None:
        pass

    def off(self, moment: float) -> None:
        pass

    def tick(self, dt: float, moment: float) -> None:
        if self.on_now:
            self.run(dt, moment)

    # ----------------------------------------------------------- creatures
    def npc_tick(self, npc, dt: float, moment: float) -> None:
        pass

    def npc_hurt(self, npc, attacker, amount: float, weapon: str) -> float:
        return amount

    def npc_down(self, npc, attacker, moment: float) -> None:
        pass

    def after_blast(self, h: Dict[str, Any], hits: int, moment: float) -> None:
        pass

    # ------------------------------------------------------------ the bots
    def bot_tick(self, moment: float) -> None:
        pass

    def bot_job(self, brain, mind: Dict[str, Any], moment: float,
                item: Optional[Dict[str, Any]]) -> bool:
        return False

    def bot_urgent(self, brain) -> bool:
        return False

    def haul_weight(self, pos: Sequence[float], p) -> float:
        return 1.0

    def move_scale(self, player) -> float:
        return 1.0

    # ------------------------------------------------------------ the client
    def snapshot(self) -> Any:
        return None

    def hud(self) -> Dict[str, Any]:
        return {}

    def join(self, player) -> None:
        pass
