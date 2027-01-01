# Sky Sprint (obstacle race) -- how to add one course, end to end

Read `COMMON.md` first (how to work, look, land). This file replaces reading the world's code: sky_sprint.py (2700
lines), sky_sprint.js (5000) and the kit. What it says was run, not remembered: the skeletons in sections 3 and 8 are a
real course that passed every check as they stand (this file was cut up and run).

STATUS: everything here is landed on the shared branch (62bdc00): `git rebase claude/peaceful-davinci-qg5a5h` first, and again if
`static/js/worlds/sky_machines.js` is not in your tree.

**If you began with an earlier copy of this file**, what has changed since (run `mapcheck --area <id>` again after the rebase):
- The browser half is there: section 8, and in `eventtests` the script checks (section 10). A machine kind of your own needs its
  `SkyMachines.register` twin, a twist of your own all seven words of `twist_text`.
- Bots no longer walk off a mover that is still under way (they fell off the front of long ones): a `clear` of your own that waits for the
  stop is not needed any more, and does no harm.
- Toes over the flank of something rising are nudged aside, not lifted onto it. A bot falls when what it stands on goes from under it.
- `c.memory`: bots line up along the deck with the first tile and go straight off the last, so both decks want the field's whole width.
- The server's `use` hook is gone: E is the browser's `use(m, body, ctx)`, which says so to the rules with `ctx.tell(m, e, n)` -> `told`.

## 1. The game on every course

Two teams of eight, Red Rockets and Blue Comets, race one course in the sky: a start deck behind a gate, **checkpoints**
in order, a **finish**. A checkpoint is a point for the team (+3 for the first racer there), the finish pays 12 9 7 5 4 3
2 1 by place, a rival bonked off is 2. Fall below `fall_y` and you are back at your last checkpoint. Power-ups (spring shoes,
rocket, feather, bubble) turn up on spots. Every 36-50 s the course's **twist** runs for 12-20 s. Rounds are 200-240 s,
two per course. Whoever is home watches from the finish deck.

Everything that moves is a function of four clocks (`hazard`, `hammer`, `laser`, `beat`) that the server sends out: the server
(for bots), each browser (for its own person) and mapcheck work the same motion out from the same numbers. A twist runs
some of the clocks faster.

**What the best courses have** (musicbox, airships, spookspire): 18-40 route marks, 250-550 units of line, 3-4 checkpoints and
a finish, 5-8 different obstacles, climbing 40-80 units from start to finish, 40-60 rigs of 15-27 kinds, 700-1250 parts,
4-5 cameras, 2-4 power-ups, 60-90 s for a good run. Yours should beat them. Aim for **7-9 set pieces, at least 4 of them on
machines**, each looking like nothing else in the game, with a place to breathe (a checkpoint deck) between.

## 2. Your files

| file | what is in it |
|---|---|
| `app/models/areas/sky_sprint/<id>.py` | `AREA`, `TWIST`, `BADGES`, `SPEECH` (+ `describe`, `CANNED`): plain data, imports nothing of the game |
| `app/game/maps/events/sky_sprint/<id>.py` | the course: `HALF SKY AMBIENT GROUND FOG`, `build(b)` |
| `app/game/worlds/area_rules/sky_sprint/<id>.py` | machines and a twist of your own. **Optional**: leave it out if the stock machines do |
| `static/js/worlds/sky_sprint/<id>.js` | rigs, machine looks (and your own machines' browser half), arrival scene, world-page picture, sounds |
| `tools/thumbstudio/sets/sky_sprint/<id>.js` | the studio picture's set: another agent does it from `guide/thumbstudio.md` |

Your id is in `ORDER` already; the course joins the rotation when the first two files exist. Your slot on the big map is fixed
by your place in `ORDER`. Build with everything in **your own coordinates** (centre 0,0); `b.at(x, y, z)` turns a point into the
map's -- only needed for points you hand to `c.machine(...)` yourself.

## 3. The skeleton (runs as it stands)

### app/models/areas/sky_sprint/ministry.py
```python
"""The Ministry of Paperwork: what the website and the bots' chat know of it."""
AREA = {"name": "The Ministry of Paperwork",
        "blurb": "Race a form to the Minister's desk before five: filing drawers for steps, walls with "
                 "a hole in the shape of you, and a stamp the size of a house."}
TWIST = {
    "kind": "deadline",                                   # = Course.done(twist=...): yours alone
    "line": "Five to five! The whole Ministry is panicking!",   # what a bot hears as it starts
    "mind": "mind the stamps",                            # in a few words
    "says": "the clock strikes five to five and every stamp in the Ministry comes down twice as fast",
    "place": "a floating office tower in the summer sky",
}
BADGES = []
SPEECH = []
```
`says` is strung into the world's description after "On the newest courses ": a clause with no capital, no full stop, no
place name. A badge is `("ss_<id>_x", "Name", "ss_<id>_x", [1, 5, 15, 40], ["Rank", "Rank", "Rank", "Rank"], "What you did.",
"em_ss_<id>_x", "times")`: as many ranks as thresholds; give it from the rules with `self.w.badge(player, "ss_<id>_x")`; paint the
emblem in your slot of static/js/engine/world_emblems.js. SPEECH rows are `("ss_<id>_y", "Title", 25, "What happened.")`, fired with
`self.w._event("ss_<id>_y", player, player.team)`, and then the module must have `describe(kind, event, name, team)` returning
`(text, "actor"|"ally"|"enemy"|"neutral")` and `CANNED = {(kind, relation): ["ow", ...]}` for each. Both are optional.

### app/game/maps/events/sky_sprint/ministry.py
```python
"""The Ministry of Paperwork: a floating office tower (the smallest course that has everything).

    start (-120,30,0) -> the in-tray (mover) -> CP1 (-76,30,0) -> the paperweight -> the filing
    cabinet (drawers) -> CP2 (-26,43,0) -> the corridor of regulations (walls) -> FINISH (36,43,0)
"""
from __future__ import annotations

import math

from ..kit import ArenaArea
from .common import JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#3a9ae8", "horizon": "#e8f6ff", "sun": [0.4, 0.8, 0.3], "clouds": 0.5, "tint": "#fffdf4"}
AMBIENT = "#d0dce8"
GROUND = "#8ab8d8"
FOG = 820.0
THEME = {
    "deck": "#f4ecd8", "trim": "#c8302a", "trim_m": "", "under": "#d8ccb0", "post": "#8a7a5a",
    "stone_a": "#c8e8d8", "stone_b": "#f4ecd8", "rail": "#8a7a5a", "arch": "#2a6a5a",
    "finish": "#c8302a", "glow": "#fff4c0", "pad": "#ff8a5a", "boost": "#ffb020", "belt": "#5a5e66",
    "roller": "#8a8e96", "hub": "#5a5e66", "start": "#fffaf0", "gate": "#c8302a", "look": "",
    "ring": "#c8a040", "grate": "#8a8e96",
}


def build(b: ArenaArea) -> None:
    b.void = True
    b.kill_y = -60.0
    b.rig("ss_cloudsea", 0.0, -20.0, 0.0, w=940.0, d=880.0, n=110, wind=[1.6, 0.6], colour="#ffffff",
          shade="#c8d8e8", size=1.4)
    b.rig("ministry_forms", -40.0, 60.0, 0.0, r=70.0, n=24)
    b.rig("ministry_clock", -100.0, 52.0, -16.0)
    c = Course(b, THEME)
    # the start deck, a gate and 16 spawns on it; yaw is the way the race sets off (pi/2 = +x)
    c.start(-120.0, 30.0, 0.0, math.pi / 2.0, width=26.0, depth=18.0)     # its front edge is x -111
    c.node(-114.0, 30.0, 0.0)
    # the in-tray: a mover from edge to edge (its mark, and the one on it, are laid for you)
    c.mover([(-106.8, 30.0, 0.0), (-86.2, 30.0, 0.0)], size=(8.0, 8.0), speed=9.0)
    c.deck(-82.0, -58.0, -7.0, 7.0, 30.0)
    c.node(-79.0, 30.0, 0.0)
    c.checkpoint(-76.0, 30.0, 0.0, "the in-tray", yaw=math.pi / 2.0, r=5.0)
    # a machine of the course's own; the mark before it names it
    weight = c.machine("ministry_weight", p=b.at(-67.0, 33.0, 0.0), reach=11.0, r=1.8, period=3.4)
    c.node(-73.0, 30.0, 0.0, m=weight)
    c.node(-60.0, 30.0, -1.0, JUMP)
    # the filing cabinet: the wall is the course's, the drawers slide out of it towards -z
    b.box([-47.5, 37.0, 5.0], [19.0, 18.0, 6.0], "#8ab8a0")
    c.drawers([(-53.0, 33.5, -0.6), (-46.0, 37.0, -0.6), (-39.0, 40.5, -0.6)], out=(0.0, -1.0))
    c.deck(-34.0, -14.0, -7.0, 7.0, 43.0, skip=("x1",))
    c.node(-30.0, 43.0, 0.0)
    c.checkpoint(-26.0, 43.0, 0.0, "the filing cabinet", yaw=math.pi / 2.0, r=5.0)
    # the corridor: three walls in turn, each with its hole, drawn by the course's own script
    c.walls(-8.0, 22.0, -7.0, 7.0, 43.0, cuts=[[(-6.0, -1.0)], [(1.0, 6.0)], [(-2.5, 2.5)]], look="ministry_wall")
    c.deck(-14.0, 26.0, -7.0, 7.0, 43.0, skip=("x0", "x1"))
    c.deck(26.0, 48.0, -10.0, 10.0, 43.0, skip=("x0",))
    c.node(25.0, 43.0, 0.0)
    c.checkpoint(36.0, 43.0, 0.0, "the Minister's desk", yaw=math.pi / 2.0, r=7.0, finish=True)
    c.node(36.5, 43.0, 0.0)
    c.power(-64.0, 30.0, 5.0)
    b.camera(-140.0, 50.0, 34.0, -96.0, 30.0, 0.0)
    b.camera(-70.0, 58.0, 34.0, -44.0, 36.0, 0.0)
    b.camera(-20.0, 64.0, 34.0, 10.0, 43.0, 0.0)
    for name, x, z in (("reception", -120.0, 0.0), ("the filing cabinet", -46.0, 0.0), ("the corridor", 8.0, 0.0)):
        b.landmark(x, z, name)
    c.done(fall_y=8.0, twist="deadline", twist_every=[36.0, 50.0], twist_for=14.0, warn=3.0, round_seconds=200.0,
           accent="#c8302a", twist_rates={"hammer": 1.6, "laser": 1.4},
           twist_text={"warn": "FIVE TO FIVE", "warnSub": "Somebody has looked at the clock...",
                       "on": "DEADLINE!", "onSub": "The stamps, the drawers and the walls all hurry",
                       "off": "They have let it slide until tomorrow", "colour": "#ff6a5a", "chip": "DEADLINE"})
```

### app/game/worlds/area_rules/sky_sprint/ministry.py
```python
"""The Ministry of Paperwork's own rules: the paperweight that swings on its chain."""
from __future__ import annotations

import math

from ... import sky_machines
from ...sky_machines import Machine, phase


@sky_machines.register
class Weight(Machine):
    """A ball at ``p`` swinging ``reach`` either way across the line, once a
    ``period``: it knocks you the way it is going."""

    kind = "ministry_weight"                         # prefix your kinds, sounds, looks and rigs with your id
    clock = "hammer"
    events = {"weighed": "m_ministry_weighed"}       # an effect's "e" -> the counter it adds to
    tallies = ("m_ministry_past",)                   # counters its "tally" adds to
    tests = (("the paperweight swings at racers, or past them", ("m_ministry_weighed", "m_ministry_past")),)

    def at(self, t):
        a = 2.0 * math.pi * phase(t, self.s["period"], self.s.get("ph", 0.0))
        x, y, z = self.s["p"]
        return [x, y, z + math.sin(a) * self.p("reach")], 1.0 if math.cos(a) > 0 else -1.0

    def extent(self):
        x, y, z = self.s["p"]
        r = self.s["reach"] + 4.0
        return [x - 5.0, x + 5.0, y - 8.0, y + 4.0, z - r, z + r]

    def touch(self, body, t, dt):
        (x, y, z), way = self.at(t)
        pos, mem = body.pos, body.of(self)
        if abs(pos[0] - x) < 3.0 and abs(pos[1] - self.s["p"][1]) < 4.0:
            if math.hypot(pos[0] - x, pos[2] - z) < self.s["r"] + 1.1:
                return {"knock": (0.0, way, 36.0, 14.0), "e": "weighed"}
            if not mem.get("past"):
                mem["past"] = True
                return {"tally": "m_ministry_past"}
            return None
        mem["past"] = False
        return None
```
The browser half of this machine and the rest of the script: section 8.

## 4. Numbers

- Body 2.4 (x) by 1.8 (z), 5.4 tall, eye 5 up. Runs 22 a second. A jump leaves at 34, gravity 62: up 9.3, a flat one lasts 1.1 s
  and carries 24 for a person, about 22 for a bot. Step up: 2.1.
- **Design to**: gaps to 12 (14 at the most), rises to 6 (7 at the most: bots come in at 8.2), landings 7 or wider (5 is hard
  for a person), walkways 6 or wider with nothing beside them, 4 for a deliberate squeeze. Drops onto a deck are free: use them.
- Between two obstacles leave 5 or more of still deck, or the first knocks people into the second.
- A jump pad: `up` 54 rises 22, 62 rises 30, 70 rises 38 (up*up/124 less 1.5 for bots).
- Fair hazards show themselves for 0.6 s or more, are open for at least half their cycle, and repeat every 2.5-5 s.
- `fall_y`: 10-20 under the lowest deck. `kill_y` stays -60.

## 5. The line

The bots, the progress bar and mapcheck all follow the **route marks**, in the order you lay them.
`c.node(x, y, z, how=WALK, **what)`: a mark standing on the deck at `y`; `how` is how to get **from it to the next one**.

- Straight legs: a bot runs straight at the next mark. Put one wherever the way bends, at the edge a jump leaves from
  (1.5-2 in from the edge), and where the jump comes down (the middle of the landing). `JUMP`: jumps as it leaves. `PAD`: the mark
  is on a pad.
- `haz=id` (what a hazard helper returned), `blink=group`, `crumble=[keys]`, `colour=group`: wait here until the way is clear.
  `m=id` or `m=[ids]`: the leg has to do with these **machines**. All of them say something about the leg that *starts* here.
- Rides and portals: `zip=id`, `cannon=id`, `carry=id`, `portal=id` on the mark where you board; `lift=1` on the mark at the foot of an updraft.
- First mark: just inside the gate. Last mark: on the finish. Marks before a `c.checkpoint(...)` belong to it, so lay them in the
  order they are run. Checkpoints and the finish stand on decks that keep still.
- After a machine helper with `line=True` (the default) the next `c.node` you lay is **where you come off it**.

A checkpoint's arch spans `2*(r+1)`: `r=5` wants a deck 13 or wider across it, `yaw` the way you run through it (0 = +z, pi/2 = +x).

## 6. The kit

`b` is the map builder in your coordinates: `b.box([x,y,z], [w,h,d], colour, **kw)`, `b.cyl`, `b.sphere`, `b.cone`, `b.wedge`,
`b.add("hexprism"|"torus"|..., p, s, c)`; kw: `studs=True`, `material="metal"|"neon"|"glass"`, `alpha=`, `r=[rx,ry,rz]`,
`collide=False`, `decal=...`. `p` is the middle. `b.rig(kind, x, y, z, yaw=0, **params)` (lists of three under keys ending `_p` are
placed for you), `b.camera(x,y,z, tx,ty,tz)`, `b.landmark(x, z, name)`, `with b.detached() as parts: ...` then `b.dynamic(key, parts,
on=True, group="")` for a solid the rules switch on and off.

`c = Course(b, THEME)`. Every theme key in the skeleton is needed.

| platforms and marks | |
|---|---|
| `c.start(x, y, z, yaw, width=34, depth=22)` | the start deck, gate and spawns; its front edge is `depth/2` on |
| `c.deck(x0, x1, z0, z1, y, colour=, trim=, skip=("x1",))` | a slab, top at `y`, 1.2 thick, 2.4 with its skirt; `skip` the sides that butt against another deck |
| `c.stones([(x,y,z)...], size=6, shape="box"\|"cyl")` | stepping stones (lay the marks yourself) |
| `c.pillar(x, z, top, bottom, r=1.6)`, `c.rail(x0, z0, x1, z1, y)` | supports; a rail nobody is stopped by |
| `c.node`, `c.checkpoint(x, y, z, name, yaw=, r=8, finish=False)`, `c.power(x, y, z)` | the line; a power-up spot |

| obstacles that were there already | returns / names |
|---|---|
| `c.pad(x,y,z, up=62, forward=0, yaw=0, r=2.6)`, `c.jelly(x0,x1,z0,z1,y, colour, up=50)` | mark on it: `PAD` |
| `c.boost(x,y,z, yaw)`, `c.belt(x0,x1,z0,z1,y, vx, vz)`, `c.log(x0,x1,z0,z1,y, v)` | nothing to name |
| `c.sweeper(x,y,z, r, h=2.2, arms=2, speed=1.4)`, `c.hammer(px,py,pz, length, axis, amp=1, period=2.6)`, `c.laser(ax,ay,az, bx,bz, move, period=3)` | `haz=` |
| `c.roller(ax,ay,az, bx,by,bz, r=1.6, period=4, travel=2.4, twist=False)`, `c.crusher(x0,x1,z0,z1,y, up=9, period=3.4, twist=False)`, `c.flames(x0,x1,z0,z1,y, period=3, on=0.4)` | `haz=` |
| `c.puncher(x,y,z, dx,dz, reach=6)`, `c.tide(x0,x1,z0,z1, lo, hi, period=14)`, `c.bumper(x,y,z, r=2.2, force=40)` | `haz=` |
| `c.blinking(group, period, on, phase)` + `c.tile(key, x0,x1,z0,z1,y, colour, group)`, `c.crumble(key, ...)`, `c.colour_floor(group, tiles, y, colours)` | `blink=`, `crumble=[keys]`, `colour=` |
| `c.turntable(x,y,z, r, w=0.6)`, `c.updraft(x0,x1,z0,z1,y, top, lift=24)`, `c.lowg(x0,x1,z0,z1,y0,y1, g=0.5)`, `c.ice(...)`, `c.zone("wind"\|"taffy", ...)` | updraft: `lift=1` |
| `c.zipline(start, end, sag=2, speed=34)`, `c.cannon(x,y,z, target, pitch=0.8)`, `c.swing(dock_a, dock_b, length)`, `c.shuttle(a, b, period=8, via=)`, `c.portal(x,y,z, dest)` | `zip=` `cannon=` `carry=` `carry=` `portal=` |

Read a helper's docstring in common.py before you use it. The owner asked for **new** obstacles: use the old ones as
connecting tissue, restyled (`look=`), never as the main event.

## 7. The stock machines

New kinds. Each helper adds the machine, its static parts, its marks and the bots' data in one call, and returns its number.
All of them take `look="<name>"` (your own drawing, section 8), `c=[colours]`, `clock="hammer"|"laser"|"beat"|"hazard"`, `phase=` (seconds),
`tw=1` (only there while the twist is on) and `twist={...}` (its own numbers while the twist is on, eased in over 1.2 s: any spec key a
row below names in *italics*).

| helper | what it is; what to give it |
|---|---|
| `c.mover(points, size=(8,8), speed=10, dwell=1.6, loop=False, stops=(), n=1, bob=0, turn=False, beads=None, low=None, oneway=False, bounce=0, board=WALK, leave=WALK, start=None, line=True)` | **A platform that travels and carries you** (keep its speed when you jump off). There and back, or round a `loop`; 2 points make a line, more a smooth curve. `points` are the middle of its top. Leave a gap of 0.2 to a deck it docks against (walk on), or 3-8 and `board=JUMP` (then give `start=(x,y,z)`). Vertical: needs `start=`. `n` share the way evenly. `turn=True` (loops) faces it along its way: then its solid is `beads=[(right, forward, side)...]`, squares along its back 5 apart. `low`: bots do not stay on below this height. `oneway`: falls to the last point and starts again: use n=3+. `bounce=42` throws up 14 whoever lands (a jelly): `leave=JUMP`. speed 6-14; between stops it peaks at half as much again. *bob, bounce, low* |
| `c.ride(machine, body=None, how=WALK, at=(right, forward))` | **A mark on a machine**: whichever body comes by, or that one. For chains: `line=False` on each mover, then `node(edge, JUMP)`, `ride(m1, how=JUMP)`, `ride(m2, how=JUMP)`, `node(far deck)`. Two marks on one back make a bot walk along it |
| `c.slats(x0,x1,z0,z1,y, n=7, axis="x", drop=7, period=5, level=0.42, groups=2, keys=None, hop=2, run=1)` | **Heddles**: every other slat level while the rest are `drop` down, then they change places. Marks on every `hop`-th slat, jumping. `keys=[[phase, offset]...]` for a motion of your own (raised ones are hurdles). Slats 4 wide. *keys* |
| `c.drawers(steps, out=(dx,dz), size=(6,5), reach=5.2, period=5, open_for=0.55, lag=1.3)` | **Drawers** sliding out of your wall as steps: `steps` the middles of their tops when out, 6-7 apart, 3-4 up each. Mark before the first is yours, `JUMP`. Keep `lag` over 1.2 |
| `c.spout(x,y,z, rise=18, r=2.6, every=4.2, blows=1.7)` | **A jet** that throws you `rise` up and holds you there while it blows. Ledge: `rise-2` or less up, its near edge 2-8 from the jet. `on=(mover,)`: on the back of each of a mover's bodies, x,y,z then right, up, forward on it. *rise, on_for* |
| `c.gaze(x0,x1,z0,z1,y, eyes=[(x,y,z,yaw)], shut=2.6, wake=0.9, open_for=1.8, grace=0.45, back=None, covers=[], sweep=None, every=7)` | **Red light, green light**: move while they stare and you are blown back to `back` or your checkpoint. `covers=[(x0,x1,z0,z1)]` are blind spots. `sweep=(half, yaw0, yaw1)`: an eye that never shuts on a head that turns. No marks: every mark whose leg is in sight takes `m=`. *shut, wake, sweep, grace_for* |
| `c.walls(x0,x1,z0,z1,y, cuts, axis="x", run=1, speed=9, every=2.8, height=11, thick=1.2, past=0)` | **Walls with holes** come down the lane at you. `cuts`: wall after wall, each a list of holes `(u0, u1)` or `(u0, u1, sill, top)`, across from the lane's middle. A hole: 3.4+ across (4+ if you run along z), 6+ high; one with a sill (2.4-5): 9+ over it. Your deck under the lane, 5+ beyond each end; mark 3 before it is laid. `past=6` with a gap before the lane pushes people right off |
| `c.orbs(start, points, land, r=2.2, speed=25, floating=False, holds=0, catch=0.55, step=0.5)` | **Bounce orbs**: touched in the air, each flings you to the next, the last onto `land`. First orb 5-13 out and 5-11 up from `start`; then up to 30 apart, any direction. `floating`: straight lines (star to star). `holds=4`: **magnets**: blue catches and holds you, red throws you on. *haste* |
| `c.current(start, points, land, r=4, speed=24, every=0, runs=0, how=JUMP)` | **A stream** through the air that carries you along `points` and drops you on `land`. Enter 5-11 out, 3-9 up. `every`/`runs`: only runs that long. *v* (its speed), *on_for* |
| `c.magnet(x,y,z, r=14, force=15, beats=((.42,-1),(.5,0),(.92,1),(1,0)), period=4, rect=None, way=(1,0), g=None)` | **Pulls (-1, blue) and pushes (1, red)** whoever is near, or with `rect` everybody on that ground along `way`. Under 18 you can lean against it, over 22 you cannot. `g=0.5`: floaty jumps while it pulls. No marks: name it. *f, beats* |
| `c.climb(x, z, y0, y1, face="x+", width=6, speed=17, wall=4, every=0, holds=0)` | **A strip up a wall** you run straight up. (x, z) the middle of its foot, `face` the way the wall looks. Builds the wall unless `wall=0`. Next node: on the ledge, straight on. *v* |
| `c.glider(x,y,z, land, speed=27, sink=4.5, turn=1.9, last=14, zone=5, lifts=[(x,z,r,up)])` | **Take hold and fly** where you look (nose down: faster) until you land or let go. Rack 2-3 in from the deck's edge; landing 20+ wide, 8-60 lower, up to 300 off: it refuses what cannot be reached. *v, sink* |
| `c.memory(x0, z0, y, along=6, across=4, axis="x", run=1, size=5, gap=0.8, step=0.42, dark=4, back=2.4, ways=5)` | **A path to remember**: the true tiles light one by one, then it is dark and the wrong ones drop. Another way each round. The decks before and after it as wide as the field (bots walk along them to be in line with the first tile); marks 2.5 before (laid) and after (yours) in the middle |
| `c.stamps(spots, y, size=(6,6), up=11, tall=5, every=2, n=1, order=None, hit="back"\|"knock")` | **A block that thumps down** on one spot after another. No marks: stand marks clear of the spots (3+ from their edges), legs passing under them take `m=`. `tw=1, hit="knock"` with a look of your own is a meteor shower. |

`c.machine(kind, **numbers)` adds one of any kind, yours included; points and rects in it have to be placed: `b.at(x, y, z)`.

Obstacles combine: `m=[a, b]` waits for both; `haz=` and `m=` together too. A machine's leg may cross belts and rollers (the bots hop
those). Bots make mistakes on all of them, more the less sure-footed they are set.

**Twists.** In `c.done`: `twist="kind"`, `twist_every=[36, 50]`, `twist_for=12..20`, `warn=3`; `twist_rates={"hammer": 1.5, "beat": 1.6, "laser":
1.3, "wind": 1.4}` runs clocks faster (up to 2); `twist_fx={"gravity": 0.6, "speed": 1.2, "jump": 1.15, "belts": -1, "lift": 1.3}` is
everybody's, times this; `twist_text` the banner (all seven keys). With `tw=1` machines and `twist=True` rollers and crushers, and
`twist={...}` on machines, most twists need no code. For the rest, in your rules module:
```python
@sky_machines.twist
class Deadline(sky_machines.Twist):
    kind = "deadline"
    tallies = ("m_ministry_deadline",)
    tests = (("the deadline comes", ("m_ministry_deadline",)),)
    def on(self, moment): self.w.counts["m_ministry_deadline"] += 1      # and run(dt, moment) every tick, off(moment)
```
A person must be able to finish during the twist: mapcheck proves the legs at the ordinary rates only.

## 7b. A machine of your own, in the rules

One class, registered, in `area_rules/sky_sprint/<id>.py`. `self.s` is its dict of numbers, `self.p("key")` one of them with the twist eased in,
`t` its clock's time. Everything but `kind` has a default. **A machine is a function of `t`**: same answer for same numbers, no state, no
random; that is why the server, every browser and mapcheck agree. (`hashed(seed, k, n)` is a die they all roll the same.)

| hook | when it is asked, and for what |
|---|---|
| `setup()`, `link()` | once, as the course is made; then when all its machines are (`self.course.by_id[id]`). Set `self.bodies` here if it has solid bodies |
| `pose(k, t)` -> `(x, y, z, yaw)` or None | where solid body `k` is: the engine collides with it, **carries whoever stands on it**, and pushes whoever is in its way |
| `shapes(k, t)` -> `[[ox, oz, w, d, y0, y1], ...]` | that body's boxes about its pose (default `self.s["body"]`); may change with `t` (a moon that wanes) |
| `footing(k, t)`, `stay` | may a bot land on body `k` then, and for how long it wants to be able to stand there |
| `extent()` -> `[x0, x1, y0, y1, z0, z1]` | everywhere it can reach. Nothing is asked of it for a body outside: get this wrong and it does nothing. Worked out for you if it has bodies, or `rect`+`y`, or `p`+`r` |
| `touch(body, t, dt)` -> effect or None | every tick for every body in its extent |
| `cycle()` | seconds until it repeats (default its `period`) |
| `clear(leg, body, T)` | may a bot set off now? Default: the run is rehearsed against `touch` and the solids. Usually enough |
| `steer(leg, body, T, order)`, `pilot(leg, body, T, dt)` | change a bot's order while it crosses; or fly the whole leg (see Gaze, Walls, Glider in sky_machines_stock.py) |
| `events`, `tallies`, `tests` | counters, and the rows the headless test wants to see at least once |
| `start(moment)`, `tick(dt, moment)` | the server's copy: a round begins; every tick. `self.w` is the world (None in mapcheck), `self.riders(k)` who stands on body `k` |
| `snapshot()`, `state()` | what the browsers must know that a clock cannot tell them: many times a second, or when it changes |
| `happened(player, e, n, moment)`, `told(player, e, msg, moment)`, `fell(player, moment)` | an effect came to a racer; a browser says so, or that E was pressed at it (False: ignore it); somebody fell |

`body` has `pos` (feet), `vy`, `airborne`, `speed` (its own legs), `wish` (x, z: the way they are going), `look`, `pitch`, and `of(self)`, a dict to
remember it by. **An effect** is a dict of: `push` (vx, vz) carried along this tick; `vy` upward speed now, exactly so with `g: 0`; `g`, `legs`
how much gravity / own running it keeps until the next tick; `fling` (vx, vy, vz, seconds) thrown until it lands; `knock` (dx, dz, force=40,
up=16); `back` True or a point; `e` (+ `n`) something to count, hear and see: **give it only on the first tick**, using the memory dict;
`tally` a counter without a word.

Three patterns: a **hazard** is `touch` returning `knock` or `back` (the paperweight above). A **moving solid** is `self.bodies = n` in `setup`, `pose`,
and `body=[[0, 0, w, d, -h, 0]]` in its spec (`y` of the pose is then the top): riding, pushing, bots boarding (`c.ride`) all follow. One
that depends on **who stands on it** (scales, a pedal) keeps a number in `tick` from `self.riders(k)`, uses it in `pose`, and sends it with `snapshot`:
move it slowly (under 4 a second), because browsers hear of it a moment late.

## 8. The script: static/js/worlds/sky_sprint/<id>.js

One file, five blocks: machines, rigs, sounds, arrival scene, world-page picture. It is loaded in the Game View **and** on the
website (for the picture alone), so every block asks first whether what it needs is there. This one runs as it stands:

```js
/* The Ministry of Paperwork (app/game/maps/events/sky_sprint/ministry.py): the
   browser half of its paperweight, its moving scenery, its arrival scene and
   its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var CREAM = '#f4ecd8', RED = '#c8302a', MINT = '#8ab8a0', BRASS = '#c8a040', INK = '#1a1a1e';
  var Rigs = global.Rigs, SM = global.SkyMachines, GA = global.GameAudio;

  // ============================================================= machines
  if (SM) {
    // the same sums as Weight in area_rules/sky_sprint/ministry.py
    SM.register('ministry_weight', {
      clock: 'hammer',
      at: function (m, t) {
        var a = 2 * Math.PI * SM.phase(t, m.s.period, m.s.ph), p = m.s.p;
        return { p: [p[0], p[1], p[2] + Math.sin(a) * SM.p(m, 'reach')], way: Math.cos(a) > 0 ? 1 : -1 };
      },
      touch: function (m, body, t, dt) {
        var w = this.at(m, t), pos = body.pos;
        if (Math.abs(pos[0] - w.p[0]) < 3 && Math.abs(pos[1] - m.s.p[1]) < 4 &&
            Math.hypot(pos[0] - w.p[0], pos[2] - w.p[2]) < m.s.r + 1.1) {
          return { knock: [0, w.way, 36, 14], e: 'weighed' };
        }
        return null;
      },
      draw: function (pen, m, t, ctx) {
        var w = this.at(m, t).p, top = [m.s.p[0], m.s.p[1] + 26, m.s.p[2]], r = m.s.r;
        var f = Rigs.frame(w, t, 1);
        pen.part(f, 'sph', [0, 0, 0], [r * 2, r * 2, r * 2], BRASS, { m: 'metal' });
        pen.part(f, 'torus', [0, 0, 0], [r * 2.2, 0.5, r * 2.2], RED);
        pen.rod(w, top, 0.25, INK, { m: 'metal' });
        pen.part(Rigs.frame(top, 0, 1), 'box', [0, 0.6, 0], [4, 1.2, 4], MINT);
      },
      heard: function (m, e, msg, ctx) { SM.play(ctx, 'ss_ministry_clang', SM.where(ctx, msg), 0.9); }
    });
    // a look of its own for a stock machine: spec look='ministry_wall' on c.walls(...)
    SM.look('ministry_wall', function (pen, m, t, ctx) {
      for (var k = 0; k < m.bodies; k++) {
        var f = SM.frame(m, k, t);                    // null while that wall is not there
        if (!f) continue;
        SM.KINDS.walls.shapes(m, k, t).forEach(function (b) {
          pen.part(f, 'box', [b[0], (b[4] + b[5]) / 2, b[1]], [b[2], b[5] - b[4], b[3]], CREAM, { st: 1 });
        });
      }
    });
  }

  // ================================================================= rigs
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash;

    /* Forms flapping round the tower like gulls; in the deadline, twice as fast. */
    Rigs.register('ministry_forms', function (spec) {
      var R = spec.r || 50, n = spec.n || 16;
      return {
        radius: R + 60,
        draw: function (pen, t, ctx) {
          var tw = ctx && ctx.twist ? ctx.twist() : null, busy = tw && tw.on ? 2 : 1;
          for (var i = 0; i < n; i++) {
            var a = t * (0.1 + hash(i) * 0.1) * busy + i / n * TAU, rr = R * (0.5 + 0.5 * hash(i * 3.1));
            var f = frame([spec.p[0] + Math.cos(a) * rr, spec.p[1] + Math.sin(t * 0.7 + i) * 5 + hash(i * 7) * 24,
                           spec.p[2] + Math.sin(a) * rr], -a, 1);
            var flap = Math.sin(t * 6 * busy + i) * 0.5;
            pen.part(child(f, [0, 0, 0], 0, 0, flap), 'box', [0.7, 0, 0], [1.4, 0.06, 2.0], '#ffffff');
            pen.part(child(f, [0, 0, 0], 0, 0, -flap), 'box', [-0.7, 0, 0], [1.4, 0.06, 2.0], CREAM);
          }
        }
      };
    });

    /* The Ministry's clock: five to five, always, until it is not. */
    Rigs.register('ministry_clock', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t, ctx) {
          var tw = ctx && ctx.twist ? ctx.twist() : null, f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'cyl', [0, 0, 0], [12, 1.4, 12], BRASS, { rx: Math.PI / 2, m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 0.5], [10.6, 1.0, 10.6], '#fffaf0', { rx: Math.PI / 2 });
          var min = tw && tw.on ? t * 2 : -TAU / 12, hour = TAU * 5 / 12;
          pen.part(child(f, [0, 0, 1.1], 0, 0, -min), 'box', [0, 2.2, 0], [0.4, 4.4, 0.2], INK);
          pen.part(child(f, [0, 0, 1.2], 0, 0, -hour), 'box', [0, 1.5, 0], [0.6, 3.0, 0.2], RED);
          for (var h = 0; h < 12; h++) {
            var a = h / 12 * TAU;
            pen.part(f, 'box', [Math.sin(a) * 4.5, Math.cos(a) * 4.5, 1.05], [0.35, 0.35, 0.1], INK);
          }
        }
      };
    });
  }

  // =============================================================== sounds
  if (GA && GA.register) {
    GA.register('ss_ministry_clang', function (vol) {
      [420, 631, 947].forEach(function (f) { this.tone({ type: 'triangle', freq: f, freqEnd: f * 0.97, dur: 0.5, gain: 0.07 * vol }); }, this);
    });
    // the twist's own tune: 'ss_twist_' + its kind (a stock one plays if there is none)
    GA.register('ss_twist_deadline', function (vol) {
      for (var i = 0; i < 5; i++) this.later(i * 150, function () { this.tone({ type: 'square', freq: 880, dur: 0.07, gain: 0.08 * vol }); });
    });
  }

  // ======================================================== arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, seg = K.seg, lerp = K.lerp, outBack = K.outBack, wobble = K.wobble;
    var SSI = global.SkySprintScenes || {}, racer = SSI.racer || function () {}, titleText = SSI.titleText;
    Intro.register('ss_ministry', {
      name: 'The Ministry of Paperwork',
      tagline: 'In at the bottom, up the filing cabinets, through the regulations -- and sign for it before five.',
      accent: RED,
      cues: [[0.4, 'ss_whoosh', 0.5], [1.7, 'ss_ministry_clang', 0.9], [3.0, 'ss_go', 0.5]],      // [seconds, sound, volume]
      shakes: [[1.7, 6, 0.4]],                                                                    // [seconds, how far, how long]
      tagY: 640, tagAt: 3.2,
      setup: function (r) {                       // r() is the scene's own dice: 0 to 1
        var d = { forms: [] };
        for (var i = 0; i < 40; i++) d.forms.push([K.between(r, 0, VW), K.between(r, 80, 620), K.between(r, 0.5, 1.4), r() * 6]);
        return d;
      },
      draw: function (ctx, t, d) {                // a 1600 x 900 stage; t runs 0 to 7
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#3a9ae8'); sky.addColorStop(1, '#e8f6ff');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        for (var f = 0; f < 7; f++) {             // the tower, storey on storey
          ctx.fillStyle = f % 2 ? CREAM : MINT;
          ctx.fillRect(1020 + f * 14, 820 - f * 110, 440 - f * 28, 104);
        }
        d.forms.forEach(function (p) {
          var x = (p[0] + t * 60 * p[2]) % VW, y = p[1] + Math.sin(t * 2 + p[3]) * 20;
          ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 3 + p[3]) * 0.6);
          ctx.fillStyle = '#ffffff'; ctx.fillRect(-14 * p[2], -18 * p[2], 28 * p[2], 36 * p[2]);
          ctx.restore();
        });
        racer(ctx, lerp(-60, 980, seg(t, 0.3, 5)), 820, 0.9, t, 0, false);
        ctx.fillStyle = '#8a7a5a'; ctx.fillRect(0, 820, VW, 80);
      },
      title: function (ctx, t, d, run) {          // run.info.name, run.alpha
        var k = outBack(seg(t, 1.4, 1.7), 1.4);
        ctx.save();
        ctx.globalAlpha = run.alpha;
        ctx.translate(560, 250 - (1 - k) * 420);
        ctx.rotate(-0.06 + wobble(t, 1.7, 0.03, 14, 4));
        ctx.strokeStyle = RED; ctx.lineWidth = 14; ctx.strokeRect(-500, -110, 1000, 220);
        titleText(ctx, (run.info.name || 'The Ministry of Paperwork').toUpperCase(), 0, 0, 900, 90, RED, '#fffaf0', 8);
        ctx.restore();
      }
    });
  }

  // =================================================== world-page picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var cap = function (c) { return [{ t: 'cyl', p: [0, 6.0, 0], s: [2.1, 0.5, 2.1], c: c }, { t: 'box', p: [0, 5.8, 1.2], s: [1.7, 0.12, 0.9], c: c }]; };
    Thumbs.registerWorld('ss_ministry', {
      sky: { top: '#3a9ae8', horizon: '#e8f6ff', sun: [0.4, 0.8, 0.3], clouds: 0.5, tint: '#fffdf4' },
      camera: [[34, 22, 40], [0, 8, -4], 54],     // from, at, how wide
      build: function (parts, k) {
        k.box([0, -0.6, 0], [30, 1.2, 14], CREAM, { st: 1 });
        k.box([0, 9, -12], [26, 20, 6], MINT);
        for (var i = 0; i < 3; i++) k.box([-8 + i * 7, 3 + i * 4, -6], [6, 2, 6], CREAM, { st: 1 });
        k.shape('sph', [8, 6, 2], [4, 4, 4], BRASS, { m: 'metal' });
        k.player(-6, 2, 0.6, { y: 0, anim: 'run', time: 0.3, wear: cap('#e8463a') });
        k.player(-1, -6, 0.2, { y: 8, anim: 'jump', time: 0.5, wear: cap('#3a8ae8') });
      }
    });
  }
})(window);
```

**Rigs** (`static/js/game/rigs.js`: read its head, 70 lines). `Rigs.register(kind, function (spec, ctx) { return {radius, update(dt, t, ctx),
draw(pen, t, ctx), event(kind, msg, ctx)}; })`. `frame(p, yaw, scale)`, `child(f, offset, rx, ry, rz, scale)`; `pen.part(f, shape, offset, size, colour,
{rx, ry, rz, a, m: 'neon'|'metal'|'glass', st: 1 studs, dec: decal})`; `pen.rod(a, b, width, colour)`. `t` is the wall clock. `ctx`: `players()`, `viewer()`,
`sound(name, at, volume)`, `twist()` {kind, on}, `clocks()` {ht, hc, lc, bt} to keep time with the course, `extra()`. `event` hears `cp` (msg.finish),
`twist`, `fell`, `mx`... People: `SkySprintFolk.person(pen, f, pose)` with `Mannequin` poses (see honeycomb's beekeeper); shared rigs: `ss_cloudsea`,
`ss_balloons`, `ss_sunrays`, `ss_gear`, `ss_torch`, `ss_snowfall`, `ss_orbiter`, `ss_chase`. **`eventtests` wants 4 kinds or more; aim for 15-25.**

**Looks.** A machine draws itself plainly in the theme's colours until its spec says `look="<id>_something"` and your script has
`SM.look('<id>_something', function (pen, m, t, ctx) {...})` (or `{draw, heard}`; `heard` returning true silences the kind's own sound). Do this for
every machine: it is where your course stops looking like the others. `m.s` its numbers, `m.bodies` how many solid ones, `SM.frame(m, k, t)` the
frame body `k` rides in, or null; `SM.p(m, 'key')` a number with the twist in it; `m.st` a scratch pad of its own. **What you draw has to be what
people stand on**: the solid is `m.s.body` (`[ox, oz, w, d, y0, y1]`, the top at the frame's y), or `SM.KINDS[m.kind].shapes(m, k, t)`. Useful there:
`SM.KINDS.spout.blowing(m, t)` (-1 quiet, else 0..1) and `.foot(m, t)`; `gaze.lid(m, t)` 0..1, `.staring(m, t)`, `.facing(m, t)`; `walls.cut(m, k, t).holes`;
`orbs.blue(m, i, t)`, `.after(m, i)`, `m.s.pts`; `current.running`, `SM.along(m.s.pts, m.s.cum, s)`; `magnet.pole(m, t)`; `climb.holds`; `memory.path(m)` with
`m.s.tiles[i]` = [key, x, z, w, d] (the tiles themselves are parts of your course: `colours=`, `material=`); `stamp.head(m, j, t)` = [x, height, z, spot, phase];
`SM.wing(pen, frame, colours, flap)` the stock glider. To keep a stock look and add to it: `SM.KINDS.mover.draw(pen, m, t, ctx); ...`.

**A machine of your own, in the browser**: `SM.register(kind, {clock, init(m), pose(m, k, t), shapes(m, k, t), touch(m, body, t, dt), draw, heard, state(m, data),
snap(m, data), use(m, body, ctx), prompt(m, body)})`. `init` sets `m.bodies`. `pose`, `shapes` and `touch` are the Python ones line for line: the same effects,
with lists for tuples (`push: [vx, vz]`, `back: true`), `SM.of(body, m)` for `body.of(self)`; leave `tally` out. Same helpers, same names: `phase smooth keyed
hashed turned wrap clamp mod along nearest thrown rising p of`. Use `SM.mod`/`SM.phase`, never bare `%` (it goes negative here and not in Python).
`eventtests` then asks both the same few thousand questions and names the first answer that differs. `ctx` there has besides the rigs' `playerPos(id)`,
`myId()`, `body()`, `toast(text, 'bad')`, `tell(m, e, n)` (to the server's `told`).

**The arrival scene** is a 2D canvas film, 7 s, 1600 x 900: `setup(r)`, `draw(ctx, t, d)`, `title(ctx, t, d, run)`; `AreaIntro.kit` has `seg(t, a, b)` 0..1, `lerp`,
`outBack`, `inOut`, `wobble`, `sputter`, `dot`, `additive`, `roundRect`, `stars`, `between`; `SkySprintScenes.racer(ctx, x, y, scale, t, phase, inTheAir)`. Look at three
others (`shots.py sky_sprint --intros --times 1,3,5`) and make yours unlike them.

## 9. What mapcheck insists on

`mapcheck` must end `0 problem(s) in total`. For a course it is mostly the **routes** row, which runs a simulated body along every leg:

- *a bot stops at the edge ... mark a jump, or close the gap*: a WALK leg over a gap of more than a toe. Decks that meet must
  meet (same y, or a step of 2 at most).
- *fell, at ...*: the jump is too long, too high, or its line clips something. The place it fell from is the clue.
- *never got there (at ...)*: something solid stands in the straight line between two marks (often a checkpoint post, or your own prop).
- *route N stands on a pad that is not its own*; *the landing is ... not level*: move the mark.
- For machines the body is flown by the bots' pilot, setting out at 16 moments of the cycle, from one still mark to the next still one;
  all 16 must arrive. *(setting out 1.4 s into a 5.0 s cycle)* says when it goes wrong, *on 11 -> 12* which leg of a chain. "waiting for the
  moment" at the end of a *never got there*: it never saw a chance -- the bodies never come near enough, or your `clear` never says yes.
- *it runs through the spout (machine 3): name it (m=3)*: an ordinary leg meets a machine: give its mark `m=`, or move it.

The geometry rows, and how courses usually break them: **z-fighting**: two decks overlapping at one height (butt them, `skip=` the trim on
the shared sides), a sign flush with its wall (stand it off 0.06+). **decor over a void**: a deck's trim or a painted plate that sticks out past
what is under it: `skip` that side. **loose decor**: a `collide=False` part that touches nothing. **walk-through clutter**: something without
collision that looks solid where people walk: make it solid or move it. **lights in the air**: neon that is not fixed to anything.
**spawns/playfield**: a prop on the start deck.

## 10. Checks

    SLOT=/tmp/claude-0/s/292981544626/scratchpad/slot.sh
    $SLOT python3 tools/mapcheck.py sky_sprint --area <id>                  # 2 s: after every change to the line
    $SLOT python3 tools/eventtests.py sky_sprint --solo <id> --only play    # 5 s: 14 bots race it for 8 minutes
    $SLOT python3 tools/eventtests.py sky_sprint --solo <id>                # the lot: script, map, play
    $SLOT python3 tools/shots.py sky_sprint <id> --out <dir> --rigsettle 0.5 --rigtime 1003 --cam=x,y,z,tx,ty,tz --cam=...
    $SLOT python3 tools/shots.py sky_sprint <id> --out <dir> --intros --times 1,3,5      # and --thumbs

Cameras are in your own coordinates. The machines are drawn as at `--rigtime`: another second, another moment of theirs. Look at a few.

The script checks prove that the browser and the server agree, solid for solid and touch for touch, that every machine draws without
tripping (your looks too), that your twist's seven words are all there and shown, that a person stands still on what moves, and that a **person's** legs (they speed up and slow down, which a bot's do not) make every machine's leg from most starts:
*4 -> 9 (slats): 1 of 5, fell* is a leg only a bot can do. Widen it.

In the play run look at `racers finish` (finishes against rounds x 14: most of the field should be home; `falls` 1-3 a bot a round is
lively, 10 is a broken leg) and at your machines' own rows. A row that fails with zeroes: nobody met that machine.

## 11. Traps

- Points among a machine's numbers that you write yourself are the map's, not yours: `p=b.at(...)`. The helpers place theirs.
- `yaw` 0 looks along +z, pi/2 along +x. A mover's `at=(right, forward)` turns with it; without `turn` it is just (x, z).
- The rects are `(x0, x1, z0, z1)` everywhere, low before high. `c.walls`' `u` runs with the other axis (up in z when you run along x).
- Lay the marks in running order, and the helper calls that lay marks with them: a `c.mover(...)` in the wrong place in the file is a line that
  doubles back.
- A `turn`ing mover faces along its line, and at a stop that comes from the points either side: put the ones before and after a stop in line
  with it, or it docks broadside, a gap away. Walked on or off sideways, the deck lies along its flank, 0.3 clear.
- A racer waits where the mark is: keep marks 3+ clear of what sweeps, thumps and shoves, and of a deck's edge where a wall can push them.
- Standing on something at one height as a mover's top at its dock: leave 0.2 between them, never overlap (it pushes people about).
- What a machine helper draws is drawn by the browser: it has no parts in the map, and mapcheck's geometry rows know nothing of it.
- A drawer, slat or mover is only there some of the time: mapcheck does not know that your own prop stands in its way. Look at pictures.
- Everybody falls here. Think of what is under each set piece: `fall_y`, and nothing solid below the line to land on and be stuck
  (a body that lands on a cloud island under the course is out of the race until it jumps off: keep islets 25+ to the side, or `collide=False`).
- Do not stand the finish deck in a machine's way: people who are home hang about on it.

## 12. Read these for ...

musicbox.py/.js: the richest course and the most inventive restyling of old obstacles; airships: big set pieces, rides; spookspire: interiors,
mood, a twist with its own machinery; weatherworks and honeycomb: compact and clear, the best first read; icepalace: ice, a palace to run
through; gamenight: props at giant scale; beanstalk: a vertical course.
sky_machines.py (the framework: its docstring), sky_machines_stock.py (13 worked machines, simplest first: Magnet, Climb, Spout, Stamp, Drawers),
sky_machines.js (their twins and their plain looks, to beat).
