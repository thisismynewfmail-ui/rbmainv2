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

and, for what a newer island may want besides:

``use``          E was pressed: something of the island's own to work (a
                 winch, a lever, a gong) -- at once, or held down (``hold``,
                 and then ``held`` once it has been)
``picked`` ``dropped`` ``banked``   treasure changes hands, or is home
``spawned`` ``killed`` ``rode``     somebody comes in, goes down, takes a ride
``can_jump`` ``can_fire`` ``gravity`` ``hurt``   what a body can do, how hard
                 the ground pulls at it, how much a hit takes off it

**A newer island's twist lives in a module of its own**, not in here:
app/game/worlds/areas/plunder_bay/<island>.py, loaded the first time a haul
is set up there, registers its class with :func:`register` and its creatures
with :func:`creature`, under names that start with the island's id.

A twist's numbers are its own; what it shares with the old ones is the
vocabulary: rings that are about to come down are ``hazards`` of the world
(so every bot steps out of them), creatures are the world's :class:`Npc`
(so everybody can shoot them and the bots see them), treasure is the
world's (``_new_item``, ``_launch``, ``_drop``), a feat counts for Old Salt
(``_feat``), and what happens goes out as ``pbx`` messages whose ``k``
starts ``tw_`` (static/js/worlds/plunder_bay_twists.js draws them).
"""
from __future__ import annotations

import heapq
import math
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .. import instance as engine
from ..instance import GRAVITY, normalise

# what each creature of the newer twists looks like to the rules: its body's
# half width, its height, where its head starts, what it is called in the
# kill feed, and where a bot aims on it.  (kind -> spec)
NPC_SHAPES: Dict[str, Dict[str, Any]] = {}
# the number each creature goes out as in the snapshots (the old three are
# 0, 1 and 2: the tentacle, the redcoat, the skeleton); one that was given
# no number goes out under its own name
NPC_CODES: Dict[str, Any] = {}
# what the twist is called in a bot's picture of the round
NAMES: Dict[str, str] = {}
# the checks the headless tests make once a twist has come round:
# kind -> [(name, ok(counts), detail(counts))]
TESTS: Dict[str, List[Tuple[str, Callable[[Dict[str, int]], bool],
                            Callable[[Dict[str, int]], Any]]]] = {}
# the creature states in which a creature is fighting (seen, shot, chased);
# a singing siren is not one of them -- a body only turns on her once her
# song has hold of it (or it decides to)
FIGHTING = ("idle", "wind", "walk", "aim", "run", "hunt", "grab")

KINDS: Dict[str, type] = {}


def flat(a: Sequence[float], b: Sequence[float]) -> float:
    return math.hypot(a[0] - b[0], a[2] - b[2])


def r2(values: Sequence[float], places: int = 2) -> List[float]:
    return [round(v, places) for v in values]


def creature(kind: str, code: Optional[int], half: float, height: float, head: float, name: str,
             aim: Tuple[float, float], fights: Sequence[str] = ()) -> None:
    """Make a creature of a newer twist known to the rules.  ``code`` None
    sends it out under its own name (which is what an island's own module
    does: nobody has to agree on numbers); ``fights`` are states of its own,
    besides the usual ones, in which the bots see, shoot and chase it."""
    NPC_SHAPES[kind] = {"half": half, "height": height, "head": head, "name": name, "aim": aim,
                        "fights": tuple(fights)}
    NPC_CODES[kind] = kind if code is None else code


def fighting(npc) -> bool:
    """Is this creature in the fight right now -- one the bots see, shoot
    and chase, and a gunner lays the cannon on?"""
    return npc.state in FIGHTING or (npc.shape is not None and npc.state in npc.shape.get("fights", ()))


def register(cls: type) -> type:
    KINDS[cls.kind] = cls
    if cls.title:
        NAMES[cls.kind] = cls.title
    if cls.tests:
        TESTS[cls.kind] = list(cls.tests)
    return cls


def ballistic(a: Sequence[float], b: Sequence[float], seconds: float) -> List[float]:
    """The velocity that carries a thing from a to b in ``seconds``."""
    t = max(0.2, seconds)
    return [(b[0] - a[0]) / t, (b[1] - a[1] + 0.5 * GRAVITY * t * t) / t, (b[2] - a[2]) / t]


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

    def throw(self, kind: str, origin: Sequence[float], to_xz: Sequence[float], seconds: float,
              moment: float, src: str = "spew", feat: bool = True) -> Dict[str, Any]:
        """A piece of treasure flung from ``origin`` to the ground at
        (x, z) -- a feat to pick up, by default (Old Salt)."""
        x, z = to_xz[0], to_xz[-1]
        to = [x, self.w._ground_at(x, z, max(origin[1], 0.0) + 30.0), z]
        item = self.w._new_item(kind, origin, src)
        item["feat"] = feat
        self.w._launch(item, list(origin), ballistic(origin, to, seconds), moment)
        return item

    def toss_to_mate(self, brain, item: Dict[str, Any], moment: float,
                     away: Optional[Sequence[float]] = None) -> bool:
        """A bot in trouble throws what it carries to a crewmate nearer
        home (and further from ``away``, if given), the way _bot_carry does
        when it is chased."""
        w = self.w
        p = brain.p
        hold = w.holds.get(p.team)
        if hold is None:
            return False
        home = flat(p.pos, hold["p"])
        best, best_s = None, 1e9
        for mate in w.players.values():
            if mate is p or mate.team != p.team or not w.in_play(mate) or w._carried(mate) is not None:
                continue
            d = math.dist(mate.pos, p.pos)
            if not 7.0 < d < 26.0 or flat(mate.pos, hold["p"]) > home + 4.0:
                continue
            if away is not None and flat(mate.pos, away) < flat(p.pos, away):
                continue
            if not w.line_of_sight([p.pos[0], p.pos[1] + 3.6, p.pos[2]],
                                   [mate.pos[0], mate.pos[1] + 2.6, mate.pos[2]]):
                continue
            if d < best_s:
                best, best_s = mate, d
        if best is None:
            return False
        origin = [p.pos[0], p.pos[1] + 3.6, p.pos[2]]
        aim = [best.pos[0], best.pos[1] + 2.6, best.pos[2]]
        seconds = 0.35 + flat(origin, aim) / 26.0
        if w._toss(p, normalise([aim[0] - origin[0], 0.0, aim[2] - origin[2]]), moment,
                   velocity=ballistic(origin, aim, seconds)):
            w.callout(brain, ["catch", "heads up", "take it", "yours"], "pb_toss", chance=0.7,
                      every=15.0, team=True)
            return True
        return False

    def unspot(self, item: Dict[str, Any], moment: float) -> None:
        """Treasure carried off its spot: the spot fills again in time."""
        k = item.get("spot", -1)
        if k is None or k < 0:
            return
        spot = self.w.spots[k]
        if spot["item"] == item["id"]:
            spot["item"] = 0
            spot["back"] = moment + self.w.rng.uniform(*LOOT_AGAIN)
        item["spot"] = -1

    def flee_point(self, brain, danger: Sequence[float], reach: float = 34.0) -> Optional[List[float]]:
        """Somewhere walkable on the far side of ``danger`` from a bot."""
        p = brain.p
        dx, dz = p.pos[0] - danger[0], p.pos[2] - danger[2]
        d = math.hypot(dx, dz) or 1.0
        want = [p.pos[0] + dx / d * reach, p.pos[1], p.pos[2] + dz / d * reach]
        return self.w.random_spot(brain.rng, near=want, radius=14.0)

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

    # ------------------------------------------------------------- the players
    def use(self, player, moment: float) -> bool:
        """E, pressed by somebody in play: True if it was for something of
        the island's own (which may start a :meth:`hold`); False leaves it
        to the cannons, the X's and the holds.  The client only sends it
        where its own half says there is something to use."""
        return False

    def hold(self, player, what: str, seconds: float, label: str, carrying: bool = False,
             **data: Any) -> None:
        """Start holding E on something of the island's own: a bar fills for
        ``seconds`` under ``label``; let go, walk away (:meth:`holding`) or
        go down and it is off; filled, it is :meth:`held`.  ``carrying``:
        it can be worked with treasure in hand."""
        act = {"k": "own", "what": what, "need": max(0.05, float(seconds)), "label": label, "t": 0.0,
               "carry": carrying}
        act.update(data)
        player.extra["pb_act"] = act
        self.w._send_me(player, force=True)

    def holding(self, player, act: Dict[str, Any], moment: float) -> bool:
        """Every tick of a :meth:`hold`: may it go on?"""
        return True

    def held(self, player, act: Dict[str, Any], moment: float) -> None:
        """A :meth:`hold` was seen through to the end."""

    def picked(self, player, item: Dict[str, Any], moment: float) -> None:
        pass

    def dropped(self, player, item: Dict[str, Any], why: str, moment: float) -> None:
        pass

    def banked(self, team: str, item: Dict[str, Any], player, moment: float) -> None:
        """Treasure went into ``team``'s hold (``player``: who brought it,
        or None for a piece that landed there)."""

    def spawned(self, player) -> None:
        pass

    def rode(self, player, ride: Dict[str, Any], moment: float) -> None:
        """Somebody has gone off on one of the island's rides
        (plunder_rides.py; ``self.w.rides.take`` sends them on one of the
        twist's own)."""

    def killed(self, killer, victim, weapon: str, moment: float) -> None:
        pass

    def hurt(self, victim, attacker, amount: float, weapon: str) -> float:
        """How much of a hit on a player lands (0: none of it)."""
        return amount

    def can_jump(self, player) -> bool:
        return True

    def can_fire(self, player) -> bool:
        return True

    def gravity(self, player) -> float:
        """How hard the ground pulls at a bot's body (1 = as usual); the
        client half's ``gravityScale`` does the same for a person's."""
        return 1.0

    # ------------------------------------------------------------ the client
    def snapshot(self) -> Any:
        return None

    def hud(self) -> Dict[str, Any]:
        return {}

    def join(self, player) -> None:
        pass


# ====================================================================== the T-Rex
# Isla Rex: the Rex comes out through the falls in front of its lair and
# hunts -- whoever carries treasure first (a chest or the idol most of all),
# anybody who comes too close, whoever shoots it.  It prowls a trail of
# ``rex`` marks (``i`` in order, ``to`` the marks each one joins: open ground
# it fits along; mark 0 is its den) and leaves the trail to run down
# somebody close in the open.  It bites where they are about to be (a
# ring); cut it down and it coughs up the treasure it swallowed.
creature("trex", 3, half=3.4, height=15.0, head=9.5, name="the T-Rex", aim=(6.5, 11.5))

REX_HP = 3200.0
REX_WALK = 10.0
REX_HUNT = 17.5             # a chest carrier makes 16.3 -- it gains on them
REX_SIGHT = 100.0
REX_SMELL = 40.0            # anybody this close, carrying or not
REX_LUNGE = 26.0            # off the trail for somebody this close in the open
REX_BITE_REACH = 11.5
REX_BITE_R = 5.5
REX_BITE_WARN = 0.8
REX_BITE_DMG = 46.0
REX_BITE_KNOCK = 30.0
REX_BITE_COOL = (1.2, 2.0)
REX_CLIMB = 9.0             # it will not bite up at somebody higher than this


def _rex_ok(c: Dict[str, int]) -> bool:
    return c.get("rex_out", 0) >= 1 and c.get("rex_bites", 0) + c.get("rex_hits", 0) >= 1


@register
class Rex(Twist):
    kind = "rex"
    title = "the T-Rex"
    npc_kinds = ("trex",)
    tests = (("the T-Rex comes out and hunts", _rex_ok,
              lambda c: "%d times out, %d locks, %d bites (%d landed), %d hits on it, %d downed" % (
                  c.get("rex_out", 0), c.get("rex_locks", 0), c.get("rex_bites", 0),
                  c.get("rex_chomps", 0), c.get("rex_hits", 0), c.get("rex_downs", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        marks = sorted(points.get("rex") or [], key=lambda m: m["i"])
        self.nodes = [list(m["p"]) for m in marks]
        self.links: List[List[int]] = [[int(j) for j in (m.get("to") or [])] for m in marks]
        for i, ls in enumerate(self.links):
            for j in ls:
                if 0 <= j < len(self.links) and i not in self.links[j]:
                    self.links[j].append(i)
        self.rex = 0
        self.hurt_by: set = set()

    def npc(self):
        npc = self.w.npcs.get(self.rex) if self.rex else None
        return npc if npc is not None and npc.alive else None

    # ------------------------------------------------------------- the trail
    def nearest(self, pos: Sequence[float], skip_den: bool = True) -> int:
        best, best_d = 0, 1e18
        for i, q in enumerate(self.nodes):
            if skip_den and i == 0 and len(self.nodes) > 1:
                continue
            d = flat(q, pos)
            if d < best_d:
                best, best_d = i, d
        return best

    def route(self, a: int, b: int) -> List[int]:
        """The trail's shortest way from node a to node b (without a)."""
        if a == b:
            return []
        dist = {a: 0.0}
        prev: Dict[int, int] = {}
        todo = [(0.0, a)]
        while todo:
            d, n = heapq.heappop(todo)
            if n == b:
                break
            if d > dist.get(n, 1e18):
                continue
            for m in self.links[n]:
                nd = d + flat(self.nodes[n], self.nodes[m])
                if nd < dist.get(m, 1e18):
                    dist[m] = nd
                    prev[m] = n
                    heapq.heappush(todo, (nd, m))
        if b not in prev:
            return []
        out = [b]
        while out[-1] in prev and prev[out[-1]] != a:
            out.append(prev[out[-1]])
        return list(reversed(out))

    def clear(self, a: Sequence[float], b: Sequence[float]) -> bool:
        """Can its body go straight from a to b: open ground, no wall, no
        drop it would not take."""
        w = self.w
        dx, dz = b[0] - a[0], b[2] - a[2]
        d = math.hypot(dx, dz)
        if d < 0.5:
            return True
        ux, uz = dx / d, dz / d
        for side in (-2.4, 0.0, 2.4):
            for h in (3.0, 8.0):
                o = [a[0] - uz * side, a[1] + h, a[2] + ux * side]
                if w.ray_world(o, [ux, 0.0, uz], d) < d - 0.5:
                    return False
        for f in (0.33, 0.66, 1.0):
            x, z = a[0] + dx * f, a[2] + dz * f
            y = w._ground_at(x, z, a[1] + 8.0)
            if abs(y - a[1]) > 4.5:
                return False
        return True

    # -------------------------------------------------------------- the round
    def on(self, moment: float) -> None:
        if not self.nodes:
            return
        w = self.w
        den = self.nodes[0]
        npc = w._new_npc("trex", den, REX_HP)
        npc.state = "rise"
        first = self.links[0][0] if self.links and self.links[0] else self.nearest(den)
        npc.yaw = math.atan2(self.nodes[first][0] - den[0], self.nodes[first][2] - den[2])
        npc.data.update({"node": 0, "path": [first], "target": 0, "ready": moment + 2.4,
                         "next_bite": moment + 3.0, "roar": moment + 1.0, "think": 0.0,
                         "plan": 0.0, "since": moment, "stuck": 0.0})
        self.rex = npc.pid
        self.hurt_by = set()
        self.count("rex_out")
        self.say("rex", s="out", id=npc.pid)

    def off(self, moment: float) -> None:
        npc = self.npc()
        if npc is None:
            return
        npc.state = "away"
        npc.data["target"] = 0
        npc.data["path"] = self.route(self.nearest(npc.pos), 0) or [0]
        self.say("rex", s="home", id=npc.pid)

    def npc_tick(self, npc, dt: float, moment: float) -> None:
        w = self.w
        d = npc.data
        if npc.state == "wind":
            target = w.players.get(d.get("target", 0))
            if target is not None:
                npc.yaw = math.atan2(target.pos[0] - npc.pos[0], target.pos[2] - npc.pos[2])
            if moment >= d.get("bite_at", 0.0) + 0.4:
                npc.state = "hunt" if d.get("target") else "walk"
            return
        if moment >= d.get("roar", 0.0) and npc.state != "away":
            d["roar"] = moment + w.rng.uniform(5.0, 9.0)
            self.say("rex", s="roar", id=npc.pid)
        if npc.state == "rise":
            self.walk(npc, d, dt, REX_WALK * 0.7, moment)
            if moment >= d["ready"]:
                npc.state = "walk"
            return
        if npc.state == "away":
            self.walk(npc, d, dt, REX_WALK * 1.2, moment)
            if not d["path"] and flat(npc.pos, self.nodes[0]) < 2.5:
                npc.alive = False
                npc.state = "gone"
                d["gone_at"] = moment + 0.3
                self.rex = 0
            return
        if moment >= d.get("think", 0.0):
            d["think"] = moment + 0.4
            self.choose(npc, d, moment)
        target = w.players.get(d.get("target", 0))
        if target is not None and not (w.in_play(target) and target.alive):
            target = None
            d["target"] = 0
        if target is None:
            npc.state = "walk"
            if not d["path"]:
                here = d.get("node", 0)
                options = [m for m in self.links[here] if m != 0] or self.links[here] or [0]
                d["path"] = [w.rng.choice(options)]
            self.walk(npc, d, dt, REX_WALK, moment)
            return
        npc.state = "hunt"
        dist = flat(target.pos, npc.pos)
        rise = target.pos[1] - npc.pos[1]
        if dist < REX_BITE_REACH and rise < REX_CLIMB and moment >= d["next_bite"]:
            self.bite(npc, d, target, moment)
            return
        if dist < REX_LUNGE and rise < REX_CLIMB and self.clear(npc.pos, target.pos):
            d["path"] = []
            self.step(npc, target.pos, dt, REX_HUNT)
            return
        if moment >= d.get("plan", 0.0) or not d["path"]:
            d["plan"] = moment + 0.7
            goal = self.nearest(target.pos)
            here = d.get("node", 0)
            if flat(npc.pos, self.nodes[here]) > 3.0:
                here = self.nearest(npc.pos)
                d["node"] = here
            d["path"] = self.route(here, goal) or ([goal] if goal != here else [])
            if not d["path"]:
                # it is as near as the trail goes: it waits, roaring, and
                # gives up on somebody it cannot get at
                d["stuck"] = d.get("stuck", 0.0) + 0.7
                if d["stuck"] > 6.0:
                    d["target"] = 0
                    d["stuck"] = 0.0
                    d["ignore"] = (target.pid, moment + 10.0)
                npc.yaw = math.atan2(target.pos[0] - npc.pos[0], target.pos[2] - npc.pos[2])
                return
            d["stuck"] = 0.0
        self.walk(npc, d, dt, REX_HUNT, moment)

    def walk(self, npc, d: Dict[str, Any], dt: float, speed: float, moment: float) -> None:
        if not d["path"]:
            return
        goal = self.nodes[d["path"][0]]
        if self.step(npc, goal, dt, speed):
            d["node"] = d["path"].pop(0)

    def step(self, npc, goal: Sequence[float], dt: float, speed: float) -> bool:
        """A stride toward ``goal``; True once it is there."""
        dx, dz = goal[0] - npc.pos[0], goal[2] - npc.pos[2]
        dist = math.hypot(dx, dz)
        stride = speed * dt
        if dist <= stride + 0.05:
            x, z = goal[0], goal[2]
            arrived = True
        else:
            x, z = npc.pos[0] + dx / dist * stride, npc.pos[2] + dz / dist * stride
            arrived = False
        y = self.w._ground_at(x, z, npc.pos[1] + 8.0)
        if dist > 0.05:
            npc.yaw = math.atan2(dx, dz)
        npc.vel = [(x - npc.pos[0]) / max(dt, 1e-3), 0.0, (z - npc.pos[2]) / max(dt, 1e-3)]
        npc.pos = [x, y, z]
        return arrived

    def choose(self, npc, d: Dict[str, Any], moment: float) -> None:
        """Who it hunts: a carrier before anybody (a chest or the idol most
        of all), anybody too close, whoever has been shooting it -- and it
        keeps to the one it has unless somebody much better comes by."""
        w = self.w
        eye = [npc.pos[0], npc.pos[1] + 11.0, npc.pos[2]]
        ignore = d.get("ignore") or (0, 0.0)
        best, best_s = None, 1e9
        for p in w.playing():
            if not p.alive or (p.pid == ignore[0] and moment < ignore[1]):
                continue
            dist = flat(p.pos, npc.pos)
            if dist > REX_SIGHT or p.pos[1] - npc.pos[1] > 16.0:
                continue
            item = w._carried(p)
            angry = p.pid in self.hurt_by and dist < 60.0
            if item is None and dist > REX_SMELL and not angry:
                continue
            if not w.line_of_sight(eye, [p.pos[0], p.pos[1] + 3.0, p.pos[2]]) and \
                    not (item is not None and dist < 26.0):
                continue
            score = dist
            if item is not None:
                score -= 50.0 if item["kind"] in ("chest", "idol") else 26.0
            if angry:
                score -= 12.0
            if p.pid == d.get("target"):
                score -= 18.0
            if score < best_s:
                best, best_s = p, score
        new = best.pid if best is not None else 0
        if new and new != d.get("target"):
            self.count("rex_locks")
            self.say("rex", s="lock", id=npc.pid, at=new)
        d["target"] = new

    def bite(self, npc, d: Dict[str, Any], target, moment: float) -> None:
        w = self.w
        lead = 0.4
        x = target.pos[0] + target.vel[0] * lead
        z = target.pos[2] + target.vel[2] * lead
        dx, dz = x - npc.pos[0], z - npc.pos[2]
        dist = math.hypot(dx, dz) or 1.0
        if dist > REX_BITE_REACH + 2.0:
            x = npc.pos[0] + dx / dist * (REX_BITE_REACH + 2.0)
            z = npc.pos[2] + dz / dist * (REX_BITE_REACH + 2.0)
        at = [x, w._ground_at(x, z, target.pos[1] + 3.0), z]
        npc.state = "wind"
        npc.vel = [0.0, 0.0, 0.0]
        npc.yaw = math.atan2(dx, dz)
        d["bite_at"] = moment + REX_BITE_WARN
        d["next_bite"] = moment + REX_BITE_WARN + w.rng.uniform(*REX_BITE_COOL)
        w.hazards.append({"k": "bite", "at": at, "when": moment + REX_BITE_WARN, "r": REX_BITE_R,
                          "dmg": REX_BITE_DMG, "knock": REX_BITE_KNOCK, "up": 15.0, "team": "",
                          "by": 0, "weapon": "the T-Rex", "src": npc.pid})
        self.count("rex_bites")
        self.say("bite", id=npc.pid, at=r2(at), r=REX_BITE_R, **{"in": REX_BITE_WARN})

    def after_blast(self, h: Dict[str, Any], hits: int, moment: float) -> None:
        if h["k"] == "bite" and hits:
            self.count("rex_chomps", hits)

    def npc_hurt(self, npc, attacker, amount: float, weapon: str) -> float:
        self.count("rex_hits")
        if attacker is not None:
            if attacker.pid not in self.hurt_by:
                self.hurt_by.add(attacker.pid)
                self.w._feat(attacker)
            if not npc.data.get("target"):
                npc.data["target"] = attacker.pid
        return amount

    def npc_down(self, npc, attacker, moment: float) -> None:
        """It crashes down and coughs up what it swallowed: jewels and gold
        flung out round it, a feat for whoever grabs them."""
        origin = [npc.pos[0], npc.pos[1] + 7.0, npc.pos[2]]
        for k, kind in enumerate(("gem", "bar", "gem", "bar", "pouch")):
            a = k * math.tau / 5.0 + self.w.rng.uniform(-0.3, 0.3)
            r = self.w.rng.uniform(6.0, 10.0)
            self.throw(kind, origin, [npc.pos[0] + math.sin(a) * r, npc.pos[2] + math.cos(a) * r],
                       self.w.rng.uniform(1.0, 1.4), moment)
        self.count("rex_downs")
        self.say("rex", s="down", id=npc.pid, by=attacker.pid if attacker is not None else 0)
        self.rex = 0

    # ---------------------------------------------------------------- the bots
    def bot_urgent(self, brain) -> bool:
        npc = self.npc()
        return npc is not None and npc.data.get("target") == brain.p.pid and \
            self.w._carried(brain.p) is not None

    def bot_job(self, brain, mind: Dict[str, Any], moment: float, item) -> bool:
        npc = self.npc()
        if npc is None or npc.state in ("away", "rise"):
            return False
        w = self.w
        p = brain.p
        dist = flat(p.pos, npc.pos)
        hunted = npc.data.get("target") == p.pid
        if item is not None and (hunted or dist < 26.0):
            # it is after me: throw it on, or run -- home, if home is the
            # other way, or anywhere away from it
            if moment >= mind.get("rex_toss", 0.0) and dist < 34.0:
                mind["rex_toss"] = moment + 1.2
                if self.toss_to_mate(brain, item, moment, away=npc.pos):
                    return True
            hold = w.holds.get(p.team)
            away = [p.pos[0] - npc.pos[0], 0.0, p.pos[2] - npc.pos[2]]
            home_way = [hold["p"][0] - p.pos[0], 0.0, hold["p"][2] - p.pos[2]] if hold else away
            if hold is not None and (away[0] * home_way[0] + away[2] * home_way[2] > 0.0 or dist > 22.0):
                brain.go(list(hold["p"]), "pb_home", precise=True)
                w.doing(brain, "running %s home with the T-Rex behind" % ("it" if hunted else "treasure"))
            else:
                if moment >= mind.get("rex_flee", 0.0) or not brain.waypoints:
                    mind["rex_flee"] = moment + 1.4
                    spot = self.flee_point(brain, npc.pos)
                    if spot is not None:
                        brain.go(spot, "pb_rexflee")
                w.doing(brain, "running from the T-Rex")
            w.callout(brain, ["REX", "it's after me", "help", "run", "big lizard behind me"],
                      "pb_rex", chance=0.5, every=25.0, team=True)
            return True
        if item is not None:
            return False
        # empty-handed and near it: some stand off and shoot it
        if "rex_brave" not in mind:
            mind["rex_brave"] = brain.rng.random() < 0.1 + 0.35 * w.pct("aggression") + \
                0.2 * brain.t("aggression", 0.5) - (0.2 if getattr(brain, "role", "") == "hauler" else 0.0)
        if not mind["rex_brave"] or dist > 70.0:
            return False
        if brain.target != npc.pid and brain._sees(npc):
            brain.target = npc.pid
            brain.target_since = moment
        if dist < 15.0:
            if moment >= mind.get("rex_flee", 0.0) or not brain.waypoints:
                mind["rex_flee"] = moment + 1.0
                spot = self.flee_point(brain, npc.pos, 18.0)
                if spot is not None:
                    brain.go(spot, "pb_rexback")
        elif dist > 34.0:
            brain.go([npc.pos[0], npc.pos[1], npc.pos[2]], "pb_rexhunt")
        else:
            brain.waypoints = []
        w.doing(brain, "fighting the T-Rex")
        w.callout(brain, ["shoot the rex", "focus the rex", "kill it", "it's huge", "REX"], "pb_rexfight",
                  chance=0.35, every=30.0)
        return True

    def haul_weight(self, pos: Sequence[float], p) -> float:
        npc = self.npc()
        if npc is None or npc.state == "away":
            return 1.0
        d = flat(pos, npc.pos)
        return 0.3 if d < 24.0 else (0.65 if d < 44.0 else 1.0)

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        npc = self.npc()
        if npc is None:
            return None
        return {"rex": npc.pid, "t": npc.data.get("target", 0)}

    def join(self, player) -> None:
        npc = self.npc()
        if npc is not None:
            player.send({"t": "pbx", "k": "tw_rex", "s": "out", "id": npc.pid, "quiet": 1})

# ================================================================ the crab tide
# Crab Cay: the red crabs' migration.  A carpet of them pours out of the
# jungle on the plateau and sweeps the whole island from its north edge
# (``extra["crab_z"][0]``) down to the sea (``[1]``), a band ``CRAB_DEPTH``
# deep across ``extra["crab_x"]``.  Anybody standing on the ground in it --
# feet no higher than ``crab_top`` -- is slowed and nipped, and the crabs
# keep trying for whatever they carry: it drops, and like anything lying
# loose in the band it is carried along on their backs towards the sea,
# where it is lost.  Anything a step up out of their way -- the boardwalks,
# the shacks' porches, the rocks, the shell -- is safe (``perch`` marks:
# where the bots climb to).  And as they go they turn up coins.
CRAB_SPEED = 7.0
CRAB_DEPTH = 18.0
CRAB_TOP = 1.3
CRAB_NIP = 3.5               # every half second in the crabs
CRAB_SLOW = 0.55
CRAB_SNATCH = (0.8, 1.3)
CRAB_GRAB = 0.5
CRAB_DIG = (0.8, 1.3)
LOOT_AGAIN = (28.0, 44.0)    # (as the world's LOOT_BACK)


def _crabs_ok(c: Dict[str, int]) -> bool:
    return c.get("crab_tides", 0) >= 1 and c.get("crab_nips", 0) + c.get("crab_coins", 0) >= 1


@register
class CrabTide(Twist):
    kind = "crabs"
    title = "the crab tide"
    tests = (("the crab tide sweeps the island", _crabs_ok,
              lambda c: "%d tides, %d nips, %d snatched, %d carried off, %d lost to the sea, %d coins" % (
                  c.get("crab_tides", 0), c.get("crab_nips", 0), c.get("crab_snatches", 0),
                  c.get("crab_carried", 0), c.get("crab_drowned", 0), c.get("crab_coins", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        cx, cz = area["centre"][0], area["centre"][2]
        z0, z1 = extra.get("crab_z") or [-100.0, 92.0]
        x0, x1 = extra.get("crab_x") or [-112.0, 112.0]
        self.z0, self.z1 = z0 + cz, z1 + cz
        self.x0, self.x1 = x0 + cx, x1 + cx
        self.top = float(extra.get("crab_top", CRAB_TOP))
        self.front = self.z0
        self.perches = self.marks("perch")
        self.nip_at: Dict[int, float] = {}
        self.snatch_at: Dict[int, float] = {}
        self.next_dig = 0.0
        self.carried: set = set()

    def in_band(self, pos: Sequence[float], ahead: float = 0.0) -> bool:
        return self.on_now and self.x0 <= pos[0] <= self.x1 and \
            self.front - CRAB_DEPTH <= pos[2] <= self.front + ahead and pos[1] <= self.top

    def on(self, moment: float) -> None:
        self.front = self.z0
        self.next_dig = moment + 1.5
        self.nip_at, self.snatch_at, self.carried = {}, {}, set()
        self.count("crab_tides")
        self.say("crabs", s="go", z=round(self.front, 2), v=CRAB_SPEED, d=CRAB_DEPTH,
                 x=[round(self.x0, 2), round(self.x1, 2)], top=self.top)

    def run(self, dt: float, moment: float) -> None:
        w = self.w
        rng = w.rng
        self.front += CRAB_SPEED * dt
        back = self.front - CRAB_DEPTH
        if back > self.z1 + 2.0:
            w.twist["until"] = moment            # the last of them are in the sea
            return
        for p in list(w.playing()):
            if not p.alive or not self.in_band(p.pos):
                continue
            if moment >= self.nip_at.get(p.pid, 0.0):
                self.nip_at[p.pid] = moment + 0.5
                w.apply_damage(p, None, CRAB_NIP, "the crabs")
                self.count("crab_nips")
                if not p.alive:
                    continue
            item = w._carried(p)
            if item is not None and moment >= self.snatch_at.get(p.pid, 0.0):
                self.snatch_at[p.pid] = moment + rng.uniform(*CRAB_SNATCH)
                if rng.random() < CRAB_GRAB:
                    w._drop(p, moment, "crabs")
                    self.count("crab_snatches")
                    self.say("crabs", s="snatch", id=p.pid)
        # loose treasure in the band rides south on the crabs' backs
        moved = False
        for item in list(w.items.values()):
            if item["state"] != "ground":
                continue
            pos = item["p"]
            if not (self.x0 <= pos[0] <= self.x1 and back <= pos[2] <= self.front and pos[1] <= self.top + 0.6):
                continue
            nz = pos[2] + CRAB_SPEED * dt
            if nz > self.z1:
                self.unspot(item, moment)
                w._lose(item, moment)
                self.count("crab_drowned")
                continue
            ny = w._ground_at(pos[0], nz, pos[1] + 2.0)
            if ny > self.top + 0.6 or ny < pos[1] - 3.0:
                continue                         # up against something: the crabs go round it
            self.unspot(item, moment)
            if item["id"] not in self.carried:
                self.carried.add(item["id"])
                self.count("crab_carried")
            item["p"] = [pos[0], ny, nz]
            moved = True
        if moved:
            w.items_dirty = True
        # and they turn up coins as they go: pouches left in their wake
        if moment >= self.next_dig:
            self.next_dig = moment + rng.uniform(*CRAB_DIG)
            if w._loose() < 54 and back > self.z0 + 6.0:
                x = rng.uniform(self.x0 + 8.0, self.x1 - 8.0)
                z = back - rng.uniform(1.0, 6.0)
                y = w._ground_at(x, z, 14.0)
                if y <= self.top and y > w.water_y - 0.2:
                    item = w._new_item("pouch", [x, y, z], "spew")
                    item["feat"] = True
                    self.count("crab_coins")

    def move_scale(self, player) -> float:
        return CRAB_SLOW if self.in_band(player.pos) else 1.0

    # ---------------------------------------------------------------- the bots
    def bot_tick(self, moment: float) -> None:
        if not self.on_now or not self.perches:
            return
        w = self.w
        for brain in self.bots():
            p = brain.p
            mind = w._mind(p)
            if p.pos[1] > self.top + 0.4:
                # up out of their way: stay put while they pass underneath
                if self.x0 <= p.pos[0] <= self.x1 and self.front - CRAB_DEPTH - 3.0 < p.pos[2] < self.front + 14.0 \
                        and w._carried(p) is None and mind.get("perched"):
                    brain.waypoints = []
                    mind["dodge_until"] = moment + 0.5
                continue
            mind["perched"] = False
            if not (self.x0 <= p.pos[0] <= self.x1):
                continue
            gap = p.pos[2] - self.front
            if gap > 30.0 or gap < -CRAB_DEPTH:
                continue
            item = w._carried(p)
            hold = w.holds.get(p.team)
            if item is not None and hold is not None and flat(p.pos, hold["p"]) < 60.0 and gap > 6.0:
                continue                         # a carrier near home runs for it
            best, best_d = None, 46.0
            for q in self.perches:
                d = flat(q, p.pos)
                if d < best_d and q[2] > self.front - CRAB_DEPTH - 2.0:
                    best, best_d = q, d
            if best is None:
                continue
            if moment >= mind.get("perch_at", 0.0) or brain.dest_key != "pb_perch":
                mind["perch_at"] = moment + 1.2
                brain.go(list(best), "pb_perch", precise=True)
            mind["dodge_until"] = moment + 0.6
            mind["perched"] = True
            w.doing(brain, "climbing out of the crabs' way")
            w.callout(brain, ["CRABS", "get up high", "crab tide", "they're coming", "ow ow ow"], "pb_crabs",
                      chance=0.35, every=30.0)

    def haul_weight(self, pos: Sequence[float], p) -> float:
        if not self.on_now:
            return 1.0
        # treasure riding off on the crabs is worth going after now
        return 1.4 if self.in_band([pos[0], min(pos[1], self.top), pos[2]]) else 1.0

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        if not self.on_now:
            return None
        return {"z": round(self.front, 2)}

    def join(self, player) -> None:
        if self.on_now:
            player.send({"t": "pbx", "k": "tw_crabs", "s": "go", "z": round(self.front, 2), "v": CRAB_SPEED,
                         "d": CRAB_DEPTH, "x": [round(self.x0, 2), round(self.x1, 2)], "top": self.top})

# ===================================================================== the monkeys
# Monkey King's Temple: a troop of monkeys pours out of the temple's gates
# (``monkey_den`` marks) and goes for the treasure -- snatching it out of a
# carrier's hands, or off the ground -- and runs it up to one of their
# hiding places (``monkey_hoard`` marks: high in the ruins, up in the trees)
# where they leave it for whoever will climb for it.  Hit a monkey --
# anything will do -- and it drops what it has (in the air: anybody can
# catch it) and bolts for home.  They find their way about with the bots'
# own map of the place, and they are quicker than anybody.
creature("monkey", 4, half=0.9, height=3.2, head=2.2, name="a monkey", aim=(1.2, 2.6))

MONKEYS = 8
MONKEY_RUN = 24.0
MONKEY_GRAB = 2.8
MONKEY_SIGHT = 80.0
MONKEY_KINDS = ("pouch", "bar", "gem", "chest", "idol")     # (as the world's KINDS)


def _monkeys_ok(c: Dict[str, int]) -> bool:
    return c.get("monkey_out", 0) >= 1 and c.get("monkey_grabs", 0) + c.get("monkey_hits", 0) >= 1


@register
class Monkeys(Twist):
    kind = "monkeys"
    title = "the monkeys"
    npc_kinds = ("monkey",)
    tests = (("the monkeys come out and steal", _monkeys_ok,
              lambda c: "%d troops, %d grabs (%d from carriers), %d stashed, %d hit and dropped it" % (
                  c.get("monkey_out", 0), c.get("monkey_grabs", 0), c.get("monkey_snatches", 0),
                  c.get("monkey_hoards", 0), c.get("monkey_hits", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        self.dens = self.marks("monkey_den")
        self.hoards = self.marks("monkey_hoard")
        self.names = [m.get("name", "") for m in points.get("monkey_hoard") or []]
        self.hoarded: Dict[int, float] = {}         # item -> when it was stashed (left alone a while)
        self.claims: Dict[int, int] = {}            # monkey -> what it is after

    def troop(self):
        return [n for n in self.w.npcs.values() if n.alive and n.kind == "monkey"]

    def nav(self):
        nav = getattr(self.w.host, "nav", None)
        return nav if nav is not None and getattr(nav, "ready", False) else None

    # -------------------------------------------------------------- the round
    def on(self, moment: float) -> None:
        if not self.dens:
            return
        w = self.w
        for k in range(MONKEYS):
            den = self.dens[k % len(self.dens)]
            npc = w._new_npc("monkey", [den[0] + w.rng.uniform(-1.5, 1.5), den[1], den[2] + w.rng.uniform(-1.5, 1.5)],
                             20.0)
            npc.state = "run"
            npc.data.update({"wait": moment + 0.25 * k, "path": [], "plan": 0.0, "item": 0, "target": None,
                             "goal": None, "think": 0.0, "hit": False})
        self.claims = {}
        self.count("monkey_out")
        self.say("monkeys", s="out")

    def off(self, moment: float) -> None:
        for npc in self.troop():
            self.let_go(npc, moment, toss=False)
            self.go_home(npc, moment)
        self.say("monkeys", s="home")

    def go_home(self, npc, moment: float) -> None:
        npc.state = "away"
        d = npc.data
        home = min(self.dens, key=lambda q: flat(q, npc.pos)) if self.dens else npc.pos
        d["goal"] = list(home)
        d["path"] = []
        d["plan"] = 0.0
        d["vanish"] = moment + 8.0

    def let_go(self, npc, moment: float, toss: bool = True) -> None:
        """Whatever it holds, it drops -- flung up in the air if it was hit."""
        w = self.w
        item = w.items.get(npc.data.get("item") or 0)
        npc.data["item"] = 0
        if item is None or item["state"] != "monkey":
            return
        origin = [npc.pos[0], npc.pos[1] + 2.6, npc.pos[2]]
        item["state"] = "ground"
        item["thrown"] = (0, "")
        if toss:
            a = w.rng.uniform(0.0, math.tau)
            w._launch(item, origin, [math.sin(a) * 4.0, 11.0, math.cos(a) * 4.0], moment)
        else:
            floor = w._floor_under(npc.pos[0], npc.pos[1] + 1.0, npc.pos[2])
            w._settle(item, [npc.pos[0], floor if floor is not None else npc.pos[1], npc.pos[2]], moment)

    # -------------------------------------------------------------- a monkey
    def npc_tick(self, npc, dt: float, moment: float) -> None:
        w = self.w
        d = npc.data
        if moment < d.get("wait", 0.0):
            return
        if npc.state == "away":
            if self.move(npc, d, dt, moment, MONKEY_RUN) or moment >= d.get("vanish", 0.0):
                npc.alive = False
                npc.state = "gone"
                d["gone_at"] = moment + 0.3
            return
        item = w.items.get(d.get("item") or 0)
        if item is not None and item["state"] == "monkey":
            item["p"] = [npc.pos[0], npc.pos[1] + 2.6, npc.pos[2]]
            if self.move(npc, d, dt, moment, MONKEY_RUN):
                # up at its hiding place: it leaves the loot there
                d["item"] = 0
                item["state"] = "ground"
                item["thrown"] = (0, "")
                w._settle(item, list(d["goal"]), moment)
                self.hoarded[item["id"]] = moment
                self.count("monkey_hoards")
                k = d.get("hoard", -1)
                self.say("monkeys", s="hoard", id=npc.pid, kind=item["kind"],
                         name=self.names[k] if 0 <= k < len(self.names) else "")
                d["target"] = None
                d["think"] = moment + 1.5
            return
        d["item"] = 0
        if moment >= d.get("think", 0.0):
            d["think"] = moment + 0.6
            self.choose(npc, d, moment)
        target = d.get("target")
        if target is None:
            # nothing worth stealing in sight: mill about the den, chattering
            if not d.get("path") and self.dens:
                den = self.dens[npc.pid % len(self.dens)]
                d["goal"] = [den[0] + w.rng.uniform(-8.0, 8.0), den[1], den[2] + w.rng.uniform(-8.0, 8.0)]
                d["plan"] = 0.0
            self.move(npc, d, dt, moment, MONKEY_RUN * 0.5)
            npc.state = "run"
            return
        kind, ident = target
        if kind == "p":
            who = w.players.get(ident)
            if who is None or not w.in_play(who) or w._carried(who) is None:
                d["target"] = None
                return
            goal, reach = who.pos, MONKEY_GRAB
        else:
            it = w.items.get(ident)
            if it is None or it["state"] != "ground":
                d["target"] = None
                return
            goal, reach = it["p"], MONKEY_GRAB
        npc.state = "grab"
        if d.get("goal") is None or flat(d["goal"], goal) > 3.0:
            d["goal"] = list(goal)
            d["plan"] = 0.0
        if flat(npc.pos, goal) < reach and abs(npc.pos[1] - goal[1]) < 3.5:
            self.grab(npc, d, target, moment)
            return
        self.move(npc, d, dt, moment, MONKEY_RUN)

    def choose(self, npc, d: Dict[str, Any], moment: float) -> None:
        """What it goes for: a carrier close by first (gold in hand is what
        it likes best), else the nearest treasure lying about that no other
        monkey is after and that is not already stashed away."""
        w = self.w
        taken = {v for k, v in self.claims.items() if k != npc.pid}
        best, best_s = None, 1e9
        for p in w.playing():
            item = w._carried(p)
            if item is None or not p.alive:
                continue
            dist = flat(p.pos, npc.pos)
            if dist > MONKEY_SIGHT or ("p", p.pid) in taken:
                continue
            score = dist - 14.0 - (10.0 if item["kind"] in ("chest", "idol") else 0.0)
            if score < best_s:
                best, best_s = ("p", p.pid), score
        for item in w.items.values():
            if item["state"] != "ground" or ("i", item["id"]) in taken:
                continue
            if moment - self.hoarded.get(item["id"], -99.0) < 25.0:
                continue
            if item["kind"] == "idol" and w.idol_state == "altar":
                continue
            dist = flat(item["p"], npc.pos)
            if dist > MONKEY_SIGHT:
                continue
            if dist < best_s:
                best, best_s = ("i", item["id"]), dist
        d["target"] = best
        if best is not None:
            self.claims[npc.pid] = best
        else:
            self.claims.pop(npc.pid, None)

    def grab(self, npc, d: Dict[str, Any], target, moment: float) -> None:
        w = self.w
        kind, ident = target
        who = None
        if kind == "p":
            who = w.players.get(ident)
            item = w._carried(who) if who is not None else None
            if item is None:
                d["target"] = None
                return
            w._release(who, item)
            item["lock"] = (who.pid, moment + 1.0)
            self.count("monkey_snatches")
            w.broadcast({"t": "pbx", "k": "drop", "id": item["id"], "by": who.pid, "why": "monkey"})
        else:
            item = w.items.get(ident)
            if item is None or item["state"] != "ground":
                d["target"] = None
                return
            self.unspot(item, moment)
        item["state"] = "monkey"
        item["fly"] = None
        item["by"] = 0
        item["p"] = [npc.pos[0], npc.pos[1] + 2.6, npc.pos[2]]
        w.items_dirty = True
        d["item"] = item["id"]
        d["target"] = None
        self.claims.pop(npc.pid, None)
        # off to the hiding place furthest from whoever is nearest
        if self.hoards:
            options = sorted(range(len(self.hoards)), key=lambda k: flat(self.hoards[k], npc.pos))[:3]
            k = w.rng.choice(options)
            d["hoard"] = k
            d["goal"] = list(self.hoards[k])
            d["plan"] = 0.0
            d["path"] = []
        npc.state = "run"
        self.count("monkey_grabs")
        self.say("monkeys", s="grab", id=npc.pid, by=who.pid if who is not None else 0, kind=item["kind"])

    def move(self, npc, d: Dict[str, Any], dt: float, moment: float, speed: float) -> bool:
        """Along the bots' map towards d["goal"]; True once it is there."""
        goal = d.get("goal")
        if goal is None:
            return True
        if flat(npc.pos, goal) < 1.2 and abs(npc.pos[1] - goal[1]) < 2.6:
            return True
        nav = self.nav()
        if moment >= d.get("plan", 0.0) or not d.get("path"):
            d["plan"] = moment + 1.2
            d["path"] = []
            if nav is not None:
                a, b = nav.nearest(npc.pos, standing=True), nav.nearest(goal)
                nodes = nav.astar(a, b, budget=900) if a >= 0 and b >= 0 else None
                if nodes:
                    d["path"] = [nav.point(n) for n in nodes] + [list(goal)]
            if not d["path"]:
                d["path"] = [list(goal)]
        step = speed * dt
        while d["path"] and step > 0.0:
            q = d["path"][0]
            dx, dy, dz = q[0] - npc.pos[0], q[1] - npc.pos[1], q[2] - npc.pos[2]
            dist = math.hypot(dx, dz)
            if dist <= step:
                npc.pos = [q[0], q[1], q[2]]
                d["path"].pop(0)
                step -= dist
                continue
            k = step / dist
            npc.yaw = math.atan2(dx, dz)
            npc.pos = [npc.pos[0] + dx * k, npc.pos[1] + dy * min(1.0, k * 1.5), npc.pos[2] + dz * k]
            step = 0.0
        npc.vel = [math.sin(npc.yaw) * speed, 0.0, math.cos(npc.yaw) * speed]
        return not d["path"] and flat(npc.pos, goal) < 1.5

    def npc_hurt(self, npc, attacker, amount: float, weapon: str) -> float:
        """One hit and it lets go of what it has and bolts home."""
        if npc.state == "away":
            return 0.0
        self.count("monkey_hits")
        had = bool(npc.data.get("item"))
        self.let_go(npc, engine.now())
        self.claims.pop(npc.pid, None)
        self.go_home(npc, engine.now())
        if attacker is not None:
            attacker.score += 2
            if had:
                self.w._feat(attacker)
        self.say("monkeys", s="hit", id=npc.pid, by=attacker.pid if attacker is not None else 0, had=1 if had else 0)
        return 0.0

    # ---------------------------------------------------------------- the bots
    def bot_job(self, brain, mind: Dict[str, Any], moment: float, item) -> bool:
        if not self.on_now:
            return False
        w = self.w
        p = brain.p
        thieves = [n for n in self.troop() if n.state != "away" and n.data.get("item")]
        if item is None and thieves:
            npc = min(thieves, key=lambda n: flat(n.pos, p.pos))
            dist = flat(npc.pos, p.pos)
            if dist < 46.0:
                if brain.target != npc.pid and brain._sees(npc):
                    brain.target = npc.pid
                    brain.target_since = moment
                if dist > 10.0:
                    brain.go([npc.pos[0], npc.pos[1], npc.pos[2]], "pb_monkey%d" % npc.pid)
                w.doing(brain, "chasing a monkey that stole the gold")
                w.callout(brain, ["MONKEY", "it took the gold", "get that monkey", "thief!", "shoot the monkey"],
                          "pb_monkey", chance=0.4, every=25.0)
                return True
        if item is not None:
            # a monkey coming for me: shoot it if I can, toss it on if I cannot
            near = [n for n in self.troop() if n.state == "grab" and n.data.get("target") == ("p", p.pid)
                    and flat(n.pos, p.pos) < 16.0]
            if near and moment >= mind.get("monkey_toss", 0.0):
                mind["monkey_toss"] = moment + 1.5
                if item["kind"] in ("chest", "idol"):
                    return self.toss_to_mate(brain, item, moment, away=near[0].pos)
        return False

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        if not self.on_now and not self.troop():
            return None
        held = []
        for npc in self.troop():
            item = self.w.items.get(npc.data.get("item") or 0)
            if item is not None and item["state"] == "monkey":
                held.append([npc.pid, MONKEY_KINDS.index(item["kind"])])
        return {"mk": held}

    def join(self, player) -> None:
        if self.on_now:
            player.send({"t": "pbx", "k": "tw_monkeys", "s": "out", "quiet": 1})


# ====================================================================== the sirens
# Siren's Reef: the sirens sit out on their rocks in the coves (``siren``
# marks: where each one sits), combing their hair -- until they sing.  Then
# whoever can hear one is charmed a little more every moment: quicker the
# nearer they are, quicker with gold in their hands (she sings to the
# gold), and not at all with rock, a wall or a hull between them and her --
# the song goes in straight lines, so the reef's columns, the wreck and the
# arches throw shadows of silence across the island.  Past a little charm
# the song drags you towards her, harder the deeper it goes; all the way
# charmed you walk to her whether you like it or not -- and if you get
# there she takes you under, and what you carried stays at the foot of her
# rock.  Strike a singing siren -- any hit will do -- and she shrieks and
# dives, silent for a while, and throws up a pearl.
creature("siren", 5, half=1.5, height=5.6, head=4.0, name="the sirens", aim=(2.2, 4.4))

SIREN_EAR = 120.0           # the song carries this far
SIREN_RATE = 0.15           # charm a second close by, in the open, empty-handed
SIREN_GOLD = {"chest": 1.6, "idol": 1.8}     # she sings to the gold (anything else 1.25)
SIREN_FADE = 0.12           # charm lost a second out of every song
SIREN_HOLD = 0.3            # the song drags once the charm is past this
SIREN_PULL = 9.0            # the drag just short of all the way charmed (a walk is 22)
SIREN_DRAG = 15.0           # all the way: walking to her
SIREN_SLOW = 0.3            # and fighting it this hard
SIREN_TAKE = 6.5            # all the way charmed and this close: taken under
SIREN_HUSH = (8.0, 11.0)    # a struck siren is under this long
SIREN_NERVE = 130.0         # the hurt that sends her under (a few good hits)
SIREN_LISTEN = 0.4          # how often a listener's line to each siren is looked at again
SIREN_MOUTH = 7.0           # where the song rises from over her seat; a listener's ear over
SIREN_EARS = 5.0            # their feet (the song carries over low rock, not walls)


def _sirens_ok(c: Dict[str, int]) -> bool:
    return c.get("siren_songs", 0) >= 1 and c.get("siren_charmed", 0) + c.get("siren_hushed", 0) >= 1


@register
class Sirens(Twist):
    kind = "sirens"
    title = "the sirens' song"
    npc_kinds = ("siren",)
    tests = (("the sirens sing, charm and are struck silent", _sirens_ok,
              lambda c: "%d songs, %d charmed, %d all the way, %d taken under, %d struck silent, %d pearls" % (
                  c.get("siren_songs", 0), c.get("siren_charmed", 0), c.get("siren_spell", 0),
                  c.get("siren_taken", 0), c.get("siren_hushed", 0), c.get("siren_pearls", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        self.seats = self.marks("siren")
        self.charm: Dict[int, float] = {}            # listener -> how charmed (0..1)
        self.ears: Dict[int, Tuple[float, List[Tuple[int, float]]]] = {}   # listener -> (until, heard)
        self.pulls: Dict[int, Tuple[float, float, int]] = {}    # listener -> (ux, uz, the siren)
        self.spell: Dict[int, int] = {}              # listener all the way charmed -> by which siren
        self.felt: set = set()                       # listeners charmed this song (counted once)
        self.song = 0
        w = self.w
        for k, seat in enumerate(self.seats):
            npc = w._new_npc("siren", seat, 100.0)
            npc.state = "sit"
            npc.yaw = math.atan2(-seat[0], -seat[2])          # facing in over the island
            npc.data.update({"k": k, "seat": list(seat), "up": 0.0, "struck": -1, "nerve": SIREN_NERVE})

    def sirens(self):
        return [n for n in self.w.npcs.values() if n.alive and n.kind == "siren"]

    # -------------------------------------------------------------- the song
    def on(self, moment: float) -> None:
        self.song += 1
        self.felt = set()
        self.ears = {}
        for npc in self.sirens():
            if npc.state != "away":
                npc.state = "sing"
        self.count("siren_songs")
        self.say("sirens", s="sing")

    def off(self, moment: float) -> None:
        for npc in self.sirens():
            if npc.state != "away":
                npc.state = "sit"
        self.ears = {}
        self.say("sirens", s="end")

    def tick(self, dt: float, moment: float) -> None:
        w = self.w
        for npc in self.sirens():
            if npc.state == "away" and moment >= npc.data.get("up", 0.0):
                npc.state = "sing" if self.on_now else "sit"
                npc.pos = list(npc.data["seat"])
                npc.data["nerve"] = SIREN_NERVE
                self.say("sirens", s="up", id=npc.pid)
        if not self.on_now and not self.charm:
            return
        for p in list(w.players.values()):
            if not w.in_play(p):
                self.charm.pop(p.pid, None)
                self.spell.pop(p.pid, None)
                self.pulls.pop(p.pid, None)
                continue
            c = self.charm.get(p.pid, 0.0)
            heard = self.hear(p, moment) if self.on_now else []
            if heard:
                item = w._carried(p)
                gold = 1.0 if item is None else SIREN_GOLD.get(item["kind"], 1.25)
                c = min(1.0, c + sum(sv for _, sv in heard) * SIREN_RATE * gold * dt)
            else:
                c = max(0.0, c - SIREN_FADE * dt)
            if c <= 0.0:
                self.charm.pop(p.pid, None)
                self.spell.pop(p.pid, None)
                self.pulls.pop(p.pid, None)
                continue
            self.charm[p.pid] = c
            if heard:
                self.aim(p, heard)
            if c >= SIREN_HOLD and p.pid not in self.felt:
                self.felt.add(p.pid)
                self.count("siren_charmed")
            pull = self.pulls.get(p.pid)
            if c >= 0.999 and pull is not None:
                if p.pid not in self.spell:
                    self.spell[p.pid] = pull[2]
                    self.count("siren_spell")
                    self.say("sirens", s="spell", id=pull[2], who=p.pid)
                npc = w.npcs.get(pull[2])
                if npc is not None and npc.alive and npc.state == "sing":
                    seat = npc.data["seat"]
                    if flat(p.pos, seat) < SIREN_TAKE and abs(p.pos[1] - seat[1]) < 7.0:
                        self.take(p, npc, moment)
                        continue
            elif p.pid in self.spell and c < 0.85:
                self.spell.pop(p.pid, None)
                self.say("sirens", s="free", who=p.pid)
            if p.brain is not None and pull is not None and c > SIREN_HOLD:
                speed = self.drag(c)
                p.extra["pb_push"] = (pull[0] * speed, pull[1] * speed, moment + 0.3)

    def drag(self, c: float) -> float:
        if c >= 0.999:
            return SIREN_DRAG
        if c <= SIREN_HOLD:
            return 0.0
        return SIREN_PULL * ((c - SIREN_HOLD) / (1.0 - SIREN_HOLD)) ** 1.3

    def hear(self, p, moment: float) -> List[Tuple[int, float]]:
        """The singing sirens this listener can hear, and how strongly: in
        reach, and nothing solid on the line from her mouth to their ear
        (looked at again every so often, not every tick)."""
        cached = self.ears.get(p.pid)
        if cached is not None and moment < cached[0]:
            return [(pid, sv) for pid, sv in cached[1]
                    if self.w.npcs.get(pid) is not None and self.w.npcs[pid].state == "sing"]
        heard: List[Tuple[int, float]] = []
        self.count("siren_listens")
        ear = [p.pos[0], p.pos[1] + SIREN_EARS, p.pos[2]]
        for npc in self.sirens():
            if npc.state != "sing":
                continue
            seat = npc.data["seat"]
            d = math.dist(ear, [seat[0], seat[1] + SIREN_MOUTH, seat[2]])
            if d >= SIREN_EAR:
                continue
            if not self.line(npc, ear):
                continue
            heard.append((npc.pid, (1.0 - d / SIREN_EAR) ** 0.5))
        self.ears[p.pid] = (moment + SIREN_LISTEN + (p.pid % 5) * 0.03, heard)
        if heard:
            self.count("siren_heard")
        return heard

    def line(self, npc, ear: Sequence[float]) -> bool:
        """Is the line from her mouth to ``ear`` clear?  Looked along in
        short legs (each leg asks the world only about what is near it)."""
        seat = npc.data["seat"]
        a = [seat[0], seat[1] + SIREN_MOUTH, seat[2]]
        delta = [ear[0] - a[0], ear[1] - a[1], ear[2] - a[2]]
        dist = math.sqrt(delta[0] ** 2 + delta[1] ** 2 + delta[2] ** 2)
        if dist < 0.5:
            return True
        u = [delta[0] / dist, delta[1] / dist, delta[2] / dist]
        start = 2.4                                   # clear of her own rock
        leg = 12.0
        while start < dist - 0.4:
            span = min(leg, dist - 0.4 - start)
            o = [a[0] + u[0] * start, a[1] + u[1] * start, a[2] + u[2] * start]
            if self.w.ray_world(o, u, span) < span - 0.05:
                return False
            start += span
        return True

    def aim(self, p, heard: List[Tuple[int, float]]) -> None:
        """Which way the song drags a listener: towards each siren they
        hear, the louder the more; and which of them has the strongest
        hold (the one who takes them, at the end)."""
        w = self.w
        vx = vz = 0.0
        best, best_s = 0, -1.0
        for pid, sv in heard:
            npc = w.npcs.get(pid)
            if npc is None:
                continue
            seat = npc.data["seat"]
            dx, dz = seat[0] - p.pos[0], seat[2] - p.pos[2]
            dl = math.hypot(dx, dz) or 1.0
            vx += dx / dl * sv
            vz += dz / dl * sv
            if sv > best_s:
                best, best_s = pid, sv
        vl = math.hypot(vx, vz)
        if vl < 1e-3 or not best:
            return
        self.pulls[p.pid] = (vx / vl, vz / vl, best)

    def take(self, p, npc, moment: float) -> None:
        """She takes them under: they drown at the foot of her rock, and
        whatever they carried lies there in the shallows."""
        self.count("siren_taken")
        self.say("sirens", s="take", id=npc.pid, who=p.pid)
        self.charm.pop(p.pid, None)
        self.spell.pop(p.pid, None)
        self.pulls.pop(p.pid, None)
        self.w.apply_damage(p, None, 1000.0, "the sirens")

    # ------------------------------------------------------------- the sirens
    def npc_tick(self, npc, dt: float, moment: float) -> None:
        if npc.state == "away":
            return
        # she turns to whoever she has the strongest hold on, or looks in
        # over the island
        seat = npc.data["seat"]
        best, best_c = None, 0.25
        for pid, pull in self.pulls.items():
            if pull[2] != npc.pid:
                continue
            c = self.charm.get(pid, 0.0)
            who = self.w.players.get(pid)
            if who is not None and c > best_c:
                best, best_c = who, c
        if best is not None:
            want = math.atan2(best.pos[0] - seat[0], best.pos[2] - seat[2])
        else:
            want = math.atan2(-seat[0], -seat[2])
        turn = (want - npc.yaw + math.pi) % math.tau - math.pi
        npc.yaw += max(-2.0 * dt, min(2.0 * dt, turn))

    def npc_hurt(self, npc, attacker, amount: float, weapon: str) -> float:
        """A hit makes her flinch and her song falter; enough of them and she
        shrieks and dives, and stays under a while.  Sending a singing siren
        under throws up a pearl (the first time each song) and is a feat."""
        if npc.state == "away":
            return 0.0
        w = self.w
        moment = engine.now()
        npc.data["nerve"] = npc.data.get("nerve", SIREN_NERVE) - max(1.0, amount)
        if npc.data["nerve"] > 0.0:
            self.count("siren_flinches")
            if attacker is not None:
                attacker.send({"t": "dealt", "a": round(amount, 1), "hs": False, "target": npc.pid,
                               "hp": int(100 * npc.data["nerve"] / SIREN_NERVE)})
            self.say("sirens", s="flinch", id=npc.pid, by=attacker.pid if attacker is not None else 0,
                     left=round(npc.data["nerve"] / SIREN_NERVE, 2))
            return 0.0
        singing = npc.state == "sing"
        npc.state = "away"
        npc.data["up"] = moment + w.rng.uniform(*SIREN_HUSH)
        self.count("siren_hushed")
        for pid in [pid for pid, pull in self.pulls.items() if pull[2] == npc.pid]:
            self.ears.pop(pid, None)
        pearl = 0
        if singing and npc.data.get("struck") != self.song:
            npc.data["struck"] = self.song
            seat = npc.data["seat"]
            origin = [seat[0], seat[1] + 3.0, seat[2]]
            if attacker is not None:
                # towards whoever struck her, coming down a little short of them
                ax, az = attacker.pos[0], attacker.pos[2]
                d = math.hypot(ax - seat[0], az - seat[2]) or 1.0
                k = max(0.35, 1.0 - 6.0 / d)
                to = [seat[0] + (ax - seat[0]) * k, seat[2] + (az - seat[2]) * k]
            else:
                a = math.atan2(-seat[0], -seat[2])
                to = [seat[0] + math.sin(a) * 14.0, seat[2] + math.cos(a) * 14.0]
            item = self.throw("gem", origin, to, w.rng.uniform(1.3, 1.7), moment, src="sunken", feat=False)
            pearl = item["id"]
            self.count("siren_pearls")
            if attacker is not None:
                w._feat(attacker)
        if attacker is not None:
            attacker.score += 2
            attacker.send({"t": "dealt", "a": round(amount, 1), "hs": False, "target": npc.pid, "hp": 0})
        self.say("sirens", s="dive", id=npc.pid, by=attacker.pid if attacker is not None else 0, pearl=pearl)
        return 0.0

    # ---------------------------------------------------------------- the bots
    def bot_tick(self, moment: float) -> None:
        if not self.charm:
            return
        w = self.w
        for brain in self.bots():
            p = brain.p
            c = self.charm.get(p.pid, 0.0)
            pull = self.pulls.get(p.pid)
            if c < 0.2 or pull is None:
                continue
            npc = w.npcs.get(pull[2])
            if npc is None or not npc.alive:
                continue
            singing = npc.state == "sing"
            # whoever she has a hold on fights her, if they can see her
            if singing and brain.target != npc.pid and brain._sees(npc):
                brain.target = npc.pid
                brain.target_since = moment
            if p.pid in self.spell and singing:
                # all the way charmed: it walks to her
                seat = npc.data["seat"]
                brain.waypoints = [[seat[0], seat[1], seat[2]]]
                brain.dest_key = "pb_siren"
                brain.repath_at = moment + 0.8
                w._mind(p)["dodge_until"] = moment + 0.5
                w.doing(brain, "walking into the sea, singing")

    def bot_job(self, brain, mind: Dict[str, Any], moment: float, item) -> bool:
        if not self.on_now:
            return False
        w = self.w
        p = brain.p
        c = self.charm.get(p.pid, 0.0)
        pull = self.pulls.get(p.pid)
        if pull is None or c < 0.35:
            return False
        npc = w.npcs.get(pull[2])
        if npc is None or npc.state != "sing":
            return False
        seat = npc.data["seat"]
        if item is not None:
            # charmed with the gold in hand: give it to a crewmate further
            # from her before she has you
            if c > 0.55 and moment >= mind.get("siren_toss", 0.0):
                mind["siren_toss"] = moment + 2.0
                if self.toss_to_mate(brain, item, moment, away=seat):
                    return True
            return False
        # empty-handed and charmed: silence her if she can be seen, else
        # get out of her line
        dist = flat(p.pos, seat)
        if brain._sees(npc) and dist < 70.0:
            if brain.target != npc.pid:
                brain.target = npc.pid
                brain.target_since = moment
            if dist > 12.0 and not self.reaches(brain):
                brain.go([seat[0], seat[1], seat[2]], "pb_siren%d" % npc.pid)
            w.doing(brain, "trying to silence a siren")
            w.callout(brain, ["SIRENS", "stop your ears", "shoot the siren", "don't listen to her",
                              "she's singing", "block your ears lads"], "pb_siren", chance=0.4, every=25.0)
            return True
        spot = self.flee_point(brain, seat, reach=30.0)
        if spot is not None:
            brain.go(spot, "pb_unsong")
            w.doing(brain, "getting out of the siren's song")
            return True
        return False

    def reaches(self, brain) -> bool:
        """Has this bot something in hand that hits from afar?"""
        weapon = brain.p.weapon()
        stats = ((weapon or {}).get("data") or {}).get("stats") or {}
        return bool(stats) and stats.get("kind") != "melee" and not stats.get("melee")

    def bot_urgent(self, brain) -> bool:
        return brain.p.pid in self.spell

    def haul_weight(self, pos: Sequence[float], p) -> float:
        if not self.on_now:
            return 1.0
        near = min((flat(pos, n.data["seat"]) for n in self.sirens() if n.state == "sing"), default=999.0)
        if near < 30.0:
            return 0.35
        if near < 55.0:
            return 0.7
        return 1.0

    def move_scale(self, player) -> float:
        return SIREN_SLOW if player.pid in self.spell else 1.0

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        out = []
        for pid, c in self.charm.items():
            pull = self.pulls.get(pid)
            if pull is None or c < 0.1:
                continue
            out.append([pid, int(round(c * 20)), pull[2], round(pull[0], 2), round(pull[1], 2)])
        return {"ch": out} if out else None

    def join(self, player) -> None:
        if self.on_now:
            player.send({"t": "pbx", "k": "tw_sirens", "s": "sing", "quiet": 1})


# ====================================================================== the typhoon
# Typhoon Stilts: the typhoon comes in over the village in gusts.  Before
# each, the wind's quarter is called (every windsock on the roofs swings
# round to it); then the gust: everybody out in the open -- nothing solid
# close upwind of them -- is shoved downwind, harder than anybody can walk,
# off the boardwalks and into the water as like as not; a chest or the idol
# is torn out of a carrier's hands now and then and tumbles away downwind;
# treasure lying loose in the open skitters along.  Halfway through comes
# the eye: a calm, and then the wind comes back from the other side.
TYPHOON_GUST = (2.4, 3.2)    # how long a gust blows
TYPHOON_LULL = (2.6, 4.4)    # between gusts
TYPHOON_WARN = 1.4           # a gust's warning
TYPHOON_PUSH = 25.0          # the shove at a gust's height (a walk is 22)
TYPHOON_LEE = 9.0            # something solid this close upwind is shelter
TYPHOON_LOW = 2.6            # the height the wind is felt at over a body's feet
TYPHOON_TEAR = 0.3           # the chance a gust tears a two-hand load away
TYPHOON_SKIT = 7.0           # how far loose treasure skitters in a gust
TYPHOON_EYE = 5.0            # the calm in the eye
TYPHOON_TURN = 0.7           # how far the wind's quarter swings between gusts
TYPHOON_LOOSE = ("pouch", "bar", "gem")


def _typhoon_ok(c: Dict[str, int]) -> bool:
    return c.get("typhoon_gusts", 0) >= 2 and c.get("typhoon_shoves", 0) >= 1


@register
class Typhoon(Twist):
    kind = "typhoon"
    title = "the typhoon"
    tests = (("the typhoon blows gusts that shove and tear", _typhoon_ok,
              lambda c: "%d gusts, %d shoves, %d sheltered, %d loads torn away, %d skittered, %d eyes" % (
                  c.get("typhoon_gusts", 0), c.get("typhoon_shoves", 0), c.get("typhoon_lee", 0),
                  c.get("typhoon_tears", 0), c.get("typhoon_skits", 0), c.get("typhoon_eyes", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        self.angle = float(extra.get("typhoon_from", 0.6))   # where the wind blows towards (radians)
        self.phase = "calm"
        self.until = 0.0
        self.k = 0.0
        self.gust_at = 0.0
        self.gust_len = 1.0
        self.eye_done = False
        self.torn = False
        self.lee: Dict[int, Tuple[float, bool]] = {}         # body -> (until, sheltered)

    # -------------------------------------------------------------- the wind
    def wind(self) -> Tuple[float, float]:
        return math.sin(self.angle), math.cos(self.angle)

    def on(self, moment: float) -> None:
        self.phase = "lull"
        self.until = moment + 1.0
        self.eye_done = False
        self.k = 0.0
        self.say("typhoon", s="on", a=round(self.angle, 2))

    def off(self, moment: float) -> None:
        self.phase = "calm"
        self.k = 0.0
        self.say("typhoon", s="off")

    def run(self, dt: float, moment: float) -> None:
        w = self.w
        tw = w.twist
        if not self.eye_done and moment >= (tw.get("at", moment) + tw.get("until", moment)) / 2.0 \
                and self.phase == "lull":
            # the eye: a calm, and the wind comes back from the other side
            self.eye_done = True
            self.phase = "eye"
            self.until = moment + TYPHOON_EYE
            self.angle += math.pi
            self.count("typhoon_eyes")
            self.say("typhoon", s="eye", a=round(self.angle, 2))
            return
        if moment >= self.until:
            if self.phase in ("lull", "eye"):
                self.angle += w.rng.uniform(-TYPHOON_TURN, TYPHOON_TURN)
                self.phase = "warn"
                self.until = moment + TYPHOON_WARN
                self.say("typhoon", s="warn", a=round(self.angle, 2))
            elif self.phase == "warn":
                self.phase = "gust"
                self.gust_at = moment
                self.gust_len = w.rng.uniform(*TYPHOON_GUST)
                self.until = moment + self.gust_len
                self.torn = False
                self.lee = {}
                self.count("typhoon_gusts")
                self.say("typhoon", s="gust", a=round(self.angle, 2), d=round(self.gust_len, 2))
            else:
                self.phase = "lull"
                self.k = 0.0
                self.until = moment + w.rng.uniform(*TYPHOON_LULL)
        if self.phase != "gust":
            self.k = 0.0
            return
        u = clamp01((moment - self.gust_at) / self.gust_len)
        self.k = math.sin(math.pi * u) ** 0.6
        wx, wz = self.wind()
        for p in w.playing():
            if not self.exposed(p, moment):
                continue
            item = w._carried(p)
            heavy = item is not None and item["kind"] in ("chest", "idol")
            push = TYPHOON_PUSH * self.k * (1.15 if heavy else 1.0)
            if p.brain is not None:
                p.extra["pb_push"] = (wx * push, wz * push, moment + 0.25)
            if u > 0.35 and heavy and not p.extra.get("pb_torn_at", 0.0) > self.gust_at:
                p.extra["pb_torn_at"] = moment
                if w.rng.random() < TYPHOON_TEAR:
                    self.tear(p, item, moment)
        if not self.torn and u > 0.45:
            self.torn = True
            self.skitter(moment)

    def exposed(self, body, moment: float) -> bool:
        """Is nothing solid close upwind of this body?  (Looked at again
        every so often, not every tick.)"""
        seen = self.lee.get(body.pid)
        if seen is not None and moment < seen[0]:
            return not seen[1]
        wx, wz = self.wind()
        origin = [body.pos[0], body.pos[1] + TYPHOON_LOW, body.pos[2]]
        sheltered = self.w.ray_world(origin, [-wx, 0.0, -wz], TYPHOON_LEE) < TYPHOON_LEE - 0.05
        self.lee[body.pid] = (moment + 0.25 + (body.pid % 4) * 0.02, sheltered)
        self.count("typhoon_lee" if sheltered else "typhoon_shoves")
        return not sheltered

    def tear(self, p, item, moment: float) -> None:
        """The wind tears a chest (or the idol) out of a carrier's hands and
        tumbles it away downwind."""
        w = self.w
        wx, wz = self.wind()
        w._drop(p, moment, "typhoon", fling=[wx * 13.0, 9.0, wz * 13.0])
        if item["kind"] != "idol":
            item["feat"] = True
        self.count("typhoon_tears")
        self.say("typhoon", s="tear", who=p.pid, kind=item["kind"], id=item["id"])

    def skitter(self, moment: float) -> None:
        """Loose treasure lying in the open goes skittering away downwind."""
        w = self.w
        wx, wz = self.wind()
        moved = 0
        for item in list(w.items.values()):
            if moved >= 12:
                break
            if item["state"] != "ground" or item["kind"] not in TYPHOON_LOOSE:
                continue
            origin = [item["p"][0], item["p"][1] + 1.2, item["p"][2]]
            if w.ray_world(origin, [-wx, 0.0, -wz], TYPHOON_LEE) < TYPHOON_LEE - 0.05:
                continue
            self.unspot(item, moment)
            item["thrown"] = (0, "")
            seconds = 0.7
            w._launch(item, list(item["p"]), [wx * TYPHOON_SKIT / seconds, 0.5 * GRAVITY * seconds,
                                              wz * TYPHOON_SKIT / seconds], moment)
            moved += 1
            self.count("typhoon_skits")

    # ---------------------------------------------------------------- the bots
    def bot_tick(self, moment: float) -> None:
        if self.phase not in ("warn", "gust"):
            return
        w = self.w
        for brain in self.bots():
            p = brain.p
            item = w._carried(p)
            if item is None or item["kind"] not in ("chest", "idol"):
                continue
            mind = w._mind(p)
            if moment < mind.get("lee_until", 0.0) or not self.exposed(p, moment):
                continue
            spot = self.shelter(brain)
            mind["lee_until"] = self.until + (self.gust_len if self.phase == "warn" else 0.0)
            if spot is None:
                continue
            brain.waypoints = [spot]
            brain.dest_key = "pb_lee"
            brain.repath_at = moment + 1.0
            mind["dodge_until"] = mind["lee_until"]
            w.doing(brain, "getting in the lee of something before the gust")

    def shelter(self, brain) -> Optional[List[float]]:
        """Somewhere close by with something solid upwind of it."""
        w = self.w
        p = brain.p
        wx, wz = self.wind()
        best, best_d = None, 1e9
        for k in range(10):
            a = k * math.tau / 10.0
            for r in (4.0, 8.0):
                x, z = p.pos[0] + math.sin(a) * r, p.pos[2] + math.cos(a) * r
                y = w._floor_under(x, p.pos[1] + 3.0, z)
                if y is None or abs(y - p.pos[1]) > 2.0:
                    continue
                if w.ray_world([x, y + TYPHOON_LOW, z], [-wx, 0.0, -wz], TYPHOON_LEE) >= TYPHOON_LEE - 0.05:
                    continue
                d = r + (0.0 if (math.sin(a) * wx + math.cos(a) * wz) > 0 else 2.0)
                if d < best_d:
                    best, best_d = [x, y, z], d
        return best

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        if self.phase == "calm":
            return None
        return {"wa": round(self.angle, 2), "ph": self.phase, "k": round(self.k, 2)}

    def join(self, player) -> None:
        if self.on_now:
            player.send({"t": "pbx", "k": "tw_typhoon", "s": "on", "a": round(self.angle, 2), "quiet": 1})


def clamp01(v: float) -> float:
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


# ====================================================================== the meteors
# Starfall Key: a meteor shower.  Shooting stars come down out of the
# radiant (``extra["radiant"]``: the point in the sky they all seem to come
# from) onto the island -- each a ring to get out of, at whoever is out in
# the open (a carrier sooner than anybody) or on one of the island's old
# craters (``crater`` marks) -- and where one strikes it leaves a lump of
# star-gold glowing in the hole.  Star-gold is treasure like any other, and
# a feat to carry off, but only while it is hot: left lying it cools into a
# lump of black rock and is gone.
METEOR_EVERY = (0.7, 1.25)
METEOR_WARN = 1.8
METEOR_R = 6.0
METEOR_DMG = 34.0
METEOR_KNOCK = 22.0
STAR_COOL = (13.0, 17.0)     # how long star-gold stays hot
STAR_KINDS = (("pouch", 0.55), ("bar", 0.3), ("gem", 0.15))


def _meteors_ok(c: Dict[str, int]) -> bool:
    return c.get("meteor_falls", 0) >= 3 and c.get("meteor_gold", 0) >= 1


@register
class Meteors(Twist):
    kind = "meteors"
    title = "the meteor shower"
    tests = (("the meteors fall and leave star-gold", _meteors_ok,
              lambda c: "%d falls, %d hits, %d star-gold, %d carried off hot, %d cooled to rock" % (
                  c.get("meteor_falls", 0), c.get("meteor_hits", 0), c.get("meteor_gold", 0),
                  c.get("meteor_grabbed", 0), c.get("meteor_cooled", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        self.craters = self.marks("crater")
        r = extra.get("radiant") or [0.0, 160.0, -300.0]
        centre = area.get("centre") or [0.0, 0.0, 0.0]
        cx, cz = centre[0], centre[2]
        self.radiant = [r[0] + cx, r[1], r[2] + cz]
        self.next_fall = 0.0
        self.hot: Dict[int, float] = {}               # star-gold -> when it cools

    def on(self, moment: float) -> None:
        self.next_fall = moment + 0.4
        self.say("meteors", s="on")

    def off(self, moment: float) -> None:
        self.say("meteors", s="off")

    def run(self, dt: float, moment: float) -> None:
        if moment >= self.next_fall:
            self.next_fall = moment + self.w.rng.uniform(*METEOR_EVERY)
            self.fall(moment)

    def tick(self, dt: float, moment: float) -> None:
        super().tick(dt, moment)
        if not self.hot:
            return
        w = self.w
        for iid, until in list(self.hot.items()):
            item = w.items.get(iid)
            if item is None:
                self.hot.pop(iid, None)
                continue
            if item["state"] in ("carried", "monkey"):
                self.hot.pop(iid, None)
                self.count("meteor_grabbed")
                continue
            if moment >= until and item["state"] == "ground":
                self.hot.pop(iid, None)
                self.count("meteor_cooled")
                self.say("meteors", s="cool", id=iid, p=r2(item["p"]))
                w._lose(item, moment)

    def fall(self, moment: float) -> None:
        """A shooting star on its way down: at somebody out in the open (a
        carrier sooner than anybody), or on an old crater."""
        w = self.w
        rng = w.rng
        at = None
        people = [p for p in w.playing() if p.alive]
        if people and rng.random() < 0.55:
            weights = [2.5 if w._carried(p) is not None else 1.0 for p in people]
            who = rng.choices(people, weights=weights)[0]
            at = [who.pos[0] + rng.uniform(-6.0, 6.0), 0.0, who.pos[2] + rng.uniform(-6.0, 6.0)]
        elif self.craters:
            spot = rng.choice(self.craters)
            at = [spot[0] + rng.uniform(-4.0, 4.0), 0.0, spot[2] + rng.uniform(-4.0, 4.0)]
        if at is None:
            return
        at[1] = w._ground_at(at[0], at[2], 60.0)
        origin = [self.radiant[0] + rng.uniform(-70.0, 70.0), self.radiant[1] + rng.uniform(-20.0, 20.0),
                  self.radiant[2] + rng.uniform(-40.0, 40.0)]
        w.hazards.append({"k": "meteor", "at": at, "when": moment + METEOR_WARN, "r": METEOR_R,
                          "dmg": METEOR_DMG, "knock": METEOR_KNOCK, "team": "", "by": 0,
                          "weapon": "a falling star", "up": 16.0})
        self.count("meteor_falls")
        self.say("meteor", s="fall", a=r2(origin), at=r2(at), r=METEOR_R, **{"in": METEOR_WARN})

    def after_blast(self, h: Dict[str, Any], hits: int, moment: float) -> None:
        if h.get("k") != "meteor":
            return
        w = self.w
        self.count("meteor_hits", hits)
        at = h["at"]
        if at[1] < w.water_y - 0.4:
            # into the water: it hisses and sinks
            self.say("meteors", s="hiss", p=r2(at))
            return
        if w._loose() >= LOOSE_CAP_STAR:
            return
        roll = w.rng.random()
        kind = "pouch"
        for k, share in STAR_KINDS:
            roll -= share
            if roll <= 0.0:
                kind = k
                break
        item = w._new_item(kind, [at[0], at[1], at[2]], "spew")
        item["feat"] = True
        item["star"] = True
        self.hot[item["id"]] = moment + w.rng.uniform(*STAR_COOL)
        self.count("meteor_gold")

    # ---------------------------------------------------------------- the bots
    def haul_weight(self, pos: Sequence[float], p) -> float:
        """Star-gold is worth running for while it is hot."""
        if not self.hot:
            return 1.0
        for iid in self.hot:
            item = self.w.items.get(iid)
            if item is not None and flat(item["p"], pos) < 1.5:
                return 2.2
        return 1.0

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        if not self.hot:
            return None
        moment = engine.now()
        return {"hot": [[iid, round(max(0.0, until - moment), 1)] for iid, until in self.hot.items()]}

    def join(self, player) -> None:
        if self.on_now:
            player.send({"t": "pbx", "k": "tw_meteors", "s": "on", "quiet": 1})


LOOSE_CAP_STAR = 60


# ====================================================================== the waterspouts
# Waterspout Shoals: waterspouts come down out of the thunderheads and go
# wandering over the shoals from one ``spout`` mark to another.  Each drags
# at whoever is near it -- round and in -- and snatches up anybody it
# reaches, unless there is something solid between them, and flings them
# out: whatever they carried goes flying too.  It sucks up loose treasure
# and throws it down somewhere else, and every so often brings up something
# off the bottom.  A cannonball through one breaks it (a feat for the
# gunner, and three points) -- until another comes down.
SPOUTS = 3
SPOUT_GROW = 2.0             # it is still reaching down this long: it catches nobody yet
SPOUT_R = 7.5                # what it catches
SPOUT_PULL_R = 18.0          # what it drags at ...
SPOUT_PULL = 11.0            # ... and how hard at its edge (a body can walk out of it)
SPOUT_SPEED = (4.5, 8.0)
SPOUT_FLING = (16.0, 24.0)   # how hard it throws a body out sideways ...
SPOUT_LIFT = (24.0, 32.0)    # ... and up
SPOUT_SPIN = 10.0
SPOUT_DMG = 10.0
SPOUT_AGAIN = 2.5            # a body it has thrown is safe from it this long
SPOUT_TOP = 26.0             # it reaches nobody higher than this over the water
SPOUT_THROW = (14.0, 26.0)   # how far loose treasure is thrown
SPOUT_DREDGE = (6.0, 10.0)   # how often each brings something up off the bottom
SPOUT_SHELL = 5.0            # a shell this close to one breaks it
SPOUT_BACK = (6.0, 10.0)     # and another comes down this long after
SPOUT_LAND = 5.0             # treasure is only thrown where the ground is lower than this
SPOUT_FIELD = (106.0, 102.0)  # ... and inside this (from the area's middle)
SPOUT_GUN = (28.0, 116.0)    # how far a bot will shoot at one (inside the world's cannon reach)
SPOUT_ARC = 0.8              # (inside the world's CANNON_ARC)
SPOUT_REACH = 5.4            # (the world's CANNON_REACH)
SPOUT_KINDS = (("pouch", 0.6), ("bar", 0.28), ("gem", 0.12))
LOOSE_CAP_SPOUT = 50


def _spouts_ok(c: Dict[str, int]) -> bool:
    return c.get("spout_spouts", 0) >= 1 and c.get("spout_moved", 0) >= 1 and \
        c.get("spout_flung", 0) + c.get("spout_throws", 0) + c.get("spout_dredged", 0) >= 1


def _wrap(angle: float) -> float:
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


def spout_pull(spout: Sequence[float], pos: Sequence[float]) -> Optional[Tuple[float, float]]:
    """How a waterspout at ``spout`` drags a body at ``pos``: round it and
    in towards it, harder the closer (static/js/worlds/plunder_bay_twists.js
    does the same for a person's own body)."""
    dx, dz = spout[0] - pos[0], spout[2] - pos[2]
    d = math.hypot(dx, dz)
    if d > SPOUT_PULL_R or d < 0.5:
        return None
    k = min(1.0, max(0.0, (SPOUT_PULL_R - d) / (SPOUT_PULL_R - SPOUT_R)))
    ux, uz = dx / d, dz / d
    return ((ux * 0.8 - uz * 0.6) * SPOUT_PULL * k, (uz * 0.8 + ux * 0.6) * SPOUT_PULL * k)


@register
class Waterspouts(Twist):
    kind = "spouts"
    title = "the waterspouts"
    tests = (("the waterspouts wander, fling and throw treasure about", _spouts_ok,
              lambda c: "%d spouts, %d legs, %d flung, %d loads thrown, %d treasure thrown, %d dredged up, "
                        "%d shots at them, %d broken" % (
                            c.get("spout_spouts", 0), c.get("spout_moved", 0), c.get("spout_flung", 0),
                            c.get("spout_drops", 0), c.get("spout_throws", 0), c.get("spout_dredged", 0),
                            c.get("spout_shots", 0), c.get("spout_broken", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        self.paths = self.marks("spout")
        centre = area.get("centre") or [0.0, 0.0, 0.0]
        self.cx, self.cz = centre[0], centre[2]
        self.spouts: List[Dict[str, Any]] = []
        self.back: List[float] = []                   # when broken ones come down again
        self.gunners: Dict[int, int] = {}             # cannon -> the bot manning it against them
        self.seq = 0
        self.seq_on = 0                               # which time round they are

    # ------------------------------------------------------------- the spouts
    def on(self, moment: float) -> None:
        self.spouts = []
        self.back = []
        self.gunners = {}
        self.seq_on += 1
        if not self.paths:
            return
        order = list(range(len(self.paths)))
        self.w.rng.shuffle(order)
        for k in order[:int(self.extra.get("spouts", SPOUTS))]:
            self.spawn(k, moment)
        self.say("spouts", s="on")

    def off(self, moment: float) -> None:
        self.say("spouts", s="off", ids=[s["id"] for s in self.spouts])
        self.spouts = []
        self.back = []
        self.gunners = {}

    def spawn(self, k: int, moment: float) -> None:
        w = self.w
        self.seq += 1
        mark = self.paths[k]
        self.spouts.append({"id": self.seq, "p": [mark[0], w.water_y, mark[2]], "v": [0.0, 0.0],
                            "at": k, "to": self.next(k), "speed": w.rng.uniform(*SPOUT_SPEED),
                            "born": moment, "hit": {}, "dredge": moment + w.rng.uniform(*SPOUT_DREDGE)})
        self.count("spout_spouts")

    def next(self, k: int) -> int:
        """Another mark to wander to: not the one it is at, and more likely
        one across the shoals than one beside it."""
        here = self.paths[k]
        options = [j for j in range(len(self.paths)) if j != k]
        if not options:
            return k
        weights = [0.5 + flat(self.paths[j], here) / 60.0 for j in options]
        return self.w.rng.choices(options, weights=weights)[0]

    def run(self, dt: float, moment: float) -> None:
        w = self.w
        for when in list(self.back):
            if moment >= when:
                self.back.remove(when)
                busy = [s["at"] for s in self.spouts]
                quiet = [k for k in range(len(self.paths)) if k not in busy and
                         all(flat(self.paths[k], p.pos) > 20.0 for p in w.playing())]
                if quiet:
                    self.spawn(w.rng.choice(quiet), moment)
                    self.say("spouts", s="down")
        for s in self.spouts:
            self.move(s, dt, moment)
            if moment - s["born"] < SPOUT_GROW:
                continue
            self.drag(s, moment)
            self.catch(s, moment)
            self.suck(s, moment)
            if moment >= s["dredge"]:
                s["dredge"] = moment + w.rng.uniform(*SPOUT_DREDGE)
                self.dredge(s, moment)

    def move(self, s: Dict[str, Any], dt: float, moment: float) -> None:
        goal = self.paths[s["to"]]
        dx, dz = goal[0] - s["p"][0], goal[2] - s["p"][2]
        d = math.hypot(dx, dz)
        step = s["speed"] * dt
        if d <= step:
            s["p"][0], s["p"][2] = goal[0], goal[2]
            s["at"] = s["to"]
            s["to"] = self.next(s["to"])
            s["speed"] = self.w.rng.uniform(*SPOUT_SPEED)
            self.count("spout_moved")
            return
        # a lazy wander either side of the straight line
        wob = math.sin(moment * 0.7 + s["id"] * 2.3) * 0.5
        ux, uz = dx / d, dz / d
        vx, vz = (ux - uz * wob) * s["speed"], (uz + ux * wob) * s["speed"]
        s["p"][0] += vx * dt
        s["p"][2] += vz * dt
        s["v"] = [vx, vz]

    def sheltered(self, s: Dict[str, Any], p) -> bool:
        """Is there something solid between the spout and this body (the
        wall of a house, a wreck's hull)?"""
        dx, dz = p.pos[0] - s["p"][0], p.pos[2] - s["p"][2]
        d = math.hypot(dx, dz)
        if d < 1.5:
            return False
        y = p.pos[1] + 2.6
        return self.w.ray_world([s["p"][0], y, s["p"][2]], [dx / d, 0.0, dz / d], d) < d - 1.2

    def drag(self, s: Dict[str, Any], moment: float) -> None:
        """The bots feel the drag through the push the world gives them (a
        person's own browser drags them)."""
        for brain in self.bots():
            p = brain.p
            if p.pos[1] > self.w.water_y + SPOUT_TOP:
                continue
            pull = spout_pull(s["p"], p.pos)
            if pull is None or self.sheltered(s, p):
                continue
            push = p.extra.get("pb_push")
            if push and push[2] > moment + 0.2:
                continue
            p.extra["pb_push"] = (pull[0], pull[1], moment + 0.15)

    def catch(self, s: Dict[str, Any], moment: float) -> None:
        w = self.w
        sx, sz = s["p"][0], s["p"][2]
        for p in list(w.playing()):
            if not p.alive or p.pos[1] > w.water_y + SPOUT_TOP or moment < s["hit"].get(p.pid, 0.0):
                continue
            dx, dz = p.pos[0] - sx, p.pos[2] - sz
            d = math.hypot(dx, dz)
            if d > SPOUT_R or self.sheltered(s, p):
                continue
            s["hit"][p.pid] = moment + SPOUT_AGAIN
            ux, uz = (dx / d, dz / d) if d > 0.5 else (math.sin(moment * 3.0), math.cos(moment * 3.0))
            out = w.rng.uniform(*SPOUT_FLING)
            vx, vz = ux * out - uz * SPOUT_SPIN, uz * out + ux * SPOUT_SPIN
            vy = w.rng.uniform(*SPOUT_LIFT)
            if w._carried(p) is not None:
                w._drop(p, moment, "waterspout", fling=[vx * 0.8 + w.rng.uniform(-6.0, 6.0), vy * 0.9,
                                                       vz * 0.8 + w.rng.uniform(-6.0, 6.0)])
                self.count("spout_drops")
            w.apply_damage(p, None, SPOUT_DMG, "a waterspout")
            if p.alive:
                w._knock(p, vx, vy, vz)
            self.count("spout_flung")
            self.say("spouts", s="fling", id=s["id"], who=p.pid, p=r2(p.pos))

    def landing(self, x: float, z: float, lo: float, hi: float) -> Optional[List[float]]:
        """Somewhere low and open within reach of (x, z) to throw treasure
        down: not on a rock top, a wreck's keel or a roof."""
        w = self.w
        for _ in range(8):
            a = w.rng.uniform(0.0, math.tau)
            dist = w.rng.uniform(lo, hi)
            tx, tz = x + math.sin(a) * dist, z + math.cos(a) * dist
            if abs(tx - self.cx) > SPOUT_FIELD[0] or abs(tz - self.cz) > SPOUT_FIELD[1]:
                continue
            ground = w._ground_at(tx, tz, 40.0)
            if ground < SPOUT_LAND:
                return [tx, ground, tz]
        return None

    def suck(self, s: Dict[str, Any], moment: float) -> None:
        """Loose treasure it passes over goes up the spout and comes down
        somewhere else."""
        w = self.w
        sx, sz = s["p"][0], s["p"][2]
        for item in list(w.items.values()):
            if item["state"] != "ground" or item["kind"] == "idol":
                continue
            if flat(item["p"], s["p"]) > SPOUT_R or item["p"][1] > w.water_y + SPOUT_TOP:
                continue
            to = self.landing(sx, sz, *SPOUT_THROW)
            if to is None:
                continue
            self.unspot(item, moment)
            item["thrown"] = (0, "")
            item["feat"] = True
            origin = [sx, w.water_y + 7.0, sz]
            w._launch(item, origin, ballistic(origin, to, w.rng.uniform(1.6, 2.2)), moment)
            self.count("spout_throws")

    def dredge(self, s: Dict[str, Any], moment: float) -> None:
        """Something comes up off the bottom in the spout and is flung out."""
        w = self.w
        if w._loose() >= LOOSE_CAP_SPOUT:
            return
        to = self.landing(s["p"][0], s["p"][2], 12.0, 22.0)
        if to is None:
            return
        roll = w.rng.random()
        kind = "pouch"
        for k, share in SPOUT_KINDS:
            roll -= share
            if roll <= 0.0:
                kind = k
                break
        origin = [s["p"][0], w.water_y + 9.0, s["p"][2]]
        self.throw(kind, origin, [to[0], to[2]], w.rng.uniform(1.6, 2.1), moment, src="spew", feat=True)
        self.count("spout_dredged")
        self.say("spouts", s="dredge", id=s["id"])

    def after_blast(self, h: Dict[str, Any], hits: int, moment: float) -> None:
        """A cannonball through a waterspout breaks it."""
        if h.get("k") != "shell" or not self.spouts:
            return
        for s in list(self.spouts):
            if flat(s["p"], h["at"]) >= SPOUT_SHELL or moment - s["born"] < SPOUT_GROW * 0.5:
                continue
            self.spouts.remove(s)
            self.back.append(moment + self.w.rng.uniform(*SPOUT_BACK))
            self.count("spout_broken")
            by = self.w.players.get(h.get("by") or 0)
            if by is not None:
                self.w._feat(by)
                by.score += 3
            self.say("spouts", s="break", id=s["id"], p=r2(s["p"]), by=by.pid if by is not None else 0)

    # ---------------------------------------------------------------- the bots
    def bot_tick(self, moment: float) -> None:
        """Get out of the way of one coming -- sooner with treasure in hand."""
        live = [s for s in self.spouts if moment - s["born"] >= SPOUT_GROW * 0.5]
        if not live:
            return
        w = self.w
        for brain in self.bots():
            p = brain.p
            if p.pos[1] > w.water_y + SPOUT_TOP:
                continue
            near = min(live, key=lambda s: flat(s["p"], p.pos))
            d = flat(near["p"], p.pos)
            carrying = w._carried(p) is not None
            if d > (SPOUT_PULL_R + 4.0 if carrying else SPOUT_R + 6.0):
                continue
            mind = w._mind(p)
            if moment < mind.get("spout_until", 0.0):
                continue
            mind["spout_until"] = moment + 1.0
            if brain.rng.random() > 0.25 + brain.skill * 0.45 + (0.2 if carrying else 0.0):
                continue
            # away from it, and out of the way it is going
            ahead = [near["p"][0] + near["v"][0] * 1.5, near["p"][1], near["p"][2] + near["v"][1] * 1.5]
            spot = self.flee_point(brain, ahead, reach=SPOUT_PULL_R + 8.0)
            if spot is None:
                continue
            brain.waypoints = [spot]
            brain.dest_key = "pb_spout"
            brain.repath_at = moment + 1.0
            mind["dodge_until"] = moment + 1.0
            w.doing(brain, "getting out of the way of a waterspout")
            w.callout(brain, ["waterspout", "spout coming", "it's coming this way", "run"], "pb_spout",
                      chance=0.35, every=25.0)

    def bot_job(self, brain, mind: Dict[str, Any], moment: float,
                item: Optional[Dict[str, Any]]) -> bool:
        """A bot by its own ship's cannon shoots at a waterspout in reach."""
        if item is not None or not self.spouts:
            return False
        w = self.w
        p = brain.p
        if moment < mind.get("spout_gun_at", 0.0):
            return False
        # not every bot is a gunner: the guards, and some of the rest each time
        # the spouts come down
        if mind.get("spout_run") != self.seq_on:
            mind["spout_run"] = self.seq_on
            mind["spout_gunner"] = getattr(brain, "role", "") == "guard" or brain.rng.random() < 0.3
        if not mind.get("spout_gunner"):
            return False
        best = None
        for c in w.cannons:
            if c["team"] != p.team:
                continue
            gunner = self.gunners.get(c["i"])
            if gunner and gunner != p.pid and gunner in w.players and w.in_play(w.players[gunner]):
                continue
            mine = flat(c["p"], p.pos)
            if mine > 40.0:
                continue
            yaw = float(c.get("yaw", 0.0))
            for s in self.spouts:
                if moment - s["born"] < SPOUT_GROW:
                    continue
                d = flat(s["p"], c["p"])
                if not SPOUT_GUN[0] < d < SPOUT_GUN[1]:
                    continue
                if abs(_wrap(math.atan2(s["p"][0] - c["p"][0], s["p"][2] - c["p"][2]) - yaw)) > SPOUT_ARC:
                    continue
                score = mine + d * 0.3
                if best is None or score < best[0]:
                    best = (score, c, s, d)
        if best is None:
            mind["spout_gun_at"] = moment + 1.5
            return False
        _, c, s, d = best
        self.gunners[c["i"]] = p.pid
        here = flat(c["p"], p.pos) < SPOUT_REACH - 0.6 and abs(p.pos[1] - c["p"][1]) < 2.0
        if not here:
            yaw = float(c.get("yaw", 0.0))
            spot = [c["p"][0] - math.sin(yaw) * 3.0, c["p"][1], c["p"][2] - math.cos(yaw) * 3.0]
            brain.go(spot, "pb_gun%d" % c["i"], precise=True)
            w.doing(brain, "running to the cannon to shoot down a waterspout")
            return True
        brain.waypoints = []
        if moment < c["ready"]:
            w.doing(brain, "waiting on the cannon, watching the waterspout")
            return True
        lead = 1.1 + d / 95.0
        spread = 8.0 * (1.25 - brain.skill)
        aim = [s["p"][0] + s["v"][0] * lead * 0.8 + brain.rng.gauss(0.0, spread), s["p"][1],
               s["p"][2] + s["v"][1] * lead * 0.8 + brain.rng.gauss(0.0, spread)]
        p.yaw = math.atan2(aim[0] - p.pos[0], aim[2] - p.pos[2])
        if w._fire_cannon(p, c, aim, moment):
            self.count("spout_shots")
            mind["spout_gun_at"] = moment + brain.rng.uniform(1.0, 2.5)
            w.doing(brain, "firing at a waterspout")
            w.callout(brain, ["break it", "right through the middle", "FIRE", "get that spout"], "pb_spout_gun",
                      chance=0.5, every=20.0)
        return True

    def haul_weight(self, pos: Sequence[float], p) -> float:
        """Treasure under a waterspout's reach can wait."""
        if not self.spouts:
            return 1.0
        near = min(flat(s["p"], pos) for s in self.spouts)
        return 0.35 if near < SPOUT_PULL_R else 1.0

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        if not self.spouts:
            return None
        moment = engine.now()
        return {"sp": [[s["id"], round(s["p"][0], 1), round(s["p"][2], 1), round(s["v"][0], 1),
                        round(s["v"][1], 1), round(moment - s["born"], 1)] for s in self.spouts],
                "r": SPOUT_R, "pr": SPOUT_PULL_R, "pull": SPOUT_PULL}

    def join(self, player) -> None:
        if self.on_now:
            player.send({"t": "pbx", "k": "tw_spouts", "s": "on", "quiet": 1})


# ====================================================================== the launch
# Shipwright's Slip: launch day.  The great hull on the slipway -- a
# switchable solid (``extra["hull_key"]``) -- is knocked free and thunders
# down the slip lane into the basin: anybody in its way is crushed and
# thrown aside, and treasure lying on the ways is swept down into the
# water.  Where it hits the water a wave runs out across the basin and over
# the low ground round it, knocking people off their feet (carriers lose
# their load) and washing loose treasure along.  The shipwrights roll the
# next hull onto the ways as soon as nobody is standing on them -- or, if
# somebody will not shift, shove them off.
# ``extra["slip"]``: x (its middle line), half (the half width it sweeps),
# stern and bow (where the hull's ends rest, z), run (how far it slides),
# top and slope (the slip's floor: its height at the stern, and how much it
# falls per unit south), height (how tall the hull stands over the floor),
# foot (where it goes into the water, z).
LAUNCH_SLIDE = 4.6           # seconds down the slip
LAUNCH_DMG = 70.0
LAUNCH_THROW = (18.0, 24.0)  # how hard the hull throws a body aside
LAUNCH_WAVE_SPEED = 19.0
LAUNCH_WAVE_REACH = 84.0
LAUNCH_WAVE_LOW = 3.6        # the wave reaches nobody higher than this over the water
LAUNCH_WAVE_PUSH = (15.0, 11.0)
LAUNCH_WASH = (8.0, 14.0)    # how far it washes loose treasure
LAUNCH_SHOVE = 8.0           # how long the shipwrights wait for the ways to clear


def _launch_ok(c: Dict[str, int]) -> bool:
    return c.get("launch_launches", 0) >= 1 and c.get("launch_waves", 0) >= 1


@register
class Launch(Twist):
    kind = "launch"
    title = "the launch"
    tests = (("the hull is launched down the slip and the wave runs out", _launch_ok,
              lambda c: "%d launches, %d crushed, %d swept down, %d waves, %d knocked over by them, %d washed along, "
                        "%d new hulls on the ways" % (
                            c.get("launch_launches", 0), c.get("launch_crushed", 0), c.get("launch_swept", 0),
                            c.get("launch_waves", 0), c.get("launch_knocked", 0), c.get("launch_washed", 0),
                            c.get("launch_hulls", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        centre = area.get("centre") or [0.0, 0.0, 0.0]
        slip = extra.get("slip") or {}
        self.x = centre[0] + float(slip.get("x", 0.0))
        self.half = float(slip.get("half", 7.2))
        self.stern = centre[2] + float(slip.get("stern", -92.0))
        self.bow = centre[2] + float(slip.get("bow", -46.0))
        self.run_len = float(slip.get("run", 54.0))
        self.top = float(slip.get("top", 12.0))
        self.slope = float(slip.get("slope", 0.14))
        self.height = float(slip.get("height", 15.0))
        self.foot = [self.x, -1.0, centre[2] + float(slip.get("foot", 8.0))]
        self.key = extra.get("hull_key", "slip_hull")
        self.state = "ready"          # ready -> sliding -> afloat -> ready again once the ways are clear
        self.t0 = 0.0
        self.s = 0.0
        self.wave_t0: Optional[float] = None
        self.afloat_at = 0.0
        self.waved: set = set()
        self.washed: set = set()
        self.knocking = False

    def floor(self, z: float) -> float:
        return self.top - self.slope * (z - self.stern)

    # ------------------------------------------------------------- the launch
    def warned(self) -> bool:
        return bool(self.w.twist.get("warned")) and not self.on_now

    def on(self, moment: float) -> None:
        if self.state != "ready":
            return
        self.state = "sliding"
        self.t0 = moment
        self.s = 0.0
        self.knocking = False
        self.w.set_dynamic(self.key, False)
        self.count("launch_launches")
        self.say("launch", s="go", t=LAUNCH_SLIDE)

    def off(self, moment: float) -> None:
        if self.state == "sliding":
            self.splash(moment)

    def in_way(self, pos: Sequence[float], s0: float, s1: float) -> bool:
        """Is this in the hull's way as it passes from s0 to s1 down the slip?"""
        if abs(pos[0] - self.x) > self.half:
            return False
        if not self.stern + s0 - 1.0 <= pos[2] <= self.bow + s1 + 1.5:
            return False
        return pos[1] < self.floor(pos[2]) + self.height

    def run(self, dt: float, moment: float) -> None:
        if self.state == "sliding":
            k = min(1.0, (moment - self.t0) / LAUNCH_SLIDE)
            s1 = self.run_len * k * k
            self.crush(self.s, s1, moment)
            self.s = s1
            if k >= 1.0:
                self.splash(moment)

    def crush(self, s0: float, s1: float, moment: float) -> None:
        w = self.w
        for p in list(w.playing()):
            if not p.alive or not self.in_way(p.pos, s0, s1):
                continue
            side = 1.0 if p.pos[0] >= self.x else -1.0
            if abs(p.pos[0] - self.x) < 0.3:
                side = 1.0 if w.rng.random() < 0.5 else -1.0
            out, up = w.rng.uniform(*LAUNCH_THROW), w.rng.uniform(16.0, 22.0)
            if w._carried(p) is not None:
                w._drop(p, moment, "launch", fling=[side * out * 0.7, up, 8.0])
            w.apply_damage(p, None, LAUNCH_DMG, "the launch")
            if p.alive:
                w._knock(p, side * out, up, 6.0)
            self.count("launch_crushed")
            self.say("launch", s="crush", who=p.pid, p=r2(p.pos))
        for item in list(w.items.values()):
            if item["state"] != "ground" or item["kind"] == "idol" or not self.in_way(item["p"], s0, s1):
                continue
            self.unspot(item, moment)
            item["thrown"] = (0, "")
            item["feat"] = True
            tx, tz = self.x + w.rng.uniform(-10.0, 10.0), self.foot[2] + w.rng.uniform(6.0, 24.0)
            to = [tx, w._ground_at(tx, tz, 20.0), tz]
            origin = [item["p"][0], item["p"][1] + 1.0, item["p"][2]]
            w._launch(item, origin, ballistic(origin, to, w.rng.uniform(1.0, 1.4)), moment)
            self.count("launch_swept")

    def splash(self, moment: float) -> None:
        self.state = "afloat"
        self.afloat_at = moment
        self.s = self.run_len
        self.wave_t0 = moment
        self.waved = set()
        self.washed = set()
        self.foot[1] = self.w.water_y
        self.count("launch_waves")
        self.say("launch", s="splash", p=r2(self.foot), v=LAUNCH_WAVE_SPEED, reach=LAUNCH_WAVE_REACH)

    def wave(self, moment: float) -> None:
        """The wave running out from where the hull went in."""
        if self.wave_t0 is None:
            return
        w = self.w
        R = (moment - self.wave_t0) * LAUNCH_WAVE_SPEED
        if R > LAUNCH_WAVE_REACH:
            self.wave_t0 = None
            return
        low = w.water_y + LAUNCH_WAVE_LOW
        for p in list(w.playing()):
            if not p.alive or p.pid in self.waved or p.pos[1] > low:
                continue
            d = flat(p.pos, self.foot)
            if not R - 5.0 < d < R + 1.0:
                continue
            self.waved.add(p.pid)
            ux, uz = ((p.pos[0] - self.foot[0]) / d, (p.pos[2] - self.foot[2]) / d) if d > 0.5 else (0.0, 1.0)
            fade = 1.0 - d / LAUNCH_WAVE_REACH * 0.6
            push, up = LAUNCH_WAVE_PUSH[0] * fade, LAUNCH_WAVE_PUSH[1] * fade
            if w._carried(p) is not None:
                w._drop(p, moment, "wave", fling=[ux * push, up, uz * push])
            w._knock(p, ux * push, up, uz * push)
            self.count("launch_knocked")
            self.say("launch", s="wave", who=p.pid)
        for item in list(w.items.values()):
            if item["state"] != "ground" or item["kind"] == "idol" or item["id"] in self.washed:
                continue
            if item["p"][1] > low:
                continue
            d = flat(item["p"], self.foot)
            if not R - 5.0 < d < R + 1.0:
                continue
            self.washed.add(item["id"])
            ux, uz = ((item["p"][0] - self.foot[0]) / d, (item["p"][2] - self.foot[2]) / d) if d > 0.5 else (0.0, 1.0)
            dist = w.rng.uniform(*LAUNCH_WASH)
            tx, tz = item["p"][0] + ux * dist, item["p"][2] + uz * dist
            to = [tx, w._ground_at(tx, tz, 20.0), tz]
            self.unspot(item, moment)
            item["thrown"] = (0, "")
            origin = [item["p"][0], item["p"][1] + 0.6, item["p"][2]]
            w._launch(item, origin, ballistic(origin, to, 0.9), moment)
            self.count("launch_washed")

    def tick(self, dt: float, moment: float) -> None:
        super().tick(dt, moment)
        self.wave(moment)
        if self.state == "afloat" and not self.on_now and self.wave_t0 is None:
            self.restock(moment)
        # the shipwrights knocking out the shores, as the warning goes up
        if self.state == "ready" and self.warned() and not self.knocking:
            self.knocking = True
            self.say("launch", s="knock")

    def restock(self, moment: float) -> None:
        """The next hull onto the ways, once nobody is standing on them --
        or once the shipwrights have waited long enough, shoving whoever is
        still there off the side."""
        w = self.w
        blocking = [p for p in w.playing() if p.alive and self.in_way(p.pos, 0.0, 0.0)]
        if blocking and moment - self.afloat_at < LAUNCH_SHOVE + 6.0:
            return
        for p in blocking:
            side = 1.0 if p.pos[0] >= self.x else -1.0
            x = self.x + side * (self.half + 3.0)
            p.pos[0] = x
            p.pos[1] = w._ground_at(x, p.pos[2], self.floor(p.pos[2]) + self.height)
            if p.brain is None:
                w.correct(p)
        for item in list(w.items.values()):
            if item["state"] == "ground" and item["kind"] != "idol" and self.in_way(item["p"], 0.0, 0.0):
                side = 1.0 if item["p"][0] >= self.x else -1.0
                x = self.x + side * (self.half + 2.5)
                item["p"] = [x, w._ground_at(x, item["p"][2], self.floor(item["p"][2]) + self.height), item["p"][2]]
                w.items_dirty = True
        self.state = "ready"
        self.s = 0.0
        w.set_dynamic(self.key, True)
        self.count("launch_hulls")
        self.say("launch", s="ready")

    # ---------------------------------------------------------------- the bots
    def bot_tick(self, moment: float) -> None:
        w = self.w
        sliding = self.state == "sliding"
        clear_ways = self.warned() or sliding
        wave_soon = (sliding and moment - self.t0 > LAUNCH_SLIDE * 0.4) or self.wave_t0 is not None
        if not clear_ways and not wave_soon:
            return
        for brain in self.bots():
            p = brain.p
            mind = w._mind(p)
            if moment < mind.get("launch_until", 0.0):
                continue
            spot = None
            if clear_ways and abs(p.pos[0] - self.x) < self.half + 3.0 and \
                    self.stern - 6.0 < p.pos[2] < self.foot[2] + 4.0 and p.pos[1] < self.floor(p.pos[2]) + self.height:
                side = 1.0 if p.pos[0] >= self.x else -1.0
                spot = w.random_spot(brain.rng, near=[self.x + side * (self.half + 9.0), p.pos[1], p.pos[2]],
                                     radius=5.0)
                w.doing(brain, "getting off the ways before the launch")
                w.callout(brain, ["clear the ways", "she's going", "get off the slip", "launch!"], "pb_launch",
                          chance=0.4, every=25.0)
            elif wave_soon and p.pos[1] < w.water_y + LAUNCH_WAVE_LOW and \
                    flat(p.pos, self.foot) < LAUNCH_WAVE_REACH * 0.7:
                if brain.rng.random() > 0.3 + brain.skill * 0.5:
                    mind["launch_until"] = moment + 1.5
                    continue
                spot = self.flee_point(brain, self.foot, reach=24.0)
                w.doing(brain, "getting up out of the way of the launch wave")
            if spot is None:
                continue
            brain.waypoints = [spot]
            brain.dest_key = "pb_launch"
            brain.repath_at = moment + 1.0
            mind["dodge_until"] = moment + 1.2
            mind["launch_until"] = moment + 1.2

    def haul_weight(self, pos: Sequence[float], p) -> float:
        """Nothing on the ways is worth it while she is about to go."""
        if (self.warned() or self.state == "sliding") and abs(pos[0] - self.x) < self.half + 1.0 and \
                self.stern - 2.0 < pos[2] < self.foot[2] + 2.0:
            return 0.15
        return 1.0

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        moment = engine.now()
        out: Dict[str, Any] = {"st": self.state}
        if self.state == "sliding":
            out["k"] = round(min(1.0, (moment - self.t0) / LAUNCH_SLIDE), 3)
        if self.state == "afloat":
            out["af"] = round(moment - self.afloat_at, 1)
        if self.wave_t0 is not None:
            out["wr"] = round((moment - self.wave_t0) * LAUNCH_WAVE_SPEED, 1)
        return out

    def join(self, player) -> None:
        if self.state != "ready":
            player.send({"t": "pbx", "k": "tw_launch", "s": "late", "st": self.state})
