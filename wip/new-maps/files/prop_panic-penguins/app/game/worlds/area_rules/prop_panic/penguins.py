"""The huddle: Penguin Station Zero's twist.

Fourteen penguins live on the station, each with a name, a hat and a beat of
its own.  They are real (they block a popper's shot, and popping one is no
way to treat a colleague), and there is nothing they like better than
something that does not move.  A hider who has stayed on one spot for some
twenty seconds gets a visitor; a few seconds later a second; once three are
stood round it that is a huddle, and the hider is shown up for as long as
they stay.  Moving on loses them.  A hop or a taunt sends them running, and
buys the hider some peace.

About once a minute the feeding bell goes, and for twenty-five seconds every
penguin on the station is out looking: faster, from further off, at anything
that has been still for six.

And the seekers can use them.  There is a bucket of fish in most rooms: take
one, throw it, and the nearest penguins come running to where it lands --
and, having eaten it, to whoever is hiding within a few steps of it.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from ...prop_twists import Twist, flat, r2, ray_at, register

STROLL, TROT, RUN = 4.6, 9.0, 14.0             # units a second: about their business, curious, in a hurry
STILL, STILL_BELL = 20.0, 6.0                  # this long on one spot and a hider is worth a look
SPOT = 3.5                                     # how far a hider must go for it to be another spot
REACH, REACH_BELL = 70.0, 130.0                # how far off a penguin takes an interest
CROWD, CROWD_BELL = 4, 5                       # how many come
NEXT, NEXT_BELL = 3.5, 0.5                     # seconds between one setting off and the next
HUDDLE = 3                                     # this many round it is a huddle
STAY, PEACE = 9.0, 24.0                        # how long they look; how long they then leave it be
SHOO = 16.0                                    # how far a taunt or a hop carries
BUCKET, THROW, FISH_LASTS, SMELL = 6.0, 42.0, 9.0, 9.0
OUT = 12.0                                     # a popped one goes off in a huff for this long
IDLE, CURIOUS, HUDDLED, SCARED, CROSS, FED = range(6)      # what the clients are told they are up to


@register
class Huddle(Twist):
    kind = "huddle"
    every, warning, length = (44.0, 58.0), 6.0, 25.0
    first = 26.0
    stat = "pp_huddle"
    award = ("Penguin Whisperer", "found %d hiders by the penguins round them")
    welcome = ("The penguins are real, and nosy: stay on one spot too long and they huddle round you for all to see. "
               "Shuffle along now and then; hop or taunt to scare them off. Seekers: throw them a fish.")
    knows = ("Real penguins huddle round any hider who stays on one spot for about twenty seconds (six while the "
             "feeding bell rings) and show it up; a taunt or a hop scares them off, and a seeker can throw a fish to "
             "call them to a place.")
    leads = {"huddle": ["follow the penguins", "the penguins have got one", "theyre all staring at something"],
             "curious": ["that penguin is onto something", "where is that penguin off to"]}
    lead_names = {"huddle": "huddle of penguins", "curious": "curious penguin"}
    tests = (
        ("the penguins huddle round somebody", lambda c: c["huddles"] > 0,
         lambda c: "%d huddles, %d shown up, %d found that way" % (c["huddles"], c["shown"], c["credited"])),
        ("hiders shake penguins off", lambda c: c["shaken"] > 0,
         lambda c: "%d shaken off, %d scared" % (c["shaken"], c["scared"])),
        ("seekers throw fish", lambda c: c["fish"] > 0,
         lambda c: "%d fish, %d sniffed somebody out, %d penguins popped by mistake" % (c["fish"], c["sniffed"], c["popped"])),
    )

    # ------------------------------------------------------------- the round
    def setup(self, area, extra, points):
        staff = extra.get("flock") or [{"n": "Gerald", "p": list(area["centre"]), "r": 40.0}]
        self.flock: List[Dict[str, Any]] = []
        for i, who in enumerate(staff):
            self.flock.append(dict(self.walker(who["p"], STROLL), id=i, name=who["n"], home=list(who["p"]), beat=float(who["r"]),
                                   tall=3.7 * float(who.get("s", 1.0)), pid=0, fish=None, wait=0.0, out=0.0, scared=0.0, cross=0, calm=0.0))
        self.spots: Dict[int, Dict[str, Any]] = {}            # hider -> the spot it is on, and since when
        self.crowds: Dict[int, Dict[str, Any]] = {}           # hider -> who is coming to look at it
        self.peace: Dict[int, float] = {}                     # hider -> left alone until
        self.fishes: List[Dict[str, Any]] = []
        self.hungry: Dict[int, float] = {}                    # seeker -> no more fish before
        self.errands: List[Any] = []                          # walks still to be worked out, one a tick
        self.look_at = 0.0

    def on_live(self, moment):
        self.spots.clear()
        for k, g in enumerate(self.flock):
            g["wait"] = moment + 0.4 * k

    def left(self, player):
        self._forget(player.pid)
        self.hungry.pop(player.pid, None)

    def found(self, prop, seeker):
        crowd = [g for g in self.flock if g["pid"] == prop.pid]
        self._forget(prop.pid)
        for g in crowd:                                       # the show is over
            g["wait"] = self.now + self.rng.uniform(1.0, 3.0)

    def _forget(self, pid):
        self.spots.pop(pid, None)
        self.crowds.pop(pid, None)
        self.peace.pop(pid, None)
        for g in self.flock:
            if g["pid"] == pid:
                self._free(g, self.now + 1.0)

    @staticmethod
    def _free(g, wait):
        g.update(pid=0, fish=None, path=[], wait=wait)

    # ------------------------------------------------------------- the bell
    def warn(self, props, moment):
        return {"p": r2(self.extra.get("bell") or self.area["centre"])}

    def on(self, props, moment):
        for g in self.flock:                                  # ears up
            if not g["pid"] and not g["path"]:
                g["wait"] = moment + self.rng.uniform(0.0, 1.5)
        return {}

    def off(self, props, moment):
        for pid in [pid for pid, crowd in self.crowds.items() if not crowd["since"]]:
            self._lose(pid, moment, 6.0)

    # ------------------------------------------------------------- every tick
    def tick(self, props, dt, moment):
        if moment >= self.look_at:
            self.look_at = moment + 0.5
            self._notice(props, moment)
            self._fish(props, moment)
        if self.errands:                                      # one way worked out a tick, never fourteen
            g, to = self.errands.pop(0)
            self.send(g, to)
            if len(g["path"]) > 1:                            # (the floor there, not the top of the table)
                g["path"][-1] = [to[0], g["path"][-2][1], to[2]]
        for g in self.flock:
            self._walk(g, dt, moment)

    def _walk(self, g, dt, moment):
        if g["out"] > moment:
            return
        if g["out"]:                                          # back from its huff, at home
            g.update(out=0.0, p=list(g["home"]), path=[], pid=0, fish=None, wait=moment + 1.0)
        hurry = g["scared"] > moment or g["cross"] or g["fish"] is not None
        speed = RUN if hurry or (g["pid"] and self.phase == "on") else TROT if g["pid"] else STROLL
        if self.step(g, dt, speed):
            return
        if g["cross"]:
            self._scold(g, moment)
        elif g["pid"]:
            prop = self.player(g["pid"])
            if prop is not None:
                g["yaw"] = math.atan2(prop.pos[0] - g["p"][0], prop.pos[2] - g["p"][2])
        elif g["fish"] is None and moment > g["wait"] and not any(e[0] is g for e in self.errands):
            g["wait"] = moment + self.rng.uniform(4.0, 10.0)
            g["fed"] = 0.0
            self.errands.append((g, self.roam(g["home"], g["beat"])))

    # ------------------------------------------------------------- being looked at
    def _notice(self, props, moment):
        """Twice a second: who has been on one spot too long, who is coming,
        who has got there, who has seen enough."""
        bell = self.phase == "on"
        limit, reach, most, gap = (STILL_BELL, REACH_BELL, CROWD_BELL, NEXT_BELL) if bell else (STILL, REACH, CROWD, NEXT)
        for prop in props:
            pid, at = prop.pid, self.spots.get(prop.pid)
            if at is None or flat(at["p"], prop.pos) > SPOT or abs(at["p"][1] - prop.pos[1]) > 2.6:
                self.spots[pid] = {"p": list(prop.pos), "since": moment}
                if at is not None:
                    self._lose(pid, moment, 7.0, prop)
                continue
            if pid in self.crowds and prop.pos[1] - at["p"][1] > 1.3:
                self._scare(prop, moment)                     # a hop, right in their faces
                continue
            if moment - at["since"] < limit or self.peace.get(pid, 0.0) > moment:
                continue
            crowd = self.crowds.get(pid)
            if crowd is None:
                if len(self.crowds) >= (4 if bell else 3):
                    continue
                crowd = self.crowds[pid] = {"since": 0.0, "next": moment, "until": 0.0, "told": 0.0}
            coming = [g for g in self.flock if g["pid"] == pid]
            if len(coming) < most and moment >= crowd["next"] and not crowd["since"]:
                crowd["next"] = moment + gap
                near = [g for g in self.flock if self._idle(g, moment) and self._off(g, prop.pos) < reach]
                if near:
                    self._go_and_look(min(near, key=lambda g: self._off(g, prop.pos)), prop)
                elif not coming:
                    self.crowds.pop(pid, None)                # nobody about
                    continue
            there = sum(1 for g in coming if self._there(g, prop))
            if there == 2 and not crowd["since"] and not crowd["told"]:
                crowd["told"] = moment
                self.lead(prop.pos, 6.0, "curious")
            if there >= HUDDLE and not crowd["since"]:
                crowd.update(since=moment, until=moment + STAY, told=0.0)
                self.count("huddles")
                self.event("pp_huddle", prop, what=self.place_name(prop.pos))
                self.say("huddle", id=pid, p=r2(prop.pos), w=[g["id"] for g in coming])
            if crowd["since"]:
                if moment > crowd["until"]:                   # they have seen it now
                    self._lose(pid, moment, PEACE)
                    self.spots[pid]["since"] = moment
                elif there >= HUDDLE and moment - crowd["told"] >= 1.0:
                    crowd["told"] = moment
                    self.show_up(prop, 1.8)

    def _idle(self, g, moment):
        return not g["pid"] and g["fish"] is None and not g["cross"] and g["out"] <= moment and g["scared"] <= moment and g["calm"] <= moment

    @staticmethod
    def _off(g, point):
        """How far off, a storey counting for a good deal more than its height."""
        return flat(g["p"], point) + 2.5 * max(0.0, abs(g["p"][1] - point[1]) - 3.0)

    def _ring(self, prop):
        w, _, d = self.size(prop)
        return max(w, d) / 2.0 + 1.9

    def _there(self, g, prop):
        return not g["path"] and flat(g["p"], prop.pos) < self._ring(prop) + 2.6 and abs(g["p"][1] - prop.pos[1]) < 6.0

    def _go_and_look(self, g, prop):
        """Round the thing, on the side it comes from, where there is room."""
        taken = [o["seat"] for o in self.flock if o["pid"] == prop.pid and o.get("seat")]
        r, came = self._ring(prop), math.atan2(g["p"][0] - prop.pos[0], g["p"][2] - prop.pos[2])
        best, worst = None, -1e9
        for k in range(8):
            a = came + k * math.tau / 8.0
            x, z = prop.pos[0] + math.sin(a) * r, prop.pos[2] + math.cos(a) * r
            room = min([math.hypot(x - t[0], z - t[2]) for t in taken] or [9.0])
            value = min(room, 3.4) * 2.0 - abs(math.sin((a - came) / 2.0))
            if value > worst:
                best, worst = [x, prop.pos[1], z], value
        spot = self.clear_spot(best, (1.4, 3.0, 1.4), 3.0) or best
        g.update(pid=prop.pid, fish=None, seat=spot, path=[])
        self.errands.append((g, spot))

    def _lose(self, pid, moment, peace, prop=None):
        """They lose interest in it (it has gone, or they have seen it)."""
        crowd = self.crowds.pop(pid, None)
        mine = [g for g in self.flock if g["pid"] == pid]
        self.errands = [e for e in self.errands if e[0]["pid"] != pid]
        for g in mine:
            self._free(g, moment + self.rng.uniform(0.8, 3.0))
            g["calm"] = moment + 2.0
        if crowd is None:
            return
        self.peace[pid] = moment + peace
        if prop is not None and mine:                         # it got away from them
            self.count("shaken", len(mine))
            self.badge(prop, "pp_shoo", len(mine))
            self.say("lost", id=pid, n=len(mine))

    def _scare(self, prop, moment):
        """A hop or a noise: every penguin near enough is off."""
        mine = [g for g in self.flock if g["pid"] == prop.pid or (self._idle(g, moment) and self._off(g, prop.pos) < SHOO * 0.6)]
        if not any(g["pid"] == prop.pid for g in mine):
            return 0
        self.errands = [e for e in self.errands if e[0]["pid"] != prop.pid]
        for g in mine:
            self._free(g, moment + 3.0)
            g["scared"] = moment + 2.6
            a = math.atan2(g["p"][0] - prop.pos[0], g["p"][2] - prop.pos[2]) + self.rng.uniform(-0.6, 0.6)
            away = [g["p"][0] + math.sin(a) * 24.0, g["p"][1], g["p"][2] + math.cos(a) * 24.0]
            self.errands.append((g, self.roam(away, 10.0)))
        self.crowds.pop(prop.pid, None)
        self.peace[prop.pid] = moment + PEACE * 0.6
        self.count("shaken", len(mine))
        self.count("scared", len(mine))
        self.badge(prop, "pp_shoo", len(mine))
        self.say("shoo", id=prop.pid, p=r2(prop.pos), n=len(mine))
        return len(mine)

    def taunted(self, prop, worth):
        if any(g["pid"] == prop.pid and flat(g["p"], prop.pos) < SHOO for g in self.flock):
            worth += min(3, self._scare(prop, self.now))
        return worth

    # ------------------------------------------------------------- the fish
    def _bucket(self, player):
        """Is there a bucket of fish to hand?  (Or somebody being one: they
        come with a fish in, like any other.)"""
        key = self.key("fish_bucket")
        for p in self.extra.get("buckets") or []:
            if flat(p, player.pos) < BUCKET and abs(p[1] - player.pos[1]) < 5.0:
                return True
        return any(self.wearing(h) == key and flat(h.pos, player.pos) < BUCKET and abs(h.pos[1] - player.pos[1]) < 5.0 for h in self.hiders())

    def wants(self, player):
        if self.is_hider(player):
            return ""
        if self.has(player) == "fish":
            return "throw the fish"
        if self.hungry.get(player.pid, 0.0) < self.now and self._bucket(player):
            return "take a fish"
        return ""

    def act(self, player, message):
        if self.has(player) == "fish":
            self.throw(player, self.look_point(player, THROW))
        else:
            self.give(player, "fish")
            self.refresh(player)

    def throw(self, player, point):
        spot = self.clear_spot(point, (0.8, 0.8, 0.8), 6.0) or list(point)
        self.give(player)
        self.hungry[player.pid] = self.now + 10.0
        self.fishes.append({"p": spot, "at": self.now + 0.9, "until": self.now + FISH_LASTS, "by": player.pid, "called": False, "seen": False})
        self.count("fish")
        eye = [player.pos[0], player.pos[1] + 4.0, player.pos[2]]
        self.say("fish", a=r2(eye), p=r2(spot), by=player.pid)
        self.event("pp_fish", player, what=self.place_name(spot))

    def _fish(self, props, moment):
        for fish in list(self.fishes):
            if moment > fish["until"]:
                self.fishes.remove(fish)
                for g in self.flock:
                    if g["fish"] is fish:
                        self._free(g, moment + 1.0)
                continue
            if moment < fish["at"]:
                continue
            if not fish["called"]:                            # it lands, and the word goes round
                fish["called"] = True
                near = sorted((g for g in self.flock if g["fish"] is None and not g["cross"] and g["out"] <= moment
                               and not (self.crowds.get(g["pid"]) or {}).get("since")), key=lambda g: self._off(g, fish["p"]))
                for k, g in enumerate([g for g in near if self._off(g, fish["p"]) < 90.0][:5]):
                    a = k * math.tau / 5.0
                    g.update(pid=0, fish=fish, path=[], scared=0.0)
                    self.errands.append((g, [fish["p"][0] + math.sin(a) * 1.7, fish["p"][1], fish["p"][2] + math.cos(a) * 1.7]))
                continue
            here = [g for g in self.flock if g["fish"] is fish and not g["path"] and flat(g["p"], fish["p"]) < 5.0]
            if len(here) < 2 or fish["seen"]:
                continue
            fish["seen"] = True                               # fed; and now, what is *that*?
            hider = self.nearest(fish["p"], [p for p in props if abs(p.pos[1] - fish["p"][1]) < 5.0], SMELL)
            fish["until"] = moment + 1.2
            if hider is None or hider.pid in self.crowds:
                continue
            self.count("sniffed")
            self.crowds[hider.pid] = {"since": 0.0, "next": moment, "until": 0.0, "told": 0.0}
            self.peace.pop(hider.pid, None)
            self.spots[hider.pid] = {"p": list(hider.pos), "since": moment - STILL}
            for g in self.flock:
                if g["fish"] is fish:
                    self._go_and_look(g, hider)
            self.say("sniffed", id=hider.pid, by=fish["by"])

    # ------------------------------------------------------------- popping one
    def shot(self, seeker, origin, direction, reach):
        now, hit, best = self.now, None, reach
        for g in self.flock:
            if g["out"] > now:
                continue
            at = ray_at(origin, direction, g["p"], (1.7, g["tall"] * 0.94, 1.5))
            if at is not None and 0.0 <= at < best:
                hit, best = g, at
        if hit is None:
            return None
        self._pop(hit, seeker, now)
        return best

    def _pop(self, g, seeker, moment):
        self.count("popped")
        self.hurt(seeker, 6, "a penguin")
        self.event("pp_wrong_penguin", seeker, who=g["name"], what=self.place_name(g["p"]))
        self.say("popped", i=g["id"], p=r2(g["p"]), by=seeker.pid)
        self._free(g, moment)
        g["out"] = moment + OUT
        for o in sorted(self.flock, key=lambda o: flat(o["p"], g["p"]))[:4]:
            if o is not g and o["out"] <= moment and flat(o["p"], g["p"]) < 26.0 and not o["pid"]:
                o.update(cross=seeker.pid, calm=moment + 9.0, fish=None, path=[])

    def _scold(self, g, moment):
        """Popped a friend, did you?"""
        who = self.player(g["cross"])
        if who is None or moment > g["calm"] or self._off(g, who.pos) > 45.0:
            g["cross"] = 0
            self._free(g, moment + 1.0)
        elif flat(g["p"], who.pos) > 5.0:
            if not any(e[0] is g for e in self.errands):
                a = math.atan2(g["p"][0] - who.pos[0], g["p"][2] - who.pos[2])
                self.errands.append((g, [who.pos[0] + math.sin(a) * 3.2, who.pos[1], who.pos[2] + math.cos(a) * 3.2]))
        else:
            g["yaw"] = math.atan2(who.pos[0] - g["p"][0], who.pos[2] - g["p"][2])

    # ------------------------------------------------------------- what people are told
    def snapshot(self):
        now, rows = self.now, []
        for g in self.flock:
            if g["out"] > now:
                continue
            mode = CROSS if g["cross"] else SCARED if g["scared"] > now else FED if g["fish"] is not None else IDLE
            if g["pid"]:
                mode = HUDDLED if (self.crowds.get(g["pid"]) or {}).get("since") else CURIOUS
            rows.append([g["id"]] + r2(g["p"]) + [round(g["yaw"], 2), mode])
        return {"p": rows}

    def hud(self):
        return {"n": sum(1 for c in self.crowds.values() if c["since"])}

    def me(self, player):
        if not self.is_hider(player):
            return {"f": 1} if self.has(player) == "fish" else {}
        out: Dict[str, Any] = {}
        who = [g["id"] for g in self.flock if g["pid"] == player.pid]
        if who:
            out["w"] = who
            if (self.crowds.get(player.pid) or {}).get("since"):
                out["h"] = 1
        else:
            at = self.spots.get(player.pid)
            left = max((STILL_BELL if self.phase == "on" else STILL) - (self.now - at["since"]), self.peace.get(player.pid, 0.0) - self.now) if at else 99.0
            if left < 8.0:
                out["s"] = max(0, int(math.ceil(left)))
        return out

    def context(self, player=None):
        lines = []
        for pid, crowd in self.crowds.items():
            prop = self.player(pid)
            if prop is not None and crowd["since"]:
                lines.append("The penguins are huddled round something in %s." % self.place_name(prop.pos))
        return lines[:2]

    # ------------------------------------------------------------- the bots
    def _danger(self, p, within):
        return self.nearest(p.pos, self.seekers(), within) is not None

    def bot_job(self, brain, mind, moment):
        """A hider with its wits about it is off before they gather -- or,
        with nobody in earshot, tells them where to go."""
        p = brain.p
        if not mind.get("hidden") or moment < mind.get("pgn_next", 0.0):
            return False
        mine = [g for g in self.flock if g["pid"] == p.pid]
        near = sum(1 for g in mine if self._there(g, p))
        go = str(int(moment // 45.0))
        if near >= 2 and not self._danger(p, 24.0) and self.wits(brain, "shoo" + go, 0.5) and moment >= float(p.extra.get("taunt_at", 0.0)):
            mind["pgn_next"] = moment + 6.0
            self.doing(brain, "telling the penguins to go and look at something else")
            self.w._taunt(p)
            return True
        at = self.spots.get(p.pid)
        limit = STILL_BELL if self.phase == "on" else STILL
        uneasy = bool(mine) or (at is not None and moment - at["since"] > limit - 3.0 and self.peace.get(p.pid, 0.0) < moment + 3.0)
        if not uneasy or not self.wits(brain, "shuffle" + go, 0.3) or (self._danger(p, 20.0) and not mine):
            return False
        mind["pgn_next"] = moment + 9.0
        return self.relocate(brain, ok=lambda h: flat(h, p.pos) > SPOT + 2.0 and abs(h[1] - p.pos[1]) < 7.0, within=46.0,
                             doing="shuffling along before the penguins make a scene")

    def bot_seek(self, brain, mind, moment):
        """A seeker takes a fish when a bucket is to hand, and throws it at
        whatever it would most like a second opinion on."""
        p = brain.p
        if self.has(p) == "fish":
            at = self._worth_a_fish(brain, mind)
            if at is not None and moment > mind.get("pgn_throw", 0.0):
                self.throw(p, at)
                self.doing(brain, "throwing the penguins a fish")
                mind["pgn_watch"] = moment + 7.0
                self.callout(brain, ["fish out, watch them", "go on penguins, find", "dinner time"], "pgn_fish", chance=0.5, every=45.0)
                return True
            return False
        if moment < mind.get("pgn_watch", 0.0) and self.fishes:
            brain.waypoints = []                              # stand and see where they go
            brain.look_yaw = math.atan2(self.fishes[-1]["p"][0] - p.pos[0], self.fishes[-1]["p"][2] - p.pos[2])
            self.doing(brain, "watching where the penguins go")
            return not any(c["since"] for c in self.crowds.values())
        if self.hungry.get(p.pid, 0.0) > moment or moment < mind.get("pgn_next", 0.0) or brain.target is not None:
            return False
        buckets = [b for b in self.extra.get("buckets") or [] if flat(b, p.pos) < 16.0 and abs(b[1] - p.pos[1]) < 4.0]
        if not buckets or not self.wits(brain, "fish" + str(int(moment // 30.0)), 0.35):
            return False
        to = min(buckets, key=lambda b: flat(b, p.pos))
        if flat(to, p.pos) > BUCKET - 1.5 and moment < mind.setdefault("pgn_give_up", moment + 6.0):
            return self.go(brain, to, "fetching the penguins a fish", near=BUCKET - 1.5, fast=False)
        mind.pop("pgn_give_up", None)
        mind["pgn_next"] = moment + 20.0
        if self.wants(p) == "take a fish":
            self.act(p, {})
            mind["pgn_throw"] = moment + self.rng.uniform(1.5, 4.0)
        return False

    def _worth_a_fish(self, brain, mind):
        """Where a noise came from, or the busiest heap of things in sight."""
        p = brain.p
        lead = mind.get("lead")
        if lead and 5.0 < flat(lead["p"], p.pos) < 34.0 and abs(lead["p"][1] - p.pos[1]) < 5.0:
            return lead["p"]
        near = [e["p"] for e in self.props_near(p.pos, 26.0) if flat(e["p"], p.pos) > 7.0 and abs(e["p"][1] - p.pos[1]) < 4.0]
        if len(near) < 4:
            return None
        return max((brain.rng.choice(near) for _ in range(4)), key=lambda q: sum(1 for o in near if flat(o, q) < 7.0))

    def bot_look(self, brain, point, name):
        near = sum(1 for g in self.flock if g["pid"] and flat(g["p"], point) < 16.0 and abs(g["p"][1] - point[1]) < 5.0)
        return 45.0 * min(near, 3)

    def bot_suspect(self, prop):
        there = sum(1 for g in self.flock if g["pid"] == prop.pid and self._there(g, prop))
        return 0.55 if (self.crowds.get(prop.pid) or {}).get("since") else 0.14 * there

    def bot_urgent(self, brain):
        return self.has(brain.p) == "fish"
