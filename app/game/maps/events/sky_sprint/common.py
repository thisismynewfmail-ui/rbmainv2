"""Sky Sprint's course kit: the pieces every obstacle course is made of.

A course is a run of platforms in the sky from a start deck to a finish,
broken by checkpoints.  Every piece here draws its platforms *and* lays the
**line** along them -- ``route`` marks, in order, each saying how to get to
the next one (walk, jump, step onto a pad, wait for a hazard) -- which is
what the bots run, what the progress bar measures and what
``tools/mapcheck.py`` runs a simulated body along to prove every jump can be
made.

Moving things are described, not built: a sweeper's arm, a pendulum
hammer, a laser, a conveyor's belt and a gust of wind are numbers in
``extra`` that the server (for the bots) and the client (for you) turn into
the same motion from the same clock.  Platforms that come and go -- blinking
tiles, crumbling biscuits, the start gates -- are switchable solids.

The newer machinery is described the same way: a **turntable** turning in
its square deck carries you round with it; an **updraft** (a burner, a
vent) lifts whoever walks into it up its column; a **bumper** throws you
off it like a pinball; **rollers** -- balls, barrels, boulders, snowballs
-- roll across the line on a rhythm and knock you flying; a **crusher**
slams down on a beat and squashes whoever is under it back to their
checkpoint; **flame jets** burst up out of their grates and do the same; a
**low-gravity** bubble makes every jump in it a float; and a **log** rolls
in its gap, carrying whoever is on it sideways (a belt, to the rules).

The numbers to design to (app/game/instance.py): a run is 22 a second, a
jump leaves the ground at 34 and gravity is 62, so a jump rises 9.3 and a
flat one carries about 24 at a run.  Gaps here are kept to 12 and rises to
6, so a person who misses has misjudged it, not run out of legs.

The newest courses add things you *ride* and things that *change under you*
(app/game/worlds/sky_obstacles.py has how each one moves): **cannons** that
fire you along an arc, **ziplines** and slides, **carriers** -- swings,
trapezes, lifts -- that dock at the edge on a clock and carry you over,
**portals**, **colour floors** whose other colours drop out when a colour
is called, **punchers** that punch out of the walls, **ice** and **tides**.
A ride's boarding mark names it (``zip=``, ``cannon=``, ``carry=``), a
portal's mark the portals it may take (``portal=``) and a mark on a colour
floor the floor (``colour=``); punchers and tides are hazards (``haz=``).

**Machines** (app/game/worlds/sky_machines.py) are kinds of obstacle that are
one class each, stock or a course's own: movers, slats, drawers, spouts, a
gaze, walls with holes in them, orbs, currents, magnets, climbs, gliders,
memory paths and stamps have helpers here, and :meth:`Course.machine` adds one
of any kind.  A mark names the machines its leg has to do with (``m=``), and
one that rides on a machine is laid with :meth:`Course.ride`.  A helper lays
the mark you set off from (and any on the machine); the course's next
``node`` is where you come off it.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ....worlds import area_rules, sky_machines
from ....worlds import sky_obstacles as obs
from ..kit import ArenaArea

DECK_T = 1.2                  # how thick a platform is
WALK, JUMP, PAD = 0, 1, 2     # how to get from a route mark to the next one


class Course:
    """Everything one course knows about itself while it is being built."""

    def __init__(self, b: ArenaArea, theme: Dict[str, str]):
        self.b = b
        self.t = theme
        self.route: List[Dict[str, Any]] = []
        self.cps = 0
        self.extra: Dict[str, List[Any]] = {"belts": [], "sweepers": [], "hammers": [],
                                            "lasers": [], "blink": [], "crumble": [],
                                            "jelly": [], "taffy": [], "wind": [],
                                            "turntables": [], "updrafts": [], "bumpers": [],
                                            "rollers": [], "crushers": [], "flames": [],
                                            "lowg": [],
                                            # the newest (sky_obstacles.py)
                                            "zips": [], "cannons": [], "carriers": [], "portals": [],
                                            "colours": [], "punchers": [], "ice": [], "tides": [],
                                            # sky_machines.py
                                            "machines": []}
        self.hazards = 0
        self.dyn = 0
        self.rides = 0

    # ------------------------------------------------------------- the line
    def node(self, x: float, y: float, z: float, how: int = WALK, **extra: Any) -> None:
        """The next point on the line; ``how`` is how to get from here to the
        one after (walk, jump, or walk onto the pad).  ``haz`` (a hazard's id)
        or ``blink`` (a tile group) says what to wait out here first."""
        entry: Dict[str, Any] = {"i": len(self.route), "seg": self.cps + 1, "how": how}
        entry.update(extra)
        self.b.mark("route", x, y, z, **entry)
        self.route.append({"p": (x, y, z), "how": how})

    def last(self) -> Tuple[float, float, float]:
        return self.route[-1]["p"]

    # ------------------------------------------------------------ platforms
    def deck(self, x0: float, x1: float, z0: float, z1: float, y: float,
             colour: Optional[str] = None, trim: Optional[str] = None,
             material: str = "", studs: bool = True, under: bool = True,
             skip: Sequence[str] = ()) -> None:
        """A platform whose top is at ``y``: a slab, a band of trim round its
        edge and a lighter skirt underneath.  ``skip`` names the sides
        ("x0", "x1", "z0", "z1") that butt against another deck, which get
        no trim (it would lie on the neighbour's top)."""
        b = self.b
        w, d = x1 - x0, z1 - z0
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        b.box([cx, y - DECK_T / 2.0, cz], [w, DECK_T, d], colour or self.t["deck"],
              studs=studs, material=material)
        edge = trim or self.t["trim"]
        em = self.t.get("trim_m", "")
        # the trim: thin bands on the slab's sides, flush with its top; the
        # x bands run the slab's depth, the z bands its width plus corners
        ex0 = x0 - (0.2 if "x0" not in skip else 0.0)
        ex1 = x1 + (0.2 if "x1" not in skip else 0.0)
        if "z0" not in skip:
            b.box([(ex0 + ex1) / 2.0, y - 0.3, z0 - 0.1], [ex1 - ex0, 0.6, 0.2], edge, collide=False,
                  material=em)
        if "z1" not in skip:
            b.box([(ex0 + ex1) / 2.0, y - 0.3, z1 + 0.1], [ex1 - ex0, 0.6, 0.2], edge, collide=False,
                  material=em)
        if "x0" not in skip:
            b.box([x0 - 0.1, y - 0.3, cz], [0.2, 0.6, d], edge, collide=False, material=em)
        if "x1" not in skip:
            b.box([x1 + 0.1, y - 0.3, cz], [0.2, 0.6, d], edge, collide=False, material=em)
        if under and w > 2.5 and d > 2.5:
            b.box([cx, y - DECK_T - 0.6, cz], [w - 1.6, 1.2, d - 1.6], self.t["under"],
                  collide=False)

    def pillar(self, x: float, z: float, top: float, bottom: float, r: float = 1.6,
               colour: Optional[str] = None) -> None:
        """A support under something, down to whatever is below.  Solid: a
        body that falls past one meets it, as it would a real one."""
        if top - bottom < 0.5:
            return
        self.b.cyl([x, (top + bottom) / 2.0, z], [r, top - bottom, r], colour or self.t["post"])

    def stones(self, points: Sequence[Tuple[float, float, float]], size: float = 6.0,
               colour: Optional[str] = None, shape: str = "box") -> None:
        """Stepping stones, jumped one to the next."""
        for k, (x, y, z) in enumerate(points):
            c = colour or (self.t["stone_a"] if k % 2 else self.t["stone_b"])
            if shape == "cyl":
                self.b.cyl([x, y - DECK_T / 2.0, z], [size, DECK_T, size], c, studs=True)
                self.b.cyl([x, y - DECK_T - 0.5, z], [size * 0.7, 1.0, size * 0.7], self.t["under"],
                           collide=False)
            else:
                self.deck(x - size / 2.0, x + size / 2.0, z - size / 2.0, z + size / 2.0, y,
                          colour=c, under=False)

    def rail(self, x0: float, z0: float, x1: float, z1: float, y: float,
             colour: Optional[str] = None, h: float = 2.4) -> None:
        """A low rail along an edge: a top bar on posts."""
        length = math.hypot(x1 - x0, z1 - z0)
        if length < 1.0:
            return
        yaw = math.atan2(x1 - x0, z1 - z0)
        c = colour or self.t["rail"]
        self.b.box([(x0 + x1) / 2.0, y + h, (z0 + z1) / 2.0], [0.4, 0.4, length], c,
                   r=[0.0, yaw, 0.0], collide=False)
        n = max(2, int(length / 6.0) + 1)
        for k in range(n):
            f = k / (n - 1)
            # each post runs up through the bar to a cap above it
            self.b.box([x0 + (x1 - x0) * f, y + (h + 0.4) / 2.0, z0 + (z1 - z0) * f],
                       [0.5, h + 0.4, 0.5], c, collide=False)

    # ----------------------------------------------------------- checkpoints
    def checkpoint(self, x: float, y: float, z: float, name: str, yaw: float = 0.0,
                   r: float = 8.0, finish: bool = False) -> None:
        """A checkpoint: an arch over the line, its banner in the course's
        colours, and the mark the rules watch for."""
        self.cps += 1
        b = self.b
        c, s = math.cos(yaw), math.sin(yaw)
        span = r + 1.0
        post = self.t["finish"] if finish else self.t["arch"]
        for side in (-1, 1):
            px, pz = x + c * span * side, z - s * span * side
            b.cyl([px, y + 5.0, pz], [1.2, 10.0, 1.2], post)
            b.sphere([px, y + 10.4, pz], [1.6, 1.6, 1.6], self.t["glow"], material="neon",
                     collide=False)
        b.box([x, y + 9.4, z], [span * 2.0, 1.2, 0.8], post, r=[0.0, yaw, 0.0], collide=False)
        label = "FINISH" if finish else "CHECKPOINT %d" % self.cps
        b.box([x, y + 11.1, z], [span * 1.4, 2.2, 0.3], post, r=[0.0, yaw, 0.0], collide=False,
              decal="t~%s~%s~#ffffff~%.2f" % (label, post, span * 1.4 / 2.2))
        b.cyl([x, y + 0.04, z], [r * 2.0, 0.08, r * 2.0], self.t["glow"], collide=False,
              material="neon", alpha=0.45)
        b.mark("cp", x, y, z, i=self.cps, r=r, name=name, finish=finish)

    # --------------------------------------------------------------- moving
    def pad(self, x: float, y: float, z: float, up: float = 62.0, forward: float = 0.0,
            yaw: float = 0.0, r: float = 2.6) -> None:
        """A jump pad: a ring set into the deck that throws you up (and on)."""
        b = self.b
        b.cyl([x, y + 0.15, z], [r * 2.0, 0.3, r * 2.0], self.t["pad"], material="metal",
              collide=False)
        b.cyl([x, y + 0.32, z], [r * 1.2, 0.06, r * 1.2], "#ffffff", material="neon",
              collide=False, alpha=0.7)
        b.mark("pad", x, y, z, v=up, f=forward, yaw=round(yaw, 3), r=r)

    def jelly(self, x0: float, x1: float, z0: float, z1: float, y: float, colour: str,
              up: float = 50.0, thick: float = 2.0) -> None:
        """A block of jelly set on the deck at ``y`` (its top ``thick`` higher,
        a step up): solid, wobbly, and a pad -- whoever lands on it is
        bounced (the client wobbles it)."""
        b = self.b
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        b.box([cx, y + thick / 2.0, cz], [x1 - x0, thick, z1 - z0], colour, material="glass",
              alpha=0.82)
        y += thick
        r = round(min(x1 - x0, z1 - z0) / 2.0 * 0.92, 2)
        b.mark("pad", cx, y, cz, v=up, f=0.0, yaw=0.0, r=r, jelly=1, c=colour,
               s=[x1 - x0, z1 - z0])

    def boost(self, x: float, y: float, z: float, yaw: float, length: float = 8.0,
              width: float = 4.0, speed: float = 48.0) -> None:
        """A speed strip: chevrons on the deck that fling you along it."""
        b = self.b
        b.box([x, y + 0.05, z], [width, 0.1, length], self.t["boost"], r=[0.0, yaw, 0.0],
              material="neon", collide=False, alpha=0.6)
        for k in range(3):
            off = (k - 1) * length / 3.2
            b.box([x + math.sin(yaw) * off, y + 0.12, z + math.cos(yaw) * off],
                  [width * 0.8, 0.06, 0.6], "#ffffff", r=[0.0, yaw, 0.0], material="neon",
                  collide=False, alpha=0.8)
        b.mark("boost", x, y, z, yaw=round(yaw, 3), l=length, w=width, speed=speed)

    def belt(self, x0: float, x1: float, z0: float, z1: float, y: float,
             vx: float, vz: float, skip: Sequence[str] = (), look: str = "") -> None:
        """A conveyor: the deck itself, with the rollers at its ends; the
        belt's motion is the client's and the server's to apply.  ``look``
        "flume" draws it as racing water rather than a moving belt."""
        b = self.b
        self.deck(x0, x1, z0, z1, y, colour=self.t["belt"], studs=False, under=False, skip=skip)
        # the rollers under each end, and the frame between them
        ry = y - DECK_T - 0.75
        if abs(vx) >= abs(vz):
            for xe in (x0 + 1.0, x1 - 1.0):
                b.cyl([xe, ry, (z0 + z1) / 2.0], [1.5, z1 - z0 - 0.4, 1.5], self.t["roller"],
                      r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
            b.box([(x0 + x1) / 2.0, ry, (z0 + z1) / 2.0], [x1 - x0 - 3.6, 1.5, z1 - z0 - 1.6],
                  self.t["under"], collide=False)
        else:
            for ze in (z0 + 1.0, z1 - 1.0):
                b.cyl([(x0 + x1) / 2.0, ry, ze], [1.5, x1 - x0 - 0.4, 1.5], self.t["roller"],
                      r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
            b.box([(x0 + x1) / 2.0, ry, (z0 + z1) / 2.0], [x1 - x0 - 1.6, 1.5, z1 - z0 - 3.6],
                  self.t["under"], collide=False)
        lo, hi = b.at(x0, y, z0), b.at(x1, y, z1)
        entry = {"rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(y, 2), "v": [round(vx, 2), round(vz, 2)]}
        if look:
            entry["look"] = look
        self.extra["belts"].append(entry)

    def sweeper(self, x: float, y: float, z: float, r: float, w: float = 1.4,
                h: float = 2.2, arms: int = 2, speed: float = 1.4, phase: float = 0.0,
                hub: float = 2.6, look: str = "") -> int:
        """A hub on a round deck with arms that sweep round it at ``h`` over
        the deck: jump them, or be knocked off."""
        b = self.b
        b.cyl([x, y + 2.4, z], [hub, 4.8, hub], self.t["hub"], material="metal")
        b.cyl([x, y + 5.0, z], [hub * 0.7, 0.6, hub * 0.7], self.t["glow"], material="neon",
              collide=False)
        self.extra["sweepers"].append({"c": b.at(x, y, z), "r": r, "h": h, "t": w, "arms": arms,
                                       "w": speed, "ph": round(phase, 3), "id": self.hazards,
                                       "look": look or self.t.get("look", "")})
        self.hazards += 1
        return self.hazards - 1

    def hammer(self, px: float, py: float, pz: float, length: float, axis: str,
               amp: float = 1.0, period: float = 2.6, phase: float = 0.0,
               head: Sequence[float] = (4.0, 4.0, 4.0), look: str = "") -> int:
        """A pendulum hung from a beam at (px, py, pz), swinging in the
        plane of ``axis`` ('x' or 'z') across the line."""
        b = self.b
        # the bearing it hangs from, under whatever holds it up
        b.box([px, py - 0.6, pz], [3.0, 1.2, 3.0], self.t["hub"], collide=False, material="metal")
        self.extra["hammers"].append({"pivot": b.at(px, py, pz), "len": length, "axis": axis,
                                      "amp": amp, "period": period, "ph": round(phase, 3),
                                      "head": list(head), "id": self.hazards, "look": look})
        self.hazards += 1
        return self.hazards - 1

    def laser(self, ax: float, ay: float, az: float, bx: float, bz: float,
              move: Sequence[float], period: float = 3.0, phase: float = 0.0) -> int:
        """A beam from (ax, az) to (bx, bz) at ``ay``, sliding back and forth
        by ``move``; touch it and you are back at your checkpoint."""
        b = self.b
        self.extra["lasers"].append({"a": b.at(ax, ay, az), "b": b.at(bx, ay, bz),
                                     "move": [round(m, 2) for m in move], "period": period,
                                     "ph": round(phase, 3), "id": self.hazards})
        self.hazards += 1
        return self.hazards - 1

    def blinking(self, group: str, period: float, on: float, phase: float) -> None:
        """A group of switchable tiles that come and go on a beat."""
        self.extra["blink"].append({"group": group, "period": period, "on": on,
                                    "ph": round(phase, 3)})

    def tile(self, key: str, x0: float, x1: float, z0: float, z1: float, y: float,
             colour: str, group: str = "", material: str = "") -> None:
        """One switchable platform (blinking, crumbling)."""
        b = self.b
        with b.detached() as parts:
            b.box([(x0 + x1) / 2.0, y - DECK_T / 2.0, (z0 + z1) / 2.0], [x1 - x0, DECK_T, z1 - z0],
                  colour, studs=True, material=material)
            b.box([(x0 + x1) / 2.0, y - DECK_T - 0.35, (z0 + z1) / 2.0],
                  [x1 - x0 - 0.8, 0.7, z1 - z0 - 0.8], self.t["under"], collide=False)
        b.dynamic(key, parts, on=True, group=group)

    def crumble(self, key: str, x0: float, x1: float, z0: float, z1: float, y: float,
                colour: str) -> None:
        self.tile(key, x0, x1, z0, z1, y, colour, group="crumble")
        lo, hi = self.b.at(x0, y, z0), self.b.at(x1, y, z1)
        self.extra["crumble"].append({"key": key, "rect": [lo[0], hi[0], lo[2], hi[2]],
                                      "y": round(y, 2)})

    def zone(self, kind: str, x0: float, x1: float, z0: float, z1: float, y: float,
             **extra: Any) -> None:
        """A patch of deck that does something to whoever stands on it (jelly
        bounces you, taffy slows you, wind blows over it)."""
        lo, hi = self.b.at(x0, y, z0), self.b.at(x1, y, z1)
        entry = {"rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(y, 2)}
        entry.update(extra)
        self.extra[kind].append(entry)

    # ------------------------------------------------------- the new machinery
    def turntable(self, x: float, y: float, z: float, r: float, w: float = 0.6,
                  phase: float = 0.0, look: str = "", frame: float = 1.6,
                  colour: Optional[str] = None, skip: Sequence[str] = ()) -> int:
        """A turntable: a disc of ``r`` set into a square deck, turning at
        ``w`` (radians a second, on the hammer clock) and carrying whoever
        stands on it round with it -- the further out, the faster.  The deck
        is the solid; the disc is drawn turning on it by the client."""
        b = self.b
        half = r + frame
        self.deck(x - half, x + half, z - half, z + half, y, colour=colour, skip=skip)
        b.cyl([x, y + 0.035, z], [r * 2.0 + 0.8, 0.07, r * 2.0 + 0.8], self.t.get("ring", self.t["trim"]),
              collide=False, material="metal")
        self.extra["turntables"].append({"c": b.at(x, y, z), "r": r, "w": w, "ph": round(phase, 3),
                                         "id": self.hazards, "look": look or self.t.get("look", "")})
        self.hazards += 1
        return self.hazards - 1

    def updraft(self, x0: float, x1: float, z0: float, z1: float, y: float, top: float,
                lift: float = 24.0, look: str = "") -> int:
        """A column of rising air over a grate at ``y``: whoever walks into it
        is lifted at ``lift`` until they come out of its top at ``top`` (and
        steers off onto whatever is there)."""
        b = self.b
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        w, d = x1 - x0, z1 - z0
        b.box([cx, y + 0.04, cz], [w - 0.6, 0.08, d - 0.6], "#1a1a20", collide=False)
        bars = max(3, int(w / 1.4))
        for k in range(bars):
            bx = x0 + 0.6 + (k + 0.5) * (w - 1.2) / bars
            b.box([bx, y + 0.13, cz], [0.3, 0.1, d - 0.8], self.t.get("grate", "#8a8e96"), collide=False,
                  material="metal")
        lo, hi = b.at(x0, y, z0), b.at(x1, y, z1)
        self.extra["updrafts"].append({"rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(y, 2),
                                       "top": round(top, 2), "lift": lift, "id": self.hazards,
                                       "look": look or self.t.get("look", "")})
        self.hazards += 1
        return self.hazards - 1

    def bumper(self, x: float, y: float, z: float, r: float = 2.2, h: float = 3.2,
               force: float = 40.0, colour: Optional[str] = None) -> int:
        """A pinball bumper standing on the deck at ``y``: solid, and whoever
        touches it is thrown off it (its cap lights as it fires)."""
        b = self.b
        c = colour or self.t.get("bumper", self.t["pad"])
        b.cyl([x, y + h / 2.0, z], [r * 2.0, h, r * 2.0], c)
        b.cyl([x, y + 0.2, z], [r * 2.0 + 0.8, 0.4, r * 2.0 + 0.8], "#f4f4f8", collide=False, material="metal")
        b.cyl([x, y + h + 0.25, z], [r * 2.0 + 0.3, 0.5, r * 2.0 + 0.3], "#f4f4f8", collide=False)
        self.extra["bumpers"].append({"c": b.at(x, y, z), "r": r, "h": h, "f": force, "id": self.hazards})
        self.hazards += 1
        return self.hazards - 1

    def roller(self, ax: float, ay: float, az: float, bx: float, by: float, bz: float,
               r: float = 1.6, period: float = 4.0, travel: float = 2.4, phase: float = 0.0,
               look: str = "", twist: bool = False) -> int:
        """Something round -- a ball, a barrel, a boulder, a snowball -- let
        go at (ax, ay, az) every ``period`` seconds (the laser clock) to roll
        to (bx, by, bz) in ``travel``: jump it, or be knocked flying.  A
        ``twist`` roller only rolls while the course's twist is on (the
        broadside's cannonballs)."""
        b = self.b
        entry = {"a": b.at(ax, ay, az), "b": b.at(bx, by, bz), "r": r,
                 "period": period, "travel": travel, "ph": round(phase, 3),
                 "id": self.hazards, "look": look or self.t.get("look", "")}
        if twist:
            entry["tw"] = 1
        self.extra["rollers"].append(entry)
        self.hazards += 1
        return self.hazards - 1

    def crusher(self, x0: float, x1: float, z0: float, z1: float, y: float, up: float = 9.0,
                period: float = 3.4, phase: float = 0.0, thick: float = 4.0, look: str = "",
                frame: Optional[str] = None, twist: bool = False, posts: bool = True) -> int:
        """A block that waits overhead and slams down on the deck on a beat
        (the hammer clock): whoever is under it is squashed back to their
        checkpoint.  Its guide posts stand at its corners.  A ``twist``
        crusher only comes down while the twist is on (and with ``posts``
        False it hangs from nothing the kit builds: the course hangs it)."""
        b = self.b
        post = frame or self.t["post"]
        top = y + up + thick + 1.0
        if posts:
            for px, pz in ((x0 - 0.7, z0 - 0.7), (x1 + 0.7, z0 - 0.7), (x0 - 0.7, z1 + 0.7), (x1 + 0.7, z1 + 0.7)):
                b.box([px, (y + top) / 2.0, pz], [1.0, top - y, 1.0], post)
            b.box([(x0 + x1) / 2.0, top + 0.5, z0 - 0.7], [x1 - x0 + 2.4, 1.0, 1.0], post, collide=False)
            b.box([(x0 + x1) / 2.0, top + 0.5, z1 + 0.7], [x1 - x0 + 2.4, 1.0, 1.0], post, collide=False)
            b.box([(x0 + x1) / 2.0, y + 0.03, (z0 + z1) / 2.0], [x1 - x0, 0.06, z1 - z0], "#1a1a1a",
                  collide=False, decal="hazard")
        lo, hi = b.at(x0, y, z0), b.at(x1, y, z1)
        entry = {"rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(y, 2), "up": up,
                 "period": period, "ph": round(phase, 3), "t": thick,
                 "id": self.hazards, "look": look or self.t.get("look", "")}
        if twist:
            entry["tw"] = 1
        self.extra["crushers"].append(entry)
        self.hazards += 1
        return self.hazards - 1

    def flames(self, x0: float, x1: float, z0: float, z1: float, y: float, period: float = 3.0,
               on: float = 0.4, phase: float = 0.0, h: float = 7.0, look: str = "") -> int:
        """Flame jets in a grate on the deck: on a beat (the beat clock) they
        burst up ``h`` high, and whoever is in them is back at their
        checkpoint.  Embers flicker in the grate just before."""
        b = self.b
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        b.box([cx, y + 0.04, cz], [x1 - x0, 0.08, z1 - z0], "#2a1a14", collide=False)
        n = max(2, int((x1 - x0) / 2.0))
        for k in range(n):
            gx = x0 + (k + 0.5) * (x1 - x0) / n
            b.box([gx, y + 0.13, cz], [0.32, 0.1, z1 - z0 - 0.4], "#4a4a52", collide=False, material="metal")
        lo, hi = b.at(x0, y, z0), b.at(x1, y, z1)
        self.extra["flames"].append({"rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(y, 2), "h": h,
                                     "period": period, "on": on, "ph": round(phase, 3), "id": self.hazards,
                                     "look": look or self.t.get("look", "")})
        self.hazards += 1
        return self.hazards - 1

    def lowg(self, x0: float, x1: float, z0: float, z1: float, y0: float, y1: float,
             g: float = 0.5) -> None:
        """A bubble of low gravity: every jump in it (between ``y0`` and
        ``y1``) floats -- ``g`` of the usual pull, going up and coming down."""
        lo, hi = self.b.at(x0, y0, z0), self.b.at(x1, y1, z1)
        self.extra["lowg"].append({"rect": [lo[0], hi[0], lo[2], hi[2]], "y0": round(y0, 2),
                                   "y1": round(y1, 2), "g": g})

    def log(self, x0: float, x1: float, z0: float, z1: float, y: float, v: float,
            colour: str = "#8a5a32", end: str = "#c8a070", look: str = "log") -> None:
        """A log lying in a gap, rolling: its long way is the rect's longer
        side, and it carries whoever is on it across itself at ``v`` (a belt,
        to the rules -- the client draws it turning).  ``y`` is the top of
        the log, the height you stand at."""
        b = self.b
        along_x = (x1 - x0) >= (z1 - z0)
        radius = ((z1 - z0) if along_x else (x1 - x0)) / 2.0
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        length = (x1 - x0) if along_x else (z1 - z0)
        cy = y - radius
        # the solid: a box inside the log as wide as its radius, its top a
        # hair under the bark at the middle and barely over it at the edges
        core = radius * 1.0
        top = cy + radius * 0.95
        if along_x:
            b.box([cx, (top + cy - radius * 0.5) / 2.0, cz], [length, top - (cy - radius * 0.5), core], colour)
        else:
            b.box([cx, (top + cy - radius * 0.5) / 2.0, cz], [core, top - (cy - radius * 0.5), length], colour)
        # the log itself, and its cut ends
        rot = [0.0, 0.0, math.pi / 2.0] if along_x else [math.pi / 2.0, 0.0, 0.0]
        b.cyl([cx, cy, cz], [radius * 2.0, length, radius * 2.0], colour, collide=False, r=rot)
        for e in (-1.0, 1.0):
            ex = cx + (e * (length / 2.0 + 0.05) if along_x else 0.0)
            ez = cz + (0.0 if along_x else e * (length / 2.0 + 0.05))
            b.cyl([ex, cy, ez], [radius * 1.8, 0.12, radius * 1.8], end, collide=False, r=rot)
        vx, vz = (0.0, v) if along_x else (v, 0.0)
        lo, hi = b.at(x0, top, z0), b.at(x1, top, z1)
        self.extra["belts"].append({"rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(top, 2),
                                    "v": [round(vx, 2), round(vz, 2)], "look": look,
                                    "r": round(radius, 2), "cy": round(cy, 2)})

    # ------------------------------------------------------- the newest kit
    # (how each moves: app/game/worlds/sky_obstacles.py; the client draws
    # them all from these numbers -- the course builds what they hang off)
    def _rid(self) -> int:
        self.rides += 1
        return self.rides - 1

    def zipline(self, start: Sequence[float], end: Sequence[float], sag: float = 2.0,
                speed: float = 34.0, look: str = "", zone: float = 3.0,
                path: Optional[Sequence[Sequence[float]]] = None, hang: float = obs.HANG,
                hop: float = 6.0, lead: float = 2.0) -> int:
        """A zipline from ``start`` (a racer's feet where they grab the trolley,
        at the edge of the top deck) down to ``end`` (their feet where it lets
        them go, over the landing).  The cable hangs ``hang`` over the feet
        and sags ``sag`` in the middle; it starts ``lead`` out past where you
        grab it (you swing out onto it, clear of the deck).  With ``path``
        (the rider's feet, in order) and ``hang`` 0 it is a slide instead:
        the course builds the chute under the path."""
        b = self.b
        sx, sy, sz = start
        ex, ey, ez = end
        land = [ex, ey + obs.LAND_CLEAR, ez]
        entry: Dict[str, Any] = {"id": self._rid(), "speed": speed, "hang": hang, "hop": hop,
                                 "zone": self._zone(sx, sz, zone), "zy": round(sy, 2),
                                 "land": b.at(*land), "look": look or self.t.get("look", "")}
        if path:
            entry["path"] = [b.at(p[0], p[1] + hang, p[2]) for p in path]
        else:
            flat = math.hypot(ex - sx, ez - sz) or 1.0
            ox, oz = (ex - sx) / flat * lead, (ez - sz) / flat * lead
            entry["a"] = b.at(sx + ox, sy + hang + 0.6, sz + oz)
            entry["b"] = b.at(ex, land[1] + hang, ez)
            entry["sag"] = sag
        self.extra["zips"].append(entry)
        return entry["id"]

    def cannon(self, x: float, y: float, z: float, target: Sequence[float], pitch: float = 0.8,
               amp: float = 0.0, period: float = 4.0, phase: float = 0.0, barrel: float = 4.0,
               look: str = "", zone: Optional[Sequence[float]] = None, aim: Optional[float] = None,
               g: float = obs.CANNON_G, height: float = 3.0) -> int:
        """A human cannonball's cannon standing on the deck at (x, y, z): its
        barrel turns about its trunnion ``height`` over the deck and fires a
        rider who has climbed into ``zone`` (a rect on the deck; by default
        the 3 x 3 just behind the carriage) along an arc that comes down on
        ``target``.  A swivel (``amp``) swings its aim either side of
        ``aim`` (by default straight at the target) on the hammer clock; the
        landing it sweeps is the circle through the target, so a deck there
        must be wide enough for the aim you fire at."""
        b = self.b
        floor = y
        y = floor + height
        yaw = math.atan2(target[0] - x, target[2] - z) if aim is None else aim
        spec = {"p": [x, y, z], "yaw": yaw, "pitch": pitch, "barrel": barrel}
        m = obs.cannon_muzzle(spec, math.atan2(target[0] - x, target[2] - z))
        dx, dz = target[0] - m[0], target[2] - m[2]
        dist = math.hypot(dx, dz)
        rise = target[1] + obs.LAND_CLEAR - m[1]
        reach = dist * math.tan(pitch) - rise
        if reach <= 0.5:
            raise ValueError("cannon at %.1f,%.1f,%.1f cannot reach %r at pitch %.2f" % (x, y, z, target, pitch))
        speed = math.sqrt(g * dist * dist / (2.0 * math.cos(pitch) ** 2 * reach))
        if zone is None:
            fx, fz = math.sin(yaw), math.cos(yaw)
            zx, zz = x - fx * (barrel * 0.5 + 2.6), z - fz * (barrel * 0.5 + 2.6)
            zone = (zx - 1.6, zx + 1.6, zz - 1.6, zz + 1.6)
        lo, hi = b.at(zone[0], y, zone[2]), b.at(zone[1], y, zone[3])
        entry = {"id": self._rid(), "p": b.at(x, y, z), "yaw": round(yaw, 4), "pitch": pitch,
                 "barrel": barrel, "speed": round(speed, 3), "g": g, "land_y": round(target[1], 2),
                 "fuse": obs.CANNON_FUSE, "zone": [lo[0], hi[0], lo[2], hi[2]], "zy": round(floor, 2),
                 "amp": amp, "period": period, "ph": round(phase, 3), "look": look or self.t.get("look", "")}
        self.extra["cannons"].append(entry)
        return entry["id"]

    def _zone(self, x: float, z: float, half: float) -> List[float]:
        lo, hi = self.b.at(x - half, 0.0, z - half), self.b.at(x + half, 0.0, z + half)
        return [lo[0], hi[0], lo[2], hi[2]]

    def swing(self, dock_a: Sequence[float], dock_b: Sequence[float], length: float, period: float = 5.0,
              phase: float = 0.0, hang: float = 0.0, inverted: bool = False, look: str = "",
              deck: Sequence[float] = (5.0, 5.0), zone: Sequence[float] = (3.0, 3.0),
              land: Optional[Sequence[float]] = None, reach: float = 3.4) -> int:
        """A swing hung from a pivot between two docks: ``dock_a`` and
        ``dock_b`` are where its deck (or its bar, for a trapeze -- ``hang``
        is how far under it the rider's feet hang) comes to rest at either
        end of its swing, ``length`` the rope.  An ``inverted`` swing stands
        on its pivot (a metronome's weight on its rod) and goes over the
        top.  Stand in ``zone`` (a rect ``reach`` back from where it docks
        at A, on the deck it docks against) and it takes you over to B,
        setting you down at ``land`` (``reach`` in from where it docks)."""
        b = self.b
        ax, ay, az = dock_a
        bx, by, bz = dock_b
        span = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / span, (bz - az) / span
        half = span / 2.0
        if length <= half:
            raise ValueError("a swing's rope must be longer than half its span")
        amp = math.asin(half / length)
        up = -1.0 if inverted else 1.0
        cx, cz = (ax + bx) / 2.0, (az + bz) / 2.0
        cy = (ay + by) / 2.0 + up * length * math.cos(amp)
        feet_a = [ax - ux * reach, ay - hang, az - uz * reach]
        if land is None:
            land = [bx + ux * reach, by - hang, bz + uz * reach]
        zx, zz = feet_a[0], feet_a[2]
        lo, hi = b.at(zx - zone[0] / 2.0, 0.0, zz - zone[1] / 2.0), b.at(zx + zone[0] / 2.0, 0.0, zz + zone[1] / 2.0)
        entry = {"id": self._rid(), "kind": "swing", "c": b.at(cx, cy, cz), "u": [round(ux, 4), round(uz, 4)],
                 "len": length, "amp": round(amp, 5), "period": period, "ph": round(phase, 3),
                 "hang": hang, "deck": list(deck), "zone": [lo[0], hi[0], lo[2], hi[2]],
                 "zy": round(feet_a[1], 2), "land": b.at(land[0], land[1] + 0.3, land[2]),
                 "look": look or self.t.get("look", "")}
        if inverted:
            entry["inverted"] = 1
        self.extra["carriers"].append(entry)
        return entry["id"]

    def shuttle(self, a: Sequence[float], b_: Sequence[float], period: float = 8.0, phase: float = 0.0,
                dwell: float = 0.18, via: Optional[Sequence[float]] = None, hang: float = 0.0,
                look: str = "", deck: Sequence[float] = (6.0, 6.0), zone: Sequence[float] = (3.0, 3.0),
                land: Optional[Sequence[float]] = None, reach: float = 3.6,
                board_dir: Optional[Sequence[float]] = None, land_dir: Optional[Sequence[float]] = None) -> int:
        """A shuttle -- a lift, a raft, a cloud, a bee -- whose deck goes
        from ``a`` to ``b_`` (its top's middle at each dock), waits there for
        ``dwell`` of its round trip, and comes back (``via`` bends its way).
        Stand in ``zone`` at the A dock and it carries you to B.  You step on
        along ``board_dir`` and off along ``land_dir`` (both the way it goes,
        unless said: a lift that goes straight up needs them)."""
        b = self.b
        ax, ay, az = a
        bx, by, bz = b_
        span = math.hypot(bx - ax, bz - az) or 1.0
        ux, uz = (bx - ax) / span, (bz - az) / span
        bdx, bdz = board_dir if board_dir is not None else (ux, uz)
        ldx, ldz = land_dir if land_dir is not None else (ux, uz)
        feet_a = [ax - bdx * reach, ay - hang, az - bdz * reach]
        if land is None:
            land = [bx + ldx * reach, by - hang, bz + ldz * reach]
        zx, zz = feet_a[0], feet_a[2]
        lo, hi = b.at(zx - zone[0] / 2.0, 0.0, zz - zone[1] / 2.0), b.at(zx + zone[0] / 2.0, 0.0, zz + zone[1] / 2.0)
        entry = {"id": self._rid(), "kind": "shuttle", "a": b.at(ax, ay, az), "b": b.at(bx, by, bz),
                 "period": period, "ph": round(phase, 3), "dwell": dwell, "hang": hang,
                 "deck": list(deck), "zone": [lo[0], hi[0], lo[2], hi[2]], "zy": round(feet_a[1], 2),
                 "land": b.at(land[0], land[1] + 0.3, land[2]), "look": look or self.t.get("look", "")}
        if via is not None:
            entry["via"] = b.at(*via)
        self.extra["carriers"].append(entry)
        return entry["id"]

    def portal(self, x: float, y: float, z: float, dest: Sequence[float], yaw: float = 0.0,
               r: float = 2.0, alt: Optional[Sequence[float]] = None, alt_yaw: float = 0.0,
               period: float = 6.0, phase: float = 0.0, on: float = 0.5, look: str = "",
               face: Optional[float] = None) -> int:
        """A portal standing on the deck at (x, y, z), turned to ``face`` (the
        way you walk into it): walk in and you are at ``dest`` (your feet),
        facing ``yaw``.  One with an ``alt`` lies part of the time -- for the
        last ``1 - on`` of every ``period`` on the beat clock it sends you to
        ``alt`` instead (its light turns from the true colour to the false)."""
        b = self.b
        entry: Dict[str, Any] = {"id": self.hazards, "c": b.at(x, y, z), "r": r, "dest": b.at(*dest),
                                 "yaw": round(yaw, 4), "face": round(yaw if face is None else face, 4),
                                 "look": look or self.t.get("look", "")}
        if alt is not None:
            entry.update({"alt": b.at(*alt), "alt_yaw": round(alt_yaw, 4), "period": period,
                          "ph": round(phase, 3), "on": on})
        self.extra["portals"].append(entry)
        self.hazards += 1
        return self.hazards - 1

    def colour_floor(self, group: str, tiles: Sequence[Tuple[float, float, float, float, int]], y: float,
                     colours: Sequence[str], period: float = 7.0, warn: float = 2.2, drop: float = 2.2,
                     phase: float = 0.0, seed: int = 1, lamp: Optional[Sequence[float]] = None,
                     look: str = "", under: Optional[str] = None, shape: str = "box") -> None:
        """A floor of tiles in ``len(colours)`` colours, each tile ``(x0, x1,
        z0, z1, colour index)`` with its top at ``y``.  Every ``period`` on
        the beat clock a colour is called -- ``warn`` beats of warning (the
        lamp shows it, the others flash) -- and every tile of another colour
        drops out for ``drop`` beats.  The tiles are switchable solids."""
        b = self.b
        entries = []
        for k, (x0, x1, z0, z1, ci) in enumerate(tiles):
            key = "%s_%d" % (group, k)
            with b.detached() as parts:
                if shape == "hex":
                    b.cyl([(x0 + x1) / 2.0, y - DECK_T / 2.0, (z0 + z1) / 2.0], [x1 - x0, DECK_T, z1 - z0],
                          colours[ci], studs=True)
                elif shape == "hexprism":
                    # a true hexagon (flat-topped: its points along x) -- it
                    # collides as its box, so a honeycomb of them has no gaps
                    b.add("hexprism", [(x0 + x1) / 2.0, y - DECK_T / 2.0, (z0 + z1) / 2.0],
                          [x1 - x0, DECK_T, z1 - z0], colours[ci], studs=True)
                else:
                    b.box([(x0 + x1) / 2.0, y - DECK_T / 2.0, (z0 + z1) / 2.0], [x1 - x0, DECK_T, z1 - z0],
                          colours[ci], studs=True)
                if shape == "hexprism":
                    b.add("hexprism", [(x0 + x1) / 2.0, y - DECK_T - 0.3, (z0 + z1) / 2.0],
                          [max(0.4, x1 - x0 - 1.0), 0.6, max(0.4, z1 - z0 - 1.0)], under or self.t["under"],
                          collide=False)
                else:
                    b.box([(x0 + x1) / 2.0, y - DECK_T - 0.3, (z0 + z1) / 2.0],
                          [max(0.4, x1 - x0 - 1.0), 0.6, max(0.4, z1 - z0 - 1.0)], under or self.t["under"],
                          collide=False)
            b.dynamic(key, parts, on=True, group="cf_" + group)
            lo, hi = b.at(x0, y, z0), b.at(x1, y, z1)
            entries.append([key, ci, round((lo[0] + hi[0]) / 2.0, 2), round((lo[2] + hi[2]) / 2.0, 2),
                            round(hi[0] - lo[0], 2), round(hi[2] - lo[2], 2)])
        xs = [t[0] for t in tiles] + [t[1] for t in tiles]
        zs = [t[2] for t in tiles] + [t[3] for t in tiles]
        lo, hi = b.at(min(xs), y, min(zs)), b.at(max(xs), y, max(zs))
        spec = {"group": group, "n": len(colours), "colours": list(colours), "period": period, "warn": warn,
                "drop": drop, "ph": round(phase, 3), "seed": seed, "tiles": entries, "y": round(y, 2),
                "rect": [lo[0], hi[0], lo[2], hi[2]], "look": look or self.t.get("look", ""), "shape": shape}
        if lamp is not None:
            spec["lamp"] = b.at(*lamp)
        self.extra["colours"].append(spec)

    def puncher(self, x: float, y: float, z: float, dx: float, dz: float, reach: float = 6.0,
                w: float = 3.6, h: float = 4.2, lift: float = 0.4, depth: float = 2.0, period: float = 3.0,
                phase: float = 0.0, look: str = "", twist: bool = False) -> int:
        """A piston in a wall: its mouth at (x, y, z) (``y`` the floor it
        punches across), punching ``reach`` out along (dx, dz) on the hammer
        clock -- it pulls back first, the tell -- a head ``w`` across and
        ``h`` tall, ``lift`` off the floor.  The course builds the wall."""
        b = self.b
        entry = {"id": self.hazards, "o": b.at(x, y, z), "dir": [dx, dz], "reach": reach, "w": w, "h": h,
                 "lift": lift, "depth": depth, "period": period, "ph": round(phase, 3),
                 "look": look or self.t.get("look", "")}
        if twist:
            entry["tw"] = 1
        self.extra["punchers"].append(entry)
        self.hazards += 1
        return self.hazards - 1

    def ice(self, x0: float, x1: float, z0: float, z1: float, y: float, grip: float = obs.ICE_GRIP) -> None:
        """Ice underfoot (the course lays the deck): you slide on it."""
        lo, hi = self.b.at(x0, y, z0), self.b.at(x1, y, z1)
        self.extra["ice"].append({"rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(y, 2), "grip": grip})

    def tide(self, x0: float, x1: float, z0: float, z1: float, lo: float, hi: float, period: float = 14.0,
             phase: float = 0.0, look: str = "") -> int:
        """Water (honey, ectoplasm...) over ``x0..x1, z0..z1`` that rises
        from ``lo`` to ``hi`` and falls again on the beat clock: caught under
        it and you are washed back to your checkpoint."""
        a, c = self.b.at(x0, lo, z0), self.b.at(x1, hi, z1)
        self.extra["tides"].append({"id": self.hazards, "rect": [a[0], c[0], a[2], c[2]], "lo": round(lo, 2),
                                    "hi": round(hi, 2), "period": period, "ph": round(phase, 3),
                                    "look": look or self.t.get("look", "")})
        self.hazards += 1
        return self.hazards - 1

    # ------------------------------------------------------------- machines
    # (what each kind does with its numbers: app/game/worlds/
    # sky_machines_stock.py.  Every helper takes ``look``, ``c`` (its colours),
    # ``clock``, ``tw`` (1: only while the twist is on), ``twist`` (its own
    # numbers while the twist is on) and anything else its kind reads.)
    def machine(self, kind: str, **spec: Any) -> int:
        """A machine of any kind, a course's own included: its numbers as the
        rules and the browser read them, so points among them have to be
        placed already (``self.b.at(x, y, z)``).  Returns its number, for the
        marks (``m=``)."""
        ident = len(self.extra["machines"])
        entry: Dict[str, Any] = {"k": kind, "id": ident, "look": self.t.get("look", ""),
                                 "c": [self.t["deck"], self.t["trim"], self.t["glow"], self.t["post"]]}
        entry.update({key: value for key, value in spec.items() if value is not None})
        self.extra["machines"].append(entry)
        return ident

    def ride(self, machine: int, body: Optional[int] = None, how: int = WALK,
             at: Tuple[float, float] = (0.0, 0.0), **extra: Any) -> None:
        """The next point on the line is on a machine's ``body`` -- a mover, a
        slat, a drawer -- and goes where that goes: on whichever of them comes
        by, if it is not said which.  ``at`` is where on it (its own right and
        forward from its middle)."""
        b = self.b
        area_rules.load("sky_sprint")            # (it may be a kind of the course's own)
        m = sky_machines.make(self.extra["machines"][machine])
        if body is None:
            body = 0 if m.bodies == 1 else -1
        px, py, pz = self.last() if self.route else (0.0, 0.0, 0.0)
        best, away = None, 1e18
        for i in range(120):
            pose = m.pose(max(body, 0), m.cycle() * i / 120.0)
            if pose is None or not m.footing(max(body, 0), m.cycle() * i / 120.0):
                continue
            ox, oz = sky_machines.turned(at[0], at[1], pose[3])
            q = (pose[0] + ox - b.ox, pose[1], pose[2] + oz - b.oz)
            d = math.dist(q, (px, py, pz))
            if d < away - 1e-6:
                best, away = q, d
        if best is None:
            raise ValueError("machine %d has no body %d to stand on" % (machine, body))
        self.node(best[0], best[1], best[2], how, on=[machine, body, at[0], at[1]], **extra)

    def _curve(self, points: Sequence[Sequence[float]], closed: bool = False, curve: bool = True,
               step: float = 2.5) -> Tuple[List[List[float]], List[float], List[float]]:
        """A line through ``points`` (a smooth one, or straight from each to the
        next) as the machines follow it: its points placed on the map, how far
        along each is, and how far along the given ones are."""
        pts = [tuple(float(v) for v in p) for p in points]
        if closed:
            pts.append(pts[0])
        out: List[List[float]] = [self.b.at(*pts[0])]
        cum, at = [0.0], [0.0]
        for i in range(len(pts) - 1):
            p1, p2 = pts[i], pts[i + 1]
            p0 = pts[i - 1] if i > 0 else (pts[-2] if closed else p1)
            p3 = pts[i + 2] if i + 2 < len(pts) else (pts[1] if closed else p2)
            n = max(1, int(math.ceil(math.dist(p1, p2) / step))) if curve and len(pts) > 2 else 1
            for k in range(1, n + 1):
                f = k / float(n)
                if n == 1:
                    q = p2
                else:
                    q = tuple(0.5 * (2.0 * p1[a] + (p2[a] - p0[a]) * f
                                     + (2.0 * p0[a] - 5.0 * p1[a] + 4.0 * p2[a] - p3[a]) * f * f
                                     + (3.0 * p1[a] - p0[a] - 3.0 * p2[a] + p3[a]) * f * f * f) for a in range(3))
                placed = self.b.at(*q)
                cum.append(round(cum[-1] + math.dist(placed, out[-1]), 4))
                out.append(placed)
            at.append(cum[-1])
        return out, cum, at

    def mover(self, points: Sequence[Sequence[float]], size: Sequence[float] = (8.0, 8.0), speed: float = 10.0,
              dwell: float = 1.6, loop: bool = False, stops: Sequence[int] = (), curve: bool = True, n: int = 1,
              phase: float = 0.0, bob: float = 0.0, bob_every: float = 4.0, turn: bool = False,
              beads: Optional[Sequence[Sequence[float]]] = None, thick: float = DECK_T,
              low: Optional[float] = None, oneway: bool = False, bounce: float = 0.0, line: bool = True,
              board: int = WALK, leave: int = WALK, start: Optional[Sequence[float]] = None, reach: float = 2.0,
              **opts: Any) -> int:
        """A platform (or a beast) that travels through ``points`` -- where the
        middle of its top is -- at ``speed`` and carries whoever stands on it.
        It goes there and back, waiting ``dwell`` at either end; ``loop`` goes
        round and round instead, at a steady pace unless it waits at ``stops``
        (numbers of points, the first of them 0).  ``n`` of them share the way,
        evenly spread.  ``bob`` rocks it up and down; ``turn`` (a loop's) faces
        it the way it goes, and then its solid is ``beads``: squares ``(right,
        forward, side)`` along its back.  ``low``: the bots do not get on or
        stay on when it is under this height (a whale that dives).  ``oneway``
        ones go to the last point and start again from the first (falling
        feathers: have several).  ``bounce`` throws whoever lands on it up at
        this speed (40 is 13 up): get off it with a bounce, ``leave=JUMP``.

        The line: the mark on the deck beside its first point (or at ``start``;
        ``board`` is how you get on) and one on its middle (``leave`` is how you
        get off).  ``line=False`` lays none: ``ride`` marks lead from one to the
        next."""
        pts, cum, at = self._curve(points, loop, curve)
        length = cum[-1]
        plan: List[List[float]] = []
        if oneway:
            plan = [[0.0, length / speed, 0.0, length]]
        elif not loop:
            trip = length / speed
            plan = [[0.0, dwell, 0.0, 0.0], [dwell, dwell + trip, 0.0, length],
                    [dwell + trip, 2.0 * dwell + trip, length, length],
                    [2.0 * dwell + trip, 2.0 * (dwell + trip), length, 0.0]]
        elif stops:
            if stops[0] != 0:
                raise ValueError("a loop's first stop is its first point")
            t = 0.0
            for j, stop in enumerate(stops):
                s0, s1 = at[stop], at[stops[j + 1]] if j + 1 < len(stops) else length
                plan += [[t, t + dwell, s0, s0], [t + dwell, t + dwell + (s1 - s0) / speed, s0, s1]]
                t = plan[-1][1]
        else:
            plan = [[0.0, length / speed, 0.0, length]]
        plan = [[round(v, 4) for v in row] for row in plan]
        if beads:
            body = [[round(q[0], 2), round(q[1], 2), q[2], q[2], -thick, 0.0] for q in beads]
        else:
            body = [[0.0, 0.0, size[0], size[1], -thick, 0.0]]
        ident = self.machine("mover", pts=pts, cum=cum, plan=plan, period=plan[-1][1], ph=round(phase, 3),
                             ease=0 if oneway or (loop and not stops) else 1, n=n, body=body,
                             once=1 if oneway else None, bounce=bounce or None, size=[size[0], thick, size[1]],
                             bob=bob or None, bobp=bob_every if bob else None, turn=1 if turn else None, low=low, **opts)
        if line:
            if start is None:
                (x0, y0, z0), (x1, _, z1) = points[0], points[1]
                d = math.hypot(x1 - x0, z1 - z0)
                if d < 1e-3:
                    raise ValueError("a mover that goes straight up needs its start= (where you get on from)")
                ux, uz = (x1 - x0) / d, (z1 - z0) / d
                off = (size[0] if abs(ux) > abs(uz) else size[1]) / 2.0 + reach
                start = (x0 - ux * off, y0, z0 - uz * off)
            self.node(start[0], start[1], start[2], board)
            self.ride(ident, None, leave)
        return ident

    def slats(self, x0: float, x1: float, z0: float, z1: float, y: float, n: int = 7, axis: str = "x",
              drop: float = 7.0, period: float = 5.0, level: float = 0.42, groups: int = 2, phase: float = 0.0,
              keys: Optional[Sequence[Sequence[float]]] = None, thick: float = 1.0, gap: float = 0.3,
              hop: int = 2, line: bool = True, run: int = 1, **opts: Any) -> int:
        """A floor of ``n`` slats across the way (you cross along ``axis``), every
        other one (``groups``) level for ``level`` of the ``period`` while the
        rest are ``drop`` below, then changing places (``keys`` for a motion of
        your own: ``[phase, offset]`` from 0 to 1).

        The line: the mark on the deck before it, then every ``hop``-th slat,
        jumping (``run`` -1 crosses it the other way)."""
        rows = []
        span = (x1 - x0 if axis == "x" else z1 - z0) / n
        for k in range(n):
            mid = (x0 if axis == "x" else z0) + (k + 0.5) * span
            at = self.b.at(mid, y, (z0 + z1) / 2.0) if axis == "x" else self.b.at((x0 + x1) / 2.0, y, mid)
            size = (round(span - gap, 2), round(z1 - z0, 2)) if axis == "x" else (round(x1 - x0, 2),
                                                                                    round(span - gap, 2))
            rows.append([at[0], at[2], size[0], size[1], k % groups])
        if keys is None:
            keys = [[0.0, 0.0], [level, 0.0], [level + 0.08, -drop], [0.92, -drop], [1.0, 0.0]]
        ident = self.machine("slats", slats=rows, y=round(y, 2), h=thick, keys=[list(k) for k in keys],
                             groups=groups, period=period, ph=round(phase, 3), axis=axis, **opts)
        if line:
            before = (x0 - 1.8 if run > 0 else x1 + 1.8) if axis == "x" else (z0 - 1.8 if run > 0 else z1 + 1.8)
            across = (z0 + z1) / 2.0 if axis == "x" else (x0 + x1) / 2.0
            self.node(before if axis == "x" else across, y, across if axis == "x" else before, JUMP)
            order = list(range(0, n, hop)) if run > 0 else list(range(n - 1, -1, -hop))
            for k in order:
                self.ride(ident, k, JUMP)
        return ident

    def drawers(self, steps: Sequence[Sequence[float]], out: Sequence[float], size: Sequence[float] = (6.0, 5.0),
                reach: float = 5.2, period: float = 5.0, open_for: float = 0.55, lag: float = 1.3,
                deep: float = 2.0, phase: float = 0.0, line: bool = True, **opts: Any) -> int:
        """Drawers that slide out of a wall as steps and in again: ``steps`` are
        the middles of their tops when they are out, ``out`` the way they come
        (x, z), ``reach`` how far they slide -- all of their depth, so that the
        course's wall shuts flush over them.  Each is out for ``open_for`` of
        the ``period`` and comes ``lag`` seconds after the one before: a hop
        takes 1.2, and with less than that a racer who gets on late is left on
        one that slides in before the next can be reached.

        The line: every drawer in turn, jumping -- the mark before the first is
        the course's (``how=JUMP``)."""
        rows = [self.b.at(*q) + [size[0], size[1], round((-k * lag) % period, 3)] for k, q in enumerate(steps)]
        ident = self.machine("drawers", drawers=rows, dir=[float(out[0]), float(out[1])], reach=reach, h=deep,
                             period=period, ph=round(phase, 3),
                             keys=[[0.0, 1.0], [open_for, 1.0], [open_for + 0.09, 0.0], [0.9, 0.0], [1.0, 1.0]], **opts)
        if line:
            for k in range(len(steps)):
                self.ride(ident, k, JUMP)
        return ident

    def spout(self, x: float, y: float, z: float, rise: float = 18.0, r: float = 2.6, every: float = 4.2,
              blows: float = 1.7, phase: float = 0.0, on: Optional[Sequence[int]] = None, line: bool = True,
              **opts: Any) -> Any:
        """A jet that blows for ``blows`` seconds in every ``every``: whoever
        stands in it is thrown ``rise`` up and held there while it lasts.  Give
        the ledge it is for ``rise - 2`` or less.  ``on=(mover,)`` puts one on
        the back of each of a mover's bodies (``(mover, body)``: of one): x, y,
        z are then its place there (right, up, forward), ``every`` is made to go
        into the mover's round, so that it blows at the same places each time,
        and a list of their numbers comes back.

        The line: the mark it is stood in on."""
        spec: Dict[str, Any] = {"r": r, "rise": rise, "period": every, "on_for": round(blows / every, 4),
                                "ph": round(phase, 3)}
        if on is None:
            self.b.cyl([x, y + 0.06, z], [r * 2.0 + 0.8, 0.12, r * 2.0 + 0.8], self.t["trim"], collide=False)
            self.b.cyl([x, y + 0.1, z], [r * 1.6, 0.16, r * 1.6], "#16202a", collide=False)
            ident = self.machine("spout", p=self.b.at(x, y, z), **spec, **opts)
            if line:
                self.node(x, y, z, WALK, m=ident)
            return ident
        host = self.extra["machines"][on[0]]
        round_ = float(host["period"])
        every = round_ / max(1, int(round(round_ / every)))
        spec.update(period=round(every, 5), on_for=round(min(0.95, blows / every), 4))
        ids = []
        for k in range(host["n"]) if len(on) < 2 else [on[1]]:
            # (each at the same places on the way, not at the same moment)
            spec["ph"] = round((phase + float(host.get("ph", 0.0)) + k * round_ / host["n"]) % every, 3)
            ids.append(self.machine("spout", on=[on[0], k, x, y, z], **spec, **opts))
        if line:
            self.ride(on[0], None if len(on) < 2 else on[1], WALK, at=(x, z), m=ids)
        return ids

    def gaze(self, x0: float, x1: float, z0: float, z1: float, y: float, eyes: Sequence[Sequence[float]],
             shut: float = 2.6, wake: float = 0.9, open_for: float = 1.8, phase: float = 0.0, height: float = 14.0,
             grace: float = 0.45, back: Optional[Sequence[float]] = None,
             covers: Sequence[Sequence[float]] = (), below: float = 3.0,
             sweep: Optional[Sequence[float]] = None, every: float = 7.0, **opts: Any) -> int:
        """Eyes at ``eyes`` (x, y, z and the way they face) over the ground
        ``x0..x1, z0..z1`` at ``y`` and ``height`` above it: shut for ``shut``
        seconds, fluttering for ``wake``, then staring for ``open_for`` --
        whoever moves there meanwhile (more than ``grace`` seconds into it) is
        blown back to ``back``, or their checkpoint.  They cannot see into
        ``covers`` (rects).

        With ``sweep`` ``(half, yaw0, yaw1)`` the (first) eye never shuts: its
        head turns from ``yaw0`` to ``yaw1`` and back ``every`` seconds and sees
        ``half`` a radian either side of straight ahead (0.3 is narrow).

        No marks: every mark of the course whose leg is in its sight names it
        (``m=``)."""
        period = every if sweep else shut + wake + open_for
        lo, hi = self.b.at(x0, y, z0), self.b.at(x1, y, z1)
        hides = []
        for cx0, cx1, cz0, cz1 in covers:
            a, c = self.b.at(cx0, y, cz0), self.b.at(cx1, y, cz1)
            hides.append([a[0], c[0], a[2], c[2]])
        return self.machine("gaze", rect=[lo[0], hi[0], lo[2], hi[2]], y0=round(y - below, 2),
                            y1=round(y + height, 2), period=round(period, 3), shut=round(shut / period, 4),
                            wake=round(wake / period, 4), ph=round(phase, 3), grace_for=grace,
                            eyes=[self.b.at(e[0], e[1], e[2]) + [round(e[3], 3) if len(e) > 3 else 0.0]
                                  for e in eyes],
                            back=self.b.at(*back) if back is not None else None, covers=hides or None,
                            sweep=[round(v, 4) for v in sweep] if sweep else None, **opts)

    def walls(self, x0: float, x1: float, z0: float, z1: float, y: float,
              cuts: Sequence[Sequence[Sequence[float]]], axis: str = "x", run: int = 1, speed: float = 9.0,
              every: float = 2.8, height: float = 11.0, thick: float = 1.2, past: float = 0.0, phase: float = 0.0,
              line: bool = True, **opts: Any) -> int:
        """Walls that come down the lane ``x0..x1, z0..z1`` at whoever runs it
        (along ``axis``, up it with ``run`` 1), one ``every`` seconds, and go
        ``past`` its near end.  ``cuts`` are their holes, wall after wall: each
        a list of ``(u0, u1)`` or ``(u0, u1, v0, v1)``, across the lane from its
        middle and up from its floor.  Be in line with one, or be pushed.

        A hole to walk through is at least 3.4 across (4 along x) and 6 high;
        one to jump through has a sill of 2.4 to 5 and 9 or more over it.  The
        line: the mark 3 before the near end; the course's next node is the
        same past the far one."""
        lane = (z1 - z0) if axis == "x" else (x1 - x0)
        far, near = ((x1, x0) if axis == "x" else (z1, z0)) if run > 0 else ((x0, x1) if axis == "x" else (z0, z1))
        near -= run * past
        mid = (z0 + z1) / 2.0 if axis == "x" else (x0 + x1) / 2.0
        a = self.b.at(far, y, mid) if axis == "x" else self.b.at(mid, y, far)
        c = self.b.at(near, y, mid) if axis == "x" else self.b.at(mid, y, near)
        rows = []
        for holes in cuts:
            holes = [[float(v) for v in (tuple(h) + (0.0, 8.0) if len(h) == 2 else h)] for h in holes]
            rows.append({"holes": holes, "bricks": _bricks(lane, height, holes)})
        ident = self.machine("walls", a=a, b=c, w=round(lane, 2), h=height, th=thick, cuts=rows, period=every,
                             travel=round(abs(far - near) / speed, 4), ph=round(phase, 3), **opts)
        if line:
            before = (x0 if run > 0 else x1) if axis == "x" else (z0 if run > 0 else z1)
            before -= run * (past + 3.0)
            self.node(before if axis == "x" else mid, y, mid if axis == "x" else before, WALK, m=ident)
        return ident

    def orbs(self, start: Sequence[float], points: Sequence[Sequence[float]], land: Sequence[float],
             r: float = 2.2, speed: float = 25.0, floating: bool = False, holds: float = 0.0, catch: float = 0.55,
             step: float = 0.5, line: bool = True, **opts: Any) -> int:
        """A chain of orbs in mid-air: touch one and it flings you on to the
        next, and the last one down onto ``land`` (your feet).  The first is
        leapt for from ``start``, on a deck: put it 5 to 13 out and 5 to 11 up.
        ``speed`` is how fast you fly from one to the next (up to 30 apart);
        ``floating`` ones carry you across in a straight line.

        With ``holds`` (a period, on the beat clock) they are magnets: blue for
        ``catch`` of it, when they catch you and hold on, and red for the rest,
        when they throw you off to the next, which is ``step`` of the period
        behind -- the flight has to fit in while that one is blue.

        The line: ``start``."""
        first = points[0]
        away, up = math.hypot(first[0] - start[0], first[2] - start[2]), first[1] - start[1]
        if away > 14.0 or not 3.0 <= up <= 12.5:
            raise ValueError("the first orb is %.1f out and %.1f up from where it is leapt for" % (away, up))
        hops = []
        chain = [list(q) for q in points]
        for k, q in enumerate(chain):
            to = [chain[k + 1][0], chain[k + 1][1] - 2.7, chain[k + 1][2]] if k + 1 < len(chain) else list(land)
            d = math.dist([q[0], q[1] - 2.7, q[2]], to)
            hops.append([round(max(0.62, d / speed), 3), 0.0 if floating and k + 1 < len(chain) else 1.0])
        if holds:
            opts.setdefault("clock", "beat")
        ident = self.machine("orbs", pts=[self.b.at(*q) for q in chain], r=r, hops=hops,
                             land=self.b.at(land[0], land[1] + 0.2, land[2]),
                             hold=[holds, catch, step] if holds else None, **opts)
        if line:
            self.node(start[0], start[1], start[2], JUMP, m=ident)
        return ident

    def current(self, start: Sequence[float], points: Sequence[Sequence[float]], land: Sequence[float],
                r: float = 4.0, speed: float = 24.0, every: float = 0.0, runs: float = 0.0, phase: float = 0.0,
                how: int = JUMP, curve: bool = True, line: bool = True, **opts: Any) -> int:
        """A stream through the air along ``points`` (its middle), ``r`` round:
        jump into it from ``start`` and it carries you to its end at ``speed``
        and drops you on ``land``.  Its first point wants to be 5 to 11 out and
        3 to 9 over the deck.  With ``every`` it runs for ``runs`` seconds of
        each.

        The line: ``start``."""
        pts, cum, _ = self._curve(points, False, curve)
        end = points[-1]
        out = max(0.6, math.dist([end[0], end[1] - 2.7, end[2]], land) / 22.0)
        ident = self.machine("current", pts=pts, cum=cum, r=r, v=speed, out=round(out, 3),
                             land=self.b.at(land[0], land[1] + 0.2, land[2]), period=every or None,
                             on_for=round(runs / every, 4) if every else None, ph=round(phase, 3), **opts)
        if line:
            self.node(start[0], start[1], start[2], how, m=ident)
        return ident

    def magnet(self, x: float, y: float, z: float, r: float = 14.0, force: float = 15.0,
               beats: Sequence[Sequence[float]] = ((0.42, -1), (0.5, 0), (0.92, 1), (1.0, 0)), period: float = 4.0,
               phase: float = 0.0, height: float = 12.0, rect: Optional[Sequence[float]] = None,
               way: Sequence[float] = (1.0, 0.0), **opts: Any) -> int:
        """A magnet standing at (x, y, z) that reaches ``r`` and ``height`` up:
        blue it pulls (-1), red it pushes (1), changing over by ``beats``
        (``[until, pole]`` through the ``period``, 0 for off); ``[[1, -1]]`` only
        ever pulls.  You can lean against a ``force`` under 18; over 22 you
        cannot walk into it at all.  With ``rect`` it is a plate instead, working
        along ``way`` all over that ground.  ``g`` 0.5 makes jumps float while it
        pulls (a magnet overhead).

        No marks: the course's marks whose legs are in its reach name it."""
        spec: Dict[str, Any] = {"p": self.b.at(x, y, z), "r": r, "f": force, "beats": [list(q) for q in beats],
                                "period": period, "ph": round(phase, 3), "y0": round(y - 2.0, 2),
                                "y1": round(y + height, 2)}
        if rect is not None:
            lo, hi = self.b.at(rect[0], y, rect[2]), self.b.at(rect[1], y, rect[3])
            spec.update(rect=[lo[0], hi[0], lo[2], hi[2]], dir=[float(way[0]), float(way[1])])
        return self.machine("magnet", **spec, **opts)

    def climb(self, x: float, z: float, y0: float, y1: float, face: str, width: float = 6.0, speed: float = 17.0,
              wall: float = 4.0, every: float = 0.0, holds: float = 0.0, phase: float = 0.0,
              colour: Optional[str] = None, line: bool = True, **opts: Any) -> int:
        """A strip up a wall that you run straight up: (x, z) the middle of its
        foot on the wall's face, ``face`` the way that faces ("x-", "x+", "z-",
        "z+"), from ``y0`` to ``y1``, the ledge on top.  Builds the wall, ``wall``
        thick (0: the course has).  With ``every`` it only holds for ``holds``
        seconds of each.

        The line: the mark 4 out from its foot; the course's next node is on the
        ledge, straight on."""
        n = {"x-": (-1.0, 0.0), "x+": (1.0, 0.0), "z-": (0.0, -1.0), "z+": (0.0, 1.0)}[face]
        b = self.b
        alongx = abs(n[0]) > 0.5
        if wall:
            b.box([x - n[0] * wall / 2.0, (y0 + y1) / 2.0 - 0.6, z - n[1] * wall / 2.0],
                  [wall if alongx else width + 2.0, y1 - y0 + 1.2, width + 2.0 if alongx else wall],
                  colour or self.t["post"])
        ident = self.machine("climb", p=b.at(x, y0, z), n=[n[0], n[1]], w=width, y1=round(y1, 2), v=speed,
                             period=every or None, on_for=round(holds / every, 4) if every else None,
                             ph=round(phase, 3), **opts)
        if line:
            self.node(x + n[0] * 4.0, y0, z + n[1] * 4.0, WALK, m=ident)
        return ident

    def glider(self, x: float, y: float, z: float, land: Sequence[float], speed: float = 27.0, sink: float = 4.5,
               turn: float = 1.9, last: float = 14.0, zone: float = 5.0,
               lifts: Sequence[Sequence[float]] = (), line: bool = True, **opts: Any) -> int:
        """A rack of gliders at the edge of the deck at (x, y, z): step under it
        and one lifts you off, to fly where you look -- ``speed`` on, ``sink``
        down a second (faster nose down) -- until you land, jump off or have had
        ``last`` seconds.  ``land`` is what the bots make for: straight on, far
        enough down to sink to (their glide takes ``sink`` / 2 to ``sink`` + 15).
        ``lifts`` ``(x, z, r, up)`` are thermals.

        The line: the mark behind the rack; the course's next node is on the
        landing (a wide one: 20 or so)."""
        away = math.hypot(land[0] - x, land[2] - z)
        need = (y - land[1]) / (away / speed)
        if not sink * 0.5 < need < sink + 14.0 or away / speed > last - 1.0:
            raise ValueError("a glider from %.0f,%.0f has to sink %.1f a second to come down at its landing, %.1f "
                             "seconds on" % (x, z, need, away / speed))
        yaw = math.atan2(land[0] - x, land[2] - z)
        lo, hi = self.b.at(x - zone / 2.0, y, z - zone / 2.0), self.b.at(x + zone / 2.0, y, z + zone / 2.0)
        ident = self.machine("glider", p=self.b.at(x, y, z), rect=[lo[0], hi[0], lo[2], hi[2]], y=round(y, 2),
                             yaw=round(yaw, 4), v=speed, sink=sink, turn=turn, last=last,
                             land=self.b.at(*land),
                             lifts=[self.b.at(q[0], 0.0, q[1])[::2] + [q[2], q[3]] for q in lifts] or None, **opts)
        if line:
            back = zone / 2.0 + 3.0
            self.node(x - math.sin(yaw) * back, y, z - math.cos(yaw) * back, WALK, m=ident)
        return ident

    def memory(self, x0: float, z0: float, y: float, along: int = 6, across: int = 4, axis: str = "x", run: int = 1,
               size: float = 5.0, gap: float = 0.8, paths: Optional[Sequence[Sequence[int]]] = None, seed: int = 1,
               ways: int = 5, step: float = 0.42, dark: float = 4.0, back: float = 2.4, phase: float = 0.0,
               colours: Optional[Sequence[str]] = None, material: str = "", line: bool = True, **opts: Any) -> int:
        """A field of tiles, ``along`` by ``across``, from its corner (x0, z0) at
        ``y``: the true ones light one after another, ``step`` seconds apart, then
        it is dark for ``dark``; step on a wrong one and it drops for ``back``
        seconds.  The way through is one of ``ways`` (or of ``paths``: lists of
        tile numbers, counting across first), another one each round.  You cross
        along ``axis`` (from its far end with ``run`` -1).

        The line: the mark 2.5 before it, in the middle; the course's next node
        is the same past it."""
        b = self.b
        pitch = size + gap
        tints = list(colours or (self.t["stone_a"], self.t["stone_b"]))
        tag = "mem%d_" % len(self.extra["machines"])
        tiles = []
        for i in range(along):
            for j in range(across):
                u, v = size / 2.0 + i * pitch, size / 2.0 + j * pitch
                x, z = (x0 + u, z0 + v) if axis == "x" else (x0 + v, z0 + u)
                key = tag + str(i * across + j)
                with b.detached() as parts:
                    b.box([x, y - DECK_T / 2.0, z], [size, DECK_T, size], tints[(i + j) % len(tints)], studs=True,
                          material=material)
                b.dynamic(key, parts, on=True, group="memory")
                at = b.at(x, y, z)
                tiles.append([key, at[0], at[2], size, size])
        if paths is None:
            paths = _paths(along, across, ways, seed)
        if run < 0:
            paths = [list(reversed(q)) for q in paths]
        longest = max(len(q) for q in paths)
        ident = self.machine("memory", tiles=tiles, y=round(y, 2), paths=[list(q) for q in paths], step=step,
                             period=round(longest * step + dark, 3), back=back, ph=round(phase, 3), **opts)
        if line:
            deep, wide = along * pitch - gap, across * pitch - gap
            u = -2.5 if run > 0 else deep + 2.5
            self.node(x0 + (u if axis == "x" else wide / 2.0), y, z0 + (wide / 2.0 if axis == "x" else u), WALK,
                      m=ident)
        return ident

    def stamps(self, spots: Sequence[Sequence[float]], y: float, size: Sequence[float] = (6.0, 6.0),
               up: float = 11.0, tall: float = 5.0, every: float = 2.0, n: int = 1,
               order: Optional[Sequence[int]] = None, phase: float = 0.0, hit: str = "back", **opts: Any) -> int:
        """``n`` blocks (a rubber stamp, a foot, a falling star) that go round
        ``spots`` (x, z) on the floor at ``y`` in ``order``, one thump ``every``
        seconds each: whoever is under one is back at their checkpoint, or with
        ``hit="knock"`` knocked flying.

        No marks: the course's marks whose legs pass under them name it, and
        stand clear of the spots."""
        return self.machine("stamp", spots=[self.b.at(q[0], y, q[1])[::2] for q in spots], y=round(y, 2),
                            w=size[0], d=size[1], up=up, th=tall, period=every, n=n,
                            seq=list(order) if order is not None else None, ph=round(phase, 3),
                            hit=hit if hit != "back" else None, **opts)

    def power(self, x: float, y: float, z: float) -> None:
        """Where a power-up turns up."""
        self.b.cyl([x, y + 0.1, z], [3.4, 0.2, 3.4], self.t["glow"], material="neon",
                   collide=False, alpha=0.5)
        self.b.mark("power", x, y, z)

    # ------------------------------------------------------------- the start
    def start(self, x: float, y: float, z: float, yaw: float, width: float = 34.0,
              depth: float = 22.0) -> Tuple[float, float, float]:
        """The start deck: two lanes, red and blue, behind a gate that drops
        at GO.  Returns the middle of the gate line."""
        b = self.b
        c, s = math.cos(yaw), math.sin(yaw)
        fx, fz = s, c                       # forward
        rx, rz = c, -s                      # right
        # the deck itself, laid out along +z and turned
        hw, hd = width / 2.0, depth / 2.0
        corners = [(x + rx * a + fx * f, z + rz * a + fz * f) for a in (-hw, hw) for f in (-hd, hd)]
        x0, x1 = min(p[0] for p in corners), max(p[0] for p in corners)
        z0, z1 = min(p[1] for p in corners), max(p[1] for p in corners)
        front = ("x1" if fx > 0.5 else "x0" if fx < -0.5 else "z1" if fz > 0.5 else "z0")
        self.deck(x0, x1, z0, z1, y, colour=self.t["start"], skip=(front,))
        gx, gz = x + fx * hd, z + fz * hd
        # the lanes painted on the deck, and the spawns
        for team, side, colour in (("red", -1, "#d84a3a"), ("blue", 1, "#3a7ad8")):
            lx, lz = x + rx * side * hw / 2.0, z + rz * side * hw / 2.0
            b.box([lx, y + 0.03, lz], [abs(rx) * (hw - 2.0) + abs(fx) * (depth - 2.0), 0.06,
                                         abs(rz) * (hw - 2.0) + abs(fz) * (depth - 2.0)],
                  colour, collide=False, alpha=0.55)
            for k in range(8):
                a = side * (3.0 + (k % 4) * (hw - 5.0) / 3.0)
                f = -hd + 4.0 + (k // 4) * 5.0
                b.team_spawn(team, x + rx * a + fx * f, y, z + rz * a + fz * f, yaw=yaw)
        # the gate: a bar across the front of each lane, switched off at GO
        with b.detached() as parts:
            b.box([gx, y + 3.0, gz], [abs(rx) * width + abs(fx) * 1.0, 6.0,
                                      abs(rz) * width + abs(fz) * 1.0], self.t["gate"],
                  material="glass", alpha=0.6)
        b.dynamic("gate", parts, on=True, group="gate")
        # its posts stand on the deck just behind the gate line
        for side in (-1, 1):
            px = gx + rx * side * (hw - 1.0) - fx * 1.5
            pz = gz + rz * side * (hw - 1.0) - fz * 1.5
            b.box([px, y + 4.5, pz], [2.0, 9.0, 2.0], self.t["arch"])
        bx, bz = gx - fx * 1.5, gz - fz * 1.5
        b.box([bx, y + 10.0, bz], [abs(rx) * width + abs(fx) * 2.0, 2.0,
                                   abs(rz) * width + abs(fz) * 2.0], self.t["arch"],
              decal="t~SKY SPRINT~%s~#ffffff~%.2f" % (self.t["arch"], width / 2.0))
        return gx, y, gz

    # -------------------------------------------------------------- finish
    def done(self, fall_y: float, twist: str, **extra: Any) -> None:
        """Hand the course's numbers to the rules.  A twist of the course's own
        says here what it does: ``twist_rates`` ({"hammer": 1.5, "beat": 1.6,
        "laser": 1.3, "wind": 1.4}: which clocks run faster), ``twist_fx``
        ({"gravity", "speed", "jump", "belts", "lift"}: everybody's, times this)
        and ``twist_text`` (the banner: warn, warnSub, on, onSub, off, colour,
        chip).  ``music`` and the like are the course's own business."""
        if self.extra["machines"]:
            area_rules.load("sky_sprint")
            for m in sky_machines.Machinery(self.extra).items:
                # how far each can reach, for the browser as for the rules
                m.s["box"] = [round(v, 2) for v in m.extent()]
            # what draws them: static/js/worlds/sky_machines.js
            self.b.rig("ss_machines", 0.0, 0.0, 0.0)
        self.b.extra.update({k: v for k, v in self.extra.items() if v})
        self.b.extra.update({"fall_y": fall_y, "twist": twist, "checkpoints": self.cps,
                             "route_len": len(self.route)})
        self.b.extra.update(extra)


# ================================================================== helpers
def _bricks(width: float, height: float, holes: Sequence[Sequence[float]]) -> List[List[float]]:
    """What is left of a wall ``width`` by ``height`` with ``holes`` cut out of
    it, as rects ``[u0, u1, v0, v1]`` (``u`` from its middle)."""
    half = width / 2.0
    edges = sorted({-half, half} | {max(-half, min(half, u)) for h in holes for u in h[:2]})
    out: List[List[float]] = []
    for u0, u1 in zip(edges, edges[1:]):
        if u1 - u0 < 1e-6:
            continue
        mid, v = (u0 + u1) / 2.0, 0.0
        for h in sorted((h for h in holes if h[0] < mid < h[1]), key=lambda h: h[2]) + [[0, 0, height, height]]:
            if h[2] - v > 0.05:
                row = [round(u0, 3), round(u1, 3), round(v, 3), round(min(h[2], height), 3)]
                # (one with the same top and bottom beside it: one brick)
                same = next((q for q in out if q[1] == row[0] and q[2:] == row[2:]), None)
                if same is not None:
                    same[1] = row[1]
                else:
                    out.append(row)
            v = max(v, h[3])
    return out


def _paths(along: int, across: int, ways: int, seed: int) -> List[List[int]]:
    """Ways through a field of tiles, from its first row to its last: a step
    on, or one or two to the side and then on, never back beside itself (so
    that there is only one way along it)."""
    rng = random.Random(seed * 7919 + along * 31 + across)
    found: List[List[int]] = []
    for _ in range(400):
        j = rng.randrange(across)
        path = [j]
        for i in range(1, along):
            path.append(i * across + j)
            if i == along - 1:
                break
            turn = rng.choice((0, 0, -1, 1, -1, 1))
            for _ in range(rng.choice((1, 1, 2)) if turn else 0):
                if 0 <= j + turn < across:
                    j += turn
                    path.append(i * across + j)
        if path not in found and len(path) > along:
            found.append(path)
        if len(found) >= ways:
            break
    return found or [[i * across for i in range(along)]]
