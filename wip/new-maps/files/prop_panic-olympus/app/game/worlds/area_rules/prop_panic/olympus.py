"""The gaze: the Olympus Storeroom's twist.

Medusa is loose.  Now and then one of four crates hisses and glows green; six
seconds later she steps out of it and walks the rooms, towards whoever is
nearest.  Every four seconds she stops, turns her head (that is the warning:
the fan she is about to look through is drawn on the floor) and LOOKS.  Anybody
in the fan with nothing in between -- hider or seeker -- is stone for four
seconds: a hider keeps its disguise but is white as marble, a seeker cannot
move or shoot.

What saves you is a column, a rack, a door: anything to stand behind.  Or one
of the three mirror shields: hold it, face her while she looks, and it is
Medusa who stands still, for the rest of her round.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from ...prop_twists import Twist, flat, r2, register

PACE = 11.0                     # how fast she walks, units a second
WALK, WIND, LOOK = 1.9, 0.95, 1.2       # one turn of hers, in seconds: a look every four
REACH = 42.0                    # how far her look carries
HALF = math.radians(34.0)       # half the width of the fan
EYES = 5.05
STONE = 4.0                     # how long you are a statue
SPARED = 7.0                    # and how long after that she cannot turn you again
TAKE = 5.5                      # how near a shield E reaches
MIRROR = math.radians(60.0)     # how squarely the shield must face her
HANG = 24.0                     # a used shield is back on its stand after this
SLOWED = 0.84                   # how fast somebody carrying one may go


def turn(a: float, b: float) -> float:
    """From one heading to another, the short way."""
    return (b - a + math.pi) % math.tau - math.pi


def heading(a, b) -> float:
    return math.atan2(b[0] - a[0], b[2] - a[2])


@register
class Gaze(Twist):
    kind = "gaze"
    every, warning, length = (40.0, 54.0), 6.0, 28.0
    first = (20.0, 27.0)
    stat = "pp_gaze"
    award = ("Stone Faced", "found %d hiders Medusa had turned to stone")
    welcome = ("Medusa is loose in the storeroom. When she stops and turns her head, get behind something: whoever she "
               "looks at is stone for a while. Three mirror shields hang about the place; face her with one.")
    knows = ("Every so often Medusa walks the rooms, and every four seconds she looks: hider or seeker, whoever is in her "
             "green fan with nothing in between is stone for four seconds. A mirror shield held facing her turns her to stone instead.")
    leads = {"gaze": ["theres a very white one over there", "medusa got one, go go", "that statue is new"]}
    lead_names = {"gaze": "hider Medusa had turned to stone"}
    tests = (
        ("Medusa turns somebody to stone", lambda c: c["stone"] > 0,
         lambda c: "%d looks: %d hiders and %d seekers turned, %d dodged" % (c["looks"], c["hid"], c["sought"], c["dodged"])),
        ("she walks her round", lambda c: c["steps"] > 30 * max(1, c["goes"]),
         lambda c: "%d units walked in %d rounds" % (c["steps"], c["goes"])),
        ("the shields are played with", lambda c: c["taken"] > 0,
         lambda c: "%d taken, %d looks sent back" % (c["taken"], c["mirrored"])),
    )

    # ================================================= a round of the game
    def setup(self, area, extra, points):
        data = extra.get("gaze") or {}
        self.crates: List[List[float]] = [list(c) for c in data.get("crates") or []]
        self.shields = [{"p": list(s[:3]), "q": int(s[3]), "by": 0, "back": 0.0}
                        for s in data.get("shields") or []]
        self.her: Optional[Dict[str, Any]] = None
        self.crate = 0
        self.turned: Dict[int, float] = {}      # pid -> until when a find of it is hers
        self.spared: Dict[int, float] = {}      # pid -> she cannot turn it before this
        self.sought: Dict[int, float] = {}      # pid -> she has been after it until then

    def spawned(self, player):
        self._drop(player.pid)

    def left(self, player):
        self._drop(player.pid)

    def found(self, prop, seeker):
        self._drop(prop.pid)

    # ------------------------------------------------ out of a crate, and back
    def warn(self, props, moment):
        """Which crate: the likelier the more people are near it."""
        people = self.everybody()

        def worth(crate) -> float:
            return 0.15 + sum(1.0 / (1.0 + (flat(crate, p.pos) + 2.0 * abs(crate[1] - p.pos[1])) / 30.0) for p in people)
        weights = [worth(c) ** 2 for c in self.crates]
        self.crate = self.rng.choices(range(len(self.crates)), weights)[0]
        crate = self.crates[self.crate]
        return {"c": self.crate, "p": r2(crate[:3]), "at": self.place_name(crate)}

    def on(self, props, moment):
        x, y, z, q = self.crates[self.crate]
        yaw = q * math.pi / 2.0
        out = [x + math.sin(yaw) * 4.6, y, z + math.cos(yaw) * 4.6]
        her = self.walker(self.clear_spot(out, reach=5.0) or out, PACE)
        her.update(yaw=yaw, head=yaw, stage="walk", until=moment + 1.2, look=0, went=0.0, think=0.0, next=0.0)
        self.her = her
        self.sought.clear()
        self._onward(moment)
        return {"p": r2(her["p"])}

    def off(self, props, moment):
        self.her = None

    def run(self, props, dt, moment):
        her = self.her
        if her is None:
            return
        if her["stage"] == "walk":
            before = list(her["p"])
            going = self.step(her, dt)
            if moment >= her["think"] and (not going or moment > her["next"]):
                her["think"] = moment + 0.6
                self._onward(moment)
            her["head"] = her["yaw"]
            her["went"] += flat(before, her["p"])
            while her["went"] >= 1.0:
                her["went"] -= 1.0
                self.count("steps")
            if moment >= her["until"]:
                her.update(stage="wind", until=moment + WIND, head=self._way_to_look(moment), look=her["look"] + 1)
                self.say("hiss", p=r2(her["p"]), head=round(her["head"], 3), **{"in": WIND})
        elif her["stage"] == "wind":
            if moment >= her["until"]:
                her.update(stage="look", until=moment + LOOK, met=set())
                self.count("looks")
        elif her["stage"] == "look":
            self._gaze(her, moment)
            if her["stage"] == "look" and moment >= her["until"]:
                self._score_dodges(her)
                her.update(stage="walk", until=moment + WALK, next=0.0)

    def tick(self, props, dt, moment):
        for shield in self.shields:             # one that was used comes back to its stand
            if shield["back"] and moment >= shield["back"]:
                shield["back"] = 0.0
                self.say("hung", i=self.shields.index(shield))

    # ------------------------------------------------------------- her round
    def _onward(self, moment):
        """Towards whoever is nearest and has not had her company yet."""
        her = self.her
        her["next"] = moment + 5.0
        people = sorted((p for p in self.everybody() if self.sought.get(p.pid, 0.0) < moment and not self.frozen(p)),
                        key=lambda p: flat(p.pos, her["p"]) + 2.5 * abs(p.pos[1] - her["p"][1]))
        for p in people[:3]:
            gap = flat(p.pos, her["p"])
            if gap > 130.0:
                break
            if gap < 12.0 and self.sees(self._eyes(her), p, REACH):
                self.sought[p.pid] = moment + 9.0       # near enough: a look will do
                continue
            if self._head_for(her, p.pos):
                self.sought[p.pid] = moment + 9.0
                return
        near = [r for r in self.rooms if r["stop"] and 8.0 < flat(r["stop"], her["p"]) < 80.0 and abs(r["stop"][1] - her["p"][1]) < 12.0]
        for room in self.rng.sample(near, min(2, len(near))):
            if self._head_for(her, room["stop"]):
                return
        self._head_for(her, self.roam(her["p"], 40.0))

    def _head_for(self, her, point) -> bool:
        """Off to a point, if there is a way.  (Where the bots' map knows none
        the walk would be a straight line, through whatever is there: she does
        not do that.)"""
        self.send(her, point)
        if len(her["path"]) < 2:
            her["path"] = []
            return False
        if len(her["path"]) > 2:
            her["path"].pop(0)                  # (the corner nearest her may be behind her)
        return True

    @staticmethod
    def _eyes(her) -> List[float]:
        return [her["p"][0], her["p"][1] + EYES, her["p"][2]]

    def _way_to_look(self, moment) -> float:
        """Which way: where most of the people she could see are, or after
        somebody who has just stepped out of sight, or the way she is going."""
        her, eyes = self.her, self._eyes(self.her)
        ways = []
        for p in self.everybody():
            gap = flat(p.pos, her["p"])
            if gap > REACH * 1.15 or abs(p.pos[1] - her["p"][1]) > 14.0:
                continue
            seen = self.sees(eyes, p, REACH * 1.15)
            ready = self.spared.get(p.pid, 0.0) < moment and not self.frozen(p)
            ways.append((heading(her["p"], p.pos), (4.0 if seen and ready else 0.6) * (1.3 - gap / REACH)))
        if not ways:
            return her["yaw"] + self.rng.uniform(-0.7, 0.7)
        best = max(ways, key=lambda w: sum(v for a, v in ways if abs(turn(w[0], a)) < HALF))
        return best[0] + self.rng.uniform(-0.12, 0.12)

    def in_fan(self, her, point, wide: float = 0.0, reach: float = REACH) -> bool:
        gap = flat(her["p"], point)
        return gap < reach and (gap < 2.0 or abs(turn(her["head"], heading(her["p"], point))) < HALF + wide)

    def _gaze(self, her, moment):
        eyes = self._eyes(her)
        for p in self.everybody():
            if self.frozen(p) or self.carried(p) or not self.in_fan(her, p.pos):
                continue
            if self.spared.get(p.pid, 0.0) > moment:
                continue
            if not self.sees(eyes, p, REACH):
                her["met"].add(p.pid)                   # in the way of it, and behind something
                continue
            if self.has(p) == "mirror" and self._faces(p, her):
                self._reflect(p, her, moment)
                return
            self._petrify(p, moment)

    def _faces(self, p, her) -> bool:
        if p.brain is not None:                         # a bot with a shield knows what it is for
            return self.wits(p.brain, "mirror", 0.7)
        return abs(turn(p.yaw, heading(p.pos, her["p"]))) < MIRROR

    def _petrify(self, p, moment):
        self.freeze(p, STONE, "marble")
        self.spared[p.pid] = moment + STONE + SPARED
        self.count("stone")
        if self.is_hider(p):
            self.count("hid")
            self.turned[p.pid] = moment + STONE + 3.0
            if self.rng.random() < 0.45:
                self.lead(p.pos, 7.0)
        else:
            self.count("sought")
        self.event("pp_stoned", p, what=self.place_name(p.pos))
        self.say("stoned", id=p.pid, p=r2(p.pos))

    def _reflect(self, p, her, moment):
        """Her own look, back at her."""
        her.update(stage="stun", until=self.w.tw["until"], path=[])
        her["head"] = heading(her["p"], p.pos)
        self.count("mirrored")
        self.badge(p, "pp_mirror")
        self.score(p, 15)
        self.note(p, "Straight back at her! +15", "good")
        self.banner("MEDUSA IS STONE", "%s held up a mirror" % p.name, "area", 2.6)
        self.event("pp_mirrored", p, what=self.place_name(p.pos))
        self.say("mirrored", id=p.pid, p=r2(her["p"]))
        shield = self._held(p)
        self.give(p)
        if shield is not None:
            shield.update(by=0, back=moment + HANG)

    def _score_dodges(self, her):
        self.count("dodged", len(her.get("met") or ()))

    def credit(self, prop, moment):
        return self.turned.get(prop.pid, 0.0) > moment

    # ------------------------------------------------------------ the shields
    def _held(self, p):
        return next((s for s in self.shields if s["by"] == p.pid), None)

    def _drop(self, pid):
        for shield in self.shields:
            if shield["by"] == pid:
                shield["by"] = 0

    def _stand(self, p, empty: bool):
        """The stand in reach with a shield on it, or the one missing its own."""
        for shield in self.shields:
            gone = bool(shield["by"] or shield["back"])
            if gone == empty and (not empty or shield["by"] == p.pid) and \
                    flat(shield["p"], p.pos) < TAKE and abs(shield["p"][1] - p.pos[1]) < 4.0:
                return shield
        return None

    def wants(self, player):
        if self.frozen(player):
            return ""
        if self.has(player) == "mirror":
            return "hang the mirror shield back up" if self._stand(player, True) else ""
        return "take the mirror shield" if self._stand(player, False) else ""

    def act(self, player, message):
        if self.has(player) == "mirror":
            shield = self._stand(player, True)
            if shield is not None:
                shield["by"] = 0
                self.give(player)
            return
        shield = self._stand(player, False)
        if shield is not None:
            shield["by"] = player.pid
            self.give(player, "mirror")
            self.count("taken")
            self.say("took", id=player.pid, p=r2(shield["p"]))

    def move_scale(self, player):
        return SLOWED if self.has(player) == "mirror" else None

    # ========================================================== the clients
    STAGES = ("walk", "wind", "look", "stun")

    def snapshot(self):
        """[x, y, z, which way she walks, which way she looks, what she is at,
        how much of that is left]"""
        her = self.her
        if her is None:
            return None
        return {"m": r2(her["p"]) + [round(her["yaw"], 2), round(her["head"], 3), self.STAGES.index(her["stage"]),
                                     round(max(0.0, her["until"] - self.now), 2)]}

    def hud(self):
        out = {"s": [0 if s["by"] or s["back"] else 1 for s in self.shields]}
        if self.her is not None:
            out["at"] = self.place_name(self.her["p"])
            out["stun"] = 1 if self.her["stage"] == "stun" else 0
        return out

    def me(self, player):
        out = {}
        if self.has(player) == "mirror":
            out["mirror"] = 1
        her = self.her
        if her is not None and her["stage"] in ("wind", "look") and not self.frozen(player) and \
                self.in_fan(her, player.pos, 0.1) and self.sees(self._eyes(her), player, REACH):
            out["fan"] = 1
        return out

    # ============================================================= the bots
    def bot_flee(self, brain):
        """Out of the fan, or behind something, while she turns her head."""
        her, p = self.her, brain.p
        if her is None or her["stage"] not in ("wind", "look") or self.frozen(p):
            return None
        mind = self.mind(brain)
        plan = mind.get("gaze")
        if plan is not None and plan[0] == her["look"]:
            return plan[1]
        to = None
        if self.in_fan(her, p.pos, 0.1) and self.sees(self._eyes(her), p, REACH) and self.has(p) != "mirror" and \
                self.wits(brain, "duck%d" % her["look"], 0.5):
            stays = self.is_hider(p) and mind.get("hidden") and not any(flat(s.pos, p.pos) < 46.0 for s in self.seekers())
            if not stays:                       # (a hider nobody is near would rather be a statue than run)
                to = self._cover(her, p)
        mind["gaze"] = (her["look"], to)
        return to

    def _cover(self, her, p):
        """The nearest step out of her sight."""
        eyes, best, best_d = self._eyes(her), None, 1e9
        for ring in (4.0, 8.0, 12.0):
            for k in range(12):
                a = k * math.tau / 12.0
                at = [p.pos[0] + math.sin(a) * ring, p.pos[1], p.pos[2] + math.cos(a) * ring]
                safe = not self.in_fan(her, at, 0.08) or not any(self.w.line_of_sight(eyes, [at[0], at[1] + h, at[2]]) for h in (1.0, 3.0, 5.0))
                d = ring + 6.0 * (flat(at, her["p"]) < 6.0)
                if safe and d < best_d:
                    spot = self.clear_spot(at, reach=0.1)
                    if spot is not None and abs(spot[1] - p.pos[1]) < 2.5:
                        best, best_d = spot, d
            if best is not None:
                return best
        return None

    def _fetch(self, brain, moment) -> bool:
        """Somebody with its wits about it goes for a shield while she is on
        her way, and then goes to meet her."""
        p, her = brain.p, self.her
        if self.has(p) == "mirror":
            if her is not None and her["stage"] != "stun" and flat(p.pos, her["p"]) < 110.0 and not self.is_hider(p):
                if flat(p.pos, her["p"]) > 16.0 or not self.sees(self._eyes(her), p, REACH):
                    return self.go(brain, her["p"], "going to show Medusa a mirror", near=10.0)
                self.doing(brain, "holding a mirror up to Medusa")
                p.yaw = heading(p.pos, her["p"])
                return True
            return False
        if self.phase == "idle" or (her is not None and her["stage"] == "stun"):
            return False
        mind = self.mind(brain)
        if self.once(brain, "fetch"):
            free = [s for s in self.shields if not s["by"] and not s["back"]]
            near = min(free, key=lambda s: math.dist(s["p"], p.pos), default=None)
            reach = 34.0 if self.is_hider(p) else 95.0
            keen = self.wits(brain, "fetch", 0.1 if self.is_hider(p) else 0.3)
            mind["shield"] = near if near is not None and keen and math.dist(near["p"], p.pos) < reach else None
        shield = mind.get("shield")
        if shield is None or shield["by"] or shield["back"]:
            return False
        if self.go(brain, shield["p"], "fetching a mirror shield", near=TAKE - 1.0, fast=False):
            return True
        if self.wants(p):
            self.act(p, {})
        mind["shield"] = None
        return True

    def bot_job(self, brain, mind, moment):
        return not mind.get("hidden") and self._fetch(brain, moment)

    def bot_seek(self, brain, mind, moment):
        return self._fetch(brain, moment)

    def bot_urgent(self, brain):
        return self.has(brain.p) == "mirror" and self.her is not None and self.her["stage"] != "stun"

    def bot_suspect(self, prop):
        return 0.55 if self.frozen(prop) else 0.0

    def bot_look(self, brain, point, name):
        """Statues are worth a visit, as soon as she has moved on."""
        now = self.now
        return 40.0 if any(until > now and flat(point, self.player(pid).pos) < 26.0
                           for pid, until in self.turned.items() if self.player(pid) is not None) else 0.0

    def context(self, player=None):
        if self.phase == "warn":
            return ["A crate is hissing and glowing green near %s: Medusa is about to step out." % self.place_name(self.crates[self.crate])]
        if self.her is None:
            return []
        if self.her["stage"] == "stun":
            return ["Medusa has been turned to stone by a mirror, for now."]
        return ["Medusa is walking about near %s; whoever she looks at turns to stone for a while." % self.place_name(self.her["p"])]
