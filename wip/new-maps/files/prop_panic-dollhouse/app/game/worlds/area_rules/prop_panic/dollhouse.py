"""Playtime: the Doll's House's twist.

The Little One giggles, claps, and leans in over the house.  Four times in
twenty-eight seconds a ring and a shadow show where the hand is coming down;
three seconds later it does, and closes on up to three things: real props
(the live ones) and any hider in the ring.  It carries them out through the
open front and puts them down in some other room, where they do not belong.
A seeker in the ring is flicked out of the way.

So a hider has a choice of its own: get out of the ring, or sit tight and be
taken somewhere else -- and, once in the air, press E to wriggle free over
whatever is below.  The hand is ticklish: three pops from the seekers and it
lets go of all it has, there and then (and no pop at it is a wrong guess).
The real things it has moved stay moved, which is some cover: a ham in the
bathroom may well be a ham.
"""
from __future__ import annotations

import math

from ...prop_twists import BODY_BOX, Twist, flat, r2, ray_at, register

GOES = 4
SHOW = 3.2                 # the ring and the shadow, before the hand is down
CARRY = 3.4                # closing, out, over, in again, opening
GO = 7.0                   # from one ring to the next
RING = 8.5
TALL = 9.0                 # how far over the floor it feels about
MOST = 3                   # how many things a hand holds
PEOPLE = 2                 # ... of them people
POPS = 3                   # how many pops tickle it into letting go
HAND = (16.0, 11.0, 17.0)
FRESH = 20.0               # a find this long after it was put down is the hand's doing
SURVIVED = 30.0
PALM = ((-2.4, 0.0, 0.8), (2.4, 0.0, 0.6), (0.0, 0.0, -2.2))


def along(path, u):
    """The point ``u`` (0 to 1) of the way along a path, by length."""
    legs = [math.dist(a, b) for a, b in zip(path, path[1:])]
    left = max(0.0, min(1.0, u)) * sum(legs)
    for a, b, leg in zip(path, path[1:], legs):
        if left <= leg:
            f = left / leg if leg > 1e-6 else 1.0
            return [a[i] + (b[i] - a[i]) * f for i in range(3)]
        left -= leg
    return list(path[-1])


@register
class Hand(Twist):
    kind = "hand"
    every = (48.0, 62.0)
    first = (24.0, 32.0)
    warning = 5.0
    length = GOES * GO
    stat = "pp_hand"
    award = ("Lost Property Officer", "found %d hiders the hand had moved")
    welcome = ("Playtime: when the Little One leans in, a ring shows where the hand is coming down. Hiders: get out of it, or "
               "sit tight and be carried off to another room (E wriggles free). Seekers: three pops tickle the hand and it lets go.")
    knows = ("At playtime a giant hand comes down where a ring shows, picks up what is in it, hiders too, and puts it down in "
             "another room; it flicks seekers away, and three pops at it make it let go.")
    leads = {"hand": ["see what the hand put down", "check where it dropped them", "something new in there"]}
    lead_names = {"hand": "delivery by hand"}
    tests = (("the hand moves things from room to room", lambda c: c["things"] > 0,
              lambda c: "%d goes, %d things, %d hiders (%d wriggled free), %d seekers flicked, %d times nothing, %d times tickled" % (
                  c["grabs"], c["things"], c["riders"], c["wriggled"], c["flicked"], c["empty"], c["tickled"])),
             ("a hider in the ring gets out of it or takes the ride", lambda c: c["dodged"] + c["riders"] > 0,
              lambda c: "%d got out, %d taken" % (c["dodged"], c["riders"])))

    # ------------------------------------------------------------- the place
    def setup(self, area, extra, points):
        self.places = [dict(p) for p in extra.get("hand") or []]
        self.little = list(extra.get("little") or area["centre"])
        self.go_now = None                         # the go it is in the middle of
        self.was = ""                              # where it had a go last
        self.put = {}                              # pid -> when the hand put them down
        self.rode = {}                             # pid -> the same, until the ride is survived
        self.fresh = ("", 0.0)                     # the room it last put things down in, and when
        self.owed = []                             # things it could not put down yet, and where they might go

    def front(self):
        """The open front of the house, along z."""
        return self.little[2] - 134.0

    def inside(self, place, point, pad=0.0):
        x0, x1, z0, z1 = place["r"]
        return x0 - pad <= point[0] <= x1 + pad and z0 - pad <= point[2] <= z1 + pad and \
            place["y"] - 1.0 <= point[1] <= place["y"] + TALL

    # -------------------------------------------------------------- the clock
    def on(self, props, moment):
        self.start(0, moment)
        return {"goes": GOES}

    def run(self, props, dt, moment):
        go = self.go_now
        if go is None:
            return
        t = moment - go["at"]
        if go["stage"] == "show" and t >= SHOW:
            self.grab(go)
        elif go["stage"] == "ride" and t >= SHOW + CARRY:
            self.down(go)
        if t >= GO and go["n"] + 1 < GOES:
            self.start(go["n"] + 1, moment)

    def off(self, props, moment):
        go = self.go_now
        if go is not None and go["stage"] == "ride":
            self.down(go)
        self.go_now = None

    def tick(self, props, dt, moment):
        if self.owed:
            owed, self.owed = self.owed, []
            for entry, spots in owed:
                self.settle(entry, spots)
        for pid, at in list(self.rode.items()):
            if moment - at < SURVIVED:
                continue
            self.rode.pop(pid)
            prop = self.player(pid)
            if prop is not None and self.is_hider(prop):
                self.badge(prop, "pp_hand_ride")
                self.count("survived")

    # ---------------------------------------------------------------- a go
    def start(self, n, moment):
        """Pick somewhere, and show it."""
        best = []
        hiders = self.hiders()
        for place in self.places:
            if place["n"] == self.was:
                continue
            here = [p for p in hiders if self.inside(place, p.pos, 6.0) and not self.carried(p)]
            real = [e for e in self.live() if not e.get("held") and self.inside(place, e["p"], 4.0)]
            weight = (1.0 if real else 0.2) + 1.6 * min(2, len(here))
            best.append((weight, place, here, real))
        if not best:
            return
        roll = self.rng.random() * sum(w for w, _, _, _ in best)
        for weight, place, here, real in best:
            roll -= weight
            if roll <= 0.0:
                break
        x0, x1, z0, z1 = place["r"]
        at = [self.rng.uniform(x0, x1), place["y"], self.rng.uniform(z0, z1)]
        wanted = [p.pos for p in here] * 2 + [e["p"] for e in real]
        if wanted:
            near = self.rng.choice(wanted)
            at[0] = max(x0, min(x1, near[0] + self.rng.uniform(-3.0, 3.0)))
            at[2] = max(z0, min(z1, near[2] + self.rng.uniform(-3.0, 3.0)))
        others = [p for p in self.places if p["n"] != place["n"]]
        to = self.rng.choice(others)
        x0, x1, z0, z1 = to["r"]
        end = [self.rng.uniform(x0, x1), to["y"], self.rng.uniform(z0, z1)]
        self.was = place["n"]
        self.go_now = {"n": n, "at": moment, "stage": "show", "place": place, "to": to, "a": at, "b": end,
                       "via": self.way(at, place, end, to), "who": [], "what": [], "in": set(), "pops": 0}
        self.say("reach", **self.news(self.go_now, 0.0))
        self.refresh()

    def news(self, go, late):
        """What a client needs to draw a go from its start to its end."""
        return {"n": go["n"] + 1, "of": GOES, "a": r2(go["a"]), "b": r2(go["b"]), "r": RING, "show": SHOW, "carry": CARRY,
                "via": [r2(p) for p in go["via"]], "room": go["place"]["n"], "to": go["to"]["n"], "late": round(late, 2)}

    def way(self, a, pa, b, pb):
        """The fist's way from one place to another: up, out, across in front
        of their chest, in, and down."""
        def out(p, place):
            if place["in"] == "front":
                return [p[0], p[1] + 5.5, self.front() + 14.0]
            return [p[0], p[1] + 24.0, p[2]]
        oa, ob = out(a, pa), out(b, pb)
        over = [(oa[0] + ob[0]) / 2.0, max(oa[1], ob[1]) + 8.0, self.little[2] - 66.0]
        return [[a[0], a[1] + 4.0, a[2]], oa, over, ob, [b[0], b[1] + 4.0, b[2]]]

    def grab(self, go):
        """The hand closes."""
        go["stage"] = "ride"
        self.count("grabs")
        ring = go["a"]
        people = [p for p in self.hiders() if self.in_ring(go, p.pos) and not self.carried(p)]
        people.sort(key=lambda p: flat(p.pos, ring))
        for pid in go["in"] - {p.pid for p in people}:
            if self.player(pid) is not None:
                self.count("dodged")
        real = sorted((e for e in self.live() if not e.get("held") and self.in_ring(go, e["p"])), key=lambda e: flat(e["p"], ring))
        people = people[:PEOPLE]
        real = real[:MOST - len(people)]
        for seeker in self.seekers():
            if self.in_ring(go, seeker.pos):
                self.flick(seeker, ring, go["place"])
        held = []
        for k, prop in enumerate(people):
            off = PALM[k]
            end = self.landing(go, self.size(prop), held)
            held.append(end)
            path = [list(prop.pos)] + [[p[i] + off[i] for i in range(3)] for p in go["via"]] + [end]
            self.carry(prop, path, CARRY, self.landed)
            go["who"].append(prop.pid)
            self.count("riders")
            self.score(prop, 4)
            self.refresh(prop)
        for k, entry in enumerate(real):
            size = self.w.kinds[entry["k"]]["size"]
            end = self.landing(go, size, held)
            held.append(end)
            self.lift(entry)
            go["what"].append((entry, end))
            self.count("things")
        if not people and not real:
            self.count("empty")
        self.say("grab", who=go["who"], what=[[e["i"], e["k"], e["q"]] for e, _ in go["what"]])

    def in_ring(self, go, point):
        return flat(point, go["a"]) < RING and go["a"][1] - 2.0 < point[1] < go["a"][1] + TALL

    def landing(self, go, size, taken):
        """Somewhere near where it is going to set a thing down."""
        b = go["b"]
        for reach in (3.0, 5.0, 7.0, 9.0):
            for _ in range(8):
                a = self.rng.random() * math.tau
                d = self.rng.uniform(0.0, reach)
                spot = self.clear_spot([b[0] + math.sin(a) * d, b[1], b[2] + math.cos(a) * d], size, reach=0.1)
                if spot is not None and abs(spot[1] - b[1]) < 3.0 and all(flat(spot, t) > 3.4 for t in taken):
                    return spot
        return self.clear_spot(b, BODY_BOX, reach=12.0) or list(b)

    def down(self, go):
        """The hand opens."""
        go["stage"] = "done"
        moved = bool(go["who"])
        for entry, end in go["what"]:
            size = self.w.kinds[entry["k"]]["size"]
            if self.settle(entry, (end, self.landing(go, size, []), self.clear_spot(go["b"], BODY_BOX, reach=14.0))):
                moved = True
        if moved:
            self.fresh = (go["to"]["n"], self.now)
            self.lead(go["b"], 4.0)
            self.event("pp_hand_drop", None, where=go["to"]["n"])
        self.say("drop", p=r2(go["b"]), some=moved)

    def settle(self, entry, spots):
        """Stand a thing at the first of ``spots`` that will have it, or
        where it came from; if somebody is in the way everywhere, it is owed
        (:meth:`tick`)."""
        spots = [s for s in spots if s is not None] + [entry["p"]]
        for spot in spots:
            if self.put_down(entry, spot, self.rng.randrange(4)):
                return True
        self.owed.append((entry, spots))
        return False

    def palm(self, go, t):
        """Where the middle of the hand is, ``t`` seconds into a go; None
        while it is not down here."""
        if go["stage"] == "show" and t > SHOW * 0.7:
            return [go["a"][0], go["a"][1] + 8.4, go["a"][2]]
        return along(go["via"], (t - SHOW) / CARRY) if go["stage"] == "ride" else None

    def shot(self, seeker, origin, direction, reach):
        """It is ticklish."""
        go = self.go_now
        at = self.palm(go, self.now - go["at"]) if go is not None else None
        if at is None:
            return None
        far = ray_at(origin, direction, [at[0], at[1] - HAND[1] / 2.0, at[2]], HAND)
        if far is None or far > reach:
            return None
        go["pops"] += 1
        over = go["pops"] >= POPS
        self.say("tickled", p=r2(at), n=go["pops"], of=POPS, over=over)
        if over:
            self.let_go(go, at)
            self.score(seeker, 5)
        return far

    def let_go(self, go, at):
        """Everything falls out of it, there and then."""
        go["stage"] = "done"
        self.count("tickled")
        for pid in go["who"]:
            prop = self.player(pid)
            if prop is not None and self.carried(prop):
                self.drop(prop)
        for entry, _ in go["what"]:
            size = self.w.kinds[entry["k"]]["size"]
            self.settle(entry, (self.clear_spot(at, size, reach=9.0), self.clear_spot(at, BODY_BOX, reach=18.0)))
        if go["who"]:
            self.lead(at, 3.0)

    def drop(self, prop):
        """A rider falls from where they are."""
        here = list(prop.pos)
        self.carry(prop, [here, [here[0], here[1] - 0.05, here[2]]], 0.1, self.landed)

    def landed(self, prop):
        """A hider the hand has let go of."""
        self.put[prop.pid] = self.rode[prop.pid] = self.now
        self.refresh(prop)

    def flick(self, seeker, ring, place):
        dx, dz = seeker.pos[0] - ring[0], seeker.pos[2] - ring[2]
        d = math.hypot(dx, dz) or 1.0
        out = 20.0 if place["in"] == "front" else 0.0      # (a room has one way out)
        self.fling(seeker, (dx / d * 15.0, 21.0, dz / d * 11.0 + out))
        self.tell(seeker, "flicked")
        self.count("flicked")

    # ------------------------------------------------------------- the people
    def wants(self, player):
        go = self.go_now
        if go is None or go["stage"] != "ride" or player.pid not in go["who"] or not self.carried(player):
            return ""
        t = self.now - go["at"] - SHOW
        return "wriggle free" if 0.7 < t < CARRY - 0.4 else ""

    def act(self, player, message):
        self.go_now["who"].remove(player.pid)
        self.count("wriggled")
        self.say("wriggle", id=player.pid, p=r2(player.pos))
        self.drop(player)

    def found(self, prop, seeker):
        self.rode.pop(prop.pid, None)

    def left(self, player):
        self.put.pop(player.pid, None)
        self.rode.pop(player.pid, None)

    def credit(self, prop, moment):
        return moment - self.put.get(prop.pid, -1e9) < FRESH

    # ------------------------------------------------------------ the clients
    def hud(self):
        go = self.go_now
        if go is None:
            return {}
        return {"n": go["n"] + 1, "of": GOES, "room": go["place"]["n"], "to": go["to"]["n"] if go["stage"] == "done" else ""}

    def me(self, player):
        go = self.go_now
        if go is None:
            return {}
        if self.carried(player):
            return {"ride": 1}
        if go["stage"] == "show" and self.in_ring(go, player.pos):
            return {"ring": 1}
        return {}

    def join(self, player):
        go = self.go_now
        if go is not None and go["stage"] != "done":
            self.tell(player, "reach", **self.news(go, self.now - go["at"]))

    # --------------------------------------------------------------- the bots
    def bot_flee(self, brain):
        """A seeker gets out from under it."""
        go, p = self.go_now, brain.p
        if go is None or go["stage"] != "show" or self.is_hider(p) or not self.in_ring(go, p.pos):
            return None
        if not self.wits(brain, "ring%d" % go["n"], 0.35):
            return None
        return self.beside(go, p.pos)

    def beside(self, go, pos):
        """Out of the ring, the short way, but still in the room."""
        a = go["a"]
        dx, dz = pos[0] - a[0], pos[2] - a[2]
        d = math.hypot(dx, dz) or 1.0
        for turn in (0.0, 0.7, -0.7, 1.5, -1.5, 2.4, -2.4, 3.1):
            s, c = math.sin(turn), math.cos(turn)
            ux, uz = (dx * c - dz * s) / d, (dx * s + dz * c) / d
            spot = self.clear_spot([a[0] + ux * (RING + 3.0), a[1], a[2] + uz * (RING + 3.0)], BODY_BOX, reach=2.0)
            if spot is not None and abs(spot[1] - a[1]) < 3.0:
                return spot
        return None

    def bot_job(self, brain, mind, moment):
        """A hider in the ring gets out of it, or -- with a seeker about, or
        for the fun of it -- takes the ride."""
        go, p = self.go_now, brain.p
        if go is None or go["stage"] != "show" or not self.in_ring(go, p.pos):
            return False
        what = "go%d" % go["n"]
        if self.once(brain, what):
            go["in"].add(p.pid)
            chased = any(math.dist(s.pos, p.pos) < 26.0 for s in self.seekers())
            ride = brain.rng.random() < (0.8 if chased else 0.35)
            mind["hand_ride"] = (go["at"], ride)
            if ride:
                self.doing(brain, "sitting tight: the hand can have it")
                self.callout(brain, ["free ride", "taxi!", "pick me pick me", "going up"], "ride", chance=0.5)
            elif self.wits(brain, what):
                self.relocate(brain, ok=lambda h: flat(h, go["a"]) > RING + 2.0 and abs(h[1] - p.pos[1]) < 5.0, within=60.0,
                              doing="getting out from under the hand")
        held = mind.get("hand_ride")
        return bool(held and held[0] == go["at"] and held[1])

    def bot_look(self, brain, point, name):
        """Where did it put things down?  Look there next."""
        room, at = self.fresh
        return 70.0 if room and name == room and self.now - at < 30.0 else 0.0

    def bot_seek(self, brain, mind, moment):
        """Somebody is getting away in it: pop it till it lets go."""
        go, p = self.go_now, brain.p
        if go is None or go["stage"] != "ride" or not go["who"]:
            return False
        at = self.palm(go, moment - go["at"])
        if math.dist(at, p.pos) > 85.0 or not self.wits(brain, "pop%d" % go["n"], 0.4):
            return False
        if moment >= mind.get("hand_pop", 0.0):
            mind["hand_pop"] = moment + brain.rng.uniform(0.4, 0.8)
            lo = [at[i] - HAND[i] / 2.0 for i in range(3)]
            hi = [at[i] + HAND[i] / 2.0 for i in range(3)]
            if self.w._sees_box(self.aim(p)[0], lo, hi):
                self.doing(brain, "popping the giant hand so that it lets go of somebody")
                self.w._bot_aim_fire(brain, lo, hi)
        return True

    def bot_suspect(self, prop):
        """Something that has just turned up where such things are not kept."""
        if self.now - self.put.get(prop.pid, -1e9) > 14.0:
            return 0.0
        room = self.room_at(prop.pos)
        return 0.14 if room is not None and self.wearing(prop) not in room["kinds"] else 0.05

    def context(self, player=None):
        go = self.go_now
        if go is None:
            return []
        if player is not None:
            return ["the giant hand is carrying you through the air right now"] if self.carried(player) else []
        return ["A toddler's giant hand is reaching into %s to pick things up." % go["place"]["n"]] if go["stage"] == "show" else []
