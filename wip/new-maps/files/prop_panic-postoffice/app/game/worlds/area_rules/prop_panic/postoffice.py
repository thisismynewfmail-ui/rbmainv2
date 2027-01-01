"""The delivery: the Dead Letter Office's twist.

Every so often the great stamp winds itself up.  Everybody hears it; nobody
knows who it is for.  Then it comes down, and one hider (two, once the night
has got going) is DELIVER TO: somewhere else.  Their own side see who it is.
The other side are told only the address.

There in time and they are signed for: points, a decoy, a fresh pair of legs.
Not there in time and they are RETURNED TO SENDER: shown to everybody where
they stand.  And a parcel can be handed on -- press E beside another hider,
and it is their problem.

How long they have is how far it is: the address is a room a fair walk off,
and the walk is measured along the corridors before the stamp comes down.
"""
from __future__ import annotations

import math

from ...prop_twists import Twist, flat, r2, register

ROAD = (58.0, 185.0)       # how far off an address may be, as the corridors run
AIR = (34.0, 130.0)        # and as the pigeon flies (the cheap look first)
PACE = 12.5                # how much of it somebody covers in a second, doors and stairs and all
GRACE = 7.0                # and the time it takes to read a label
LEAST, MOST = 15.0, 30.0
LATE = 5.0                 # how long a late one is shown to everybody
WORTH = 15                 # what a delivery is worth
WARMTH = 7.0               # how long after it a find still counts as the post's doing
PAIR_FROM = 4              # so many hiders left, and the stamp comes down twice
REACH = 5.0                # an arm's length, to hand a parcel on
TRIES = 14
STEP = 7.0                 # how far apart the letters of the paper trail lie


@register
class Deliver(Twist):
    kind = "deliver"
    every, first = (34.0, 46.0), (18.0, 26.0)
    warning, length = 6.0, 24.0
    award = ("Return to Sender", "found %d hiders out for delivery")
    welcome = ("Now and then the great stamp comes down on a hider, who must get to the room on its label in time "
               "or be shown to everybody. Seekers are told only the address: be there first. A hider can hand its "
               "parcel on to another with E.")
    knows = ("The great stamp sends a hider to another room against the clock; the seekers hear only the address, and "
             "a late parcel is returned to sender and lit up.")
    leads = {"deliver": ["parcel on the move", "camp the address", "somebody is being delivered",
                         "ill sign for it"]}
    lead_names = {"deliver": "late parcel"}
    tests = (
        ("the great stamp sends hiders out", lambda c: c["stamped"] > 0,
         lambda c: "%d stamped, %d handed on" % (c["stamped"], c["handed"])),
        ("some are delivered", lambda c: c["delivered"] > 0,
         lambda c: "%d delivered, %.0f seconds to spare on average" % (
             c["delivered"], c["spare"] / float(max(1, c["delivered"])))),
        ("and some are returned, or caught on the way", lambda c: c["returned"] + c["caught"] > 0,
         lambda c: "%d returned, %d caught on the way" % (c["returned"], c["caught"])),
    )

    # =============================================================== a round
    def setup(self, area, extra, points):
        self.out = []              # what is on its way: {pid, room, path, state}; state 0 out, 1 done, 2 lost
        self.due = []              # what the stamp is winding up for (nobody is told)
        self.warm = {}             # pid -> until when finding them is the post's doing
        self.used = []             # the addresses it has had lately
        self.last = []             # and the hiders

    def carrying(self, player):
        """The parcel somebody is, if they are one and still on their way."""
        for parcel in self.out:
            if parcel["pid"] == player.pid and not parcel["state"]:
                return parcel
        return None

    def road(self, a, b):
        """The way from ``a`` to ``b`` along the floors, and how long it is."""
        walker = self.walker(a, 1.0)
        self.send(walker, b)
        path = [list(a)] + walker["path"]
        return path, sum(math.dist(p, q) for p, q in zip(path, path[1:]))

    # =============================================================== the stamp
    def warn(self, props, moment):
        """It winds up.  It has somebody in mind: whoever has sat still the
        longest, as a rule, and hardly ever the same one twice."""
        n = 2 if len(props) >= PAIR_FROM and self.last else 1
        fresh = [p for p in props if p.pid not in self.last] or list(props)
        ranked = sorted(fresh, key=lambda p: -min(self.still_for(p), 60.0) - self.rng.uniform(0.0, 45.0))
        self.due = [{"pid": p.pid, "room": None, "path": [], "tries": 0, "all": 0.0} for p in ranked[:n]]
        return {}

    def warned(self, props, dt, moment):
        for parcel in self.due:                # (one road a tick: they take some working out)
            if parcel["room"] is None and parcel["tries"] < TRIES:
                self.address(parcel)
                return

    def address(self, parcel):
        """Find a parcel somewhere to go: a room that is a walk away, not one
        of the last few, and not where the other one is going."""
        prop = self.player(parcel["pid"])
        if prop is None:
            parcel["tries"] = TRIES
            return
        here = self.room_at(prop.pos)
        taken = self.used[-6:] + [p["room"]["name"] for p in self.due if p["room"]]
        for loose in (False, True):
            rooms = [r for r in self.rooms if r["stop"] and r is not here and (loose or r["name"] not in taken) and
                     (loose or AIR[0] < math.dist(r["stop"], prop.pos) < AIR[1])]
            if rooms:
                break
        else:
            parcel["tries"] = TRIES
            return
        room = self.rng.choice(rooms)
        path, length = self.road(prop.pos, room["stop"])
        parcel["tries"] += 1
        if (len(path) > 2 and ROAD[0] <= length <= ROAD[1]) or parcel["tries"] >= TRIES:
            parcel.update(room=room, path=path, all=length)

    def on(self, props, moment):
        self.out = []
        for parcel in self.due:
            while parcel["room"] is None and parcel["tries"] < TRIES:
                self.address(parcel)
            if parcel["room"] is not None and self.player(parcel["pid"]) is not None:
                self.out.append({"pid": parcel["pid"], "room": parcel["room"], "path": parcel["path"],
                                 "all": parcel["all"], "state": 0, "hands": 0})
        self.due = []
        if not self.out:                       # everybody it had in mind has been found already
            self.stop()
            return {"out": []}
        time = max(min(MOST, max(LEAST, GRACE + p["all"] / PACE)) for p in self.out)
        self.lasts(time)
        for parcel in self.out:
            prop, name = self.player(parcel["pid"]), parcel["room"]["name"]
            self.used.append(name)
            self.warm[prop.pid] = moment + time + WARMTH
            self.count("stamped")
            self.label(prop, parcel)
            self.event("pp_stamped", prop, what=name)
            self.lead(parcel["room"]["stop"], 3.0, "deliver")
        self.last = [p["pid"] for p in self.out]
        return {"out": self.list()}

    def label(self, prop, parcel, giver=""):
        """Tell somebody they have been posted, and lay them a trail."""
        trail, since = [], 0.0
        for a, c in zip(parcel["path"], parcel["path"][1:]):
            since += math.dist(a, c)
            if since >= STEP:
                since = 0.0
                trail.append(r2(c, 1))
        trail.append(r2(parcel["room"]["stop"], 1))
        self.tell(prop, "stamped", to=parcel["room"]["name"], path=trail, **({"from": giver} if giver else {}))
        self.refresh(prop)

    def list(self):
        return [[p["room"]["name"], r2(p["room"]["stop"]), p["state"]] for p in self.out]

    # =============================================================== on its way
    def run(self, props, dt, moment):
        for parcel in self.out:
            if parcel["state"]:
                continue
            prop = self.player(parcel["pid"])
            if prop is None:
                parcel["state"] = 2
            elif self.room_at(prop.pos) is parcel["room"]:
                self.sign_for(parcel, prop, moment)
        if all(p["state"] for p in self.out):
            self.stop()

    def sign_for(self, parcel, prop, moment):
        parcel["state"] = 1
        self.warm[prop.pid] = moment + WARMTH
        self.count("delivered")
        self.count("spare", int(self.left_of_it))
        self.score(prop, WORTH, "pp_delivered")
        prop.extra["decoys"] = int(prop.extra.get("decoys", 0)) + 1
        prop.extra["scurry_at"] = 0.0
        self.say("delivered", id=prop.pid, p=r2(prop.pos), to=parcel["room"]["name"], n=WORTH)
        self.event("pp_delivered", prop, what=parcel["room"]["name"])
        self.refresh(prop)
        self.refresh()
        if prop.brain is not None:             # a bot does not wait about for a receipt
            room = parcel["room"]
            self.relocate(prop.brain, ok=lambda h: self.room_at(h) is not room, within=60.0,
                          doing="finding somewhere else to be undeliverable")

    def off(self, props, moment):
        for parcel in self.out:
            prop = self.player(parcel["pid"])
            if parcel["state"] or prop is None:
                continue
            parcel["state"] = 2
            self.count("returned")
            self.show_up(prop, LATE)
            where = self.place_name(prop.pos)
            self.say("returned", id=prop.pid, p=r2(prop.pos), at=where)
            self.event("pp_returned", prop, what=where)

    # =============================================================== the people
    def found(self, prop, seeker):
        parcel = self.carrying(prop)
        if parcel is not None:
            parcel["state"] = 2
            self.count("caught")

    def left(self, player):
        self.warm.pop(player.pid, None)

    def credit(self, prop, moment):
        return self.warm.get(prop.pid, 0.0) > moment

    def taunted(self, prop, worth):
        """Cheek from a parcel in transit is worth double."""
        return worth * 2 if self.carrying(prop) else worth

    def near_mate(self, player):
        """Another hider within arm's reach who is not a parcel already."""
        mates = [p for p in self.hiders() if p.pid != player.pid and self.carrying(p) is None and
                 flat(p.pos, player.pos) < REACH and abs(p.pos[1] - player.pos[1]) < 4.0]
        return self.nearest(player.pos, mates)

    def wants(self, player):
        if self.phase != "on" or not self.is_hider(player):
            return ""
        parcel = self.carrying(player)
        if parcel is None or parcel["hands"] >= 2:
            return ""
        mate = self.near_mate(player)
        return "hand your parcel on to %s" % mate.username if mate is not None else ""

    def act(self, player, message):
        parcel, mate = self.carrying(player), self.near_mate(player)
        if parcel is None or mate is None:
            return
        parcel["pid"] = mate.pid
        parcel["hands"] += 1
        parcel["path"], _ = self.road(mate.pos, parcel["room"]["stop"])
        self.warm[mate.pid] = self.now + self.left_of_it + WARMTH
        self.warm.pop(player.pid, None)
        self.count("handed")
        self.tell(player, "handed", id=player.pid)
        self.label(mate, parcel, giver=player.username)

    # =============================================================== what they are told
    def hud(self):
        return {"out": self.list()} if self.phase == "on" else {"out": []}

    def me(self, player):
        if self.phase != "on" or not self.is_hider(player):
            return {}
        parcel = self.carrying(player)
        if parcel is not None:
            return {"to": parcel["room"]["name"], "p": r2(parcel["room"]["stop"])}
        for parcel in self.out:
            if not parcel["state"]:
                return {"mate": parcel["pid"], "for_": parcel["room"]["name"]}
        return {}

    def context(self, player=None):
        if self.phase == "warn":
            return ["the great stamp is winding itself up"]
        if self.phase != "on":
            return []
        mine = self.carrying(player) if player is not None else None
        if mine is not None:
            return ["it has been stamped and must get to %s in %d seconds" % (mine["room"]["name"], self.left_of_it)]
        return ["a parcel is out for delivery to %s" % p["room"]["name"] for p in self.out if not p["state"]]

    # =============================================================== the bots
    def bot_job(self, brain, mind, moment):
        """A stamped one goes, if it has the nerve; one that has not sits
        tight and hopes nobody reads the label.  Either will hand the thing
        to a neighbour if there is one."""
        prop = brain.p
        parcel = self.carrying(prop) if self.phase == "on" else None
        if parcel is None:
            return False
        if self.once(brain, "pass") and self.wants(prop) and brain.rng.random() < 0.25 + 0.5 * brain.t("chaos", 0.1):
            self.act(prop, {})
            self.doing(brain, "handing its parcel to somebody else")
            return True
        if not self.wits(brain, "go", 0.62):
            self.doing(brain, "sitting tight and hoping nobody reads the label")
            return False
        self.callout(brain, ["delivering myself", "im a parcel now", "first class or bust"], "stamped", 0.5, 40.0)
        return self.go(brain, parcel["room"]["stop"], "delivering itself to %s" % parcel["room"]["name"], near=2.0)

    def waiting_for(self, brain):
        """The address a seeking bot has taken it on itself to watch."""
        going = [p for p in self.out if not p["state"]]
        if self.phase != "on" or not going or not self.wits(brain, "camp", 0.15):
            return None
        return going[brain.p.pid % len(going)]

    def bot_seek(self, brain, mind, moment):
        """One or two of them go and stand where it has to arrive."""
        parcel = self.waiting_for(brain)
        if parcel is None or mind.get("lead") is not None or self.w._bot_suspect(brain, mind, moment):
            return False
        stop, name = parcel["room"]["stop"], parcel["room"]["name"]
        if flat(brain.p.pos, stop) > 190.0:
            return False
        if self.go(brain, stop, "off to %s to sign for a parcel" % name, near=7.0, fast=False):
            return True
        brain.waypoints = []
        self.doing(brain, "waiting in %s for a parcel" % name)
        self.w._bot_look_about(brain, mind, moment, stop)
        self.w._bot_guess(brain, mind, moment, brain.p.pos)
        return True

    def bot_urgent(self, brain):
        return self.waiting_for(brain) is not None

    def bot_look(self, brain, point, name):
        if self.phase != "on":
            return 0.0
        return 110.0 if any(not p["state"] and math.dist(p["room"]["stop"], point) < 22.0 for p in self.out) else 0.0

    def bot_suspect(self, prop):
        return 0.15 if self.phase == "on" and self.carrying(prop) is not None and self.still_for(prop) < 0.5 else 0.0
