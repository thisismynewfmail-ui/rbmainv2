"""The quill: the twist of the Unfinished Map (app/game/maps/events/
plunder_bay/inkwell.py).

The cartographer whose desk the island is on is still drawing it.  Each time
round they lean over the sheet and the quill comes down, first on one side of
it and the next time on the other -- the sheet was folded while it was wet,
so whatever is done on one side is printed on the other at the same moment:

* it **inks a pair of bridges in**, stroke by stroke -- each stroke of a
  span is a switchable solid of its own (``quill_<pair>_<e|w>_<stroke>``),
  so the deck can be run along right behind the nib;
* it **marks two X's**, one in each half.  While their ink is wet an X hides
  more than a chest: bars and a jewel come up with it;
* it shakes itself out: **gilding** (bars, pouches, a jewel -- a feat to
  pick up) and **blots**, a ring where each is about to land, a puddle that
  drags at your feet where it did;
* it **scratches an old pair out**, stroke by stroke, from under whoever is
  still on it: into the ink of the fold, no worse than wet.

While it is scratching -- and only then: the rest of the time it is far too
quick -- the nib can be shot to pieces.  Break it, and what it was scratching
out stands after all, and the gold leaf it was loaded with flies about.

Two pairs of the four stand between times.  The bots walk by a graph of their
own for the length of the haul, on which a bridge that is not there (or is
about to not be) is too dear to take.

``extra["quill"]``: ``spans`` (each pair's z and the height of its deck),
``x0`` and ``x1`` (the banks), ``w`` (how wide a deck is), ``cuts`` (strokes
to a span), ``up`` (the pairs that stand at the start) and ``tape`` (the strip
of sticky tape: x0, x1, z0, z1 and its height), all in the island's own
coordinates.
"""
from __future__ import annotations

import copy
import math
import threading
from array import array
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from .... import instance as engine
from ....instance import Player
from ...plunder_twists import Twist, creature, flat, r2, register

creature("quill", 24, half=2.4, height=15.0, head=0.0, name="the quill", aim=(3.0, 9.0))

HP = (900.0, 90.0)               # the nib: so much, and so much more for each body in the haul
TINK = 0.0                       # what a hit on it does while it is not scratching
COME = 1.4                       # seconds from where it hangs to the paper
INK_CUT = 1.05                   # a stroke of a bridge
CROSS = 1.5                      # from one piece of work to the next
X_CUT = 0.8                      # one arm of an X
SHAKE = 3.0                      # shaking itself out
RUB_CUT = 1.3                    # scratching a stroke out
RUB_QUICK = 0.7                  # ... when there are two pairs to get through
SHAKES = 4                       # how often it lets fly: two of gilding, a blot
SPLASH = 3.6                     # whoever is this near the nib is splashed
SPLASH_SLOW = 3.2                # seconds of it
BLOT_WARN = 1.5
BLOT_R = 4.6
BLOT_DMG = 8.0
PUDDLE = 10.0                    # how long a blot stays wet
WET = 42.0                       # how long an X does
SLOW_TAPE = 0.62
SLOW_INKED = 0.6
SLOW_PUDDLE = 0.72
GILT = (("pouch", 0.45), ("bar", 0.4), ("gem", 0.15))
FAR = 1e6
KINDS = ("e", "w")


def _ok(c: Dict[str, int]) -> bool:
    return c.get("quill_spans", 0) >= 1 and c.get("quill_xs", 0) >= 1 and \
        c.get("quill_rubbed", 0) + c.get("quill_snaps", 0) >= 1


@register
class Quill(Twist):
    kind = "quill"
    title = "the cartographer's quill"
    npc_kinds = ("quill",)
    tests = (("the quill inks bridges in, marks X's and scratches bridges out", _ok,
              lambda c: "%d spans inked, %d strokes, %d X's marked (%d dug up wet), %d spans scratched out, %d fell in, "
                        "%d snapped, %d gilding, %d blots, %d splashed" % (
                            c.get("quill_spans", 0), c.get("quill_strokes", 0), c.get("quill_xs", 0),
                            c.get("quill_wet", 0), c.get("quill_rubbed", 0), c.get("quill_fell", 0),
                            c.get("quill_snaps", 0), c.get("quill_gilt", 0), c.get("quill_blots", 0),
                            c.get("quill_splashed", 0))),)

    # ---------------------------------------------------------------- setup
    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        centre = area.get("centre") or [0.0, 0.0, 0.0]
        self.cx, self.cz = centre[0], centre[2]
        conf = extra.get("quill") or {}
        self.spans = [(float(s["z"]), float(s["y"])) for s in conf.get("spans") or []]
        self.x0, self.x1 = float(conf.get("x0", 36.0)), float(conf.get("x1", 56.0))
        self.half = float(conf.get("w", 8.0)) / 2.0
        self.cuts = int(conf.get("cuts", 5))
        self.tape = [float(v) for v in conf.get("tape") or []]
        self.up: List[int] = [int(p) for p in conf.get("up") or []]
        down = [p for p in range(len(self.spans)) if p not in self.up]
        self.w.set_dynamic_keys([key for p in down for key in self.keys(p)], False)
        self.side = 1.0 if self.w.rng.random() < 0.5 else -1.0
        self.plan: Optional[Dict[str, Any]] = None
        self.legs: List[Dict[str, Any]] = []
        self.at = 0
        self.nib = [self.cx, 60.0, self.cz]
        self.npc_id = 0
        self.snapped = False
        self.wet: Dict[int, float] = {}               # an X -> when its ink is dry
        self.puddles: List[Dict[str, Any]] = []
        self.inked: Dict[int, float] = {}             # a body -> when it has wiped itself off
        self.think = 0.0
        self.grid: Any = None                         # the bots' graph, this haul's own
        self.decks: List[List[Tuple[int, int, float]]] = []
        self.shut: Set[int] = set(down)               # the pairs the bots may not count on

    def keys(self, p: int, cut: Optional[int] = None) -> List[str]:
        cuts = range(self.cuts) if cut is None else (cut,)
        return ["quill_%d_%s_%d" % (p, side, k) for k in cuts for side in KINDS]

    def here(self, x: float, y: float, z: float) -> List[float]:
        """The island's own coordinates, on the big map."""
        return [x + self.cx, y, z + self.cz]

    # ------------------------------------------------------------- the plan
    def draw_up(self, moment: float) -> Dict[str, Any]:
        """What it will do this time round: told as the warning goes up, so
        everybody can see it dotted in."""
        w, rng = self.w, self.w.rng
        down = [p for p in range(len(self.spans)) if p not in self.up]
        ink = rng.choice(down) if down else -1
        spare = max(0, min(2, len(self.up) + (1 if ink >= 0 else 0) - 2))
        out = rng.sample(sorted(self.up), min(spare, len(self.up)))
        # an X in each half: a pair of marks (they come two by two, a place
        # and its print) with neither of them live
        pairs = []
        for i in range(0, len(w.digs) - 1, 2):
            a, c = w.digs[i], w.digs[i + 1]
            if not a["live"] and not c["live"] and moment - max(a["dug"], c["dug"]) > 12.0:
                pairs.append((i, i + 1))
        x = list(rng.choice(pairs)) if pairs else []
        self.side = -self.side
        self.plan = {"ink": ink, "out": out, "x": x, "sd": self.side}
        self.shut.update(out)
        self.chart()
        self.say("quill", s="plan", ink=ink, out=out, x=x, sd=self.side,
                 t=round(max(0.0, w.twist.get("next", moment) - moment), 1))
        return self.plan

    def lay_out(self, moment: float) -> None:
        """The plan as legs: what the nib does from when to when, and where."""
        plan = self.plan or self.draw_up(moment)
        sd = plan["sd"]
        t = moment
        legs: List[Dict[str, Any]] = []
        at = self.here(sd * 74.0, 66.0, 96.0)

        def leg(do: str, seconds: float, to: Sequence[float], **more: Any) -> None:
            nonlocal t, at
            legs.append(dict(more, do=do, t0=t, t1=t + seconds, a=list(at), b=list(to), begun=False))
            t += seconds
            at = list(to)

        step = (self.x1 - self.x0) / self.cuts

        def span(do: str, p: int, seconds: float) -> None:
            z, y = self.spans[p]
            leg("cross", COME if not legs else CROSS, self.here(sd * self.x1, y, z))
            for k in range(self.cuts):
                leg(do, seconds, self.here(sd * (self.x1 - step * (k + 1)), y, z), p=p, k=k)

        if plan["ink"] >= 0:
            span("ink", plan["ink"], INK_CUT)
        if plan["x"]:
            spot = next((self.w.digs[i]["p"] for i in plan["x"]
                         if (self.w.digs[i]["p"][0] - self.cx) * sd > 0), self.w.digs[plan["x"][0]]["p"])
            leg("cross", CROSS, [spot[0] - 2.4, spot[1], spot[2] - 2.4])
            leg("mark", X_CUT, [spot[0] + 2.4, spot[1], spot[2] + 2.4], n=0)
            leg("cross", 0.35, [spot[0] + 2.4, spot[1], spot[2] - 2.4])
            leg("mark", X_CUT, [spot[0] - 2.4, spot[1], spot[2] + 2.4], n=1)
        leg("cross", 1.0, self.here(sd * 30.0, 46.0, 8.0))
        leg("shake", SHAKE, self.here(sd * 30.0, 46.0, 8.0), flung=0)
        for p in plan["out"]:
            span("rub", p, RUB_QUICK if len(plan["out"]) > 1 else RUB_CUT)
        leg("lift", 1.8, self.here(sd * 74.0, 70.0, 96.0))
        self.legs, self.at = legs, 0

    # ------------------------------------------------------------ on and off
    def on(self, moment: float) -> None:
        if not self.spans:
            return
        self.lay_out(moment)
        self.snapped = False
        self.nib = list(self.legs[0]["a"])
        npc = self.w._new_npc("quill", self.nib, HP[0] + HP[1] * len(self.w.playing()))
        npc.state = "rise"
        self.npc_id = npc.pid
        self.count("quill_times")

    def npc(self):
        npc = self.w.npcs.get(self.npc_id) if self.npc_id else None
        return npc if npc is not None and npc.alive else None

    def leg(self) -> Optional[Dict[str, Any]]:
        return self.legs[self.at] if self.at < len(self.legs) else None

    def off(self, moment: float) -> None:
        # whatever it had not got to is done with one flourish
        for leg in self.legs[self.at:]:
            self.done(leg, moment)
        self.legs, self.at = [], 0
        self.plan = None
        npc = self.npc()
        if npc is not None:
            npc.alive = False
            npc.state = "gone"
            npc.data["gone_at"] = moment + 1.0
        self.npc_id = 0

    def over(self) -> None:
        if self.grid is not None and self.w.bots is not None:
            self.w.bots.nav = getattr(self.w.host, "nav", None) or self.w.bots.nav
        self.grid = None

    # -------------------------------------------------------------- at work
    def run(self, dt: float, moment: float) -> None:
        while True:
            leg = self.leg()
            if leg is None:
                break
            if not leg["begun"]:
                leg["begun"] = True
                self.begin(leg, moment)
            if moment < leg["t1"]:
                break
            self.done(leg, moment)
            self.at += 1
        npc = self.npc()
        leg = self.leg()
        if leg is None:
            if npc is not None:
                npc.state = "away"
            return
        old = self.nib
        self.nib = self.where(leg, moment)
        if npc is not None:
            npc.pos = list(self.nib)
            k = 1.0 / max(dt, 1e-3)
            npc.vel = [(self.nib[i] - old[i]) * k for i in range(3)]
            npc.state = "walk" if leg["do"] in ("ink", "mark", "rub") else "away"
        if leg["do"] == "shake":
            u = (moment - leg["t0"]) / SHAKE
            while leg["flung"] < SHAKES and u > (leg["flung"] + 0.4) / SHAKES:
                leg["flung"] += 1
                self.fling(leg["flung"], moment)
        elif leg["do"] in ("ink", "mark", "rub"):
            self.splash(moment)

    def where(self, leg: Dict[str, Any], moment: float) -> List[float]:
        """Where the nib is on this leg."""
        u = max(0.0, min(1.0, (moment - leg["t0"]) / max(0.05, leg["t1"] - leg["t0"])))
        a, b = leg["a"], leg["b"]
        if leg["do"] in ("cross", "lift"):
            u = u * u * (3.0 - 2.0 * u)
            high = min(16.0, 3.0 + flat(a, b) * 0.2)
            return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + math.sin(u * math.pi) * high,
                    a[2] + (b[2] - a[2]) * u]
        if leg["do"] == "shake":
            return [b[0] + math.sin(moment * 11.0) * 5.0, b[1] + math.sin(moment * 7.0) * 3.0,
                    b[2] + math.cos(moment * 9.0) * 4.0]
        pos = [a[i] + (b[i] - a[i]) * u for i in range(3)]
        if leg["do"] == "ink":                         # up and down the width of the deck
            pos[2] += math.sin(u * math.tau * 2.0) * self.half * 0.8
        elif leg["do"] == "rub":                       # backwards and forwards, hard
            pos[2] += math.sin(moment * 16.0) * self.half * 0.9
            pos[0] += math.cos(moment * 11.0) * 1.2
        return pos

    def begin(self, leg: Dict[str, Any], moment: float) -> None:
        if leg["do"] == "rub":
            self.say("quill", s="rub", p=leg["p"], c=leg["k"], t=round(leg["t1"] - leg["t0"], 2))
        elif leg["do"] == "ink" and leg["k"] == 0:
            self.say("quill", s="ink", p=leg["p"], t=round((leg["t1"] - leg["t0"]) * self.cuts, 2))

    def done(self, leg: Dict[str, Any], moment: float) -> None:
        w = self.w
        do = leg["do"]
        if do == "ink":
            w.set_dynamic_keys(self.keys(leg["p"], leg["k"]), True)
            self.count("quill_strokes")
            self.say("quill", s="seg", p=leg["p"], c=leg["k"])
            if leg["k"] == self.cuts - 1:
                self.up.append(leg["p"])
                self.shut.discard(leg["p"])
                self.chart()
                self.count("quill_spans")
        elif do == "mark" and leg["n"] == 1:
            marked = [i for i in (self.plan or {}).get("x") or [] if not w.digs[i]["live"]]
            for i in marked:
                w.digs[i]["live"] = True
                self.wet[i] = moment + WET
            if marked:
                w.items_dirty = True
                self.count("quill_xs", len(marked))
                self.say("quill", s="x", x=marked)
        elif do == "rub" and not self.snapped:
            self.rub(leg["p"], leg["k"], moment)

    def rub(self, p: int, k: int, moment: float) -> None:
        """A stroke of a bridge gone, both the drawing and its print."""
        w = self.w
        z, y = self.spans[p]
        step = (self.x1 - self.x0) / self.cuts
        lo, hi = self.x1 - step * (k + 1), self.x1 - step * k
        fell = []
        for body in w.playing():
            ax = abs(body.pos[0] - self.cx)
            if lo - 0.6 < ax < hi + 0.6 and abs(body.pos[2] - self.cz - z) < self.half + 1.0 and -0.5 < body.pos[1] - y < 3.0:
                fell.append(body.pid)
        w.set_dynamic_keys(self.keys(p, k), False)
        # treasure that was lying on it goes down too
        for item in list(w.items.values()):
            if item["state"] != "ground" or abs(item["p"][2] - self.cz - z) > self.half + 1.0:
                continue
            if lo - 0.5 < abs(item["p"][0] - self.cx) < hi + 0.5 and abs(item["p"][1] - y) < 1.5:
                self.unspot(item, moment)
                w._launch(item, [item["p"][0], item["p"][1] + 0.4, item["p"][2]], [0.0, 3.0, 0.0], moment)
        self.count("quill_fell", len(fell))
        self.say("quill", s="gone", p=p, c=k, fell=fell)
        if k == self.cuts - 1:
            if p in self.up:
                self.up.remove(p)
            self.shut.add(p)
            self.chart()
            self.count("quill_rubbed")

    # --------------------------------------------------------- shaking it out
    def fling(self, n: int, moment: float) -> None:
        """A flick of the wrist: gilding for either half, and a blot."""
        w, rng = self.w, self.w.rng
        plan = self.plan or {}
        goals: List[Tuple[float, float]] = []
        if plan.get("ink", -1) >= 0:
            z = self.spans[plan["ink"]][0]
            goals += [(self.x1 + 5.0, z), (self.x0 - 5.0, z)]
        for i in (plan.get("x") or [])[:1]:
            goals.append((abs(w.digs[i]["p"][0] - self.cx), w.digs[i]["p"][2] - self.cz))
        if not goals:
            goals = [(62.0, 24.0), (30.0, -40.0)]
        gx, gz = goals[(n - 1) % len(goals)]
        roll, kind = rng.random(), "pouch"
        for name, share in GILT:
            roll -= share
            if roll <= 0.0:
                kind = name
                break
        dx, dz = rng.uniform(-4.0, 4.0), rng.uniform(-4.0, 4.0)
        for s in (1.0, -1.0):
            if w._loose() < 58:
                self.throw(kind, list(self.nib), self.here(s * (gx + dx), 0.0, gz + dz), rng.uniform(1.7, 2.3), moment)
                self.count("quill_gilt")
        # ... and the blot: near somebody, more often than not
        bodies = [b for b in w.playing() if b.pos[1] > -2.0]
        if bodies and rng.random() < 0.7:
            who = rng.choice(bodies)
            x, z = who.pos[0] + rng.uniform(-5.0, 5.0), who.pos[2] + rng.uniform(-5.0, 5.0)
            top = who.pos[1] + 7.0
        else:
            q = self.here(rng.choice((1.0, -1.0)) * rng.uniform(24.0, 100.0), 0.0, rng.uniform(-90.0, 90.0))
            x, z, top = q[0], q[2], 60.0
        at = [x, w._ground_at(x, z, top), z]
        w.hazards.append({"k": "blot", "at": at, "when": moment + BLOT_WARN, "r": BLOT_R, "dmg": BLOT_DMG, "knock": 9.0,
                          "up": 8.0, "team": "", "by": 0, "weapon": "a blot of ink"})
        self.count("quill_blots")
        self.say("quill", s="drop", a=r2(self.nib), at=r2(at), t=BLOT_WARN, r=BLOT_R)

    def after_blast(self, h: Dict[str, Any], hits: int, moment: float) -> None:
        if h.get("k") != "blot":
            return
        self.puddles.append({"p": list(h["at"]), "r": BLOT_R + 0.6, "until": moment + PUDDLE})
        for body in self.w.playing():
            if flat(body.pos, h["at"]) < BLOT_R + 1.0 and abs(body.pos[1] - h["at"][1]) < 5.0:
                self.splashed(body, moment, SPLASH_SLOW)

    def splash(self, moment: float) -> None:
        """Whoever stands under the nib gets the ink."""
        for body in self.w.playing():
            if flat(body.pos, self.nib) > SPLASH or not -4.0 < body.pos[1] - self.nib[1] < 5.0:
                continue
            if moment < self.inked.get(body.pid, 0.0) - SPLASH_SLOW * 0.4:
                continue
            fresh = moment >= self.inked.get(body.pid, 0.0)
            self.splashed(body, moment, SPLASH_SLOW)
            if fresh:
                dx, dz = body.pos[0] - self.nib[0], body.pos[2] - self.nib[2]
                n = math.hypot(dx, dz) or 1.0
                self.w._knock(body, dx / n * 9.0, 7.0, dz / n * 9.0)

    def splashed(self, body: Player, moment: float, seconds: float) -> None:
        if moment >= self.inked.get(body.pid, 0.0):
            self.count("quill_splashed")
            self.say("quill", s="splash", who=body.pid, t=seconds)
        self.inked[body.pid] = moment + seconds

    # ------------------------------------------------------------- every tick
    def tick(self, dt: float, moment: float) -> None:
        super().tick(dt, moment)
        if self.plan is None and not self.on_now and self.w.twist.get("warned"):
            self.draw_up(moment)
        if self.grid is None:
            self.chart()
        if self.wet:
            self.dug(moment)
        if self.puddles:
            self.puddles = [q for q in self.puddles if q["until"] > moment]

    def dug(self, moment: float) -> None:
        """An X somebody has got to the bottom of before its ink was dry."""
        w = self.w
        for i, until in list(self.wet.items()):
            d = w.digs[i]
            if d["live"] and moment < until:
                continue
            del self.wet[i]
            if d["live"] or moment - d["dug"] > 1.0:
                continue
            who = None
            for body in w.playing():
                item = w._carried(body)
                if item is not None and item["src"] == "dig" and flat(body.pos, d["p"]) < 7.0:
                    who = body
                    break
            for kind, a in (("bar", 0.4), ("bar", 2.5), ("gem", 4.6)):
                turn = a + w.rng.uniform(-0.4, 0.4)
                self.throw(kind, [d["p"][0], d["p"][1] + 1.5, d["p"][2]],
                           [d["p"][0] + math.sin(turn) * 5.0, 0.0, d["p"][2] + math.cos(turn) * 5.0], 0.9, moment)
            self.count("quill_wet")
            if who is not None:
                w._feat(who)
                w.badge(who, "pb_quill_x")
                who.score += 3
            self.say("quill", s="wet", i=i, by=who.pid if who is not None else 0, p=r2(d["p"]))

    # ---------------------------------------------------------- the nib itself
    def npc_hurt(self, npc, attacker, amount: float, weapon: str) -> float:
        leg = self.leg()
        if leg is not None and leg["do"] == "rub":
            return amount
        if attacker is not None and engine.now() >= npc.data.get("tink", 0.0):
            npc.data["tink"] = engine.now() + 0.25
            self.say("quill", s="tink")
        return amount * TINK

    def npc_down(self, npc, attacker, moment: float) -> None:
        """Snapped: what it was scratching out is whole again, and the gold
        it was loaded with is everybody's."""
        w = self.w
        self.snapped = True
        saved = sorted({leg["p"] for leg in self.legs if leg["do"] == "rub" and (leg["p"] in self.up)})
        for p in saved:
            w.set_dynamic_keys(self.keys(p), True)
            self.shut.discard(p)
        self.legs = self.legs[:self.at]
        self.chart()
        for k in range(6):
            a = k * math.tau / 6.0 + w.rng.uniform(-0.3, 0.3)
            s = 1.0 if k % 2 else -1.0
            x = self.cx + s * (abs(npc.pos[0] - self.cx) + (12.0 if k < 3 else -12.0))
            self.throw("bar" if k % 3 else "gem", [npc.pos[0], npc.pos[1] + 6.0, npc.pos[2]],
                       [x + math.sin(a) * 3.0, 0.0, npc.pos[2] + math.cos(a) * 5.0], 1.5, moment)
        self.count("quill_snaps")
        if attacker is not None:
            w._feat(attacker)
            w.badge(attacker, "pb_quill_snap")
        self.say("quill", s="snap", p=r2(npc.pos), by=attacker.pid if attacker is not None else 0, saved=saved)

    # ---------------------------------------------------------------- the bots
    def chart(self) -> None:
        """The bots' graph, with every bridge on it priced as it stands: a
        copy of the map's, for this haul alone (the host's other games of
        this map have their own bridges up)."""
        bots, base = self.w.bots, getattr(self.w.host, "nav", None)
        if bots is None or base is None or not base.ready:
            return
        if self.grid is None:
            mine = copy.copy(base)
            mine.out_cost, mine.in_cost = array("f", base.out_cost), array("f", base.in_cost)
            mine.fields, mine._pending_fields, mine._field_busy = {}, [], False
            mine._field_lock = threading.Lock()
            self.grid, self.decks = mine, []
            for z, y in self.spans:
                ways: List[Tuple[int, int, float]] = []
                for node in self.deck_nodes(mine, z, y):
                    for k in range(mine.in_off[node], mine.in_off[node + 1]):
                        a = mine.in_to[k]
                        for j in range(mine.out_off[a], mine.out_off[a + 1]):
                            if mine.out_to[j] == node:
                                ways.append((k, j, mine.in_cost[k]))
                                break
                self.decks.append(ways)
            bots.nav = mine
        for p, ways in enumerate(self.decks):
            shut = p in self.shut
            for k, j, cost in ways:
                self.grid.in_cost[k] = self.grid.out_cost[j] = FAR if shut else cost

    def deck_nodes(self, grid, z: float, y: float) -> List[int]:
        out = []
        for s in (1.0, -1.0):
            xa, xb = sorted((self.cx + s * (self.x0 + 0.2), self.cx + s * (self.x1 - 0.2)))
            i0, j0 = grid.column(xa, self.cz + z - self.half - 1.0)
            i1, j1 = grid.column(xb, self.cz + z + self.half + 1.0)
            for i in range(i0 - 1, i1 + 2):
                for j in range(j0 - 1, j1 + 2):
                    for node in grid.cols.get(i * grid.nz + j, ()):
                        if xa < grid.px[node] < xb and abs(grid.pz[node] - self.cz - z) < self.half + 1.0 and \
                                abs(grid.py[node] - y) < 0.4:
                            out.append(node)
        return out

    def on_span(self, pos: Sequence[float], among) -> int:
        """Which of these pairs' decks this is on (-1: none of them)."""
        ax = abs(pos[0] - self.cx)
        if not self.x0 - 0.5 < ax < self.x1 + 0.5:
            return -1
        for p in among:
            z, y = self.spans[p]
            if abs(pos[2] - self.cz - z) < self.half + 1.0 and -1.5 < pos[1] - y < 6.0:
                return p
        return -1

    def bot_tick(self, moment: float) -> None:
        plan = self.plan
        if plan is None or moment < self.think:
            return
        self.think = moment + 0.25
        w = self.w
        left = w.twist.get("next", moment) - moment if not self.on_now else 0.0
        leg = self.leg()
        doomed = [p for p in plan["out"] if p in self.up] if not self.snapped and left < 3.0 else []
        work = leg is not None and leg["do"] in ("ink", "mark", "rub")
        npc = self.npc()
        for brain in self.bots():
            p = brain.p
            mind = w._mind(p)
            if moment < mind.get("quill_until", 0.0):
                continue
            span = self.on_span(p.pos, doomed)
            if span >= 0:
                # off the bridge it is about to scratch out, by the nearer end
                z, y = self.spans[span]
                s = 1.0 if p.pos[0] > self.cx else -1.0
                ax = abs(p.pos[0] - self.cx)
                x = self.x1 + 3.0 if ax > (self.x0 + self.x1) / 2.0 else self.x0 - 3.0
                spot = self.here(s * x, y, z + max(-2.5, min(2.5, p.pos[2] - self.cz - z)))
                w.doing(brain, "getting off a bridge before it is scratched out")
                w.callout(brain, ["get off the bridge", "it's rubbing it out", "bridge is going", "move move"],
                          "pb_quill_off", chance=0.4, every=25.0)
            elif work and flat(p.pos, self.nib) < SPLASH + 3.0 and abs(p.pos[1] - self.nib[1]) < 6.0 and \
                    brain.rng.random() < 0.4 + brain.skill * 0.5:
                dx, dz = p.pos[0] - self.nib[0], p.pos[2] - self.nib[2]
                n = math.hypot(dx, dz) or 1.0
                spot = w.random_spot(brain.rng, near=[p.pos[0] + dx / n * 9.0, p.pos[1], p.pos[2] + dz / n * 9.0],
                                     radius=4.0)
                w.doing(brain, "keeping clear of the nib")
            else:
                # the odd one takes a shot at it while it can be broken
                if npc is not None and leg is not None and leg["do"] == "rub" and brain.target is None and \
                        w._carried(p) is None and flat(p.pos, npc.pos) < 85.0 and brain.rng.random() < 0.3 and \
                        w.line_of_sight([p.pos[0], p.pos[1] + 4.6, p.pos[2]],
                                        [npc.pos[0], npc.pos[1] + 6.0, npc.pos[2]]):
                    brain.target = npc.pid
                    brain.target_since = moment
                    w.callout(brain, ["shoot the quill", "break the nib", "snap it", "save the bridge"],
                              "pb_quill_shoot", chance=0.4, every=25.0)
                continue
            if spot is None:
                continue
            brain.waypoints = [spot]
            brain.dest_key = "pb_quill"
            brain.repath_at = moment + 1.0
            mind["quill_until"] = moment + 0.8
            mind["dodge_until"] = moment + 0.8

    def haul_weight(self, pos: Sequence[float], p) -> float:
        for i in self.wet:
            if flat(self.w.digs[i]["p"], pos) < 1.0:
                return 2.4                             # an X with the ink still wet on it
        if self.plan is not None and self.on_span(pos, self.plan["out"]) >= 0:
            return 0.2
        return 1.0

    def slowed(self, body, moment: float) -> float:
        pos = body.pos
        scale = 1.0
        t = self.tape
        if t and t[0] < abs(pos[0] - self.cx) < t[1] and t[2] < pos[2] - self.cz < t[3] and 0.0 < pos[1] - t[4] < 1.6:
            scale = SLOW_TAPE
        if moment < self.inked.get(body.pid, 0.0):
            scale = min(scale, SLOW_INKED)
        elif any(flat(q["p"], pos) < q["r"] and abs(q["p"][1] - pos[1]) < 1.5 for q in self.puddles):
            scale = min(scale, SLOW_PUDDLE)
        return scale

    def move_scale(self, player) -> float:
        return self.slowed(player, engine.now())

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        moment = engine.now()
        # (which X's there are: the needles of the compass roses point at them)
        out: Dict[str, Any] = {"lx": [i for i, d in enumerate(self.w.digs) if d["live"]]}
        leg = self.leg()
        if leg is not None and not self.snapped:
            out["do"] = leg["do"]
            out["n"] = r2(self.nib)
            out["sd"] = 1 if (self.plan or {}).get("sd", 1.0) > 0 else -1
        if self.plan is not None:
            out["ink"], out["out"], out["x"] = self.plan["ink"], self.plan["out"], self.plan["x"]
        if self.wet:
            out["wet"] = [[i, round(until - moment, 1)] for i, until in self.wet.items()]
        if self.puddles:
            out["pu"] = [r2(q["p"], 1) + [round(q["r"], 1), round(q["until"] - moment, 1)] for q in self.puddles]
        return out

    def hud(self) -> Dict[str, Any]:
        return {"up": sorted(self.up)}

    def join(self, player) -> None:
        if self.plan is not None:
            player.send({"t": "pbx", "k": "tw_quill", "s": "plan", "ink": self.plan["ink"], "out": self.plan["out"],
                         "x": self.plan["x"], "sd": self.plan["sd"], "t": 0, "quiet": 1})
