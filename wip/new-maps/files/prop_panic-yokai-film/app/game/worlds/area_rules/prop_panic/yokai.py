"""The Hour of the Old Things: The Hundred-Year Inn's twist.

Whatever reaches its hundredth birthday in this house wakes up.  Every so
often the great drum on the hill beats six times, and then for twenty-five
seconds every real thing in the place has one eye open: the light-footed ones
(the live props) hop about near where they belong.

**A hider** has a few seconds to press E and open an eye too.  With it open
it may hop along, slowly, without looking out of place: a chance to move house
in plain sight.  One that has not is the only thing in the room asleep, and a
seeker who has it in view for a moment sees that: it is shown up, snoring.

**A seeker** may bow (E) to any old thing, and it glances towards a hider: to
the inch at one that is asleep, vaguely at one that is awake, for they stick
together.  Bow to a hider by mistake and it looks the other way.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from ...prop_twists import Twist, flat, r2, register

WINK = 6.0                 # how long a hider has to open its eye with the rest
NOTICE = 36.0              # how near a seeker sees that something is asleep
STARE = 1.0                # ... after having it in view this long
SNORE = 6.0                # how long that shows it up
NAP = 8.0                  # and how long before it can be noticed again
CREEP = 0.48               # how fast a thing with its eye open may hop along
BOW_REACH = 9.0
BOW_COOL = 12.0
TELL = 80.0                # how far off an old thing knows of a hider
BEAT = 0.5                 # the live things hop in time, a few to a beat
HOPPERS = 3
STRAY = 6.5                # none of them further than this from where it belongs
TIDY = 5.0                 # the last seconds of the hour: everything hurries home
CLOSE = 16.0               # a wink with a seeker this near is a brave one
EYE = 4.6


def facing(yaw: float, frm, to) -> float:
    """How far round from the way ``yaw`` looks ``to`` is, in radians."""
    return abs((math.atan2(to[0] - frm[0], to[2] - frm[2]) - yaw + math.pi) % math.tau - math.pi)


@register
class Hundred(Twist):
    kind = "hundred"
    first = (20.0, 28.0)
    every = (42.0, 56.0)
    warning = 6.0
    length = 25.0
    stat = "pp_hundred"
    award = ("Keeper of the Hour", "found %d things that slept through it")
    welcome = ("When the great drum beats, everything old in the inn opens one eye. Hiding? Press E and open yours with "
               "them, and you can hop along in plain sight. Seeking? Look for whatever is still asleep, and bow (E) to an "
               "old thing: it may glance at somebody.")
    knows = ("Every so often the old things all open one eye and hop about; a hider must press E to open one too, or it is the "
             "only thing asleep. Bow to an old thing and it glances towards a hider.")
    leads = {"hundred": ["that ones asleep", "something is snoring", "the only thing asleep, over here"],
             "bow": ["the furniture says this way", "it looked over there", "follow its eye"]}
    lead_names = {"hundred": "snore", "bow": "glance"}
    tests = (("hiders open an eye with the old things", lambda c: c["awake"] > 0,
              lambda c: "%d opened, %d caught asleep" % (c["awake"], c["caught"])),
             ("the old things hop about", lambda c: c["hops"] > 0, lambda c: "%d hops, %d still out of place" % (c["hops"], c["astray"])),
             ("seekers bow to them", lambda c: c["bows"] > 0, lambda c: "%d bows, %d told on somebody" % (c["bows"], c["told"])))

    # ------------------------------------------------------------- the round
    def setup(self, area, extra, points):
        self.awake: Dict[int, float] = {}          # hiders with an eye open, and since when
        self.brave: set = set()                    # ... and a seeker right there
        self.seen: Dict[int, float] = {}           # how long a sleeper has been looked at
        self.rest: Dict[int, float] = {}           # not noticed again before
        self.bowed: Dict[int, float] = {}          # a seeker's next bow
        self.rises: Dict[int, float] = {}          # when a bot will think of its eye
        self.began = self.beat = self.look = self.tidied = 0.0
        self.home: Dict[int, Tuple[List[float], int]] = {e["i"]: (list(e["p"]), int(e["q"])) for e in self.live()}
        self.keep_off = [tuple(d) for d in extra.get("doors") or []]

    def left(self, player):
        for book in (self.awake, self.seen, self.rest, self.bowed, self.rises):
            book.pop(player.pid, None)
        self.brave.discard(player.pid)

    def found(self, prop, seeker):
        self.awake.pop(prop.pid, None)
        self.brave.discard(prop.pid)

    def warn(self, props, moment):
        return {"beats": int(self.warning)}

    def on(self, props, moment):
        self.awake, self.seen, self.rest, self.rises, self.brave = {}, {}, {}, {}, set()
        self.began = self.beat = self.look = moment
        return {"nap": WINK}

    def run(self, props, dt, moment):
        if moment >= self.look:
            self.look = moment + 0.25
            self.watch(props, 0.25, moment)
        if moment >= self.beat:
            self.beat = moment + BEAT
            if self.left_of_it > TIDY:
                self.hop(moment)
            else:
                self.go_home(6)

    def off(self, props, moment):
        self.go_home(len(self.home))
        for prop in props:
            if prop.pid in self.brave and prop.pid in self.awake:
                self.badge(prop, "pp_wink")
                self.count("brave")
        self.awake = {}

    def tick(self, props, dt, moment):
        # one that could not get home (somebody stood there) keeps trying
        if self.phase != "on" and moment >= self.tidied:
            self.tidied = moment + 1.0
            self.go_home(4)

    # --------------------------------------------------------- who is asleep
    def asleep(self, prop) -> bool:
        return self.phase == "on" and prop.pid not in self.awake and self.now > self.began + WINK

    def watch(self, props, dt, moment):
        """Four times a second: a seeker with a sleeper in view for long enough
        sees what is wrong with it."""
        seekers = self.seekers()
        for prop in props:
            near = [s for s in seekers if math.dist(s.pos, prop.pos) < (CLOSE if prop.pid in self.awake else NOTICE)]
            if prop.pid in self.awake:
                if near:
                    self.brave.add(prop.pid)
                continue
            if not self.asleep(prop) or self.rest.get(prop.pid, 0.0) > moment:
                continue
            looked = any(facing(s.yaw, s.pos, prop.pos) < 0.9 and
                         self.sees([s.pos[0], s.pos[1] + EYE, s.pos[2]], prop, NOTICE) for s in near)
            self.seen[prop.pid] = max(0.0, self.seen.get(prop.pid, 0.0) + (dt if looked else -dt * 0.5))
            if self.seen[prop.pid] >= STARE:
                self.seen[prop.pid] = 0.0
                self.rest[prop.pid] = moment + SNORE + NAP
                self.count("caught")
                self.show_up(prop, SNORE)
                self.say("snore", id=prop.pid, p=r2(prop.pos))
                self.event("pp_asleep", prop, what=self.name_of(self.wearing(prop)))

    def name_of(self, key: str) -> str:
        return str(self.w.kinds.get(key, {}).get("name", "old thing"))

    def credit(self, prop, moment):
        return self.phase == "on" and prop.pid not in self.awake and moment > self.began + WINK

    # ------------------------------------------------------------------- E
    def wants(self, player):
        if self.phase != "on":
            return ""
        if self.is_hider(player):
            return "" if player.pid in self.awake else "open your eye"
        if self.bowed.get(player.pid, 0.0) > self.now:
            return ""
        thing = self.in_front(player)
        return "bow to the %s" % self.name_of(thing[1]).lower() if thing else ""

    def act(self, player, message):
        if self.is_hider(player):
            self.open_eye(player)
        else:
            self.bow(player)

    def open_eye(self, prop):
        late = self.now > self.began + WINK
        self.awake[prop.pid] = self.now
        self.count("awake")
        self.say("wink", id=prop.pid, p=r2(prop.pos), late=1 if late else 0)
        self.note(prop, "Your eye is open. Hop along, slowly, and nobody will mind.", "good")

    def in_front(self, seeker) -> Optional[Tuple[Any, str]]:
        """What a seeker would be bowing to: (the real thing's entry or the
        hider it really is, its kind)."""
        best, best_d = None, BOW_REACH
        for entry in self.props_near(seeker.pos, BOW_REACH):
            if entry.get("held") or abs(entry["p"][1] - seeker.pos[1]) > 6.0:
                continue
            d = flat(entry["p"], seeker.pos)
            if d < best_d and (d < 2.0 or facing(seeker.yaw, seeker.pos, entry["p"]) < 0.7):
                best, best_d = (entry, entry["k"]), d
        for prop in self.hiders():
            d = flat(prop.pos, seeker.pos)
            if d < best_d and abs(prop.pos[1] - seeker.pos[1]) < 6.0 and \
                    (d < 2.0 or facing(seeker.yaw, seeker.pos, prop.pos) < 0.7):
                best, best_d = (prop, self.wearing(prop)), d
        return best

    def bow(self, seeker) -> Optional[List[float]]:
        """A seeker bows; what it bowed to glances at somebody.  Returns about
        where, for a bot."""
        thing = self.in_front(seeker)
        if thing is None:
            return None
        what, key = thing
        self.bowed[seeker.pid] = self.now + BOW_COOL
        self.count("bows")
        prop = None if isinstance(what, dict) else what
        at = what["p"] if prop is None else prop.pos
        news: Dict[str, Any] = {"p": r2(at), "k": key, "i": what["i"] if prop is None else -1, "id": prop.pid if prop else 0}
        self.say("bowed", by=seeker.pid, p=r2(at))
        if prop is not None and prop.pid not in self.awake:
            self.tell(seeker, "glance", none=1, **news)          # it does not so much as stir
            self.note(prop, "A seeker just bowed to you, and you were asleep.", "bad")
            return None
        others = [h for h in self.hiders() if h is not prop and math.dist(h.pos, at) < TELL]
        if not others:
            self.tell(seeker, "glance", shrug=1, **news)
            return None
        # the one that is still asleep first: they have no patience with it
        aim = min(others, key=lambda h: math.dist(h.pos, at) * (0.5 if self.asleep(h) else 1.0))
        angle = math.atan2(aim.pos[0] - at[0], aim.pos[2] - at[2])
        off = self.rng.gauss(0.0, 0.05 if self.asleep(aim) else 0.3)
        if prop is not None:
            off = math.pi + self.rng.uniform(-0.8, 0.8)          # (a hider looks anywhere but there)
            self.count("lies")
            self.note(prop, "A seeker bowed to you. You looked the other way.", "good")
        else:
            self.count("told")
        dy = aim.pos[1] - at[1]
        self.tell(seeker, "glance", a=round(angle + off, 2), up=1 if dy > 7.0 else -1 if dy < -7.0 else 0, **news)
        self.event("pp_bow", seeker, what=self.name_of(key))
        d = min(math.dist(aim.pos, at), 40.0)
        where = [at[0] + math.sin(angle + off) * d, aim.pos[1], at[2] + math.cos(angle + off) * d]
        self.lead(where, 5.0, "bow")
        return where

    def move_scale(self, player):
        return CREEP if self.phase == "on" and player.pid in self.awake and self.is_hider(player) else None

    # ------------------------------------------------------- the real things
    def hop(self, moment):
        """A few of the live things, near somebody who can see them, hop a step
        or two."""
        people = self.everybody()
        for entry in self.live():                                # (one that found no room to come down in)
            if entry.get("held") and not self.crowded(dict(entry, p=self.home[entry["i"]][0]), people, 2.6):
                self.put_down(entry, *self.home[entry["i"]])
        about = [e for e in self.live() if not e.get("held") and any(flat(p.pos, e["p"]) < 64.0 and
                 abs(p.pos[1] - e["p"][1]) < 20.0 for p in people)]
        self.rng.shuffle(about)
        done = 0
        for entry in about:
            if done >= HOPPERS:
                break
            done += 1 if self.step_aside(entry, people) else 0

    def crowded(self, entry, people, room: float = 4.0) -> bool:
        return any(flat(p.pos, entry["p"]) < room and abs(p.pos[1] - entry["p"][1]) < 7.0 for p in people)

    def step_aside(self, entry, people) -> bool:
        if self.crowded(entry, people):
            return False
        here, quarter = list(entry["p"]), int(entry["q"])
        home = self.home[entry["i"]][0]
        a, d = self.rng.random() * math.tau, self.rng.uniform(1.8, 3.2)
        to = [here[0] + math.sin(a) * d, here[1], here[2] + math.cos(a) * d]
        if flat(to, home) > STRAY:
            a = math.atan2(home[0] - here[0], home[2] - here[2])
            to = [here[0] + math.sin(a) * d, here[1], here[2] + math.cos(a) * d]
        if any(abs(y - to[1]) < 3.0 and math.hypot(to[0] - x, to[2] - z) < r for x, y, z, r in self.keep_off):
            return False
        q = int(round(a / (math.pi / 2.0))) % 4                  # it looks where it is going
        w, h, depth = self.w.kinds[entry["k"]]["size"]
        room = self.room_at(here)
        self.lift(entry)
        spot = self.clear_spot(to, (depth, h, w) if q % 2 else (w, h, depth), 0.1)
        if spot is not None and abs(spot[1] - home[1]) < 0.3 and (room is None or self.room_at(spot) is room) and \
                self.put_down(entry, spot, q):
            self.count("hops")
            return True
        self.put_down(entry, here, quarter)
        return False

    def go_home(self, most: int) -> None:
        people = None
        for entry in self.live():
            p, q = self.home[entry["i"]]
            if not entry.get("held") and flat(entry["p"], p) < 0.01 and entry["q"] == q:
                continue
            if most <= 0:
                return
            most -= 1
            if people is None:
                people = self.everybody()
            if any(flat(one.pos, p) < 2.6 and abs(one.pos[1] - p[1]) < 6.0 for one in people):
                self.count("astray", 0)
                continue
            self.put_down(entry, p, q)

    # -------------------------------------------------------------- clients
    def snapshot(self):
        return {"a": sorted(self.awake)} if self.phase == "on" else None

    def hud(self):
        if self.phase != "on":
            return {}
        return {"asleep": sum(1 for p in self.hiders() if p.pid not in self.awake)}

    def me(self, player):
        if self.phase != "on":
            return {}
        if self.is_hider(player):
            return {"eye": 1} if player.pid in self.awake else {"eye": 0, "nap": max(0, int(self.began + WINK - self.now + 0.99))}
        return {"bow": max(0, int(self.bowed.get(player.pid, 0.0) - self.now + 0.99))}

    # ----------------------------------------------------------------- bots
    def bot_job(self, brain, mind, moment):
        """A hider thinks of its eye (sooner the brighter it is); with it open,
        a restless one takes the chance to move somewhere better."""
        p = brain.p
        if self.phase != "on":
            return False
        if p.pid not in self.awake:
            when = self.rises.get(p.pid)
            if when is None:
                if self.wits(brain, "eye", 0.62):
                    when = self.began + brain.rng.uniform(0.6, 5.2 - 2.4 * min(1.0, brain.skill))
                else:                                            # slept in; some of them never wake at all
                    when = self.began + (brain.rng.uniform(7.0, 15.0) if brain.rng.random() < 0.6 else 99.0)
                self.rises[p.pid] = when
            if moment >= when:
                self.open_eye(p)
                self.doing(brain, "opening one eye with the rest of the old things")
            return False
        if not mind.get("hidden") or not self.once(brain, "stroll"):
            return False
        if brain.rng.random() > 0.2 + 0.5 * brain.t("explore", 0.2) + (0.25 if brain.role == "runner" else 0.0) or self.left_of_it < 9.0:
            return False
        seekers = self.seekers()
        return self.relocate(brain, ok=lambda h: flat(h, p.pos) > 7.0 and abs(h[1] - p.pos[1]) < 3.0 and
                             all(math.dist(s.pos, h) > 14.0 for s in seekers), within=min(34.0, self.left_of_it * 1.7),
                             doing="hopping along with one eye open, like everything else")

    def bot_seek(self, brain, mind, moment):
        """A seeker with manners bows to something old and goes where it looks."""
        p = brain.p
        if self.phase != "on" or moment < self.began + 2.0 or self.bowed.get(p.pid, 0.0) > moment or not self.wits(brain, "bow", 0.5):
            return False
        near = [e for e in self.props_near(p.pos, BOW_REACH - 1.0) if not e.get("held") and abs(e["p"][1] - p.pos[1]) < 4.0]
        if not near or brain.rng.random() > 0.2:
            return False
        entry = min(near, key=lambda e: flat(e["p"], p.pos))
        p.yaw = brain.look_yaw = math.atan2(entry["p"][0] - p.pos[0], entry["p"][2] - p.pos[2])
        where = self.bow(p)
        self.doing(brain, "bowing to a %s" % self.name_of(entry["k"]).lower())
        if where is not None:
            self.callout(brain, ["thank you %s" % self.name_of(entry["k"]).lower(), "it looked this way", "much obliged"], "bow", chance=0.5)
        return where is not None

    def bot_suspect(self, prop):
        if self.phase != "on":
            return 0.0
        if prop.pid in self.awake:
            return -0.3 if self.w.moving(prop) else -0.01        # one more thing hopping about
        return 0.45 if self.asleep(prop) else 0.0

    def context(self, player=None):
        if self.phase != "on":
            return []
        if player is None:
            return ["It is the Hour of the Old Things: everything in the inn has one eye open and the lighter things are hopping about."]
        if self.is_hider(player):
            return ["You have one eye open, like all the old things, and can hop along slowly without being noticed."] if player.pid in self.awake \
                else ["You have not opened your eye yet, and everything else has."]
        return ["You can bow to an old thing and it will glance towards a hider."]
