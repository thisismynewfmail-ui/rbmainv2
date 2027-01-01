"""The huddle: Penguin Station Zero's twist.

A dozen penguins wander the station.  A hider who keeps still too long has
the nearest of them waddle over and huddle round it; once three are there
it is shown up for as long as they stay.  Moving off breaks the huddle, and
a taunt sends them running.
"""
from __future__ import annotations

import math

from ...prop_twists import Twist, flat, r2, register

PENGUINS = 12
WADDLE, RUN = 5.0, 11.0
STILL = 14.0               # a hider this long still is worth a look
REACH = 45.0               # how far off a penguin notices
CROWD = 4                  # how many come
BORED = 9.0                # how long they stay
REST = 25.0                # and how long they then leave that hider alone
SHOO = 14.0


@register
class Huddle(Twist):
    kind = "huddle"
    every = None                                   # always about: everything is in tick
    stat = "pp_huddle"
    award = ("Penguin Whisperer", "found %d hiders by their huddle")
    welcome = ("The penguins are curious: keep still too long and they huddle round you for everyone "
               "to see. Move now and then, or taunt to scare them off.")
    knows = "Penguins huddle round any hider who has kept still too long, and show it up."
    leads = {"huddle": ["follow the penguins", "theyre round something", "penguins got one"]}
    lead_names = {"huddle": "huddle of penguins"}
    tests = (("the penguins huddle round somebody", lambda c: c["huddles"] > 0,
              lambda c: "%d huddles, %d shown up, %d shooed off" % (c["huddles"], c["shown"], c["shooed"])),)

    def setup(self, area, extra, points):
        home = extra.get("rookery") or area["centre"]
        self.flock = [dict(self.walker(self.roam(home, 30.0), WADDLE), id=i, round=0, wait=0.0, a=0.0)
                      for i in range(PENGUINS)]
        self.crowds = {}                           # pid -> {"since": when three were there, or 0}
        self.rest = {}                             # pid -> not again before
        self.scares = []

    def tick(self, props, dt, moment):
        for prop in props:
            if prop.pid not in self.crowds and self.still_for(prop) > STILL and \
                    self.rest.get(prop.pid, 0.0) < moment and len(self.crowds) < 2:
                self.gather(prop)
        for pid, crowd in list(self.crowds.items()):
            prop = self.player(pid)
            mine = [g for g in self.flock if g["round"] == pid]
            if prop is None or self.still_for(prop) < 1.0 or not mine or \
                    (crowd["since"] and moment > crowd["since"] + BORED):
                self.scatter(pid, moment)
                continue
            there = sum(1 for g in mine if flat(g["p"], prop.pos) < 5.0)
            if there >= 3 and not crowd["since"]:
                crowd["since"] = moment
                self.count("huddles")
                self.event("pp_huddle", prop, what=self.place_name(prop.pos))
                self.say("huddle", id=pid, p=r2(prop.pos))
            if crowd["since"]:
                self.show_up(prop, 2.0)            # again and again: it shows while they stay
        for g in self.flock:
            if self.step(g, dt, RUN if g["round"] or g["wait"] < 0.0 else None):
                continue
            if g["round"]:                         # there: face the one in the middle
                prop = self.player(g["round"])
                if prop is not None:
                    g["yaw"] = math.atan2(prop.pos[0] - g["p"][0], prop.pos[2] - g["p"][2])
            elif g["wait"] <= 0.0:
                g["wait"] = moment + self.rng.uniform(2.0, 8.0)
            elif moment > g["wait"]:
                g["wait"] = 0.0
                self.send(g, self.roam(g["p"], 40.0))

    def gather(self, prop):
        near = sorted((g for g in self.flock if not g["round"]), key=lambda g: flat(g["p"], prop.pos))
        near = [g for g in near if flat(g["p"], prop.pos) < REACH][:CROWD]
        if len(near) < 3:
            return
        self.crowds[prop.pid] = {"since": 0.0}
        for i, g in enumerate(near):
            a = i * math.tau / len(near)
            g["round"] = prop.pid
            self.send(g, [prop.pos[0] + math.sin(a) * 3.0, prop.pos[1], prop.pos[2] + math.cos(a) * 3.0])

    def scatter(self, pid, moment):
        self.crowds.pop(pid, None)
        self.rest[pid] = moment + REST
        for g in self.flock:
            if g["round"] == pid:
                g["round"], g["wait"] = 0, -1.0
                self.send(g, self.roam(g["p"], 30.0))

    def taunted(self, prop, worth):
        if any(g["round"] == prop.pid and flat(g["p"], prop.pos) < SHOO for g in self.flock):
            self.count("shooed")
            self.scatter(prop.pid, self.now)
        return worth

    # ---- what the clients draw: [id, x, y, z, yaw, huddling]
    def snapshot(self):
        return {"p": [[g["id"]] + r2(g["p"]) + [round(g["yaw"], 2), 1 if g["round"] else 0]
                      for g in self.flock]}

    def me(self, player):
        if not self.is_hider(player):
            return {}
        left = STILL - self.still_for(player)
        return {"still": max(0, int(left))} if left < 6.0 else {}

    # ---- the bots
    def bot_job(self, brain, mind, moment):
        """A hider with its wits about it shuffles along before they notice."""
        p = brain.p
        if not mind.get("hidden") or self.still_for(p) < STILL - 3.0 or not self.wits(brain, str(int(moment // 60))):
            return False
        return self.relocate(brain, ok=lambda h: flat(h, p.pos) > 8.0, within=40.0,
                             doing="shuffling along before the penguins notice")

    def bot_suspect(self, prop):
        return 0.5 if (self.crowds.get(prop.pid) or {}).get("since") else 0.0
