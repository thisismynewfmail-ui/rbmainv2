"""The security sweep: Jetway Terminal's twist (and the two smaller things
its rules do, the walkways and the arches).

**The sweep.**  The tannoy asks for belongings to be ready; seven seconds
later a tall green curtain of X-rays starts from one edge of the place and
goes through every wall, floor and aeroplane in it to the other, in about
twenty-four seconds -- and, some of the time, comes back.  A hider it passes
is shown up as the person they are for a few seconds, unless the X-ray
cannot see into them: because they are made of *metal*, or because they are
behind *lead* (the rooms in ``extra["lead"]``, the operators' own booth
first).  So a hider with the warning in their ears looks for something metal
to be -- and then has to be that in a room where it may not belong, while
every seeker in the building takes a second look at anything made of metal.

**The walkways** (``extra["belts"]``) do what walkways do: walk with one and
you fly, walk against it and you get nowhere.

**The arches** at security (``extra["arches"]``) beep when something made of
metal goes through one by itself.

Where the curtain is depends on nothing but the clock, so the client
(static/js/worlds/prop_panic/airport.js) works it out from the same numbers.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Set

from ...prop_twists import Twist, flat, r2, register

ACROSS = 24.0              # seconds from edge to edge
REST = 2.0                 # ... and before it comes back
BACK = 0.4                 # how often it does
SHOWN = 4.5                # seconds of everybody seeing your bones
WARY = 22.0                # how long after it a seeker looks twice at metal
WITH, AGAINST = 1.55, 0.6  # walking along a walkway, and the other way
BEEP_AGAIN = 6.0           # an arch leaves somebody alone this long
SIDES = {(0, 1): "the west", (0, -1): "the east", (2, 1): "the runway", (2, -1): "the road"}


@register
class XRay(Twist):
    kind = "xray"
    every = (44.0, 58.0)
    first = (24.0, 32.0)
    warning = 7.0
    length = ACROSS
    stat = "pp_xray"
    award = ("Head of Security", "found %d by their bones")
    welcome = ("When security sweeps the terminal, a green curtain of X-rays goes through every wall in it: be "
               "something made of metal before it gets to you, or get behind lead.")
    knows = ("The X-ray shows up any hider it passes, unless they are disguised as something metal or are in one of "
             "the lead-lined rooms.")
    leads = {"xray": ["bones over there", "xray got one", "saw a skeleton"],
             "beep": ["the arch beeped", "somebody at security", "beep beep"]}
    lead_names = {"xray": "skeleton", "beep": "beeping arch"}
    tests = (
        ("the X-ray shows somebody up", lambda c: c["bones"] > 0,
         lambda c: "%d shown up, %d came out solid, %d behind lead, %d goes" % (
             c["bones"], c["solid"], c["lead"], c["goes"])),
        ("hiders get through it by being metal", lambda c: c["solid"] > 0,
         lambda c: "%d solid, %d changed in time, %d went for the lead" % (c["solid"], c["dressed"], c["ran"])),
    )

    # =============================================================== the round
    def setup(self, area: Dict[str, Any], extra: Dict[str, Any], points: Dict[str, Any]) -> None:
        cx, _, cz = area["centre"]
        hx, hz = area.get("half") or (190.0, 160.0)
        self.edges = {0: (cx - hx - 4.0, cx + hx + 4.0), 2: (cz - hz - 4.0, cz + hz + 4.0)}
        self.lead_rooms: List[Dict[str, Any]] = list(extra.get("lead") or [])
        self.belts: List[Dict[str, Any]] = list(extra.get("belts") or [])
        self.arches: List[List[float]] = list(extra.get("arches") or [])
        self.run_data: Dict[str, Any] = {}
        self.started = 0.0
        self.side: Dict[int, int] = {}            # pid -> which side of the curtain they were on
        self.scanned: Set[int] = set()            # ... who it has been through on this pass
        self.leg = 0
        self.caught = self.came_out = 0
        self.turned: Dict[int, float] = {}        # pid -> when they became something metal for it
        self.over = -1e9
        self.beeped: Dict[int, float] = {}
        self.scales: Dict[int, float] = {}
        # the hiding places with something metal to be beside them
        self.metal_spots = {i for i, h in enumerate(self.w.hides)
                            if any(self.is_metal(e["k"]) and abs(e["p"][1] - h[1]) < 2.0
                                   for e in self.props_near(h, 15.0))}

    # =============================================================== the curtain
    def curtain(self, moment: float) -> Optional[float]:
        """Where it is now along its axis, or None between passes."""
        d = self.run_data
        if not d:
            return None
        u = (moment - self.started) / ACROSS
        if 0.0 <= u <= 1.0:
            return d["a"] + (d["b"] - d["a"]) * u
        u = (moment - self.started - ACROSS - REST) / ACROSS
        if d["back"] and 0.0 <= u <= 1.0:
            return d["b"] + (d["a"] - d["b"]) * u
        return None

    def reaches(self, point, moment: float) -> float:
        """Seconds until it gets to a point (a big number: it will not)."""
        d = self.run_data
        if not d:
            return 1e9
        if self.phase == "warn":
            return self.left_of_it + abs(point[d["axis"]] - d["a"]) / abs(d["b"] - d["a"]) * ACROSS
        f = (point[d["axis"]] - d["a"]) / (d["b"] - d["a"])
        for due in (self.started + f * ACROSS, self.started + ACROSS + REST + (1.0 - f) * ACROSS if d["back"] else 0.0):
            if due > moment:
                return due - moment
        return 1e9

    def behind_lead(self, point) -> bool:
        for r in self.lead_rooms:
            x0, x1, z0, z1 = r["r"]
            if x0 <= point[0] <= x1 and z0 <= point[2] <= z1 and r["y"][0] <= point[1] <= r["y"][1]:
                return True
        return False

    def safe(self, prop) -> bool:
        return self.is_metal(prop) or self.behind_lead(prop.pos)

    def warn(self, props, moment: float) -> Dict[str, Any]:
        axis = 0 if self.rng.random() < 0.72 else 2
        a, b = self.edges[axis]
        if self.rng.random() < 0.5:
            a, b = b, a
        self.run_data = {"axis": axis, "a": round(a, 2), "b": round(b, 2), "back": int(self.rng.random() < BACK)}
        self.caught = self.came_out = 0
        self.side, self.scanned, self.leg = {}, set(), 0
        self.turned = {}
        return dict(self.run_data, across=ACROSS, rest=REST, side=SIDES[(axis, 1 if b > a else -1)])

    def on(self, props, moment: float) -> None:
        self.started = moment
        self.lasts(ACROSS + ((REST + ACROSS) if self.run_data["back"] else 0.0))

    def run(self, props, dt: float, moment: float) -> None:
        at = self.curtain(moment)
        leg = 1 if moment - self.started > ACROSS else 0
        if leg != self.leg:
            self.leg = leg
            self.side, self.scanned = {}, set()
        if at is None:
            return
        axis = self.run_data["axis"]
        for prop in props:
            side = 1 if prop.pos[axis] >= at else -1
            was = self.side.get(prop.pid, side)
            self.side[prop.pid] = side
            # (somebody carried or put across the place did not go through it)
            if side != was and prop.pid not in self.scanned and abs(prop.pos[axis] - at) < 9.0:
                self.scanned.add(prop.pid)
                self.scan(prop)

    def scan(self, prop) -> None:
        """It goes through somebody."""
        if self.behind_lead(prop.pos):
            self.count("lead")
            self.tell(prop, "through", how="lead")
        elif self.is_metal(prop):
            self.count("solid")
            self.came_out += 1
            self.score(prop, 4, "pp_xray_metal")
            self.tell(prop, "through", how="metal")
        else:
            self.count("bones")
            self.caught += 1
            self.show_up(prop, SHOWN)
            self.say("bones", id=prop.pid, p=r2(prop.pos), secs=SHOWN)
            self.event("pp_xray_caught", prop, what=self.place_name(prop.pos))

    def off(self, props, moment: float) -> None:
        self.over = moment
        self.run_data = {}
        self.say("swept", bones=self.caught, solid=self.came_out)

    # =============================================================== the smaller things
    def tick(self, props, dt: float, moment: float) -> None:
        for prop in props:
            if not self.is_metal(prop) or self.beeped.get(prop.pid, 0.0) > moment:
                continue
            for i, arch in enumerate(self.arches):
                if abs(prop.pos[0] - arch[0]) < 3.2 and abs(prop.pos[2] - arch[2]) < 1.4 and \
                        abs(prop.pos[1] - arch[1]) < 4.0:
                    self.beeped[prop.pid] = moment + BEEP_AGAIN
                    self.count("beeps")
                    self.say("beep", i=i, p=r2(arch))
                    self.lead(arch, 5.0, "beep")
                    self.event("pp_xray_beep", prop, what="security")
                    break

    def belt_at(self, point) -> Optional[Dict[str, Any]]:
        for belt in self.belts:
            x0, x1, z0, z1 = belt["r"]
            if x0 <= point[0] <= x1 and z0 <= point[2] <= z1 and abs(point[1] - belt["y"]) < 1.6:
                return belt
        return None

    def move_scale(self, player) -> Optional[float]:
        belt = self.belt_at(player.pos)
        scale = 1.0
        if belt is not None:
            along = player.vel[0] * belt["v"][0] + player.vel[2] * belt["v"][1]
            scale = WITH if along > 1.0 else AGAINST if along < -1.0 else self.scales.get(player.pid, WITH)
        if self.scales.get(player.pid, 1.0) != scale:
            self.scales[player.pid] = scale
            if player.brain is None:
                self.refresh(player)
        return scale

    def changed(self, prop, key: str, was: str) -> None:
        if self.phase != "idle" and self.is_metal(key) and not self.is_metal(was or key):
            self.turned[prop.pid] = self.now

    def left(self, player) -> None:
        for book in (self.side, self.turned, self.beeped, self.scales):
            book.pop(player.pid, None)

    def context(self, player=None) -> List[str]:
        if player is None or not self.is_hider(player):
            return []
        return ["you are made of metal: the X-ray cannot see into you" if self.is_metal(player) else
                "you are not made of metal: the X-ray would show you up"]

    # =============================================================== the bots
    def bot_job(self, brain, mind: Dict[str, Any], moment: float) -> bool:
        """A hider who keeps its head becomes something metal before the
        curtain gets to it; if there is nothing metal about, it makes for
        lead, or for a hiding place with something metal beside it."""
        p = brain.p
        if self.phase == "idle":
            return False
        due = self.reaches(p.pos, moment)
        if due > 60.0 or self.safe(p) or not self.wits(brain, "sweep"):
            return False
        if mind.get("lead_at") is not None:
            return self.to_lead(brain, mind, mind["lead_at"])
        if self.once(brain, "sweep%d" % self.leg):
            if self.dress(brain, self.is_metal, within=20.0, doing="turning into something metal"):
                self.count("dressed")
                self.callout(brain, ["be metal", "find something metal", "xray coming"], "xray", chance=0.35)
                return True
            best, best_d = None, max(0.0, due - 1.5) * 12.0
            for r in self.lead_rooms:
                d = flat(r["stop"], p.pos) * 1.35 + abs(r["stop"][1] - p.pos[1]) * 2.0
                if d < best_d:
                    best, best_d = r, d
            if best is not None:
                mind["lead_at"] = list(best["stop"])
                self.count("ran")
                return self.to_lead(brain, mind, mind["lead_at"])
            reach = max(0.0, due - 2.0) * 10.0
            if reach > 12.0 and self.metal_spots:
                good = [self.w.hides[i] for i in self.metal_spots]
                if self.relocate(brain, ok=lambda h: any(flat(h, g) < 0.1 and abs(h[1] - g[1]) < 0.1 for g in good),
                                 within=reach, doing="looking for something metal to be"):
                    self.count("moved")
        return False

    def to_lead(self, brain, mind: Dict[str, Any], stop) -> bool:
        if self.go(brain, stop, "getting behind the lead", near=2.6):
            return True
        mind["lead_at"] = None
        mind["hidden"] = False
        if mind.get("spot") is not None:
            self.w._drop_claims(brain.p.pid)
            mind["spot"] = None
        brain.waypoints = []
        self.doing(brain, "behind the lead, waiting for it to pass")
        return True

    def bot_dress(self, brain, key: str) -> float:
        # (a hider who knows the place would rather be metal to begin with)
        return 0.3 * brain.skill if self.is_metal(key) else 0.0

    def bot_look(self, brain, point, name: str) -> float:
        """While it goes, the place to be is just behind it."""
        at = self.curtain(self.now) if self.phase == "on" else None
        if at is None:
            return 0.0
        d = self.run_data
        way = (1 if d["b"] > d["a"] else -1) * (-1 if self.leg else 1)
        behind = (at - point[d["axis"]]) * way
        return 70.0 if -6.0 < behind < 46.0 else 0.0

    def bot_suspect(self, prop) -> float:
        if not self.is_metal(prop) or self.now - self.over > WARY:
            return 0.0
        return 0.24 if prop.pid in self.turned else 0.1

    def snapshot(self) -> Any:
        return None
