"""The rules Doctor Morrow's Volcano brings: the trapdoors.

Fourteen squares of the floor are hatches (``extra["hatches"]``, and a solid
for each in the place, its group the room it belongs to).  While the twist
is on they open in waves of four or five: each blinks for a second and a
half, drops, and shuts again.  Whoever is on one falls through a glass shaft
into the pool of the grotto, unhurt; so does a body, a revolver, a clue.
Nobody else has to go that way, which is the use of it.

What the place always has, twist or no twist: a button by each of the four
big rooms (``console`` marks) that opens that room's hatches, once a twist;
the suggestion box in the canteen, which stands beside a hatch of its own
and works whenever anybody is moved to make a suggestion; the button marked
LIGHTS, which is a story in itself; and a jury of three who give marks to
whatever falls in the water.
"""
from __future__ import annotations

import math

from .... import instance as engine
from ...whodunit_twists import Twist, r2, register

BLINK, OPEN, PAUSE = 1.5, 2.8, 0.9         # a wave: the lamps, the hole, a breath
FUSE = 1.0                                 # a button's lamps are quicker
WATER, BED = -17.0, -19.4                  # (the place's SEA and its pool's floor)
DIVE = 6.5                                 # a fall worth a mark
ROOMS = {"con": "the conference hall", "lou": "the lounge", "cas": "the casino", "ctl": "the control centre"}
NEVER_BOTH = ({"gan1", "gan2"}, {"con1", "con3"})

GET_OFF = ["not the stripes", "off off off", "why is it blinking", "the floor!!", "i do not like that noise"]
AWAY = ["see you down there", "bye", "taking the quick way", "nope"]
FOUND = ["a white hair, rather long", "a bill for fourteen hinges", "a monocle, smudged", "a seating plan, with crosses on it",
         "a receipt for one shark", "an invitation in somebody else's name"]


@register
class Trapdoors(Twist):
    kind = "trapdoors"
    title = "the trapdoors are opening"
    every, lasts, warns = (32.0, 46.0), 26.0, 5.0
    shadows = False
    badge = "wd_trapdoors"
    tests = (
        ("trapdoors open in waves", lambda c: c.get("lair_opened", 0) >= 8, lambda c: c.get("lair_opened", 0)),
        ("somebody falls through one", lambda c: c.get("lair_dropped", 0) >= 1, lambda c: c.get("lair_dropped", 0)),
        ("whoever falls lands in the water", lambda c: c.get("lair_splashes", 0) >= 1, lambda c: c.get("lair_splashes", 0)),
        ("nobody is left in a shaft", lambda c: c.get("lair_stuck", 0) == 0, lambda c: c.get("lair_stuck", 0)),
        ("bots get off a blinking one", lambda c: c.get("lair_hopped", 0) >= 1, lambda c: c.get("lair_hopped", 0)),
    )

    def setup(self, area, extra, points):
        self.at = {h["key"]: list(h["p"]) for h in extra.get("hatches") or []}
        self.room = {h["key"]: h["room"] for h in extra.get("hatches") or []}
        self.index = {key: i for i, key in enumerate(sorted(self.at))}
        self.buttons = [(list(m["p"]), str(m.get("room") or "")) for m in points.get("console") or []]
        self.box = self.marks("suggest")
        self.switch = self.marks("lights")
        self.blinking = {}                 # key -> (when it opens, for how long)
        self.open = {}                     # key -> when it shuts
        self.next_wave = 0.0
        self.last = set()                  # the wave before
        self.pressed = set()               # the buttons used this time round
        self.falling = {}                  # pid -> (key, height, when)
        self.high = {}                     # pid -> how high they were, last on their feet
        self.was = {}                      # pid -> their height a tick ago
        self.out = 0                       # how many it has had this time
        self.box_at = self.lights_at = 0.0

    # ================================================================ the floor
    def on(self, moment):
        self.next_wave = moment + 0.5
        self.pressed, self.last, self.out = set(), set(), 0

    def run(self, playing, dt, moment):
        if moment >= self.next_wave and self.left_of_it > BLINK + OPEN:
            self.next_wave = moment + BLINK + OPEN + PAUSE
            self.arm(self.wave(playing), moment, BLINK)

    def wave(self, playing):
        """Four or five of them: seldom one that has just been, more often
        one with somebody about (the Doctor is watching)."""
        pool = [k for k in self.at if k not in self.blinking and k not in self.open]
        want, out = self.rng.choice((4, 5, 5)), []
        while pool and len(out) < want:
            weight = []
            for key in pool:
                about = sum(1 for p in playing if self.near(p, self.at[key], 11.0, 3.0))
                weight.append((0.25 if key in self.last else 1.0) * (1.0 + 1.4 * min(3, about)))
            key = self.rng.choices(pool, weight)[0]
            pool.remove(key)
            if not any(key in pair and pair & set(out) for pair in NEVER_BOTH):
                out.append(key)
        self.last = set(out)
        return out

    def arm(self, keys, moment, fuse, stay=OPEN):
        keys = [k for k in keys if k in self.at and k not in self.blinking and k not in self.open]
        for key in keys:
            self.blinking[key] = (moment + fuse, stay)
        if keys:
            self.keep_off(keys)
            self.say("blink", keys=keys, t=fuse)
        return keys

    def tick(self, playing, dt, moment):
        due = [k for k, (when, _) in self.blinking.items() if moment >= when]
        if due:
            for key in due:
                self.open[key] = moment + self.blinking.pop(key)[1]
            self.let_fall(due, playing, moment)
        shut = [k for k, when in self.open.items() if moment >= when]
        if shut:
            for key in shut:
                del self.open[key]
            self.solids(shut, True)
        self.watch(playing, moment)

    def let_fall(self, keys, playing, moment):
        gone = [(p, key) for p in playing for key in keys if self.standing_on(p, key)]
        loose = [c for c in self.w.clues.values()
                 if any(abs(c["p"][0] - self.at[k][0]) < 3.0 and abs(c["p"][2] - self.at[k][2]) < 3.0 and
                        abs(c["p"][1] - self.at[k][1]) < 1.5 for k in keys)]
        self.solids(keys, False)
        for clue in loose:                 # what lay on it goes too
            clue["p"] = self.ground([clue["p"][0], clue["p"][1] - 2.5, clue["p"][2]])
        self.count("lair_opened", len(keys))
        self.say("open", keys=keys)
        for p, key in gone:
            self.take(p, key, moment)

    def take(self, p, key, moment):
        self.falling[p.pid] = (key, p.pos[1], moment)
        self.out += 1
        self.count("lair_dropped")
        self.say("drop", id=p.pid, key=key)
        self.event("wd_lair_drop", p, where=self.place(self.at[key]))

    def watch(self, playing, moment):
        """Everybody's way down: into an open hatch they walked into, into
        the water, and what the jury makes of it."""
        here = set()
        for p in playing:
            here.add(p.pid)
            y, was = p.pos[1], self.was.get(p.pid, p.pos[1])
            self.was[p.pid] = y
            if y >= was - 0.02:            # (on their feet, or on the way up)
                self.high[p.pid] = y
            if p.pid not in self.falling and self.open and y < was - 0.3:
                for key in self.open:
                    top = self.at[key]
                    if was > top[1] - 1.5 >= y and abs(p.pos[0] - top[0]) < 3.2 and abs(p.pos[2] - top[2]) < 3.2:
                        self.take(p, key, moment)
                        break
            if was > WATER >= y and self.high.get(p.pid, y) - BED > DIVE and was - y < 14.0:
                self.splash(p, self.high.get(p.pid, y) - BED)
            fell = self.falling.get(p.pid)
            if fell is not None and moment - fell[2] > 6.0:
                if p.alive and y > WATER and math.hypot(p.pos[0] - self.at[fell[0]][0], p.pos[2] - self.at[fell[0]][2]) < 3.4 \
                        and y < self.at[fell[0]][1] - 2.0:
                    self.count("lair_stuck")
                del self.falling[p.pid]
        for kept in (self.falling, self.high, self.was):
            for pid in [k for k in kept if k not in here]:
                del kept[pid]

    def splash(self, p, fall):
        self.falling.pop(p.pid, None)
        self.high[p.pid] = BED
        # three marks: height counts for something, and the jury for the rest
        marks = [max(5, min(99, int(round(34.0 + fall * 0.85 + self.rng.gauss(0.0, 13.0))))) for _ in range(3)]
        self.count("lair_splashes")
        self.score(p, badge="wd_lair_splash")
        self.say("splash", id=p.pid, p=r2([p.pos[0], WATER, p.pos[2]]), s=marks, h=int(fall))

    def off(self, moment):
        self.keep_off(list(self.blinking), False)
        self.blinking = {}
        self.solids(list(self.open), True)
        self.open = {}

    # =============================================================== the buttons
    def what_here(self, player, moment):
        y = player.pos[1]
        if self.on_now:
            for at, room in self.buttons:
                if abs(at[1] - y) < 2.5 and room not in self.pressed and self.near(player, at, 3.4, 2.5):
                    return ("button", room, 0.7, "open the floor of %s" % ROOMS.get(room, "this room"))
        for at in self.box:
            if abs(at[1] - y) < 2.0 and moment >= self.box_at and self.near(player, at, 2.9, 2.0):
                return ("suggest", 0, 1.0, "post a suggestion")
        for at in self.switch:
            if abs(at[1] - y) < 2.0 and moment >= self.lights_at and self.near(player, at, 3.2, 2.0):
                return ("lights", 0, 0.5, "press LIGHTS")
        return None

    def do(self, player, kind, key, moment):
        if kind == "button" and self.on_now and key not in self.pressed:
            self.pressed.add(key)
            self.count("lair_buttons")
            self.arm([k for k, room in self.room.items() if room == key], moment, FUSE)
            self.say("button", room=key, where=ROOMS.get(key, ""))
            self.event("wd_lair_button", player, where=ROOMS.get(key, ""))
        elif kind == "suggest" and moment >= self.box_at:
            self.box_at = moment + 14.0
            self.count("lair_suggestions")
            self.tell(player, "noted")
            self.arm(["cnt1"], moment, 0.45, 2.0)
        elif kind == "lights" and moment >= self.lights_at:
            self.lights_at = moment + 40.0
            self.say("lights", p=r2(self.switch[0]))

    # ================================================================== the bots
    def bot(self, brain, role):
        p = brain.p
        if not (self.blinking or self.open):
            return False
        mind = self.w._mind(p)
        for key, (when, _) in self.blinking.items():
            if not self.standing_on(p, key):
                continue
            # quick enough to notice?  (decided once for each time it blinks)
            if mind.get("lair_sees") != (key, when):
                mind["lair_sees"] = (key, when)
                who, sure = self.w.prime_suspect(p)
                hunted = role == "innocent" and who is not None and sure >= 0.7 and math.dist(who.pos, p.pos) < 26.0
                mind["lair_quick"] = not hunted and brain.rng.random() < 0.3 + 0.6 * brain.skill
                if hunted:
                    self.callout(brain, AWAY, "lair_away", chance=0.5)
            if mind["lair_quick"] and self.step_off(brain):
                if mind.get("lair_hop") != (key, when):
                    mind["lair_hop"] = (key, when)
                    self.count("lair_hopped")
                    self.callout(brain, GET_OFF, "lair_off", chance=0.25, every=60.0)
                self.doing(brain, "getting off a trapdoor")
                return True
            self.stand(brain)
            self.doing(brain, "looking at a light that has started to blink")
            return True
        # somebody with a knife behind them, and a hole in the floor: gone
        if role == "innocent" and self.open:
            who, sure = self.w.prime_suspect(p)
            if who is not None and sure >= 0.7 and math.dist(who.pos, p.pos) < 24.0:
                for key in self.open:
                    top = self.at[key]
                    if self.near(p, top, 11.0, 2.5) and self.sees(p.pos, [top[0], p.pos[1], top[2]]):
                        brain.waypoints = [[top[0], BED, top[2]]]
                        self.doing(brain, "jumping down a trapdoor")
                        self.callout(brain, AWAY, "lair_away", chance=0.5)
                        return True
        return False

    def job(self, brain, role):
        p = brain.p
        mind = self.w._mind(p)
        if self.on_now:
            # a button close by, and somebody else on that room's squares:
            # not everybody can resist (the murderer least of all)
            if mind.get("lair_round") != self.w.counts["twists"]:
                mind["lair_round"] = self.w.counts["twists"]
                keen = {"murderer": 0.75, "detective": 0.5}.get(role, 0.2 + 0.5 * brain.t("chaos", 0.08))
                mind["lair_press"] = brain.rng.random() < keen
            if mind["lair_press"]:
                for at, room in self.buttons:
                    if room in self.pressed or not self.near(p, at, 26.0, 4.0):
                        continue
                    if any(o is not p and self.standing_on(o, [k for k, r in self.room.items() if r == room]) for o in self.guests()):
                        return {"at": at, "r": 2.8, "act": True, "say": "reaching for a red button", "key": "lairbtn" + room}
        elif self.box and role == "innocent":
            # one guest in six has a suggestion to make, once
            if "lair_idea" not in mind:
                mind["lair_idea"] = brain.rng.random() < 0.16
            if mind["lair_idea"] and engine.now() >= self.box_at and self.near(p, self.box[0], 46.0, 4.0):
                if self.near(p, self.box[0], 2.2, 2.0):
                    mind["lair_idea"] = False
                return {"at": self.box[0], "r": 2.2, "act": True, "say": "posting a suggestion", "key": "lairbox"}
        return None

    # =========================================================== words and screens
    def clue(self, player, clue):
        return self.rng.choice(FOUND) if self.rng.random() < 0.5 else None

    def hint(self, kind, msg, killers):
        if kind == "seen" and msg.get("where"):
            msg["sub"] = "The cat has stopped purring and is looking at %s" % msg["where"]
        elif kind == "suspects":
            msg["sub"] = "The Doctor suspects everybody. The cat suspects these"

    def context(self):
        return ["Striped panels in the floor are trapdoors: when they blink, whoever stands on one falls, unhurt, into the "
                "grotto at the bottom of the volcano."]

    def snapshot(self):
        if not self.blinking and not self.open:
            return None
        return {"b": [self.index[k] for k in self.blinking], "o": [self.index[k] for k in self.open]}

    def hud(self):
        return {"out": self.out, "used": sorted(self.pressed)} if self.on_now else {}

