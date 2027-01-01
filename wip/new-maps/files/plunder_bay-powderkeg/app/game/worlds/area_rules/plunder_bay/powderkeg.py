"""Powderkeg Point's rules (app/game/maps/events/plunder_bay/powderkeg.py):
the lit fuse.

Every so often somebody lights one of the fuse lines that run over the
island to the bank's round door.  The spark takes twenty-five seconds to
get there, at a jog, and the kegs along its way go up as it passes (a ring
round each first).  What happens then is up to everybody:

* **Stamp it out**: stand on the spark and hold E for a second.  It slows
  to a crawl while there is a foot on it, so the other crew has that long to
  change your mind.  A spark put out leaves a gold bar, and that is that.
* **Let it burn**: the door comes off the vault, rolls down the grand
  stair and bowls over the skittles (mind the door); gold comes down all
  over the terraces; and the bank stands open until the iron shutter drops.
  Nobody is shut in: there is a night exit in its floor.

Whoever is behind wants it to burn, whoever is ahead wants it out, and a
crew with nobody's hands free wants it out whoever is ahead -- so who wants
what turns over from one fuse to the next.  When none is burning anybody
can start one: hold E at the slow-match where a line begins.

The volunteers' mortars are the island's own way of getting about: step
into one and it goes off, two of them up from the range to the fort and two
from the fort home to the wharf, treasure and all.

What it reads is ``extra["fuse"]`` (everything in the island's own
coordinates): ``lines`` (``pts``, a run of points from the brazier to the
door, and ``kegs``, [x, y, z, n] for the switchable solid ``keg_<n>``),
``braziers`` ([x, y, z, line]), ``mortars``, ``door``, ``front`` (the wall
it is in), ``vault`` (the room: x0, x1, z0, z1, y0, y1), ``inside`` (where the
gold in it stands), ``rain`` (where the rest comes down), ``roll`` (the way
the door goes) and ``wait`` (where to stand while it burns).  The door, the
shutter and the skittles are the solids ``vault_door``, ``vault_shutter`` and
``skittles``.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .... import instance as engine
from ...plunder_twists import Twist, ballistic, flat, r2, register

FUSE_SECONDS = 25.0           # from the brazier to the door
FUSE_STAMP = 1.0              # how long a foot has to stay on it
FUSE_REACH = 4.6
FUSE_RISE = 4.5
FUSE_CRAWL = 0.12             # how fast it goes with a foot on it
FUSE_AGAIN = 12.0             # after one is over, before a slow-match will light another
FUSE_LIGHT = 1.2              # holding the slow-match to it
FUSE_BRAZIER = 5.0

KEG_WARN = 1.3
KEG_R = 6.0
KEG_DMG = 26.0
KEG_KNOCK = 24.0
KEG_BACK = 16.0               # another is rolled up in its place

DOOR_R = 10.0
DOOR_DMG = 58.0
DOOR_KNOCK = 34.0
DOOR_WARN = 2.6
ROLL = (15.0, 4.4)            # how fast the door sets off, and gathers
ROLL_HALF = 3.4               # what it takes with it, either side
ROLL_DMG = 44.0
PINS_BACK = 15.0

OPEN_FOR = 24.0               # how long the bank stands open
SHUT_WARN = 4.0
REFIT = 12.0                  # the shutter, until the next door is hung
FOUNTAIN = ("gem", "bar", "pouch", "bar", "chest", "pouch", "gem", "bar", "pouch", "bar", "gem", "pouch")
INSIDE = ("chest", "bar", "bar", "gem", "bar", "gem")

MORTAR_R = 2.7
MORTAR_LOAD = 0.9
MORTAR_COOL = 3.5

BOT_RUN = 19.0                # what a bot counts on covering in a second, corners and all


def _fuse_ok(c: Dict[str, int]) -> bool:
    return c.get("fuse_lit", 0) >= 1 and c.get("fuse_booms", 0) + c.get("fuse_snuffed", 0) >= 1


@register
class Fuse(Twist):
    kind = "fuse"
    title = "the lit fuse"
    tests = (("a fuse is lit, and is stamped out or blows the bank open", _fuse_ok,
              lambda c: "%d lit (%d by hand), %d stamped out, %d bangs, %d kegs up, %d bowled over by the door, "
                        "%d pieces out of the bank, %d mortar shots" % (
                            c.get("fuse_lit", 0), c.get("fuse_relit", 0), c.get("fuse_snuffed", 0),
                            c.get("fuse_booms", 0), c.get("fuse_kegs", 0), c.get("fuse_bowled", 0),
                            c.get("fuse_robbed", 0), c.get("fuse_shots", 0))),)

    # ================================================================ the haul
    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        centre = area.get("centre") or [0.0, 0.0, 0.0]
        conf = extra.get("fuse") or {}

        def at(q: Sequence[float]) -> List[float]:
            return [q[0] + centre[0], q[1], q[2] + centre[2]]

        self.lines: List[Dict[str, Any]] = []
        for line in conf.get("lines") or []:
            pts = [at(q) for q in line["pts"]]
            marks = [0.0]
            for a, b in zip(pts, pts[1:]):
                marks.append(marks[-1] + math.dist(a, b))
            entry = {"name": line.get("name", "the line"), "side": line.get("side", ""), "pts": pts, "marks": marks,
                     "len": marks[-1], "v": marks[-1] / FUSE_SECONDS, "kegs": []}
            for x, y, z, n in line.get("kegs") or []:
                p = at([x, y, z])
                entry["kegs"].append({"p": p, "s": self.nearest_s(entry, p), "key": "keg_%d" % int(n)})
            entry["kegs"].sort(key=lambda k: k["s"])
            self.lines.append(entry)
        self.braziers = [(at(q), int(q[3])) for q in conf.get("braziers") or []]
        self.mortars = [{"p": at(m["p"]), "to": at(m["to"]), "t": float(m["t"]), "kind": m["kind"], "side": m["side"],
                         "load": 0.0, "ready": 0.0} for m in conf.get("mortars") or []]
        self.door_at = at(conf.get("door") or [0.0, 30.0, 0.0])
        self.front = float(conf.get("front", 0.0)) + centre[2]
        self.floor = self.lines[0]["pts"][-1][1] if self.lines else 24.0
        v = conf.get("vault") or [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.vault = [v[0] + centre[0], v[1] + centre[0], v[2] + centre[2], v[3] + centre[2], v[4], v[5]]
        self.inside = [at(q) for q in conf.get("inside") or []]
        self.rain = [[q[0] + centre[0], q[1] + centre[2]] for q in conf.get("rain") or []]
        self.wait = [at(q) for q in conf.get("wait") or []]
        roll = [at(q) for q in conf.get("roll") or []]
        self.roll = {"pts": roll, "marks": [0.0]}
        for a, b in zip(roll, roll[1:]):
            self.roll["marks"].append(self.roll["marks"][-1] + math.dist(a, b))
        self.roll["len"] = self.roll["marks"][-1]

        self.st = "idle"                       # idle -> lit -> (idle, or open -> idle)
        self.line = -1
        self.s = 0.0                           # how far along the line the spark is
        self.warned = False
        self.hold: Dict[int, float] = {}       # who has a foot on it, how long
        self.match: Dict[int, List[float]] = {}   # who is at a brazier: [which, how long]
        self.next_line: Optional[int] = None
        self.over_at = -1e9
        self.down: Dict[str, float] = {}       # kegs that have gone up
        self.due: set = set()                  # ... and the ones about to
        self.door = "on"                       # on / gone / shutter
        self.refit_at = 0.0
        self.shut_at = 0.0
        self.shutting = False
        self.fountain: List[Tuple[float, str]] = []
        self.roll_t0: Optional[float] = None
        self.rolled: set = set()
        self.pins_at = 0.0                     # when the skittles were bowled over (0: they are up)
        self.loot: set = set()                 # what came out of the bank and has not been carried off yet
        self.flying: Dict[int, Dict[str, float]] = {}
        self.wants: Dict[str, str] = {}
        self.squad: Dict[int, str] = {}

    # ------------------------------------------------------------ the line
    @staticmethod
    def point_at(line: Dict[str, Any], s: float) -> List[float]:
        pts, marks = line["pts"], line["marks"]
        for i in range(len(pts) - 1):
            if s <= marks[i + 1] or i == len(pts) - 2:
                span = marks[i + 1] - marks[i] or 1.0
                k = max(0.0, min(1.0, (s - marks[i]) / span))
                return [pts[i][q] + (pts[i + 1][q] - pts[i][q]) * k for q in range(3)]
        return list(pts[-1])

    @staticmethod
    def nearest_s(line: Dict[str, Any], p: Sequence[float]) -> float:
        """How far along a line the place nearest to ``p`` is."""
        best, best_d = 0.0, 1e18
        for i, (a, b) in enumerate(zip(line["pts"], line["pts"][1:])):
            ab = [b[q] - a[q] for q in range(3)]
            n = sum(v * v for v in ab) or 1e-9
            k = max(0.0, min(1.0, sum((p[q] - a[q]) * ab[q] for q in range(3)) / n))
            d = sum((a[q] + ab[q] * k - p[q]) ** 2 for q in range(3))
            if d < best_d:
                best, best_d = line["marks"][i] + math.sqrt(n) * k, d
        return best

    def spark(self) -> List[float]:
        return self.point_at(self.lines[self.line], self.s)

    def left(self) -> float:
        """Seconds until the spark is at the door, if nobody touches it."""
        line = self.lines[self.line]
        return (line["len"] - self.s) / line["v"]

    @staticmethod
    def by(pos: Sequence[float], p: Sequence[float], reach: float = FUSE_REACH) -> bool:
        return flat(pos, p) < reach and abs(pos[1] - p[1]) < FUSE_RISE

    def in_vault(self, pos: Sequence[float], pad: float = 0.0) -> bool:
        v = self.vault
        return v[0] - pad <= pos[0] <= v[1] + pad and v[2] - pad <= pos[2] <= v[3] + pad and v[4] <= pos[1] <= v[5]

    # =========================================================== it is lit
    def on(self, moment: float) -> None:
        w = self.w
        if not self.lines:
            return
        pick, self.next_line = self.next_line, None
        if pick is None or not 0 <= pick < len(self.lines):
            options = [i for i in range(len(self.lines)) if i != self.line]
            # (the two lines through the basin are one line that divides)
            pick = w.rng.choices(options, [1.0 if i < 2 else 0.6 for i in options])[0]
        self.line = pick
        self.s = 0.0
        self.st = "lit"
        self.warned = False
        self.hold = {}
        self.match = {}
        self.due = set()
        self.hang_door()
        for keg in self.lines[pick]["kegs"]:
            self.keg_back(keg["key"], keg["p"], force=True)
        self.count("fuse_lit")
        w.twist["until"] = moment + FUSE_SECONDS + 0.6
        self.say("fuse", s="lit", line=pick, v=round(self.lines[pick]["v"], 2), t=FUSE_SECONDS)
        self.plan(moment)

    def run(self, dt: float, moment: float) -> None:
        if self.st == "lit":
            self.burn(dt, moment)
        elif self.st == "open":
            self.robbing(moment)

    def burn(self, dt: float, moment: float) -> None:
        w = self.w
        line = self.lines[self.line]
        p = self.spark()
        for pid in list(self.hold):
            q = w.players.get(pid)
            if q is None or not w.in_play(q) or not q.extra.get("using") or not self.by(q.pos, p, FUSE_REACH + 1.2):
                self.hold.pop(pid)
                continue
            self.hold[pid] += dt
            if self.hold[pid] >= FUSE_STAMP:
                self.snuff(q, p, moment)
                return
        self.s = min(line["len"], self.s + line["v"] * dt * (FUSE_CRAWL if self.hold else 1.0))
        left = self.left()
        w.twist["until"] = moment + left + 0.6
        for keg in line["kegs"]:
            if keg["s"] > self.s + 0.5:
                break
            if keg["key"] in self.due or keg["key"] in self.down:
                continue
            self.due.add(keg["key"])
            w.hazards.append({"k": "keg", "at": list(keg["p"]), "when": moment + KEG_WARN, "r": KEG_R, "dmg": KEG_DMG,
                              "knock": KEG_KNOCK, "up": 15.0, "team": "", "by": 0, "weapon": "a powder keg",
                              "key": keg["key"]})
            self.say("fuse", s="keg", at=r2(keg["p"]), r=KEG_R, **{"in": KEG_WARN})
        if not self.warned and left < DOOR_WARN:
            self.warned = True
            self.say("fuse", s="soon", at=r2([self.door_at[0], self.floor, self.front + 3.0]), r=DOOR_R,
                     **{"in": round(left, 2)})
        if self.s >= line["len"] - 0.05:
            self.boom(moment)

    def snuff(self, player, p: Sequence[float], moment: float) -> None:
        """Out: a wet purse for whoever's foot it was."""
        w = self.w
        self.st = "idle"
        self.hold = {}
        player.extra.pop("using", None)
        player.score += 5
        self.count("fuse_snuffed")
        w._stat(player, "snuffed")
        w._feat(player)
        w.badge(player, "pb_snuffed")
        a = math.atan2(player.pos[0] - p[0], player.pos[2] - p[2])
        self.throw("bar", [p[0], p[1] + 0.8, p[2]], [player.pos[0] + math.sin(a) * 1.5, player.pos[2] + math.cos(a) * 1.5],
                   0.9, moment)
        self.say("fuse", s="out", who=player.pid, p=r2(p), left=round(self.left(), 1))
        w.twist["until"] = moment
        if player.brain is not None:
            w.callout(player.brain, ["got it", "phew", "not today", "wet thumb", "its out"], "pk_out", chance=0.8, every=20.0)

    def off(self, moment: float) -> None:
        if self.st == "open":
            self.shut(moment)
        self.st = "idle"
        self.hold = {}
        self.over_at = moment
        self.squad = {}
        for brain in self.bots():
            brain.p.extra.pop("pk_job", None)

    def over(self) -> None:
        """The haul is over: nobody is left with a foot on anything."""
        self.hold = {}
        self.match = {}
        self.flying = {}
        self.squad = {}

    # ======================================================= the bank is open
    def boom(self, moment: float) -> None:
        w = self.w
        self.st = "open"
        self.hold = {}
        self.door = "gone"
        self.shut_at = moment + OPEN_FOR
        self.shutting = False
        w.twist["until"] = self.shut_at
        w.set_dynamic("vault_door", False)
        at = [self.door_at[0], self.floor, self.front + 3.0]
        w.hazards.append({"k": "bankdoor", "at": at, "when": moment, "r": DOOR_R, "dmg": DOOR_DMG, "knock": DOOR_KNOCK,
                          "up": 20.0, "team": "", "by": 0, "weapon": "the vault door"})
        self.roll_t0 = moment + 0.25
        self.rolled = set()
        self.fountain = [(moment + 0.35 + 0.17 * i, kind) for i, kind in enumerate(FOUNTAIN)]
        for spot, kind in zip(self.inside, INSIDE):
            item = w._new_item(kind, spot, "spew")
            item["feat"] = True
            self.loot.add(item["id"])
        self.count("fuse_booms")
        self.say("fuse", s="boom", t=OPEN_FOR)
        w._broadcast_state()
        self.regroup(moment)

    def robbing(self, moment: float) -> None:
        w = self.w
        while self.fountain and moment >= self.fountain[0][0]:
            kind = self.fountain.pop(0)[1]
            if not self.rain:
                break
            x, z = w.rng.choice(self.rain)
            origin = [self.door_at[0] + w.rng.uniform(-3.0, 3.0), self.door_at[1] + 4.0, self.front + 2.0]
            item = self.throw(kind, origin, [x + w.rng.uniform(-1.5, 1.5), z + w.rng.uniform(-1.5, 1.5)],
                              w.rng.uniform(2.0, 2.9), moment)
            self.loot.add(item["id"])
        if self.roll_t0 is not None:
            self.bowl(moment)
        if not self.shutting and moment >= self.shut_at - SHUT_WARN:
            self.shutting = True
            self.say("fuse", s="shutter", **{"in": round(self.shut_at - moment, 1)})

    def bowl(self, moment: float) -> None:
        """The door on its way down the stair, over the skittles and into
        the sea: anybody it meets is bowled aside."""
        w = self.w
        t = moment - self.roll_t0
        if t < 0.0:
            return
        d = ROLL[0] * t + ROLL[1] * t * t
        if d >= self.roll["len"]:
            self.roll_t0 = None
            self.say("fuse", s="plunge", p=r2(self.roll["pts"][-1]))
            return
        p = self.point_at(self.roll, d)
        for q in list(w.playing()):
            if q.pid in self.rolled or abs(q.pos[0] - p[0]) > ROLL_HALF or abs(q.pos[2] - p[2]) > 6.0 or \
                    not p[1] - 5.0 < q.pos[1] < p[1] + 9.0:
                continue
            self.rolled.add(q.pid)
            side = 1.0 if q.pos[0] >= p[0] else -1.0
            if w._carried(q) is not None:
                w._drop(q, moment, "bowled over", fling=[side * 12.0, 15.0, 9.0])
            w.apply_damage(q, None, ROLL_DMG, "the vault door")
            if q.alive:
                w._knock(q, side * 24.0, 21.0, 10.0)
            self.count("fuse_bowled")
            self.say("fuse", s="bowled", who=q.pid, p=r2(q.pos))
        if not self.pins_at and p[2] > self.pins_z() - 6.0:
            self.pins_at = moment
            w.set_dynamic("skittles", False)
            self.say("fuse", s="strike")

    def pins_z(self) -> float:
        boxes = ((self.w.area.get("dynamic") or {}).get("skittles") or {}).get("boxes") or []
        return min((lo[2] for lo, _hi in boxes), default=1e9)

    def shut(self, moment: float) -> None:
        """The iron shutter drops.  Whoever is under it is in or out,
        whichever is nearer; what is left inside belongs to the bank again;
        whoever is left inside has the night exit."""
        w = self.w
        x = self.door_at[0]
        for q in w.playing():
            if abs(q.pos[0] - x) < 6.0 and self.front - 3.6 < q.pos[2] < self.front + 2.8 and \
                    self.floor - 3.0 < q.pos[1] < self.floor + 9.0:
                out = q.pos[2] > self.front - 1.6
                q.pos[2] = self.front + 3.2 if out else self.front - 5.2
                q.pos[1] = max(q.pos[1], self.floor)
                if q.brain is None:
                    w.correct(q)
        for item in list(w.items.values()):
            if item["state"] == "ground" and item["kind"] != "idol" and self.in_vault(item["p"]):
                self.loot.discard(item["id"])
                w._lose(item, moment)
        self.fountain = []
        self.door = "shutter"
        self.refit_at = moment + REFIT
        w.set_dynamic("vault_shutter", True)
        self.say("fuse", s="shut")

    def hang_door(self) -> None:
        """The next door is hung in place of the shutter."""
        if self.door == "on":
            return
        self.door = "on"
        self.w.set_dynamic("vault_door", True)
        self.w.set_dynamic("vault_shutter", False)
        self.say("fuse", s="door")

    # ============================================================ all the time
    def tick(self, dt: float, moment: float) -> None:
        super().tick(dt, moment)
        w = self.w
        if self.door == "shutter" and moment >= self.refit_at and self.st == "idle":
            self.hang_door()
        if self.pins_at and moment - self.pins_at > PINS_BACK and self.roll_t0 is None and self.clear("skittles"):
            self.pins_at = 0.0
            w.set_dynamic("skittles", True)
            self.say("fuse", s="pins")
        if self.down:
            for key, when in list(self.down.items()):
                if moment - when > KEG_BACK:
                    self.keg_back(key)
        self.shoot_volunteers(moment)
        self.fly_on(moment)
        self.light(dt, moment)
        for iid in list(self.loot):
            item = w.items.get(iid)
            if item is None:
                self.loot.discard(iid)
            elif item["state"] == "carried":
                self.loot.discard(iid)
                who = w.players.get(item["by"])
                if who is not None:
                    self.count("fuse_robbed")
                    w._stat(who, "robbed")
                    w.badge(who, "pb_vault")

    def clear(self, key: str, pad: float = 2.0) -> bool:
        """Is nobody standing where this solid goes back?"""
        for lo, hi in ((self.w.area.get("dynamic") or {}).get(key) or {}).get("boxes") or []:
            for q in self.w.playing():
                if lo[0] - pad < q.pos[0] < hi[0] + pad and lo[2] - pad < q.pos[2] < hi[2] + pad and \
                        lo[1] - 5.6 < q.pos[1] < hi[1] + 0.4:
                    return False
        return True

    def keg_back(self, key: str, p: Optional[Sequence[float]] = None, force: bool = False) -> None:
        """Another keg rolled up where one has gone (as soon as nobody is
        standing there -- or at once, if its line has just been lit)."""
        if key not in self.down:
            return
        if not self.clear(key):
            if not force:
                return
            for q in self.w.playing():
                if p is not None and flat(q.pos, p) < 2.6 and abs(q.pos[1] - p[1]) < 3.4:
                    q.pos[1] = p[1] + 3.3
                    if q.brain is None:
                        self.w.correct(q)
        self.down.pop(key, None)
        self.w.set_dynamic(key, True)

    def after_blast(self, h: Dict[str, Any], hits: int, moment: float) -> None:
        if h.get("k") != "keg":
            return
        self.count("fuse_kegs")
        self.due.discard(h["key"])
        self.down[h["key"]] = moment
        self.w.set_dynamic(h["key"], False)

    # ----------------------------------------------------- the slow-match
    def may_light(self, moment: float) -> bool:
        return self.st == "idle" and self.door == "on" and not self.on_now and not self.w.twist.get("warned") and \
            moment - self.over_at >= FUSE_AGAIN and self.w.phase == "active"

    def brazier_by(self, pos: Sequence[float]) -> int:
        best, best_d = -1, FUSE_BRAZIER
        for k, (p, _line) in enumerate(self.braziers):
            d = flat(p, pos)
            if d < best_d and abs(p[1] - pos[1]) < 3.4:
                best, best_d = k, d
        return best

    def light(self, dt: float, moment: float) -> None:
        for pid in list(self.match):
            q = self.w.players.get(pid)
            k = int(self.match[pid][0])
            if q is None or not self.w.in_play(q) or not q.extra.get("using") or not self.may_light(moment) or \
                    self.brazier_by(q.pos) != k:
                self.match.pop(pid)
                continue
            self.match[pid][1] += dt
            if self.match[pid][1] < FUSE_LIGHT:
                continue
            q.extra.pop("using", None)
            q.score += 2
            self.match = {}
            self.next_line = self.braziers[k][1]
            self.w.twist["next"] = moment
            self.w.twist["warned"] = True
            self.count("fuse_relit")
            self.say("fuse", s="match", who=pid)
            return

    # ------------------------------------------------------------- hold E
    def use(self, player, moment: float) -> bool:
        if self.st == "lit" and self.by(player.pos, self.spark()):
            player.extra["using"] = True
            self.hold.setdefault(player.pid, 0.0)
            self.say("fuse", s="stamp", who=player.pid)
            return True
        k = self.brazier_by(player.pos)
        if k >= 0 and self.may_light(moment) and self.w._carried(player) is None:
            player.extra["using"] = True
            self.match.setdefault(player.pid, [float(k), 0.0])
            return True
        return False

    def unuse(self, player) -> None:
        self.hold.pop(player.pid, None)
        self.match.pop(player.pid, None)

    # -------------------------------------------------------- the mortars
    def shoot_volunteers(self, moment: float) -> None:
        w = self.w
        for i, m in enumerate(self.mortars):
            if moment < m["ready"]:
                continue
            inside = [q for q in w.playing() if q.pid not in self.flying and flat(q.pos, m["p"]) < MORTAR_R and
                      -0.8 < q.pos[1] - m["p"][1] < 2.4]
            if not inside:
                m["load"] = 0.0
                continue
            if not m["load"]:
                m["load"] = moment
                self.say("mortar", s="load", i=i)
                continue
            if moment - m["load"] < MORTAR_LOAD:
                continue
            m["load"] = 0.0
            m["ready"] = moment + MORTAR_COOL
            self.say("mortar", s="fire", i=i)
            for q in inside:
                self.launch(q, m, moment)

    def launch(self, q, m: Dict[str, Any], moment: float) -> None:
        w = self.w
        to = [m["to"][0] + w.rng.uniform(-1.4, 1.4), m["to"][1], m["to"][2] + w.rng.uniform(-1.4, 1.4)]
        v = ballistic(q.pos, to, m["t"])
        self.count("fuse_shots")
        q.extra["launch_until"] = moment + m["t"] + 1.2
        self.flying[q.pid] = {"until": moment + m["t"] + 0.5, "from": moment, "vx": v[0], "vz": v[2]}
        if q.brain is not None:
            q.brain.airborne = True
            q.brain.vy = v[1]
            q.brain.climb = None
            q.brain.waypoints = []
            w._mind(q)["dodge_until"] = moment + m["t"]
        else:
            q.send({"t": "pbx", "k": "tw_mortar", "s": "fly", "v": r2(v), "t": m["t"], "to": r2(to)})

    def fly_on(self, moment: float) -> None:
        """Bots in the air go where the mortar sent them, whatever they
        would rather be doing (a person's own browser flies them)."""
        for pid, f in list(self.flying.items()):
            q = self.w.players.get(pid)
            if q is None or not q.alive or moment > f["until"]:
                self.flying.pop(pid)
                continue
            if q.brain is None:
                continue
            if moment - f["from"] > 0.3 and not q.brain.airborne:
                self.flying.pop(pid)
                q.extra.pop("pb_push", None)
                self.w._mind(q)["dodge_until"] = 0.0
                q.brain.repath_at = 0.0
                q.brain.dest_key = ""
                continue
            q.extra["pb_push"] = (f["vx"], f["vz"], moment + 0.2)
            q.brain.waypoints = []
            q.brain.strafe_until = 0.0

    # ================================================================ the bots
    def plan(self, moment: float) -> None:
        """As a fuse is lit each crew makes up its mind: the one behind
        would rather it burned, the one ahead (or with everybody's arms full)
        would rather it did not -- and sends whoever can get to it."""
        w = self.w
        pts = w.points
        bots = [b for b in self.bots() if (w._carried(b.p) or {}).get("kind") not in ("chest", "idol")]
        self.squad = {}
        self.wants = {}
        for team, other in (("red", "blue"), ("blue", "red")):
            mine = [b for b in bots if b.p.team == team]
            lead = pts.get(team, 0) - pts.get(other, 0)
            free = sum(1 for b in mine if w._carried(b.p) is None and flat(b.p.pos, self.door_at) < 85.0)
            theirs = sum(1 for b in bots if b.p.team == other and w._carried(b.p) is None and
                         flat(b.p.pos, self.door_at) < 85.0)
            burn = max(0.12, min(0.92, 0.58 - lead / 130.0 + (free - theirs) * 0.06))
            self.wants[team] = "burn" if w.rng.random() < burn else "out"
        for team in ("red", "blue"):
            mine = [b for b in bots if b.p.team == team]
            if self.wants[team] == "out":
                able = sorted(((self.meet(b.p)[1], k, b) for k, b in enumerate(mine)), key=lambda e: e[:2])
                for late, _k, b in able[:3 if len(mine) > 4 else 2]:
                    if late < 3.0:
                        self.squad[b.p.pid] = "stamp"
            else:
                near = sorted(mine, key=lambda b: flat(b.p.pos, self.spark()))
                if any(v == "out" for v in self.wants.values()):
                    for b in near[:2]:
                        self.squad[b.p.pid] = "guard"
                for b in sorted(mine, key=lambda b: flat(b.p.pos, self.door_at)):
                    if b.p.pid not in self.squad and w._carried(b.p) is None and \
                            sum(1 for q in mine if self.squad.get(q.p.pid) == "wait") < 3:
                        self.squad[b.p.pid] = "wait"

    def regroup(self, moment: float) -> None:
        """The door is off: whoever is near enough and has their hands free
        goes for what is inside."""
        w = self.w
        self.squad = {}
        for team in ("red", "blue"):
            free = [b for b in self.bots() if b.p.team == team and w._carried(b.p) is None and
                    flat(b.p.pos, self.door_at) < 130.0]
            free.sort(key=lambda b: flat(b.p.pos, self.door_at) + abs(b.p.pos[1] - self.floor) * 2.0)
            for b in free[:3]:
                self.squad[b.p.pid] = "rob"

    def meet(self, p) -> Tuple[List[float], float]:
        """Where a bot can get to the line before the spark does, and how
        late it would be for the best it can do (under nothing: in time)."""
        line = self.lines[self.line]
        best = (self.spark(), 1e9)
        s = self.s
        while s <= line["len"]:
            q = self.point_at(line, s)
            run = (flat(q, p.pos) * 1.3 + abs(q[1] - p.pos[1]) * 1.4) / BOT_RUN
            late = run - (s - self.s) / line["v"]
            if late < 0.0:
                return q, late
            if late < best[1]:
                best = (q, late)
            s += 6.0
        return best

    def bot_urgent(self, brain) -> bool:
        p = brain.p
        return p.pid in self.flying or p.pid in self.hold or p.pid in self.match or \
            (self.st != "idle" and p.pid in self.squad) or self.in_vault(p.pos)

    def bot_job(self, brain, mind: Dict[str, Any], moment: float, item: Optional[Dict[str, Any]]) -> bool:
        w = self.w
        p = brain.p
        if p.pid in self.flying:
            w.doing(brain, "flying, after a fashion")
            return True
        if self.in_vault(p.pos):
            return self.leave(brain, moment, item)
        if item is not None:
            return item["kind"] in ("chest", "idol") and self.shot_home(brain, moment)
        job = self.squad.get(p.pid)
        if self.st == "lit":
            if job == "stamp":
                return self.stamp(brain, moment)
            if job == "guard":
                return self.guard(brain, moment)
            if job == "wait" and self.left() < 3.0 + flat(p.pos, self.door_at) / BOT_RUN * 1.4:
                return self.gather(brain, moment)
        elif self.st == "open" and job == "rob":
            return self.rob(brain, moment)
        elif self.st == "idle":
            return self.play_with_matches(brain, mind, moment)
        return False

    def stamp(self, brain, moment: float) -> bool:
        w = self.w
        p = brain.p
        spark = self.spark()
        if p.pid in self.hold:
            brain.waypoints = []
            p.yaw = math.atan2(spark[0] - p.pos[0], spark[2] - p.pos[2])
            w.doing(brain, "stamping on the fuse")
            return True
        if self.by(p.pos, spark, FUSE_REACH - 0.8):
            brain.waypoints = []
            p.extra["using"] = True
            w.use(p, {})
            w.doing(brain, "stamping on the fuse")
            w.callout(brain, ["im on it", "stamping it out", "cover me", "hold them off"], "pk_stamp", chance=0.7,
                      every=20.0, team=True)
            return True
        near = flat(p.pos, spark) < 16.0
        to = spark if near else self.meet(p)[0]
        if near and abs(p.pos[1] - spark[1]) < 2.2:
            ahead = self.point_at(self.lines[self.line], self.s + 3.0)
            brain.waypoints = [[ahead[0], p.pos[1], ahead[2]]]
            brain.dest_key = "pk_spark"
        else:
            brain.go([to[0], to[1] - 0.2, to[2]], "pk_spark%d" % int(self.s / 14.0), precise=True)
        w.doing(brain, "running to stamp out the fuse on %s" % self.lines[self.line]["name"])
        w.callout(brain, ["fuse!", "stamp it out", "get the spark", "somebody put that out"], "pk_fuse", chance=0.5,
                  every=30.0, team=True)
        return True

    def guard(self, brain, moment: float) -> bool:
        w = self.w
        p = brain.p
        spark = self.spark()
        foe, best = None, 30.0
        for q in w.players.values():
            if q.team != p.team and w.in_play(q):
                d = flat(q.pos, spark) - (12.0 if q.pid in self.hold else 0.0)
                if d < best:
                    foe, best = q, d
        if foe is not None and brain.target != foe.pid and brain._sees(foe):
            brain.target = foe.pid
            brain.target_since = moment
        ahead = self.point_at(self.lines[self.line], self.s + 9.0)
        if flat(p.pos, ahead) > 9.0:
            brain.go([ahead[0], ahead[1] - 0.2, ahead[2]], "pk_guard%d" % int(self.s / 14.0))
        w.doing(brain, "seeing the fuse safely to the vault")
        w.callout(brain, ["let it burn", "leave it", "protect the fuse", "hands off it"], "pk_guard", chance=0.5, every=30.0,
                  team=True)
        return True

    def gather(self, brain, moment: float) -> bool:
        w = self.w
        p = brain.p
        if not self.wait:
            return False
        spot = min(self.wait, key=lambda q: flat(q, p.pos) + (p.pid * 7 + int(q[0])) % 9)
        if flat(spot, p.pos) > 3.0 or abs(spot[1] - p.pos[1]) > 2.5:
            if not self.shot_up(brain, moment):
                brain.go(list(spot), "pk_wait", precise=True)
        else:
            brain.waypoints = []
            p.yaw = math.atan2(self.door_at[0] - p.pos[0], self.door_at[2] - p.pos[2])
        w.doing(brain, "waiting for the bank to open")
        w.callout(brain, ["any second now", "fingers in ears", "wait for it", "here we go"], "pk_wait", chance=0.4,
                  every=30.0)
        return True

    def rob(self, brain, moment: float) -> bool:
        """Into the vault while it is open: straight in at the door (the
        bots' map of the place has it shut), out again with something."""
        w = self.w
        p = brain.p
        step = [self.door_at[0], self.floor, self.front + 5.0]
        run = (flat(p.pos, step) * 1.3 + abs(p.pos[1] - step[1]) * 1.4) / BOT_RUN
        inside = [i for i in w.items.values() if i["state"] == "ground" and self.in_vault(i["p"]) and
                  not w._claimed("i%d" % i["id"], p, moment)]
        if not inside or run + 2.4 > self.shut_at - moment:
            self.squad.pop(p.pid, None)
            return False
        best = max(inside, key=lambda i: {"chest": 12, "gem": 6, "bar": 4}.get(i["kind"], 2) - flat(i["p"], p.pos) * 0.1)
        w._claim("i%d" % best["id"], p, moment)
        w.doing(brain, "robbing the bank")
        w.callout(brain, ["its open", "in in in", "grab everything", "to the vault"], "pk_rob", chance=0.6, every=30.0,
                  team=True)
        if abs(p.pos[0] - step[0]) < 7.0 and self.front < p.pos[2] < self.front + 13.0 and abs(p.pos[1] - self.floor) < 2.5:
            brain.waypoints = [[step[0], self.floor, self.front + 1.6], [step[0], self.floor, self.front - 5.6],
                               list(best["p"])]
            brain.dest_key = "pk_in"
            brain.repath_at = moment + 3.0
        elif not self.shot_up(brain, moment):
            brain.go(step, "pk_door", precise=True)
        return True

    def leave(self, brain, moment: float, item: Optional[Dict[str, Any]]) -> bool:
        """Inside the bank: take something, and get out -- by the door while
        it is open, down the night exit once it is not."""
        w = self.w
        p = brain.p
        left = self.shut_at - moment if self.st == "open" else 0.0
        if self.st == "open" and item is None and left > 1.6:
            near = [i for i in w.items.values() if i["state"] == "ground" and self.in_vault(i["p"])]
            if near:
                best = min(near, key=lambda i: flat(i["p"], p.pos))
                brain.waypoints = [list(best["p"])]
                brain.dest_key = "pk_in"
                brain.repath_at = moment + 1.0
                w.doing(brain, "robbing the bank")
                return True
        if self.st == "open" and left > (p.pos[2] - self.front) / -BOT_RUN + 0.5:
            brain.waypoints = [[self.door_at[0], self.floor, min(self.front - 5.0, p.pos[2] + 2.0)],
                               [self.door_at[0], self.floor, self.front + 5.0]]
            brain.dest_key = "pk_leave"
            brain.repath_at = moment + 1.0
            w.doing(brain, "leaving the bank in a hurry")
            return True
        if item is not None:
            return False                       # home, which starts with the night exit
        hold = w.holds.get(p.team)
        if hold is None:
            return False
        brain.go(list(hold["p"]), "pk_night")
        w.doing(brain, "taking the night exit")
        return True

    def ride(self, brain, kind: str, side: str, near: float) -> bool:
        """To a mortar, if there is one of that kind close by, and into it."""
        p = brain.p
        for m in self.mortars:
            if m["kind"] != kind or (side and m["side"] != side):
                continue
            if flat(m["p"], p.pos) > near or abs(m["p"][1] - p.pos[1]) > 4.0:
                continue
            if flat(m["p"], p.pos) < 1.4:
                brain.waypoints = []
            else:
                brain.go(list(m["p"]), "pk_mortar", precise=True)
            return True
        return False

    def shot_home(self, brain, moment: float) -> bool:
        """Something heavy to carry, and up on the fort: the quick way home."""
        if not self.ride(brain, "home", brain.p.team, 62.0):
            return False
        self.w.doing(brain, "going home by mortar")
        self.w.callout(brain, ["volunteering", "going up", "see you at the ship", "wheee"], "pk_mortar", chance=0.5,
                       every=40.0)
        return True

    def shot_up(self, brain, moment: float) -> bool:
        return brain.p.pos[1] < 8.0 and self.ride(brain, "up", "", 34.0)

    def play_with_matches(self, brain, mind: Dict[str, Any], moment: float) -> bool:
        """Now and then a bot with nothing in its hands, close to a
        slow-match, in a crew that is behind, starts one itself."""
        w = self.w
        p = brain.p
        k = int(mind.get("pk_light", -1))
        if k < 0:
            if moment < mind.get("pk_think", 0.0) or not self.may_light(moment):
                return False
            mind["pk_think"] = moment + 5.0
            near = [i for i, (q, _l) in enumerate(self.braziers) if flat(q, p.pos) < 40.0]
            other = "blue" if p.team == "red" else "red"
            behind = w.points.get(other, 0) - w.points.get(p.team, 0)
            if not near or brain.rng.random() > 0.05 + max(0.0, min(0.3, behind / 200.0)) + 0.1 * brain.t("chaos", 0.1):
                return False
            k = min(near, key=lambda i: flat(self.braziers[i][0], p.pos))
            mind["pk_light"] = k
            mind["pk_light_until"] = moment + 14.0
        if not self.may_light(moment) or moment > mind.get("pk_light_until", 0.0):
            mind["pk_light"] = -1
            return False
        at = self.braziers[k][0]
        if p.pid in self.match:
            brain.waypoints = []
            return True
        if flat(at, p.pos) < FUSE_BRAZIER - 1.2 and abs(at[1] - p.pos[1]) < 2.6:
            brain.waypoints = []
            p.yaw = math.atan2(at[0] - p.pos[0], at[2] - p.pos[2])
            p.extra["using"] = True
            w.use(p, {})
        else:
            d = flat(at, p.pos) or 1.0
            brain.go([at[0] + (p.pos[0] - at[0]) / d * 2.6, at[1], at[2] + (p.pos[2] - at[2]) / d * 2.6], "pk_match%d" % k,
                     precise=True)
        w.doing(brain, "lighting the fuse")
        w.callout(brain, ["got a light?", "this one's for the bank", "oops", "what does this do"], "pk_match", chance=0.7,
                  every=40.0)
        return True

    def bot_tick(self, moment: float) -> None:
        """Out of the way of the door: before it goes, and once it is on its
        way down."""
        w = self.w
        soon = self.st == "lit" and self.left() < 3.2
        if not soon and self.roll_t0 is None:
            return
        gone = 0.0
        if self.roll_t0 is not None:
            t = max(0.0, moment - self.roll_t0)
            gone = self.point_at(self.roll, min(self.roll["len"], ROLL[0] * t + ROLL[1] * t * t))[2]
        x = self.door_at[0]
        for brain in self.bots():
            p = brain.p
            if p.pid in self.flying or abs(p.pos[0] - x) > ROLL_HALF + 1.6 or p.pos[2] < self.front - 1.0:
                continue
            if self.roll_t0 is not None and (p.pos[2] < gone - 4.0 or self.squad.get(p.pid) == "rob" and p.pos[2] < gone):
                continue
            if self.roll_t0 is None and p.pos[2] > self.front + 34.0:
                continue
            mind = w._mind(p)
            if moment < mind.get("pk_dodge", 0.0):
                continue
            mind["pk_dodge"] = moment + 0.6
            if brain.rng.random() > 0.35 + brain.skill * 0.6 or p.pid in self.hold:
                continue
            side = 1.0 if p.pos[0] >= x else -1.0
            brain.waypoints = [[x + side * (ROLL_HALF + 3.0), p.pos[1], p.pos[2]]]
            brain.dest_key = "pk_dodge"
            brain.repath_at = moment + 0.8
            mind["dodge_until"] = max(mind.get("dodge_until", 0.0), moment + 0.7)
            w.callout(brain, ["mind the door", "DOOR", "incoming", "move move"], "pk_door", chance=0.5, every=25.0)

    def haul_weight(self, pos: Sequence[float], p) -> float:
        """What is in the vault is not to be had by walking up to it (the
        ones who are robbing it know the way); and nothing in front of the
        door is worth it just before it goes."""
        if self.in_vault(pos):
            return 0.0
        if self.st == "lit" and self.left() < 4.0 and abs(pos[0] - self.door_at[0]) < 9.0 and \
                self.front - 1.0 < pos[2] < self.front + 12.0:
            return 0.2
        return 1.0

    # ============================================================== the client
    def snapshot(self) -> Any:
        if self.st == "lit":
            out: Dict[str, Any] = {"st": 1, "l": self.line, "s": round(self.s, 1)}
            if self.hold:
                out["h"] = list(self.hold)
            return out
        if self.st == "open":
            return {"st": 2, "sh": round(self.shut_at - engine.now(), 1)}
        return {"st": 0, "m": 1 if self.may_light(engine.now()) else 0}

    def hud(self) -> Dict[str, Any]:
        return {"st": self.st, "door": self.door, "line": self.line}

    def join(self, player) -> None:
        player.send({"t": "pbx", "k": "tw_fuse", "s": "late", "st": self.st, "door": self.door, "line": self.line,
                     "v": round(self.lines[self.line]["v"], 2) if 0 <= self.line < len(self.lines) else 0,
                     "pins": 0 if self.pins_at else 1})
