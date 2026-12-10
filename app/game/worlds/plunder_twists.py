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

