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

And a course may bring **machines** nobody else has (app/game/worlds/
sky_machines.py): :meth:`Course.machine` puts one down, ``haz=`` waits for it
like any other hazard, :meth:`Course.aboard` is a mark on one of its moving
decks, ``ride=`` one where it takes you along and ``use=`` one where E is
pressed (a lever) if the way on is not clear.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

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
                                            # the course's own (sky_machines.py)
                                            "machines": []}
        self.hazards = 0
        self.dyn = 0
        self.rides = 0

    # ------------------------------------------------------------- the line
    def node(self, x: float, y: float, z: float, how: int = WALK, **extra: Any) -> None:
        """The next point on the line; ``how`` is how to get from here to the
        one after (walk, jump, or walk onto the pad).  ``haz`` (a hazard's id,
        or a list of them) or ``blink`` (a tile group) says what to wait out
        here first."""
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
               force: float = 40.0, colour: Optional[str] = None, look: str = "") -> int:
        """A pinball bumper standing on the deck at ``y``: solid, and whoever
        touches it is thrown off it (its cap lights as it fires).  With a
        ``look`` of the course's own only its solid is built here: the course's
        script draws it (SkySprint.look)."""
        b = self.b
        c = colour or self.t.get("bumper", self.t["pad"])
        b.cyl([x, y + h / 2.0, z], [r * 2.0, h, r * 2.0], c)
        entry = {"c": b.at(x, y, z), "r": r, "h": h, "f": force, "id": self.hazards}
        if look:
            entry["look"] = look
        else:
            b.cyl([x, y + 0.2, z], [r * 2.0 + 0.8, 0.4, r * 2.0 + 0.8], "#f4f4f8", collide=False, material="metal")
            b.cyl([x, y + h + 0.25, z], [r * 2.0 + 0.3, 0.5, r * 2.0 + 0.3], "#f4f4f8", collide=False)
        self.extra["bumpers"].append(entry)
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

    # ------------------------------------------------- the course's own kinds
    # (what they are: app/game/worlds/areas/sky_sprint/<course>.py, or one of
    # the stock movers, "wheel" and "track", in app/game/worlds/sky_machines.py;
    # what they look like: static/js/worlds/sky_sprint/<course>.js)
    def machine(self, kind: str, x: float, y: float, z: float, **spec: Any) -> int:
        """One of the course's own machines, standing at (x, y, z).  Everything
        else it is told goes to its formulas as it is, except what is a place:
        a point under a key ending in ``_p``, a list of points under one ending
        in ``_ps``, and a rectangle [x0, x1, z0, z1] called ``rect``, ``zone``
        or anything ending in ``_rect`` are given in the course's own
        coordinates and moved to where it stands.  ``period`` is how long its
        cycle lasts on its clock and ``ph`` how far into it (seconds) it
        starts; ``tw`` 1 has it there only while the twist is on, ``hint`` is a
        line shown to whoever comes near one (within ``hint_r``), and ``label``
        what the bots call this one.  Nothing is built: the course builds
        whatever it stands on or comes out of.  Returns its id, for ``haz=``,
        ``ride=`` and :meth:`aboard`."""
        b = self.b

        def tidy(value: Any) -> Any:
            if isinstance(value, float):
                return round(value, 4)
            if isinstance(value, (list, tuple)):
                return [tidy(v) for v in value]
            return value
        entry: Dict[str, Any] = {"id": self.hazards, "kind": kind, "p": b.at(x, y, z)}
        for key, value in spec.items():
            if key.endswith("_ps"):
                value = [b.at(*p) for p in value]
            elif key.endswith("_p"):
                value = b.at(*value)
            elif key in ("rect", "zone") or key.endswith("_rect"):
                lo, hi = b.at(value[0], 0.0, value[2]), b.at(value[1], 0.0, value[3])
                value = [lo[0], hi[0], lo[2], hi[2]]
            entry[key] = tidy(value)
        self.extra["machines"].append(entry)
        self.hazards += 1
        return self.hazards - 1

    def aboard(self, machine: int, how: int = WALK, car: Optional[int] = None, dx: float = 0.0,
               dz: float = 0.0, **extra: Any) -> None:
        """The next mark on the line is on one of a machine's moving decks --
        ``car`` says which, or whichever comes by -- ``dx, dz`` off the middle
        of it.  You get there from the mark before when it can be reached,
        stand there while it carries you, and leave for the next mark
        (``how``: walk off, or jump) when that can be."""
        where = next(m["p"] for m in self.extra["machines"] if m["id"] == machine)
        entry: Dict[str, Any] = {"i": len(self.route), "seg": self.cps + 1, "how": how, "on": machine}
        if car is not None:
            entry["car"] = car
        if dx or dz:
            entry["off"] = [round(dx, 2), round(dz, 2)]
        entry.update(extra)
        self.b.points.setdefault("route", []).append(dict(entry, p=list(where)))
        self.route.append({"p": (where[0] - self.b.ox, where[1], where[2] - self.b.oz), "how": how, "on": machine})

    def _place_aboard(self) -> None:
        """A mark on a moving deck is nowhere in particular: for whatever only
        wants to know about where on the course it is (the progress bar, a
        racer who has lost the line) it is on the way between the last mark on
        firm ground and the next."""
        marks = self.b.points.get("route") or []
        for k, mark in enumerate(marks):
            if mark.get("on") is None:
                continue
            before = next((m for m in reversed(marks[:k]) if m.get("on") is None), None)
            after = next((m for m in marks[k:] if m.get("on") is None), None)
            ends = [m for m in (before, after) if m is not None]
            if len(ends) == 2:
                i0, i1 = marks.index(before), marks.index(after)
                f = (k - i0) / float(i1 - i0)
                mark["p"] = [round(before["p"][a] + (after["p"][a] - before["p"][a]) * f, 2) for a in range(3)]
            elif ends:
                mark["p"] = list(ends[0]["p"])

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
        """Hand the course's numbers to the rules.

        ``fall_y``: below this you have fallen off.  ``twist``: its twist, one
        of the ones there are or one of the course's own, which also needs
        ``twist_rates`` (how much faster it runs the clocks: {"hammer": 1.4,
        "laser": 1.3, "beat": 1.5, "wind": 1.2}, any of them) and
        ``twist_text`` (its words: warn, warnSub, on, onSub, off, chip, and its
        colour).  ``twist_every`` [least, most] seconds between them,
        ``twist_for`` how long one lasts, ``warn`` how long before it is
        announced, ``round_seconds`` and ``accent`` (the course's colour)."""
        self._place_aboard()
        self.b.extra.update({k: v for k, v in self.extra.items() if v})
        self.b.extra.update({"fall_y": fall_y, "twist": twist, "checkpoints": self.cps,
                             "route_len": len(self.route)})
        self.b.extra.update(extra)
