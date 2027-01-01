"""The rules the Palais des Illusions brings: the lamps flare, the glass
sings, and phantoms walk out of the mirrors.

A phantom is the image of a guest who is really there -- their avatar, their
name over it -- and goes about the rooms the way a guest does.  It can do
nobody any harm.  Struck, it breaks with a crash the whole palace hears, and
everybody is told where: a detective who shoots one is not disgraced, only
out of a bullet; a murderer who knifes one has shown the knife for nothing,
and it stays in their hand a moment for whoever comes to look.

What gives a phantom away is for the eye, and the script's to draw: no
shadow, a shimmer close to, a name that reads backwards for a blink -- and,
in a palace of mirrors, no reflection.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List

from .... import instance as engine
from ...whodunit_twists import Doubles, Twist, r2, register

STEPPING = 7.0                             # how fast one comes out of the glass
OUT = 2.6                                  # the marks stand this far in front of it
SHOWN = 3.0                                # how long a wasted knife stays out
PENGUIN = -1                               # a phantom of nobody here

CHECK_LINES = ["no reflection = phantom, check the mirrors", "stand by a mirror so i can see you", "is that really you",
               "phantoms have no shadow", "wave if youre real"]
FOOLED_LINES = ["it broke??", "that was a phantom", "ok who saw that", "i hate this place"]


@register
class Phantoms(Twist):
    kind = "phantoms"
    title = "the phantoms are walking"
    every, lasts, warns = (32.0, 46.0), 26.0, 5.0
    shadows = False                        # they hide nobody: they are only more people
    badge = "wd_phantoms"
    tests = (
        ("phantoms step out of the mirrors", lambda c: c.get("palais_out", 0) >= 5, lambda c: c.get("palais_out", 0)),
        ("they go about the rooms", lambda c: c.get("palais_far", 0) >= 200, lambda c: c.get("palais_far", 0)),
        ("somebody goes for one", lambda c: c.get("palais_struck", 0) >= 1, lambda c: c.get("palais_struck", 0)),
    )

    def setup(self, area: Dict[str, Any], extra: Dict[str, Any], points: Dict[str, List[Dict[str, Any]]]) -> None:
        self.doubles = Doubles(self)
        self.glass = [(list(m["p"]), float(m.get("yaw") or 0.0)) for m in points.get("glass") or []]
        self.ways: List[Any] = []          # the glasses it will be this time
        self.shown: Dict[int, float] = {}  # murderers with their knife out: pid -> until
        self.far = 0.0
        # the Moving Pavement: [x0, x1, z0, z1, its height, how fast] a deck
        self.decks = list(extra.get("decks") or [])

    # ------------------------------------------------------------ it comes
    def warn(self, moment: float) -> None:
        """Which mirrors: spread through the palace, some of them near people."""
        guests = self.guests()
        n = min(7, max(4, len(guests) // 2 + 1))
        left = list(self.glass)
        self.rng.shuffle(left)
        self.ways = []
        for k in range(min(n, len(left))):
            if k % 2 and guests:
                near = self.rng.choice(guests).pos
                way = min(left, key=lambda g: abs(math.dist(g[0], near) - 24.0))
            else:
                way = left[0]
            left.remove(way)
            self.ways.append(way)
        self.say("ripple", at=[self._pane(w) for w in self.ways])

    @staticmethod
    def _pane(way: Any) -> List[float]:
        """The middle of the glass a mark stands in front of."""
        p, yaw = way
        return r2([p[0] - math.sin(yaw) * OUT, p[1] + 4.0, p[2] - math.cos(yaw) * OUT])

    def on(self, moment: float) -> None:
        guests = self.guests()
        if not self.ways:
            self.warn(moment)
        images = [p.pid for p in guests]
        self.rng.shuffle(images)
        # (the one a detective has an eye on walks out of a glass for certain)
        for p in guests:
            if p.brain is not None and self.w.role(p) in ("detective", "hero"):
                who, sure = self.w.prime_suspect(p)
                if who is not None and sure > 0.3 and who.pid in images:
                    images.remove(who.pid)
                    images.insert(0, who.pid)
        if self.rng.random() < 0.3 and len(self.ways) > 4:
            images.insert(self.rng.randrange(len(self.ways)), PENGUIN)
        for way, who in zip(self.ways, images * 2):
            p, yaw = way
            back = [p[0] - math.sin(yaw) * (OUT + 1.6), p[1], p[2] - math.cos(yaw) * (OUT + 1.6)]
            double = self.doubles.add(who, back, yaw)
            double.speed = STEPPING
            double.data["wait"] = None
            double.data["born"] = moment
            double.send([p])
            self.count("palais_out")
        self.say("out", at=[self._pane(w) for w in self.ways])
        self.event("wd_palais_out")
        self.refresh()

    def run(self, playing: List[Any], dt: float, moment: float) -> None:
        was = {key: list(d.pos) for key, d in self.doubles.all.items()}
        self._stroll(moment)
        self.doubles.step(dt, moment)
        far = 0.0
        for key, d in self.doubles.all.items():
            far += math.dist(was[key], d.pos)
            if d.speed == STEPPING and not d.path:
                d.speed = self.doubles.speed * (0.45 if self.rng.random() < 0.3 else 1.0)
        self.far += far
        if self.far >= 10.0:
            self.count("palais_far", int(self.far))
            self.far = 0.0

    def _stroll(self, moment: float) -> None:
        """Where a phantom goes when it has nowhere to be: more often than not
        to where somebody is, the way people do.  One way found a tick."""
        for double in self.doubles.all.values():
            wait = double.data.get("wait")
            if double.path or wait is None or moment < wait or self.rng.random() > 0.65:
                continue
            guests = [p for p in self.guests() if p.pid != double.data["who"] and 10.0 < math.dist(p.pos, double.pos) < 62.0]
            spot = self.spot_near(self.rng.choice(guests).pos, 9.0) if guests else None
            if spot:
                double.data["wait"] = None
                double.send(self.route(double.pos, spot, 1500))
            return

    def tick(self, playing: List[Any], dt: float, moment: float) -> None:
        # the pavement takes whoever stands on it along (a person's own
        # browser does that for them: the script)
        for p in playing:
            if p.brain is None or p.pos[1] > 6.0:
                continue
            for x0, x1, z0, z1, y, v in self.decks:
                if x0 < p.pos[0] < x1 and z0 < p.pos[2] <= z1 and abs(p.pos[1] - y) < 0.5:
                    self.push(p, v, 0.0, hold=0.12)
        for pid, until in list(self.shown.items()):
            p = self.player(pid)
            if p is None or moment > until:
                self.shown.pop(pid)
            else:
                self.show_knife(p)

    def off(self, moment: float) -> None:
        if self.doubles.all:
            self.say("gone", at=[r2(d.pos) for d in self.doubles.all.values()])
        self.doubles.clear()
        self.ways = []
        self.shown = {}

    # ------------------------------------------------------------- it breaks
    def targets(self, player: Any):
        return self.doubles.targets() if self.on_now else ()

    def struck(self, player: Any, key: Any, how: str, at: Any) -> bool:
        double = self.doubles.pop(key)
        if double is None:
            return False
        where = self.place(double.pos)
        self.count("palais_struck")
        self.score(player, badge="wd_shattered")
        self.say("shatter", id=key, p=r2(double.pos), where=where, how=how)
        self.event("wd_palais_shatter", player if how == "shot" else None, where=where, how=how)
        if self.is_murderer(player):
            # the knife is out and everybody is looking round
            self.shown[player.pid] = engine.now() + SHOWN
            for other in self.onlookers(player.pos, but=[player]):
                if other.brain is not None and not self.is_murderer(other):
                    self.suspect(other, player, 0.85)
            self.lead(double.pos)
        self.refresh()
        return False                       # nothing given back: the gun is empty, the knife is slow

    # ----------------------------------------------------------- the screens
    def snapshot(self) -> Any:
        return {"d": self.doubles.rows()} if self.doubles.all else None

    def hud(self) -> Dict[str, Any]:
        return {"n": len(self.doubles.all)} if self.on_now else {}

    # -------------------------------------------------------------- the bots
    def _fooled(self, brain: Any) -> bool:
        """Whether this bot will fall for them this time: about half do."""
        mind = self.w._mind(brain.p)
        if mind.get("palais_n") != self.w.counts["twists"]:
            mind["palais_n"] = self.w.counts["twists"]
            mind["palais_fooled"] = self.rng.random() < 0.82 - 0.4 * float(getattr(brain, "skill", 0.5) or 0.5)
            mind["palais_bold"] = self.rng.random() < 0.5
            mind["palais_wary"] = self.rng.random() < 0.35
        return bool(mind["palais_fooled"])

    def _seen(self, player: Any, reach: float, who: Any = None) -> Any:
        """The nearest phantom ``player`` can see (of ``who``, if given)."""
        best, best_d = None, reach
        for d in self.doubles.all.values():
            if who is not None and d.data["who"] != who.pid:
                continue
            far = math.dist(d.pos, player.pos)
            if far < best_d and d.speed != STEPPING and self.sees(player.pos, d.pos):
                best, best_d = d, far
        return best

    def bot(self, brain: Any, role: str) -> bool:
        if not self.on_now or not self.doubles.all or not self._fooled(brain):
            return False
        p = brain.p
        if role in ("detective", "hero"):
            who, sure = self.w.prime_suspect(p)
            if who is None or sure < 0.6:
                return False
            double = self._seen(p, 48.0, who)
            if double is None or (self.sees(p.pos, who.pos) and math.dist(p.pos, who.pos) < math.dist(p.pos, double.pos)):
                return False
            if self.attack(brain, double.pos):
                self.callout(brain, FOOLED_LINES, "palais_fooled", 0.5)
            self.doing(brain, "taking aim at " + self.name(who))
            return True
        if role == "murderer":
            double = self._seen(p, 40.0)
            if double is None:
                return False
            about = [q for q in self.onlookers(p.pos, but=[p]) if math.dist(q.pos, p.pos) < 36.0]
            if len(about) > (1 if self.w._mind(p).get("palais_bold") else 0):
                return False
            if math.dist(p.pos, double.pos) < 5.4:
                self.attack(brain, double.pos)
            else:
                self.go(brain, double.pos, "palais%d" % (int(double.pos[0] / 6.0) * 97 + int(double.pos[2] / 6.0)))
            self.doing(brain, "stalking somebody who is not there")
            return True
        return False

    def flee(self, brain: Any, role: str) -> Any:
        """Somebody a bot is afraid of, walking up to it: it does not stop to
        ask whether they have a shadow."""
        if role != "innocent" or not self.on_now or not self._fooled(brain):
            return None
        p = brain.p
        who, sure = self.w.prime_suspect(p)
        if who is None or sure < 0.7:
            return None
        double = self._seen(p, 15.0, who)
        if double is None:
            return None
        rooms = [q for q in self.marks("roam") if 18.0 < math.dist(q, p.pos) < 70.0]
        if not rooms:
            return None
        return max(rooms, key=lambda q: math.dist(q, double.pos) - math.dist(q, p.pos) * 0.4), "running from a reflection"

    def job(self, brain: Any, role: str) -> Any:
        """The wary ones go and stand by a mirror, and look who is in it."""
        if role != "innocent" or not self.on_now or self._fooled(brain) or not self.glass:
            return None
        mind = self.w._mind(brain.p)
        if not mind.get("palais_wary"):
            return None
        if mind.get("palais_at_n") != self.w.counts["twists"]:
            near = sorted(self.glass, key=lambda g: math.dist(g[0], brain.p.pos))[:3]
            mind["palais_at"], mind["palais_at_n"] = self.rng.choice(near)[0], self.w.counts["twists"]
        self.callout(brain, CHECK_LINES, "palais_check", 0.02, 60.0)
        return {"at": mind["palais_at"], "say": "checking the mirrors", "r": 4.0, "key": "palais_glass"}

    def context(self) -> List[str]:
        if not self.on_now:
            return ["Every mirror in this palace is real, and a few of them have no glass in them: the ones with a violet lamp are ways through."]
        return ["Phantoms are walking: %d of the guests you can see are images out of the mirrors. They cannot hurt anybody; "
                "they have no shadow and no reflection, and they break if they are struck." % len(self.doubles.all)]
