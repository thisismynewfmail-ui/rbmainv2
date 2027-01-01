"""The rules The Midnight Mystery Hour brings to Whodunit.

The broadcast.  The lamps say STAND BY, a gong goes, and then the station is
ON THE AIR for half a minute.  Nobody may say a word.  Every running step
shows through the walls as a ring of sound (that half is the script's:
static/js/worlds/whodunit/onair.js); a walk makes none.  And the narrator on
the wireless, who has read the last page, names the room the murderer is in
-- or was, ``STALE`` seconds ago.  Only those within earshot of a set hear it.
Hold E by one and it is turned up, and carries twice as far; a murderer has
another idea, and pulls the plug: that set says no more until the next
broadcast.  (It can be seen to be dead.  So can whoever is standing by it.)

What the place always does, on the air or off it: the toys in the Sound
Effects Library and elsewhere, the jelly that throws people through the
skylight, and the third lift, which fetches back whoever goes over the edge.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .... import instance as engine
from ...whodunit_twists import Act, Twist, flat, r2, register

HEAR, LOUD = 16.0, 32.0                     # how far a set carries, and one turned up
STOREY = 9.0                                # (and how far up and down)
STALE = 4.0                                 # how old the narrator's news is
FIRST, EVERY = 2.4, 5.2                     # the first line, and the time between two
AT_SET, AT_TOY = 3.8, 3.8                   # how near one has to stand
LOST = -34.0                                # over the edge, and falling
BOING = 46.0                                # off the jelly: up through the skylight

# what the narrator says of a room ("{at}" comes out as "in the newsroom", "on
# the mast deck"; "{it}" as the name alone)
LINES = (
    "We take you now to {it}. Quietly. QUIETLY.",
    "At that very moment, {at}, a hand closed round a knife.",
    "The killer stopped to listen, {at}. So should you.",
    "Nobody had thought to look {at}. Nobody who came back.",
    "It was quiet {at}. Too quiet. (I am paid by the word.)",
    "A board creaked {at}. Then the one beside it.",
    "\"Not here,\" thought the murderer, {at}. \"Not yet.\"",
    "Meanwhile, {at}, somebody hummed our tune. Slightly flat.",
    "A shadow crossed {it}, and it was not on the list of players.",
    "Dear listener, if you are {at}: do not turn round.",
    "And who was that {at}, wiping something on the scenery?",
    "A light went out {at}. We have asked for a new bulb.",
)
FOUND = "...and there, {at}, they found -- oh. Oh dear. That is not in the script."
ON = ("stair", "terrace", "roof", "deck", "balcony", "landing", "bridge", "catwalk", " set")


def at(name: str) -> str:
    """"in the newsroom", "on the back roof", "at the top of the archive"."""
    low = name.lower()
    return ("at " if " top " in low else "on " if any(word in low for word in ON) else "in ") + name


# the toys: what holding E says, how long before one can be played with again
TOYS: Dict[str, Tuple[str, float]] = {
    "laugh": ("make them laugh", 7.0),
    "piano": ("play the last chord", 4.0),
    "chimes": ("ring the chimes", 4.0),
    "doors": ("slam every door", 4.0),
    "thunder": ("shake the thunder sheet", 4.0),
    "scream": ("open a tin of SCREAMS", 9.0),
    "wind": ("crank up the wind", 5.0),
    "march": ("march the army past", 6.0),
    "bells": ("ring the bells", 4.0),
    "horn": ("honk the taxi", 2.0),
    "bulletin": ("read the bulletin", 3.0),
    "jelly": ("poke it", 2.0),
}

# what somebody picked up (the case file's line for everybody)
CLUES = (
    "a page of the script, one name underlined", "a ticket for Studio A, torn in half", "a wet glove, left hand",
    "half a coconut with a fingerprint on it", "a fan letter to the murderer", "a tin marked SILENCE, empty",
    "a knife-shaped gap in the prop box", "a cue card: NOW, in red pencil", "a wristwatch stopped at midnight",
    "a footprint in the gravel tray", "a button off a page boy's jacket", "a spoonful of lime jelly",
)


@register
class OnAir(Twist):
    kind = "onair"
    title = "the broadcast"
    every, lasts, warns = (30.0, 42.0), 28.0, 6.0
    shadows = False
    mute = "Shh! We are on the air."
    badge = "wd_onair"
    tests = (
        ("the narrator names a room", lambda c: c.get("onair_lines", 0) >= 3, lambda c: c.get("onair_lines", 0)),
        ("somebody hears it on a wireless", lambda c: c.get("onair_heard", 0) >= 3, lambda c: c.get("onair_heard", 0)),
    )

    # ------------------------------------------------------------- the case
    def setup(self, area: Dict[str, Any], extra: Dict[str, Any], points: Dict[str, List[Dict[str, Any]]]) -> None:
        # the sets: where one stands to work it, where it is, what its room is called
        self.sets = [(list(m["p"]), list(m.get("at") or m["p"]), str(m.get("name") or "the station"))
                     for m in sorted(points.get("radio") or [], key=lambda m: int(m.get("i", 0)))]
        self.toys = [(list(m["p"]), str(m.get("what") or ""), list(m.get("at") or m["p"]))
                     for m in points.get("toy") or [] if m.get("what") in TOYS]
        self.ready: Dict[str, float] = {}                       # toy -> when it can be played with again
        lift = (points.get("lift") or [{}])[0]
        self.lift = list(lift["p"]) if lift.get("p") else None
        self.jelly = next((where for _, what, where in self.toys if what == "jelly"), None)
        self.stand = extra.get("onair_jelly") or []             # [[half width, height of its top], ...]
        self.bounced: Dict[int, float] = {}
        self.dead = self.loud = 0                               # bits, one to a set
        self.past: Dict[int, List[Tuple[float, List[float]]]] = {}   # murderer -> where they have been
        self.next_line = 0.0
        self.turn = self.said = 0
        self.next_past = 0.0
        self.toy_turn = 0.0
        self.talk_at = 0.0

    def live(self, moment: float) -> None:
        self.toy_turn = moment + 14.0

    # -------------------------------------------------------- the broadcast
    def on(self, moment: float) -> None:
        self.dead = self.loud = 0
        self.next_line = moment + FIRST

    def run(self, playing: List[Any], dt: float, moment: float) -> None:
        if moment >= self.next_line and self.left_of_it > 1.5:
            self.next_line = moment + EVERY
            self._narrate(moment)

    def off(self, moment: float) -> None:
        self.dead = self.loud = 0
        self.talk_at = moment + 1.2
        for p in self.guests():
            self.w._mind(p).pop("air_hot", None)

    def _remember(self, moment: float) -> None:
        """Where each murderer has been, for as long as the narrator lags."""
        for p in self.killers():
            track = self.past.setdefault(p.pid, [])
            track.append((moment, list(p.pos)))
            while len(track) > 1 and track[1][0] <= moment - STALE:
                track.pop(0)

    def hears(self, pos: Sequence[float]) -> int:
        """The set that can be heard at ``pos`` (the loudest there), or -1."""
        best, best_d = -1, 1.0
        for i, (_, dial, _name) in enumerate(self.sets):
            if self.dead >> i & 1 or abs(dial[1] - 3.0 - pos[1]) > STOREY:
                continue
            d = flat(dial, pos) / (LOUD if self.loud >> i & 1 else HEAR)
            if d < best_d:
                best, best_d = i, d
        return best

    def _narrate(self, moment: float) -> None:
        killers = self.killers()
        if not killers:
            return
        self.turn += 1
        murderer = killers[self.turn % len(killers)]
        track = self.past.get(murderer.pid)
        spot = track[0][1] if track else list(murderer.pos)
        where = self.place(spot) or "the building"
        self.count("onair_lines")
        n = self.said % len(LINES)
        # (not the same twelve in the same order every night)
        self.said += 1 + self.rng.randrange(4)
        self._broadcast(LINES[n].format(at=at(where), it=where), where, spot, moment)
        self.event("wd_narrator", None, where=at(where))

    def _broadcast(self, line: str, where: str, spot: Sequence[float], moment: float) -> None:
        """A line goes out: to whoever is in earshot of a set that works."""
        led = []
        for p in self.guests():
            i = self.hears(p.pos)
            if i < 0:
                continue
            self.count("onair_heard")
            if p.brain is None:
                self.tell(p, "line", m=line, i=i, where=where)
                continue
            self.w._mind(p)["air_hot"] = (where, moment + 6.5)
            if self.is_murderer(p):
                continue
            led.append(p)
            # whoever can be seen to be in that room had better have a good reason
            for other in self.guests():
                if other is not p and self.place(other.pos) == where and math.dist(other.pos, p.pos) < 44.0 and \
                        self.sees(p.pos, other.pos):
                    self.suspect(p, other, 0.14)
        self.lead(spot, [p for p in led if self.w.armed(p)])

    def found(self, player: Any, body: Dict[str, Any], moment: float) -> None:
        if not self.on_now or self.next_line - moment < 1.0:
            return
        # the one line of the evening nobody wrote
        where = self.place(body["p"]) or "the building"
        self.next_line = moment + EVERY
        for p in self.guests():
            i = self.hears(p.pos)
            if i >= 0 and p.brain is None:
                self.tell(p, "line", m=FOUND.format(at=at(where)), i=i, where=where)

    def clue(self, player: Any, clue: Dict[str, Any]) -> Optional[str]:
        return CLUES[int(clue.get("id", 0)) % len(CLUES)]

    def hint(self, kind: str, msg: Dict[str, Any], killers: List[Any]) -> None:
        if kind == "seen" and msg.get("where"):
            msg["sub"] = "A flash from the newsroom: the murderer is %s" % at(msg["where"])

    # ------------------------------------------------- what the place does
    def tick(self, playing: List[Any], dt: float, moment: float) -> None:
        if moment >= self.next_past:
            self.next_past = moment + 0.5
            self._remember(moment)
        for p in playing:
            if p.pos[1] < LOST and self.lift is not None:
                self._going_up(p)
            elif self.jelly is not None and p.brain is None and abs(p.pos[0] - self.jelly[0]) < 6.0:
                self._bounce(p, moment)
        if self.talk_at and moment >= self.talk_at:
            self.talk_at = 0.0
            self._talk_it_over()

    def _going_up(self, p: Any) -> None:
        """Over the edge: forty floors down, and up again in the third lift."""
        self.teleport(p, self.lift, math.pi / 2.0)
        self.say("up", id=p.pid)
        self.count("onair_lifts")
        self.event("wd_going_up", p)

    def _bounce(self, p: Any, moment: float) -> None:
        """Whoever lands on the jelly goes up again, a good deal further."""
        dx, dz = abs(p.pos[0] - self.jelly[0]), abs(p.pos[2] - self.jelly[2])
        for half, top in self.stand:
            if max(dx, dz) < half + 0.9 and abs(p.pos[1] - top) < 0.5 and p.vel[1] < 6.0:
                if moment - self.bounced.get(p.pid, -9.0) > 0.5:
                    self.bounced[p.pid] = moment
                    self.push(p, 0.0, 0.0, BOING)
                    self.say("boing", id=p.pid, p=r2(p.pos))
                    self.count("onair_bounces")
                return

    def _talk_it_over(self) -> None:
        """Off the air, and everybody may speak: what did it say?"""
        for brain in self.bots():
            heard = self.w._mind(brain.p).get("air_last")
            if not heard:
                continue
            self.w._mind(brain.p).pop("air_last", None)
            if self.is_murderer(brain.p):
                self.callout(brain, ["whoever wrote that show needs a holiday", "that narrator says any old thing",
                                     "I was nowhere near it", "is that thing even plugged in"], "air_m", chance=0.3, every=70.0)
            else:
                self.callout(brain, ["the radio said %s" % heard, "it said %s. who was there??" % heard,
                                     "who was %s just now" % at(heard), "phew. did anyone hear the narrator",
                                     "%s. I heard it, on the radio" % heard], "air", chance=0.4, every=50.0)

    # -------------------------------------------------------- holding E
    def what_here(self, player: Any, moment: float) -> Optional[Act]:
        if self.on_now:
            i = self._set_at(player)
            if i >= 0 and not self.dead >> i & 1:
                if self.is_murderer(player):
                    return ("off", i, 0.9, "pull the plug")
                if not self.loud >> i & 1:
                    return ("up", i, 0.5, "turn it up")
        for p, what, _ in self.toys:
            if abs(player.pos[0] - p[0]) < AT_TOY and self.near(player, p, AT_TOY, 3.0):
                return ("toy", what, 0.0, TOYS[what][0]) if moment >= self.ready.get(what, 0.0) else None
        return None

    def _set_at(self, player: Any) -> int:
        for i, (stand, _, _name) in enumerate(self.sets):
            if abs(player.pos[0] - stand[0]) < AT_SET and self.near(player, stand, AT_SET, 3.0):
                return i
        return -1

    def do(self, player: Any, kind: str, key: Any, moment: float) -> None:
        if kind == "toy":
            self._play(key, moment)
            return
        i = int(key)
        if not self.on_now or not 0 <= i < len(self.sets) or self.dead >> i & 1:
            return
        where = self.sets[i][2]
        if kind == "off" and self.is_murderer(player):
            self.dead |= 1 << i
            self.loud &= ~(1 << i)
            self.count("onair_plugs")
            self.score(player, badge="wd_deadair")
            self.say("plug", i=i, p=r2(self.sets[i][1]))
            self.event("wd_unplugged", None, where=at(where))
            # whoever was looking saw whose hand it was
            for p in self.onlookers(player.pos, but=[player]):
                if p.brain is not None:
                    self.suspect(p, player, 0.5)
        elif kind == "up":
            self.loud |= 1 << i
            self.count("onair_turned_up")
            self.say("loud", i=i, p=r2(self.sets[i][1]))

    def _play(self, what: str, moment: float) -> None:
        where = next((a for _, w, a in self.toys if w == what), None)
        if where is None or moment < self.ready.get(what, 0.0):
            return
        self.ready[what] = moment + TOYS[what][1]
        self.count("onair_toys")
        self.say("toy", toy=what, p=r2(where))

    # ------------------------------------------------------- to the screens
    def snapshot(self) -> Optional[Dict[str, Any]]:
        """Which sets are dead and which turned up, a bit to each."""
        return {"d": self.dead, "u": self.loud} if self.dead or self.loud else None

    def me(self, player: Any) -> Dict[str, Any]:
        """Is there a set within earshot?  (The chip says so.)"""
        return {"h": 1 if self.hears(player.pos) >= 0 else 0} if self.on_now else {}

    def context(self) -> List[str]:
        if self.on_now:
            return ["The radio station is on the air: nobody can speak, running is heard through the walls, and the "
                    "narrator on the wireless sets names the room the murderer is in."]
        return ["The place is a radio station on top of a skyscraper, in the rain; every so often it goes on the air."]

    def observe(self) -> Dict[str, Any]:
        return {"dead": self.dead, "loud": self.loud}

    # ------------------------------------------------------------- the bots
    def _plan(self, brain: Any, role: str) -> str:
        """What this one does about tonight's broadcast, settled once a
        twist: "set" (get to a wireless), "plug", "hush" (carry on, softly)
        or "run" (has not understood the assignment)."""
        mind = self.w._mind(brain.p)
        if mind.get("air") != self.w.counts["twists"]:
            mind["air"] = self.w.counts["twists"]
            luck = brain.rng.random()
            if role == "murderer":
                plan = "plug" if luck < 0.3 + 0.4 * self.w.pct("stealth") else "hush"
            elif role in ("detective", "hero"):
                plan = "set" if luck < 0.8 else "hush"
            else:
                plan = "set" if luck < 0.5 else ("run" if luck > 0.72 + 0.25 * brain.skill else "hush")
            mind["air_plan"] = plan
            mind["air_set"] = self._nearest_set(brain.p) if plan in ("set", "plug") else -1
            mind["air_up"] = brain.rng.random() < 0.6
        return mind["air_plan"]

    def _nearest_set(self, p: Any) -> int:
        best, best_d = -1, 75.0
        for i, (stand, _, _name) in enumerate(self.sets):
            if self.dead >> i & 1:
                continue
            d = flat(stand, p.pos) + abs(stand[1] - p.pos[1]) * 2.6
            if d < best_d:
                best, best_d = i, d
        return best

    def move_scale(self, player: Any) -> Optional[float]:
        if player.brain is None or not self.on_now:
            return None
        mind = player.extra.get("wd_mind") or {}
        if mind.get("air") != self.w.counts["twists"] or mind.get("air_plan") == "run" or \
                self.w._pressing(player.brain, self.w.role(player)):
            return None                     # (running for it, whoever hears)
        return 0.46

    def flee(self, brain: Any, role: str) -> Any:
        """The narrator has just named the room this bot is in."""
        p = brain.p
        mind = self.w._mind(p)
        hot = mind.get("air_hot")
        if hot is None:
            return None
        mind["air_last"] = hot[0]
        moment = engine.now()
        away = mind.get("air_away")
        if away is not None and moment < away[1]:
            return away[0], "getting out of %s" % hot[0]
        mind.pop("air_away", None)
        if not self.on_now or moment > hot[1] or self.place(p.pos) != hot[0] or role in ("detective", "hero"):
            mind.pop("air_hot", None)
            return None
        mind.pop("air_hot", None)
        rooms = [q for q in self.marks("roam") if 16.0 < flat(q, p.pos) < 60.0 and abs(q[1] - p.pos[1]) < 9.0 and
                 self.place(q) != hot[0]]
        if not rooms:
            return None
        to = brain.rng.choice(sorted(rooms, key=lambda q: flat(q, p.pos))[:5])
        mind["air_away"] = (to, moment + 5.0)
        return to, "getting out of %s" % hot[0]

    def job(self, brain: Any, role: str) -> Optional[Dict[str, Any]]:
        p = brain.p
        if not self.on_now:
            return self._toy_job(brain, role)
        plan = self._plan(brain, role)
        if plan not in ("set", "plug"):
            return None
        mind = self.w._mind(p)
        i = mind.get("air_set", -1)
        if i < 0:
            return None
        if self.dead >> i & 1:
            mind["air_set"] = self._nearest_set(p) if plan == "set" else -1
            return None
        stand, _, name = self.sets[i]
        if plan == "plug":
            close = self.near(p, stand, 6.0)
            if close and self.onlookers(p.pos, but=[p]):
                return {"at": stand, "r": 6.0, "say": "warming their hands by the wireless"}
            return {"at": stand, "act": True, "say": "up to something by the wireless"}
        if mind.get("air_up") and not self.loud >> i & 1:
            return {"at": stand, "act": True, "say": "turning up the wireless %s" % at(name)}
        spot = mind.get("air_spot")
        if spot is None or spot[0] != i:
            spot = (i, self.w._offset(stand, p, 4.0))
            mind["air_spot"] = spot
        return {"at": spot[1], "say": "listening to the wireless %s" % at(name), "key": "air%d" % i}

    def _toy_job(self, brain: Any, role: str) -> Optional[Dict[str, Any]]:
        """Off the air, somebody now and then cannot keep their hands off the
        thunder sheet."""
        p = brain.p
        mind = self.w._mind(p)
        moment = engine.now()
        mine = mind.get("toy")
        if mine is not None:
            stand, what, until = mine
            if moment < until and moment >= self.ready.get(what, 0.0):
                return {"at": stand, "act": True, "r": 3.0, "say": "about to %s" % TOYS[what][0]}
            mind.pop("toy", None)
            return None
        if moment < self.toy_turn or role == "detective" or self.coming:
            return None
        near = [(s, w) for s, w, _ in self.toys if abs(s[1] - p.pos[1]) < 4.0 and flat(s, p.pos) < 26.0 and
                moment >= self.ready.get(w, 0.0)]
        if not near:
            return None
        self.toy_turn = moment + brain.rng.uniform(11.0, 20.0)
        stand, what = brain.rng.choice(near)
        mind["toy"] = (stand, what, moment + 9.0)
        return None
