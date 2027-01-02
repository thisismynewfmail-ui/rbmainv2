"""The rules the Clay House brings: a golem walks round the house, and whoever
runs by it is picked up and carried off; it has bricked a door up, too."""
from __future__ import annotations

from ...whodunit_twists import Trail, Twist, Walker, register

SPEED = 11.0
REACH = 7.0                                # how near it runs somebody down
CARRY = 3.0                                # seconds in its arms


@register
class Golem(Twist):
    kind = "MYTWIST"
    title = "the golem is walking"
    every, lasts, warns = (36.0, 50.0), 22.0, 5.0
    badge = "wd_MYTWIST"
    tests = (("the golem takes hold of a runner", lambda c: c.get("MYPLACE_grabs", 0) >= 1,
              lambda c: c.get("MYPLACE_grabs", 0)),)

    def setup(self, area, extra, points):
        self.trail = Trail(points.get("walk") or [])
        self.golem = None
        self.held = None                   # (pid, until)
        self.shut = []

    def warn(self, moment):
        # which door it will be: worked out once, so that no room is cut off
        self.shut = self.pick_solids("doors", 1)

    def on(self, moment):
        self.solids(self.shut, True)
        self.golem = Walker(1, self.trail.nodes[0], speed=SPEED, width=5.0, height=12.0, depth=4.0, turn=2.5)

    def run(self, playing, dt, moment):
        g = self.golem
        if g.step(dt):                     # at the end of its way: towards whoever is nearest
            prey = self.nearest(g.pos)
            g.send(self.trail.way(g.pos, prey.pos) if prey is not None else [])
        if self.held is not None:
            p = self.player(self.held[0])
            if p is not None and moment < self.held[1]:
                self.carry(p, [g.pos[0], g.pos[1] + 7.0, g.pos[2]])
                self.show_knife(p)
                return
            self.put_down()
        for p in playing:
            if self.running(p) and self.near(p, g.pos, REACH, 8.0):
                self.held = (p.pid, moment + CARRY)
                self.count("MYPLACE_grabs")
                self.say("grab", id=p.pid, where=self.place(p.pos))
                self.event("wd_MYPLACE_grab", p)
                break

    def put_down(self):
        p = self.player(self.held[0]) if self.held is not None else None
        self.held = None
        if p is not None:
            self.let_go(p)

    def off(self, moment):
        self.put_down()
        self.golem = None
        self.solids("doors", False)

    def snapshot(self):                    # -> data(tw) in the script, twenty times a second
        return {"g": self.golem.row(1 if self.held else 0)} if self.golem is not None else None

    def hud(self):                         # -> state(tw) and hud(tw), once a second
        return {"held": self.held[0]} if self.held is not None else {}

    def move_scale(self, player):          # the bots have the sense to walk when it is near
        if self.golem is not None and player.brain is not None and \
                self.near(player, self.golem.pos, 26.0, 10.0) and player.pid % 4:
            return 0.45
        return None

    def flee(self, brain, role):
        if self.golem is not None and self.near(brain.p, self.golem.pos, 12.0, 10.0):
            away = max(self.trail.nodes, key=lambda q: (q[0] - self.golem.pos[0]) ** 2 + (q[2] - self.golem.pos[2]) ** 2)
            return away, "keeping clear of the golem"
        return None
