"""The rules Rang Mahal brings: Holi.

Everybody wears one of six colours, and a knife leaves something behind: on
the back of whoever it finds is a handprint in the colour the murderer was
wearing.  So a body says whom to look at -- until the drums call Holi, powder
goes up over the courts in clouds, nobody sees ten steps through one, and
whoever stands in it is its colour when it settles.

In the quiet between, anybody may dip their hands in one of the palace's bowls
(hold E) and come away another colour.  It takes three seconds, and whoever
is about sees them do it.  While the drums go, the same bowls are for
throwing: a handful (press E) and there is a cloud where you aimed it.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from .... import instance as engine
from ...whodunit_twists import Twist, flat, r2, register

NAMES = ("saffron", "gulal pink", "turmeric", "parrot green", "peacock blue", "jamun purple")
WAVE = 1.5                                 # seconds between two waves of clouds
HANGS = 7.5                                # how long one stays in the air
MOST = 15                                  # in the air at once, all over the palace
SOAK = 0.45                                # this long in one and you are its colour
DRY = 3.0                                  # and this long before the next can take
BLIND = 10.0                               # how far anybody sees through one
WASH = 3.0                                 # holding E at a bowl
AGAIN = 1.6                                # between two handfuls


@register
class Powder(Twist):
    kind = "powder"
    title = "it is Holi"
    every, lasts, warns = (32.0, 44.0), 26.0, 6.0
    tests = (
        ("everybody is dealt a colour", lambda c: c.get("rangmahal_dealt", 0) >= 10, lambda c: c.get("rangmahal_dealt", 0)),
        ("clouds go up on Holi", lambda c: c.get("rangmahal_clouds", 0) >= 20, lambda c: c.get("rangmahal_clouds", 0)),
        ("somebody comes out of one another colour", lambda c: c.get("rangmahal_dusted", 0) >= 5, lambda c: c.get("rangmahal_dusted", 0)),
        ("a knife leaves a handprint", lambda c: c.get("rangmahal_prints", 0) >= 1, lambda c: c.get("rangmahal_prints", 0)),
        ("bots dip their hands, and throw", lambda c: c.get("rangmahal_dips", 0) + c.get("rangmahal_throws", 0) >= 2,
         lambda c: "%d dips, %d handfuls" % (c.get("rangmahal_dips", 0), c.get("rangmahal_throws", 0))),
    )

    def setup(self, area, extra, points):
        self.wearing: Dict[int, int] = {}            # pid: which of the six
        self.prints: Dict[int, Dict[str, Any]] = {}  # body id: its handprint (who by is for the server alone)
        self.shown: List[List[Any]] = []             # the ones somebody has found: [colour, whose body, where]
        self.changes: List[Dict[str, Any]] = []      # hands dipped: who, from what, when, who saw
        self.clouds: List[Dict[str, Any]] = []
        self.soaking: Dict[int, float] = {}
        self.dry: Dict[int, float] = {}
        self.threw: Dict[int, float] = {}
        self.holis = 0
        self.next_id = 1
        self.next_wave = 0.0
        self.bowls = points.get("bowl") or []
        self.spots = points.get("cloud") or []

    # =========================================================== the case
    def live(self, moment):
        """Everybody's colour for the case, as even as it can be: a colour is
        never one guest's alone, or the first handprint would end it."""
        guests = self.guests()
        self.rng.shuffle(guests)
        six = list(range(6))
        self.rng.shuffle(six)
        six = six[:max(2, min(6, len(guests) // 2))]
        for k, p in enumerate(guests):
            self.wearing[p.pid] = six[k % len(six)]
            self.count("rangmahal_dealt")
            self.tell(p, "dealt", c=self.wearing[p.pid])
        self.refresh()

    def wears(self, player) -> int:
        return self.wearing.setdefault(player.pid, player.pid % 6)

    def dye(self, player, colour: int, how: str, moment: float) -> None:
        self.wearing[player.pid] = colour
        self.soaking.pop(player.pid, None)
        self.dry[player.pid] = moment + DRY
        self.say("dust", id=player.pid, c=colour, how=how)

    # =============================================================== Holi
    def on(self, moment):
        self.holis += 1
        self.clouds = []
        self.next_wave = moment + 0.2
        self.event("wd_rangmahal_holi")
        for spot in self.rng.sample(self.spots, min(8, len(self.spots))):
            self.cloud(spot["p"], spot.get("r", 8.0), self.rng.randrange(6), moment)

    def cloud(self, pos, r: float, colour: int, moment: float, life: float = HANGS) -> None:
        self.clouds.append({"id": self.next_id, "p": list(pos), "r": r, "c": colour, "at": moment, "until": moment + life})
        self.say("cloud", i=self.next_id, p=r2(pos, 1), r=round(r, 1), c=colour, s=life)
        self.next_id += 1
        self.count("rangmahal_clouds")

    def run(self, playing, dt, moment):
        self.clouds = [c for c in self.clouds if moment < c["until"]]
        if moment >= self.next_wave and self.left_of_it > 4.0:
            self.next_wave = moment + WAVE
            self.wave(playing, moment)
        for p in playing:
            c = self.cloud_at(p.pos, moment - 0.35)
            if c is None or c["c"] == self.wears(p) or moment < self.dry.get(p.pid, 0.0):
                self.soaking.pop(p.pid, None)
            elif moment - self.soaking.setdefault(p.pid, moment) >= SOAK:
                self.dye(p, c["c"], "cloud", moment)
                self.count("rangmahal_dusted")

    def cloud_at(self, pos, before: float = 1e18) -> Optional[Dict[str, Any]]:
        for c in self.clouds:
            if c["at"] <= before and flat(pos, c["p"]) < c["r"] * 0.84 and -4.0 < pos[1] - c["p"][1] < 7.0:
                return c
        return None

    def wave(self, playing, moment):
        """Up where the guests are, mostly, and one for the look of it."""
        free = [s for s in self.spots if all(math.dist(s["p"], c["p"]) > 7.0 for c in self.clouds)]
        for k in range(3):
            if not free or len(self.clouds) >= MOST:
                return
            if k < 2 and playing:
                p = self.rng.choice(playing)
                near = sorted(free, key=lambda s: flat(s["p"], p.pos) + 3.0 * abs(s["p"][1] - p.pos[1]))[:3]
                spot = self.rng.choice(near)
            else:
                spot = self.rng.choice(free)
            free.remove(spot)
            self.cloud(spot["p"], spot.get("r", 8.0), self.rng.randrange(6), moment)

    def off(self, moment):
        self.clouds = []
        self.soaking = {}

    def sight(self, a, b):
        """Nobody makes anybody out past ten steps through a cloud."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        span = dx * dx + dz * dz or 1e-6
        for c in self.clouds:
            q, r = c["p"], c["r"] * 0.84
            t = max(0.0, min(1.0, ((q[0] - a[0]) * dx + (q[2] - a[2]) * dz) / span))
            x, z = a[0] + dx * t - q[0], a[2] + dz * t - q[2]
            if x * x + z * z < r * r and -4.0 < a[1] + dy * t - q[1] < 7.0:
                return BLIND
        return None

    # ========================================================== the bowls
    def bowl_here(self, player) -> Optional[int]:
        x, y, z = player.pos
        for i, m in enumerate(self.bowls):
            p = m["p"]
            if abs(p[1] - y) < 3.0 and abs(p[0] - x) < 8.0 and abs(p[2] - z) < 8.0:
                q = m.get("at") or p
                if math.hypot(p[0] - x, p[2] - z) < 3.0 or math.hypot(q[0] - x, q[2] - z) < m.get("r", 4.6):
                    return i
        return None

    def what_here(self, player, moment):
        i = self.bowl_here(player)
        if i is None:
            return None
        c = int(self.bowls[i].get("c", 0))
        if self.on_now:
            if moment < self.threw.get(player.pid, 0.0):
                return None
            return ("throw", i, 0.0, "throw a handful of %s" % NAMES[c])
        if c == self.wears(player):
            return None
        return ("dip", i, WASH, "dip your hands in %s" % NAMES[c])

    def do(self, player, kind, key, moment):
        c = int(self.bowls[key].get("c", 0))
        if kind == "throw":
            self.threw[player.pid] = moment + AGAIN
            at = [player.pos[0] + math.sin(player.yaw) * 7.0, player.pos[1], player.pos[2] + math.cos(player.yaw) * 7.0]
            floor = self.ground([at[0], player.pos[1] + 1.0, at[2]])
            if abs(floor[1] - player.pos[1]) < 9.0:
                at = floor
            self.say("throw", id=player.pid, c=c, p=r2(at, 1))
            self.cloud(at, 5.0, c, moment, 5.0)
            self.count("rangmahal_throws")
            return
        was = self.wears(player)
        saw = self.onlookers(player.pos, but=[player])
        self.changes.append({"pid": player.pid, "was": was, "at": moment, "saw": {p.pid for p in saw}})
        self.dye(player, c, "bowl", moment)
        self.count("rangmahal_dips")
        for p in saw:
            self.tell(p, "dipped", id=player.pid, c=c, was=was)
        if saw:
            self.event("wd_rangmahal_dip", player, by=self.name(player), colour=NAMES[c])
        # what it looks like depends on what has been found already
        bad = any(m["found"] and m["c"] == was for m in self.prints.values())
        for p in saw:
            if p.brain is not None and not self.is_murderer(p):
                self.suspect(p, player, 0.42 if bad else 0.10)

    # ===================================================== the handprints
    def body(self, body, victim, murderer):
        if murderer is None:
            return None
        c = self.wears(murderer)
        self.prints[body["id"]] = {"c": c, "by": murderer.pid, "at": body["at"], "found": False}
        self.count("rangmahal_prints")
        if murderer.brain is not None:
            # to the nearest bowl with them, some time soon -- the careful ones
            self.w._mind(murderer)["powder_wash"] = murderer.brain.rng.random() < 0.35 + 0.5 * self.w.pct("stealth")
        return {"c": c}

    def found(self, player, body, moment):
        mark = self.prints.get(body["id"])
        if mark is None:
            return
        mark["found"] = True
        c, where = mark["c"], self.place(body["p"])
        self.shown.append([c, body["name"], where])
        self.say("print", c=c, id=body["id"], name=body["name"], where=where)
        self.event("wd_rangmahal_print", player, victim=body["name"], colour=NAMES[c])
        self.score(player, 10)
        self.count("rangmahal_found")
        self.refresh()
        # the bots look round for who is wearing it, as anybody would: the
        # fewer they are, the worse for them
        now = [p for p in self.guests() if self.wears(p) == c]
        keen = 0.8 + 0.4 * self.w.pct("eyes")
        amount = {1: 0.46, 2: 0.40, 3: 0.33}.get(len(now), 0.25) * keen
        for brain in self.bots():
            bot = brain.p
            if self.is_murderer(bot):
                continue
            for p in now:
                self.suspect(bot, p, amount)
            # and whoever they saw change out of it since
            for change in self.changes:
                who = self.player(change["pid"])
                if who is not None and change["was"] == c and change["at"] >= mark["at"] and bot.pid in change["saw"]:
                    self.suspect(bot, who, 0.45)
            if self.wears(bot) == c:
                self.callout(brain, ["i was %s the whole time" % NAMES[c], "its not me just cause im %s" % NAMES[c],
                                     "loads of people are %s" % NAMES[c]], "powder_me", chance=0.4, every=50.0)
                if not self.w.armed(bot) and brain.rng.random() < 0.14:
                    self.w._mind(bot)["powder_wash"] = True      # (nervous, and it will look like it)
            else:
                self.callout(brain, ["whos %s??" % NAMES[c], "its somebody %s" % NAMES[c], "%s hands!!" % NAMES[c]],
                             "powder_who", chance=0.25, every=40.0)

    def killed(self, victim, killer, weapon):
        """Red-handed: shot still wearing the colour of a print they left."""
        if killer is None or killer is victim or not self.is_murderer(victim):
            return
        c = self.wears(victim)
        if any(m["by"] == victim.pid and m["c"] == c for m in self.prints.values()):
            self.count("rangmahal_redhanded")
            self.say("redhanded", id=killer.pid, who=victim.pid, c=c)
            self.score(killer, 25, badge="wd_powder")

    def hint(self, kind, msg, killers):
        if kind == "seen" and killers:
            c = self.wears(killers[0])
            msg["sub"] = "Somebody in %s, in %s" % (NAMES[c], msg.get("where") or "the palace")
            for brain in self.bots():
                if not self.is_murderer(brain.p):
                    for p in self.guests():
                        if self.wears(p) == c:
                            self.suspect(brain.p, p, 0.14)
        elif kind == "trail":
            msg["sub"] = "Somebody is treading powder through the palace"

    def left(self, player):
        self.wearing.pop(player.pid, None)

    # ======================================================== the clients
    def hud(self) -> Dict[str, Any]:
        return {"c": {str(pid): c for pid, c in self.wearing.items()}, "n": self.holis, "pr": self.shown[-4:]}

    def me(self, player) -> Dict[str, Any]:
        return {"c": self.wearing[player.pid]} if player.pid in self.wearing else {}

    # =========================================================== the bots
    def _spot(self, bot, kind: str, reach: float, but: int = -1) -> Optional[List[float]]:
        """The nearest bowl (not of colour ``but``) or cloud mark to a bot, a
        floor counting for more than the steps to it."""
        best, best_d = None, reach
        for m in self.bowls if kind == "bowl" else self.spots:
            if kind == "bowl" and int(m.get("c", 0)) == but:
                continue
            d = flat(m["p"], bot.pos) + 2.5 * abs(m["p"][1] - bot.pos[1])
            if d < best_d:
                best, best_d = m["p"], d
        return list(best) if best is not None else None

    def job(self, brain, role):
        p, mind = brain.p, self.w._mind(brain.p)
        if p.pid not in self.wearing:
            return None
        if self.on_now:
            if role == "murderer":
                return None                # (this is what it was waiting for)
            # out in it, throwing it, or keeping out of it: made up once a Holi
            if mind.get("powder_holi") != self.holis:
                roll = brain.rng.random()
                mind["powder_holi"] = self.holis
                mind["powder_play"] = "throw" if roll < 0.30 else ("dance" if roll < 0.62 else ("dodge" if roll < 0.82 else ""))
                mind["powder_spot"] = self._spot(p, "bowl" if roll < 0.30 else "cloud", 60.0) if roll < 0.62 else None
            at = mind.get("powder_spot")
            if at is None:
                return None
            if mind["powder_play"] == "throw":
                return {"at": at, "act": True, "say": "throwing powder", "key": "powder%d_%d" % (at[0], at[2])}
            return {"at": at, "r": 3.5, "say": "out in the colours", "key": "powder%d_%d" % (at[0], at[2])}
        if role in ("detective", "hero"):
            return None
        # between two Holis: wash it off, or change for the fun of it (so that
        # a hand in a bowl is not a confession)
        if "powder_whim" not in mind:
            mind["powder_whim"] = self.w.live_at + brain.rng.uniform(12.0, 260.0)
        moment = engine.now()
        if role == "innocent" and moment >= mind["powder_whim"]:
            mind["powder_whim"] = 1e18
            mind["powder_wash"] = True
        if not mind.get("powder_wash"):
            return None
        goal = mind.get("powder_bowl")
        if goal is None or moment > goal[1]:
            at = self._spot(p, "bowl", 75.0, self.wears(p))
            if at is None:
                mind["powder_wash"] = False
                return None
            goal = mind["powder_bowl"] = (at, moment + 22.0, self.wears(p), goal is not None)
            if goal[3]:                    # twice round and not there: never mind
                mind["powder_wash"] = False
                mind.pop("powder_bowl", None)
                return None
        if self.wears(p) != goal[2]:       # done (or Holi did it for them)
            mind["powder_wash"] = False
            mind.pop("powder_bowl", None)
            return None
        if role == "murderer" and self.near(p, goal[0], 9.0) and self.onlookers(p.pos, but=[p]):
            return None                    # not with somebody watching
        return {"at": goal[0], "act": True, "say": "going to a bowl of powder", "key": "bowl%d_%d" % (goal[0][0], goal[0][2])}

    def flee(self, brain, role):
        """Some keep the colour they have: out of a cloud, and quickly."""
        if not self.on_now or role == "murderer":
            return None
        mind = self.w._mind(brain.p)
        if mind.get("powder_play") != "dodge":
            return None
        c = self.cloud_at(brain.p.pos)
        if c is None:
            return None
        out = mind.get("powder_out")
        if out is None or out[0] != c["id"]:
            dx, dz = brain.p.pos[0] - c["p"][0], brain.p.pos[2] - c["p"][2]
            d = math.hypot(dx, dz) or 1.0
            reach = c["r"] + 5.0
            want = [c["p"][0] + dx / d * reach, brain.p.pos[1], c["p"][2] + dz / d * reach]
            out = mind["powder_out"] = (c["id"], self.spot_near(want, 7.0))
        return (out[1], "keeping their colour") if out[1] is not None else None

    def context(self):
        lines = ["Everybody in the palace wears a colour of powder on their clothes, and can change it at a bowl."]
        for c, name, where in self.shown[-2:]:
            wearing = [self.name(p) for p in self.guests() if self.wears(p) == c]
            lines.append("The handprint on %s's body (%s) was %s; wearing that now: %s." % (
                name, where, NAMES[c], ", ".join(wearing) or "nobody"))
        return lines

    def observe(self) -> Dict[str, Any]:
        return {"colours": len(set(self.wearing.values())) if getattr(self, "wearing", None) else 0, "holis": getattr(self, "holis", 0)}
