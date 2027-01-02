# Prop Panic (prop hunt) -- how to add one place, end to end

Read `COMMON.md` first (how to work, look, land). This file replaces reading the world's code: `prop_panic.py` (3400 lines),
`prop_twists.py` (1200), `prop_panic.js` (2500), the catalogue and the kits. **What it says was run, not remembered**: the
skeleton in section 3 is a real place that passed every check (`--solo`: 38 of 38), with its pictures looked at.

STATUS: the framework is on the shared branch (`git rebase claude/peaceful-davinci-qg5a5h` to have it). Beside this file:
`prop_panic_example/` -- `data.py place.py rules.py script.js`, a second complete place whose twist is a *flock of creatures*
(always about, walking the bots' paths), and `kinds.txt`, all 220 things that exist already with sizes, hp and metal;
`decals_builtin.jpg`, 107 patterns the engine can already paint, by name.

## 1. The game in every place

Two teams of up to eight, Dust Bunnies (red) and Feather Dusters (blue). One **hides**, one **seeks**; next round the other way
round; two rounds per place, then the server moves on. 40 s countdown: hiders run off and become things, seekers stand blind in
**the pen**. Then its door opens and the round runs `round_seconds` (yours: 250) or until every hider is found.

A **hider** looks at any real prop within 14 and presses E to become it (R turns it a quarter); it *is* that size: a teapot has a
teapot's hull. Tools: taunt (noise, 2-6 points), 2 decoys, scurry (1.6x for 3 s). Third person. A **seeker** (a player's body, first
person) has a popper (20 damage, range 140; **shooting a real prop costs 4 health**), a sniffer (every 30 s, says how near), 2 glitter bombs
(show up what they hit). A found hider watches the rest. In the last minute every hider squeaks every 20 s.

So a place is good when: **every room has a stock of things that belong there** (3+ of most kinds: a hider needs a crowd of its own
sort), sight lines are broken, every room has two doors, there are high and low places, and nothing looks like a lone teapot on a lawn.
Its **twist** forces hiders to move, choose or react about once a minute. It must be fair (a warning, a way out), readable at once on
both sides, and played by the bots of both teams.

## 2. Your files, in the order to write them

| file | what is in it |
|---|---|
| `app/models/areas/prop_panic/<id>.py` | `AREA TWIST DISGUISES BADGES SPEECH describe CANNED`: plain data, imports nothing of the game |
| `app/game/maps/events/prop_panic/<id>.py` | the place, and the things to hide as that it brings (`cat.extend`) |
| `app/game/worlds/area_rules/prop_panic/<id>.py` | the rules: one `Twist` class |
| `static/js/worlds/prop_panic/<id>.js` | rigs, decal painters, sounds, the twist's client half; under `// ==== arrival and picture ====` its arrival scene and diorama |
| `tools/thumbstudio/sets/prop_panic/<id>.js` | the studio picture's set: a later agent makes it from `guide/thumbstudio.md`, not the builder |
| `static/js/engine/world_emblems.js` | **shared**: only inside your slot `// ---- prop_panic: <id>`: one emblem per badge |

The place joins the rotation, the website and the tests when the first two files exist (`ORDER` has your id already). Nothing else
needs touching: not catalogue.py, not prop_panic.py, not prop_panic.js. Start from the files in `prop_panic_example/` (`sed
s/penguins/<id>/g`) or from section 3, get `--solo <id>` green while the place is still small, land, then grow it.

Names: everything of yours starts with your id -- rig kinds (`<id>_flag`), messages, painters, sounds (`pp_<short>_...`), badges
(`pp_...`), emblems (`em_pp_...`). `AreaIntro` and `Thumbs` names are exactly `pp_<id>`. The twist's `kind` is any new word, the same
in four places: data `TWIST["kind"]`, the place's `extra["twist"]`, `Twist.kind`, `PPTwists.register(kind`.

## 3. The skeleton (runs as it stands)

### app/models/areas/prop_panic/penguins.py
```python
"""Penguin Station Zero (Prop Panic): what the web side knows about it."""
from __future__ import annotations

AREA = {"name": "Penguin Station Zero",
        "blurb": "A research hut at the bottom of the world, and a dinner bell nobody dares to miss."}
TWIST = {
    "kind": "bell",                                      # = the rules' Twist.kind = the place's extra["twist"]
    "mind": "be indoors for the bell",                   # website, in brackets after the name
    "says": "a dinner bell rings and shows up any hider still out in the open",   # a clause: no capital, no full stop
    "line": "The dinner bell! Anyone out in the open gets shown up.",             # the bots hear it as the twist starts
    "hide": "The dinner bell! Get a roof over you before it stops.",              # the same for hiders (optional)
    "place": "an Antarctic research station",            # what kind of place it is (optional)
}
DISGUISES = 2                                            # how many kinds cat.extend adds (yours: 15-30)
BADGES = [("pp_bell_ringer", "Bell Ringer", "pp_bell", [1, 5, 15, 40, 100],      # id, name, stat, five levels
           ["Gong", "Chime", "Peal", "Carillon", "Big Ben"],                     # the five levels' names
           "At Penguin Station Zero, found a hider the bell had shown up.",
           "em_pp_bell", "hiders belled")]               # emblem (painted in your slot of world_emblems.js), unit
SPEECH = [("pp_bell_caught", "Belled", 30, "Penguin Station Zero: the bell shows up a hider.")]  # id, title, weight, what


def describe(kind, event, name, team):
    """One of SPEECH from the side of the bot called ``name``: (text, actor | ally | victim | neutral)."""
    who = str(event.get("by") or "somebody")
    if who == name:
        return ("The bell has shown you up.", "victim")
    if team and str(event.get("by_team") or "") == team:
        return ("The bell has shown up your teammate %s." % who, "victim")
    return ("The bell has shown up a hider near %s." % (event.get("what") or "here"), "ally")


CANNED = {("pp_bell_caught", "victim"): ["noo the bell", "wrong place"],         # stock lines, small letters
          ("pp_bell_caught", "ally"): ["ding ding", "saw one", "they are outside!"]}
```
Points of a find the twist gave away go to the badge stat `pp_<kind>` (`Twist.stat` for another name). `BADGES = []`, `SPEECH = []` are fine, but
if you list a speech event it needs `describe` text for *every* side and `CANNED` lines, and somebody must send it (`self.event`).

### static/js/engine/world_emblems.js, inside your slot only
```js
  emblem('em_pp_bell', function (ctx) {
    // a dinner bell, ringing
    inked(ctx, circlePath(64, 64, 46), '#2a5a8a');
    inked(ctx, function (c) { c.moveTo(44, 78); c.quadraticCurveTo(46, 38, 64, 36); c.quadraticCurveTo(82, 38, 84, 78); c.closePath(); }, '#f2c230');
    inked(ctx, circlePath(64, 86, 7), CREAM);
  });
```

### app/game/maps/events/prop_panic/penguins.py
```python
"""Penguin Station Zero -- a research hut on the ice.

    z -80  ice cliffs
    z -36  +-- the bunk room --+-- the galley --+
    z -12  +------ door -------+----- door -----+      the garage (the seekers' pen)
    z   0        the yard                               x 34..62, z -20..6
    z  44  terraces down to the shore

The twist is the bell (app/game/worlds/area_rules/prop_panic/penguins.py).
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, backdrop, flight, ground, perimeter, rect, sign_decal, slab, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, S, place, stamp
from .grounds import Spots, rig, room, skirt_ring, stepped_roof, wall_with
from .rooms import covering, pen_door, tiled

HALF = (80.0, 80.0)                          # half the playable size (yours: 105-125)
SKY = {"top": "#7ab8e8", "horizon": "#eaf6ff", "sun": [0.5, 0.35, 0.6], "clouds": 0.4, "tint": "#f4fbff"}
AMBIENT, GROUND, FOG = "#b8c8d8", "#eef6fb", 800.0
RED, STEEL = "#d8402a", "#8a96a2"
T, F, TOP = 1.0, 1.2, 12.0                   # outer walls, the hut's floor, its ceiling
HUT, MID = rect(-44.0, 12.0, -36.0, -12.0), -14.0
PEN = rect(34.0, 62.0, -20.0, 6.0)

cat.extend("penguins", {                     # short names here; "penguins_fuel_drum" everywhere else
    "fuel_drum": cat.thing("Fuel drum", (1.8, 2.8, 1.8), 70, [                  # name, (w, h, d), hp, parts
        C(0.0, 0.0, 0.0, 1.7, 2.7, 1.7, RED, m="metal"),                        # x, BOTTOM y, z, w, h, d, colour
        C(0.0, 1.8, 0.0, 1.8, 0.16, 1.8, "#a82a1a", m="metal")], speed=0.95, tags=["metal"]),
    "snow_globe": cat.thing("Snow globe", (1.2, 1.5, 1.2), 20, [
        C(0.0, 0.0, 0.0, 1.1, 0.4, 1.1, "#7a3a24"), S(0.0, 0.3, 0.0, 1.2, 1.2, 1.2, "#cfeaff"),
        B(0.0, 0.45, 0.0, 0.4, 0.5, 0.4, "#2a2a30")], speed=1.15, tags=["small", "table"]),
})


def _hut(b: ArenaArea) -> None:
    x0, x1, z0, z1 = HUT
    inner = rect(x0 + T, x1 - T, z0 + T, z1 - T)
    slab(b, HUT, F, F, STEEL)
    tiled(b, inner, F, "#b8906a", "planks", 8.0)
    wall_with(b, "x", z1 - T / 2.0, T, x0 + T, x1 - T, F, TOP, RED,             # doors, then windows: (from, to, bottom, top)
              [(-32.0, -26.0, F, F + 8.5), (-4.0, 2.0, F, F + 8.5)], [(-22.0, -16.0, F + 3.0, F + 7.0)], out=1)
    wall_with(b, "x", z0 + T / 2.0, T, x0 + T, x1 - T, F, TOP, RED, (), [(-36.0, -26.0, F + 3.0, F + 7.0)], out=-1)
    for x, out in ((x0 + T / 2.0, -1), (x1 - T / 2.0, 1)):                      # walls along z full depth, the others between
        wall_with(b, "z", x, T, z0, z1, F, TOP, RED, (), [(-28.0, -20.0, F + 3.0, F + 7.0)], out=out)
    wall_with(b, "z", MID, 0.6, z0 + T, z1 - T, F, TOP, "#e8dcc8", [(-26.0, -20.0, F, F + 8.5)], ())
    slab(b, inner, TOP + 0.6, 0.6, "#5a6470")
    stepped_roof(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), TOP + 0.6, "#ffffff", tiers_n=3, rise=1.4)
    for a, c in ((-33.0, -25.0), (-5.0, 3.0)):
        flight(b, "z", z1 + 2.4, z1, a, c, 0.0, F, STEEL, fill=0.0)
    wall_sign(b, -10.0, 10.0, z1 + 0.35, 10.0, 1.6, sign_decal("STATION ZERO", RED, "#ffffff", 6.2), "z+", RED)
    for x in (-39.0, -29.0):
        stamp(b, fx.bed("#3a6ab0", 6.0, 9.0), x, z0 + T + 4.8, F)               # furniture: solid, nobody can be it
    stamp(b, fx.counter(12.0), 0.0, z0 + T + 1.8, F)
    stamp(b, fx.table(8.0, 4.0), -4.0, -22.0, F)
    for x, z, key, y, q in ((-41.0, -15.0, "armchair", F, 1), (-34.0, -23.0, "fuel_drum", F, 0),
                            (-24.0, -15.0, "footstool", F, 0), (-17.0, -23.5, "footstool", F, 0),
                            (-4.0, -22.0, "snow_globe", F + fx.TABLE_TOP, 0), (-2.0, -22.4, "teapot", F + fx.TABLE_TOP, 0),
                            (-3.0, -33.6, "stock_pot", F + fx.COUNTER_TOP, 0), (-4.0, -18.4, "dining_chair", F, 2),
                            (8.0, -16.0, "bin", F, 0), (-11.0, -33.0, "log_basket", F, 0)):
        place(b, key, x, z, y, q)                                              # a real prop: solid, and what hiders can be


def build(b: ArenaArea) -> None:
    rng = random.Random(1911)
    ground(b, GROUND, soil="#a8c0d0", material="")
    perimeter(b, 14.0, "#dceef8", cap="#ffffff", rng=rng, ragged=16.0)
    backdrop(b, "peaks", 0.0, rng, ["#c8dcea", "#dceaf4", "#b0c8da"])
    skirt_ring(b, "#dceaf4")
    for i in range(3):                       # terraces: side by side, each standing on the ground
        slab(b, rect(-70.0, 70.0, 44.0 + i * 10.0, 54.0 + i * 10.0), 1.2 + i * 1.2, 1.2 + i * 1.2, "#d4e6f2")
    covering(b, rect(-44.0, 30.0, -9.0, 8.0), 0.0, "#c8dcea")
    _hut(b)
    for x, z, key, q in ((-50.0, -20.0, "fuel_drum", 0), (-52.5, -18.0, "fuel_drum", 0), (24.0, -30.0, "box_pallet", 0),
                         (-20.0, 24.0, "beacon", 0), (50.0, 24.0, "spare_tyre", 0), (10.0, 30.0, "traffic_cone", 0)):
        place(b, key, x, z, 0.0, q)
    for x, z in ((-8.0, 14.0), (0.0, 18.0), (-30.0, 6.0)):
        place(b, "snow_globe", x, z, 0.0, live=True)                           # one the twist may lift, move or wake
    # ---- the pen: a closed room whose only way out is pen_door
    x0, x1, z0, z1 = PEN
    slab(b, rect(x0 + T, x1 - T, z0 + T, z1 - T), 0.4, 0.4, STEEL)
    wall_with(b, "x", z1 - T / 2.0, T, x0 + T, x1 - T, 0.0, TOP, "#4a6a8a", [(45.0, 51.0, 0.4, 9.4)], ())
    wall_with(b, "x", z0 + T / 2.0, T, x0 + T, x1 - T, 0.0, TOP, "#4a6a8a", (), ())
    for x in (x0 + T / 2.0, x1 - T / 2.0):
        wall_with(b, "z", x, T, z0, z1, 0.0, TOP, "#4a6a8a", (), ())
    slab(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), TOP + 0.8, 0.8, "#ffffff")
    pen_door(b, "x", z1 - T / 2.0, 45.0, 51.0, 0.4, 9.4, T, "#c8a030")
    # ---- what moves (drawn by the clients, never solid)
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="snow", wind=[0.7, 0.2])
    rig(b, "pp_birds", 0.0, 40.0, 30.0, bird="gull", n=5, r=34.0)
    rig(b, "pp_smoke", -30.0, TOP + 6.0, -24.0, n=6)
    rig(b, "penguins_flag", 24.0, 0.0, 0.0, h=16.0)
    # ---- what the rules read
    room(b, "the bunk room", rect(-43.0, MID - 0.3, -35.0, -13.0), F, F + 8.0, (-30.0, F, -18.0))
    room(b, "the galley", rect(MID + 0.3, 11.0, -35.0, -13.0), F, F + 8.0, (2.0, F, -28.0))
    for x, y, z in ((-30.0, F, -18.0), (4.0, F, -18.0), (-20.0, 0.0, 0.0), (10.0, 0.0, 10.0), (-50.0, 0.0, 10.0),
                    (-10.0, 0.0, 34.0), (30.0, 0.0, 34.0), (-60.0, 0.0, -40.0), (20.0, 0.0, -50.0)):
        b.team_spawn("props", x, y + 0.6, z, yaw=math.pi)                       # the hiders, all over the place
    for x in (40.0, 45.0, 51.0, 56.0):
        for z in (-14.0, -7.0):
            b.team_spawn("hunters", x, 1.0, z, yaw=0.0)                         # the seekers, in the pen
    b.mark("pen", 48.0, 1.0, -8.0, r=12.0)
    spots = Spots(b)                         # moves a mark that has no room for a body to the nearest place that has
    for level, x, z in ((F, -24.5, -20.0), (F, -36.0, -16.0), (F, 8.0, -22.0), (F, -10.0, -28.0), (F, 2.0, -16.0),
                        (0.0, -56.0, -24.0), (0.0, -20.0, 18.0), (0.0, 16.0, 22.0), (0.0, 26.0, -36.0), (0.0, 70.0, -40.0),
                        (0.0, 70.0, 20.0), (0.0, -70.0, 30.0), (0.0, -20.0, -50.0), (1.2, -60.0, 49.0), (2.4, 50.0, 59.0),
                        (3.6, 0.0, 69.0)):
        spots.mark("hide", level, x, z)                                        # where the bots hide
    for level, x, z, name in ((F, -28.0, -18.0, "the bunk room"), (F, 0.0, -18.0, "the galley"), (0.0, -14.0, 6.0, "the yard"),
                              (0.0, -58.0, -6.0, "the drums"), (0.0, 0.0, -52.0, "the back of the hut"),
                              (1.2, -30.0, 49.0, "the first terrace"), (3.6, 30.0, 69.0, "the shore")):
        spots.mark("search", level, x, z, name=name)                           # where they look, and what they call it
        b.landmark(x, z, name)
    b.camera(30.0, 26.0, 40.0, -14.0, 4.0, -14.0)
    b.camera(-60.0, 18.0, 36.0, 0.0, 4.0, 0.0)
    b.camera(-40.0, 9.0, -14.6, -26.0, 4.0, -30.0)
    b.extra.update({"accent": RED, "twist": "bell", "pen_key": "pen", "round_seconds": 250.0,
                    "bell": b.at(-14.0, TOP + 7.0, -24.0)})                    # your own data: points through b.at
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]
    cat.finish(b, "footstool")               # last; what a hider is until it picks: plain, small, common here
```

### app/game/worlds/area_rules/prop_panic/penguins.py
```python
"""The bell: Penguin Station Zero's twist.  It rings for a while, and when it
stops, any hider still out in the open is shown up."""
from __future__ import annotations

from ...prop_twists import Twist, r2, register


@register
class Bell(Twist):
    kind = "bell"
    every, warning, length = (45.0, 60.0), 5.0, 10.0          # quiet, warning, the thing itself (seconds)
    award = ("Bell Ringer", "found %d hiders by the bell")    # the round's award for most finds it gave away
    welcome = "The dinner bell rings now and then: any hider out in the open when it stops is shown up. Get a roof over you."
    knows = "A dinner bell shows up any hider who is out in the open when it stops ringing."
    leads = {"bell": ["the bell got one", "someone is outside"]}
    lead_names = {"bell": "hider the bell gave away"}
    tests = (("the bell shows somebody up", lambda c: c["caught"] > 0,
              lambda c: "%d caught in %d goes" % (c["caught"], c["goes"])),)

    def warn(self, props, moment):
        return {"p": r2(self.extra["bell"])}                  # goes out with the news; also in st in hud()

    def off(self, props, moment):
        caught = [p for p in props if self.in_the_open(p)]
        for prop in caught:
            self.show_up(prop, 5.0)
            self.count("caught")
            self.event("pp_bell_caught", prop, what=self.place_name(prop.pos))
        self.say("belled", ids=[p.pid for p in caught])

    def taunted(self, prop, worth):
        return worth * 2 if self.phase == "on" and self.in_the_open(prop) else worth

    def me(self, player):
        return {"open": 1} if self.is_hider(player) and self.phase != "idle" and self.in_the_open(player) else {}

    # ---- the bots
    def bot_job(self, brain, mind, moment):
        if self.phase == "idle" or not self.in_the_open(brain.p) or not self.wits(brain) or not self.once(brain):
            return False
        return self.relocate(brain, ok=lambda h: not self.open_at(h, 5.4), doing="getting under a roof for the bell")

    def bot_look(self, brain, point, name):
        return 30.0 if self.phase == "on" and self.open_at(point, 5.4) else 0.0
```

### static/js/worlds/prop_panic/penguins.js
```js
/* Penguin Station Zero (Prop Panic): its moving scenery, its twist's client
   half, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/penguins.py builds the place). */
(function (global) {
  'use strict';
  var NAME = 'Penguin Station Zero', ACCENT = '#d8402a';

  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_pg_bell', function (vol) {
      this.tone({ type: 'sine', freq: 880, freqEnd: 860, dur: 0.9, gain: 0.12 * vol });
    });
  }

  var Rigs = global.Rigs;
  if (Rigs) {
    Rigs.register('penguins_flag', function (spec, ctx) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var h = spec.h || 14, f = Rigs.frame(spec.p, spec.yaw || 0, 1);
          var tw = ctx && ctx.twist ? ctx.twist() : null, fast = tw && tw.phase === 'on' ? 3 : 1;   // no ctx.twist on the world page
          pen.part(f, 'cyl', [0, h / 2, 0], [0.4, h, 0.4], '#8a96a2', { m: 'metal' });
          for (var i = 0; i < 5; i++) {
            pen.part(f, 'box', [0.7 + i * 1.1, h - 1.6 + Math.sin(t * 5 * fast - i) * 0.14 * i, 0], [1.1, 2.6, 0.1], i % 2 ? '#ffffff' : ACCENT);
          }
        }
      };
    });
  }

  // ================================================== the twist's client half
  if (global.PPTwists) {
    global.PPTwists.register('bell', {
      warn: function (msg) { this.banner('DINNER BELL', 'Get a roof over you!', 'area', 2600); this.play('pp_pg_bell', msg.p, 1); },
      on: function () { this.sound2d('pp_pg_bell', 0.8); },
      messages: { belled: function (msg) { var self = this; (msg.ids || []).forEach(function (id) { var p = self.posOf(id); if (p) self.burst(p, ACCENT, 14); }); } },
      hud: function () {
        if (this.phase() === 'idle') return 'be indoors when the dinner bell rings';
        return '<b>DINNER BELL</b> ' + Math.ceil(this.left()) + 's' + (this.me().open ? ' &bull; <b>you are out in the open!</b>' : '');
      },
      reveal: 'The bell caught you out in the open!',
      sky: function (tw) { return tw.phase === 'on' ? { top: '#4a5ab0', horizon: '#ffc890', tint: '#ffd0a0' } : null; }
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, seg = K.seg;
    Intro.register('pp_penguins', {
      name: NAME, tagline: 'Dinner is served. Outdoors is not.', accent: ACCENT,
      cues: [[0.6, 'pp_pg_bell', 0.7], [3.4, 'slam', 0.3]], shakes: [[3.4, 3, 0.25]], tagY: 660, tagAt: 3.9,
      setup: function (r) { var d = { snow: [] }; for (var i = 0; i < 90; i++) d.snow.push([r() * VW, r() * VH, K.between(r, 60, 160)]); return d; },
      draw: function (ctx, t, d) {
        ctx.fillStyle = '#8ac0f0'; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 640, VW, VH - 640);
        d.snow.forEach(function (s) { ctx.fillRect((s[0] + t * 40) % VW, (s[1] + t * s[2]) % VH, 4, 4); });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase(), k = K.outBack(seg(t, 3.2, 3.7), 1.6);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 260); ctx.scale(k, k);
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 92, 1150, 0.05);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = ACCENT; ctx.fillText(name, 0, 4); ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pp_penguins', {
      sky: { top: '#7ab8e8', horizon: '#eaf6ff', sun: [0.5, 0.6, 0.6], clouds: 0.4, tint: '#f4fbff' },
      camera: [[9, 6, 14], [0, 2.4, -2], 46],                                  // eye, target, field of view
      build: function (parts, k) {
        k.box([0, -0.25, 0], [90, 0.5, 70], '#eef6fb');
        k.box([-4, 5, -12], [24, 10, 8], ACCENT);
        k.attach(0.4, 0, 3.4, 0, [{ t: 'cyl', p: [0, 1.35, 0], s: [1.7, 2.7, 1.7], c: ACCENT, m: 'metal' }]);
      }
    });
  }
})(window);
```
The guards (`if (global.PPTwists)`, `if (Rigs)`, `if (Intro)`, `if (Thumbs...)`) are needed: the world page and shots.py load this file without the game.

## 4. What the rules read from the place

| in the place | what for | newest places have |
|---|---|---|
| `HALF` | half the playable size; the solid edge (16 thick) is outside it | 105-125 each way |
| `b.team_spawn("props", x, y, z, yaw)` | hiders, all over the place, indoors and out | 12-16 (16 is best) |
| `b.team_spawn("hunters", ...)` | seekers, **inside the pen** | 8-12 |
| `b.mark("pen", x, y, z, r=)` + `pen_door(...)` | the pen: a closed, roofed room, ~20 x 20 or more, whose *only* way out is one `pen_door` (key `"pen"`); put it so its door opens on the middle of the place, not in a corner | 1 |
| `spots.mark("hide", level, x, z)` | where bots hide: **beside real props** (a bot becomes a prop within 22 that fits where it stands, on the same level), spread over every room and level | 55-78 |
| `spots.mark("search", level, x, z, name=)` | where seeking bots go and look, and what they call it in chat ("the galley"): one per room or corner, lower case, with "the" | 17-27 |
| `room(b, name, rect, y0, y1, stop)` | rooms your twist knows: inner walls, the heights feet are at in them, a clear place to stand. Outdoor areas can be rooms too. Two storeys: two rooms, different `y` | as needed |
| `b.landmark(x, z, name)` | names for the chat; the nearest is what `place_name` says outside a room | one per search stop |
| `b.camera(x, y, z, tx, ty, tz)` | what somebody with nobody to watch sees, and what shots.py renders by itself; make the first the postcard | 3-5 |
| `place(b, key, x, z, y, quarter, live=False)` | a real prop: solid, on the hiders' list. `quarter` 0 faces +z | 110-420, of 40-90 kinds |
| `stamp(b, parts, x, z, y, quarter)` | furniture (`fx.*`): solid, nobody can be it | freely |
| `b.extra` | `accent`, `twist`, `pen_key: "pen"`, `round_seconds: 250.0`, and your twist's own data: **world coordinates**, so points through `b.at(x, y, z)` | |
| `cat.finish(b, starter)` | **last**: collects the kinds; `starter` is what a hider is until it picks (plain, small, several about) | |

`Spots.mark` nudges a spot without room for a body to the nearest that has one, and lists the hopeless ones in `extra["dropped_spots"]`: look
at that list. `y` in `place` is the surface it stands on (floor, `F + fx.TABLE_TOP` 3.0, `F + fx.COUNTER_TOP` 3.2, `fx.shelf_tops(n)`).

**Your own kinds** (15-30): `cat.thing(name, (w, h, d), hp, parts, speed=1.0, tags=[...])`, parts with `B` box, `R` rounded box, `C` upright
cylinder, `S` sphere, `K` cone: `(x, y0, z, w, h, d, colour, m="metal"|"neon"|"glass", dec="planks", wrap=1, a=0.5, ghost=1, turn=1)`, `y0` the part's *bottom*,
the thing standing on (0, 0, 0) facing +z. Checked as they go in: size 0.6-3.6 wide and deep, at most 6.4 tall; 1-18 parts, none poking out of the
size; hp 10-120 (15 a flower, 40 a teapot, 100 a wardrobe); speed 0.8-1.25. Every kind must stand somewhere (better: 3+ times), and
`DISGUISES` must be their number. The name is read after "a/an" ("hiding as an Ice-core rack"): singular, no article. Only things with their real
size filled: a hull much bigger than its picture (a ladder, an open umbrella) feels unfair to both sides. Keep faces of touching parts apart (z-fighting).
Tags: `metal` / `not_metal` settle `is_metal` (else: half its bulk drawn in metal); anything else is for you (`self.tags(x)`).
`size_class`: **small** = at most 2.0 wide and deep and 2.2 tall; **big** = 4.4+ tall, 2.8+ wide or 13+ in volume; else **middling**.

**Live props** (`live=True`) are the ones a twist may `lift`, `put_down`, or have the client pose (hop, wake, glow). They are kept out of the static
map: drawn every frame, colliding as one box. Use 10-60 of them, single-floor clutter, not every prop. All else about them is the same.

## 5. The rules: every hook of `Twist` (app/game/worlds/prop_twists.py)

Override what you need; each does nothing by default. `props` is always the hiders still standing; `moment` is `self.now`. 20 ticks a second.

**Class attributes**: `kind`; `every=(50, 64)` seconds quiet between goes, or **`None`: no clock, always about, all in `tick`**; `first` the quiet before
the first (default half of `every`); `warning=6.0` (0: none); `length=12.0`; `announce=True` (bots hear `TWIST["line"]` as it starts); `welcome` (told to newcomers), `knows`
(one sentence, for the bots); `leads {why: [chat lines]}`, `lead_names {why: "trail of ..."}`; `stat`; `award=("Title", "found %d ...")`; `tests=((name, ok(c), detail(c)), ...)`:
rows of the headless test, `c` = your `count`s plus `c["goes"]`, `c["shown"]`, `c["credited"]`. **Write at least one row that fails if the twist never does anything.**

| hook | when |
|---|---|
| `setup(area, extra, points)` | a round is about to start (nobody has spawned): reset *everything* here; `self.rooms`, `self.extra`, `self.points` are ready |
| `on_live(moment)` | the pen opens |
| `tick(props, dt, moment)` | every tick of the live round, after the clock |
| `warn(props, moment) -> dict` | the warning starts; what it returns goes to every client with the news and stays in `st` |
| `warned(props, dt, moment)` / `run(props, dt, moment)` | every tick of the warning / of the thing itself |
| `on(props, moment) -> dict` / `off(props, moment)` | it starts / it is over |
| `spawned(player)`, `left(player)` | somebody came into the round (everybody, at its start) / left the server: forget them. Sides only change between two rounds, before `setup` |
| `found(prop, seeker)` | a hider was popped (already out) |
| `changed(prop, key, was)` | a hider became a `key` |
| `moved(prop, distance, moment)`, `stayed(prop, seconds, moment)` | one of the two for every hider, every half second |
| `taunted(prop, worth) -> int` | a hider taunts; return its points |
| `shot(seeker, origin, direction, reach) -> float or None` | a popper goes off: return how far off your creature was hit (`ray_at`), and the shot stops there and is no wrong guess |
| `wants(player) -> str` | E: what it would do for this player now ("open your eye"), "" when it is not yours. Both teams. While it says something, E does that *instead of* becoming a thing. Asked 4 times a second per person: keep it cheap |
| `act(player, message)` | they pressed it (`message` has what the client's `use()` returned) |
| `action(player, kind, message)` | anything the script sent with `this.send(kind, data)`; check it, a client can send anything |
| `move_scale(player) -> float or None` / `gravity(player) -> float` | how fast they may go (0: not) / how hard gravity pulls (1 normal). Browser, server and bots all obey |
| `credit(prop, moment) -> bool` | was this find your doing though nothing was shown up? (after `show_up` it counts by itself, up to 9 s later) |
| `snapshot() -> data` | every tick, to everybody: moving things as short number lists (`r2(p)`) |
| `hud() -> dict` | once a second and at every turn of the clock, to **everybody**, as `st` |
| `me(player) -> dict` | only to that player, as `this.me()`: secrets, countdowns, "you are in the open" |
| `join(player)` | somebody came in mid-round: `tell` them what `hud` and `snapshot` do not say |
| `bot_flee(brain) -> point or None` | either side: run there *now* (a shadow overhead). It runs until you return None |
| `bot_job(brain, mind, moment) -> bool` | a hiding bot thinks (about 4 a second); `mind.get("hidden")`: it is in its place. True: you have dealt with it this time |
| `bot_seek(brain, mind, moment) -> bool` | the same for a seeking bot |
| `bot_spot(point) -> float` | how much better a hiding place is: -40 puts them off, -80 rules it out |
| `bot_dress(brain, key) -> float` | how much better a disguise is, -1 to 1 |
| `bot_look(brain, point, name) -> float` | how much sooner to search a stop: 30 a nudge, 120 next |
| `bot_suspect(prop) -> float` | how odd it looks: the added chance that a glance notices it (0.1 a little, 0.4 a lot) |
| `bot_urgent(brain) -> bool` | a seeking bot is busy with the twist: do not call it away |
| `context(player=None) -> [str]` | what a bot would say is going on |

**Helpers** (all `self.`). *Time*: `now rng phase` ("idle" "warn" "on") `left_of_it`, `lasts(s)` (this go, said in `warn`/`on`/`run`), `stop()`, `again(s)`, `count(key, n=1)`.
*People*: `hiders() seekers() everybody() player(pid) is_hider(p) nearest(point, people, within)`, `speed_of(p)`, `still_for(p)` (from the pen's opening on), `aim(p) -> (eye, way)`,
`look_point(p, reach=40)` (where a thing they throw lands), `looking_at(p)` (the real prop, or None).
*Things*: `wearing(p) key("parcel")`, and of a hider or a key alike `is_metal(x) size_class(x) tags(x)`; `size(p) -> (w, h, d)`; `live() props_near(point, r)` (entries `{i, k, p, q, live, held}`).
*Places*: `rooms` (`{name, r, y, stop, kinds}`), `room_at(point) place_name(point) spot_in(room, size=(2,2,2)) far_spot(player, lo, hi, ok=None) clear_spot(near, size, reach)`,
`in_the_open(p, reach=40) open_at(point, height, reach)` (nothing solid overhead), `sees(eye, player, reach)`.
*Doing things to them*: `show_up(p, seconds, why)` (mark, name tag, bots come, the badge counts; again: longer), `lead(point, noise, why)` (seeking bots go and look),
`put(player, point, yaw, settle=True)`, `fling(player, (vx, vy, vz))` (a jump is 34 up), `carry(player, path, seconds, then=None)` with `arc(a, b, height)`, `freeze(player, seconds, "stone"|"ice"|"")`, `thaw frozen carried`,
`resize(p, k) -> what it got` (0.4-2.5, as far as there is room), `swap(a, b, costumes=False)`, `become(p, key) -> bool`, `give(player, "fish")` / `give(player)` / `has(player)` (a thing in the hand),
`lift(entry)`, `put_down(entry, point, quarter) -> bool` (False: somebody is there), `score(player, points, badge="")`, `badge(player, stat)`, `hurt(player, amount, what)`.
*Telling*: `say(k, **data)` to everybody and `tell(player, k, **data)` -> `messages[k]` in the client, and to every rig as `pp_<k>`; `note(player or None, text, "good"|"bad"|"")`, `banner(title, sub, kind, seconds)`,
`refresh(player=None)`, `event("pp_...", player, what=...)` (bots talk about it).
*Creatures on the ground*: `walker(at, speed)`, `send(w, to)`, `step(w, dt, speed=None) -> still walking`, `roam(near, radius)`: they walk the bots' paths, stairs and all. Flying ones: your own few lines.
*Bots*: `once(brain, what="")` (first time this go), `wits(brain, what="", weight=.55)` (does it keep its head this time: by skill and the Bots Zone's slider; **gate everything clever with it**),
`go(brain, point, doing) -> still on its way`, `relocate(brain, ok(point), within, doing)` (to another hiding place), `dress(brain, ok(key), within, doing)` (into something nearby), `doing(brain, text)`, `callout(brain, lines)`.
A bot "presses E" when you call `self.act(brain.p, {})` yourself. `brain.p` is its player, `brain.rng` its dice, `brain.skill` 0-1.
Module functions: `from ...prop_twists import Twist, register, flat, r2, arc, ray_at`: `flat(a, b)` ground distance, `ray_at(origin, direction, at, (w, h, d))` a ray against a creature standing at `at`.

## 6. The client half: `PPTwists.register(kind, {...})`

All optional; `this` is the api below. `reset()` new round or map; `warn(msg) on(msg) off(msg)` (`msg` = what the rules returned, + `msg['in']` / `msg['for']` seconds); `messages: {k: fn(msg)}`; `snapshot(data)` (null
between rounds); `me(mine)`; `hud(st) -> html` the panel's line, **for both sides and every phase**; `draw(renderer, dt, time)`; `reveal` the toast of a hider shown up (text, or `{why: text}`); `mark(renderer, pos, size, top, time, id, why)` over it (default: an arrow in `accent`);
`pose(id, parts, pos, hider) -> parts` change how anybody is drawn (world coordinates; copy a part before moving it); `prop(d, time) -> pose or null` for each live prop; `tag(player, tag) -> {sub, colour, hide}`; `held: {fish: [parts]}` what `give` puts in the right hand (from the palm,
z the way they face; not seen by yourself in first person); `sky(tw) -> {top, horizon, tint, clouds} or null` fades the whole light over and back; `ambient(tw) -> colour` only the light from below; `veil() -> {bg: css, a: 0-1, html}` over the picture (and over the HUD: keep the middle clear);
`prompt() -> text` (words only; E does something only when the rules' `wants` says so); `use() -> {...}` sent with E; `ray(origin, dir, dist) -> dist` so the shooter's own tracer stops at your creature (the rules' `shot` decides); `gravity()`, `locked: 'text'`.
A **pose** is `{x, y, z, yaw, lean, roll, s, hide}`, off its place, tipped on its foot.

`this`: `phase() left() tw().msg state()` the clock; `me() myId() isMe(id) isHider(id) amHider() amProp() posOf(id) sizeOf(id) frozen(id) riding(id) has(id) dis()` people (`dis()[id]` = `[kind, quarter, size]`);
`extra()` the map's extra; `decor() live() kind(k) kindName(k) partsOf(k, q) lookalikes(key, far, limit)` props (real ones *and* hiders dressed alike); `play(name, p, vol) sound2d(name, vol)`; `banner(title, sub, kind, ms) toast(html, kind) say(text, kind) flash(colour, ms) burst(p, colour, n) notes(p, colour)`;
`pen(renderer)` a rigs pen (`pen.part(frame, 'box', offset, size, colour, {m, a, dec, dw})` with `Rigs.frame(p, yaw, scale)`, `Rigs.child(f, offset, rx, ry, rz)`), `drawKind(renderer, k, q, p, pose) rawBox(renderer, x, y, z, sx, sy, sz, colour, {m: 2 is neon, a, yaw, kind}) tinted(parts, colour, k)`; `near(p, far) eye()`;
`rayAt(origin, dir, at, [w, h, d])`, `send(kind, data)` -> the rules' `action`, `rigs(kind, msg)`, `now()`, `client`, `arena`.
`new PPTwists.Movers({rate: 9, jump: 16})` eases creatures after the snapshots: `.set([[id, x, y, z, yaw, ...more], ...])`, `.step(dt) -> [{id, p, yaw, went, speed, age, more}]` (`went` = ground covered: drive the legs with it and feet never skate), `.clear()`.
**Rigs** get a `ctx` in the game: `ctx.twist()` (`{kind, phase, warn, left, ...}`), `ctx.players()`, `ctx.sound(name, at, vol)`, `ctx.round()`; and `event(kind, msg)` with every message as `pp_<k>`. Guard it (`ctx && ctx.twist`): there is none on the world page.

The default looks: `freeze(…, "stone")` turns them grey and dims their own screen, `"ice"` blue; a carried player rides the same path on every screen. Nothing to draw for those.

## 7. Numbers

- A body is 3.2 x 5.4 x 2.0 for mapcheck and the bots' map (2.4 x 5.4 x 1.8 where it really collides), eye 5.05. Step up 2.1. Jump 9.3 (bots 8.2). Run 22 a second. Falls never hurt.
  **A hider has the hull of its thing, but a bot always walks as a full body**: no route, hide or search spot in a crawl space.
- Bots' grid is **4.0** here: doors 6+ wide and 8.5 high, corridors 6+, stairs 6+ wide (`flight`, risers up to 2.1), 8+ clear overhead, 10+ underground. A bot drops at most 34.
- Between furniture leave 4+ clear so a seeker gets round everything; keep 3.5 clear before every door on both sides.
- Existing places: 1700-7400 parts (best new ones 2900-7400), 40-90 kinds, 55-78 hides, 17-27 searches, 26-68 rigs, tick under 15 ms. Budget: 7000 parts, 60 live props, a twist tick under 1 ms.
- Round 250 s, first twist after ~25-35 s: 3-4 goes with `every=(45, 60)`. A warning of 4-7 s is what a person needs to do something about it; a bot walks ~14 a second, paths and all.
- `carry`: 3-5 s for ~40 units. `freeze`: up to 4 s before it stops being fun. `show_up`: 4-6 s. `resize`: 0.7-1.4 keeps things believable.

## 8. mapcheck: what it insists on, and how it usually breaks

`$SLOT python3 tools/mapcheck.py prop_panic --area <id>` must end `0 problem(s)`, **and read the `routes` line: it is printed but not counted.**

| line | means | usual cause, and the cure |
|---|---|---|
| z-fighting | two faces on one plane, looking the same way, over 1 sq unit | trim, signs, rugs flush with a wall or floor: stand proud by 0.06+; floors in a building over the building's slab: `covering`/`tiled` (0.04 proud), never a second slab at the same height; roofs *on* walls; `wall_with` along z full depth, along x fitted between (as in the skeleton) |
| decor over a void / loose decor | a non-solid part touches nothing | lamps, leaves, signs a hair off their wall: let them touch or sink in 0.05 |
| lights in the air | neon hanging free by > 1.5 | give it a rod, a bracket, a chain |
| walk-through clutter | a non-solid part a body could stand in, 0.6+ deep | `collide=True`, or lift it over 5.4, or make it paint-thin. Parts turned by anything but quarter turns about y do **not** collide: hide an aligned solid inside them |
| strung through | a pole or rope through a slab | end it at the surface |
| spawns and markers | a body does not fit, or no floor within 3 | 1.2 clear all round; `Spots` does this for hides and searches, not for `team_spawn` |
| playfield | ground missing, or somewhere you fall out | cover holes dug into `ground(holes=)` with a bed (`grounds.water`) |
| routes | a spawn, search or hide cannot be walked to, or not back | a door under 6 wide, a riser over 2.1, a table across the door, an island: give everything a second way |

Live props are checked where they start, as if they were static.

## 9. Checks and pictures (all through `SLOT=/tmp/claude-0/s/292981544626/scratchpad/slot.sh`)

The slot script *queues*: with everybody building, a command may wait minutes for its turn. Never put a `timeout` round it (it dies in the queue and looks like a hang);
run long ones in the background, and batch: many `--cam` in one call.

    $SLOT python3 tools/mapcheck.py prop_panic --area <id>                 # seconds
    $SLOT python3 tools/eventtests.py prop_panic --solo <id>               # client + map + 21 minutes of bots: a minute or two
    $SLOT python3 tools/eventtests.py prop_panic --only catalogue          # names, badges, emblems, speech, CANNED
    $SLOT python3 tools/shots.py prop_panic <id> --out DIR --cam "x,y,z,tx,ty,tz" ...    (--intros, --thumbs)
    $SLOT python3 tools/roundshots.py prop_panic <id> --when on+3 --as hider --at "x,y,z" --wear <kind> --look "yaw,pitch" --out DIR

`--solo` wants: 4+ rig kinds that are all registered, the `pp_<id>` scene and picture, no bot ever inside geometry, at most 2 rescues, 2+ rounds, every kind you bring standing somewhere and `DISGUISES`
equal to their number, and your own `tests` rows. **Read its counts**: found, wrong, your twist's numbers -- a twist nobody ever suffers from is a broken twist that passes.

**roundshots.py is how you see your twist** (~8 s a picture): a round of bots is played, then the real game page is fed what the server sent. `--when live+20 | warn+2 | on+3 | off+1 | news:<k>+0.5` (your own `say(k)`), `--go 2` the second time,
`--beside` from a few steps off whoever the news is about, `--cam` any view of that moment, `--shots 4 --every 0.5` a strip, `--as seeker` the other side. Look at every phase from both sides. Tick stages that threw are printed first.

## 10. Toolbox

**Imports** as in the skeleton. `..kit`: `rect(x0, x1, z0, z1)`, `slab(b, rect, top, thickness, colour, **o)`, `plate(b, [rects], ...)`, `carve(rect, holes)`, `flight(b, axis, near, far, lo, hi, y_near, y_far, colour, fill=0.0)` stairs landing exactly on both floors,
`wall_sign(b, x, y, z, w, h, decal, facing, colour)`, `sign_decal(text, bg, fg, aspect=w/h)`, `letters(b, x, y, z, text, h, bg, fg, facing)`, `lantern(b, x, y, z, colour, post)`, `ground(b, colour, soil, material, holes)`, `perimeter`, `backdrop(kind: mesas peaks pines city hills clouds)`.
`.grounds`: `Surfaces(b).lay(rect, top, colour)` ground covers that never overlap (`tiers(s, rect, [(inset, top), ...], colour)` a stepped hill, `Layer(b, base)` the same on a raised level), `wall_with stepped_roof cone_roof battlements rail boulder flowers flat water skirt_ring rig room Spots scatter`.
`.rooms`: `shell(b, rect, y0, y1, colour, holes={"z+": [(from, to, bottom, top)]})` four walls, glazed; `partition stairwell_floor interior paint covering tiled trim window pen_door`. `.furniture`: `bed wardrobe dresser counter stove fridge sink_unit table sofa bookcase shelf_unit fireplace bathtub toilet basin painting pendant display_case plinth hedge raised_bed lamp_stand bench till_counter rug`.
Raw parts: `b.box / cyl / sphere / cone / wedge([x, y, z], [w, h, d], colour, r=[rx, ry, rz], material="metal|neon|glass|grass", alpha=, studs=, decal=, collide=)`, centred. A wedge is tall at -z and thin at +z. Solids: boxes exactly; cyl 0.86, sphere 0.78, cone 0.6 of their width.

**Decals** print on the part's own +z face, stretched over all of it (keep the aspect; big floors in squares: `tiled`); `part["dw"] = 1` puts it on every face. Names: `decals_builtin.jpg` (on brown: they are see-through, the part's colour shows). Your own: `Textures.registerPainter('<id>_x', function (ctx) { ... })`, 128 x 128, in your script.

**Shared rigs**: `pp_weather weather="snow|rain|drizzle|mist|motes|embers|leaves|petals|fireflies|stardust" (join with +) wind=[x, z]` (never under a roof), `pp_clouds n h`, `pp_moon s colour halo sun=1`, `pp_birds bird="crow|gull|dove|pigeon|bat|owl" n r`, `pp_smoke n size colour`, `pp_flag w h colours`, `pp_glow size colour shape flicker`.
`rig(b, kind, x, y, z, yaw, **params)`: points among the params must be named so they move with the area: `*_p` a point, `*_path` a list of points, `*_rect`, `*_xz` a list of [x, z].

**People** in scenes are mannequins: `PPRigs.person(pen, Rigs.frame(p, yaw, 1), pose)`, e.g. `Mannequin.merge(Mannequin.idle(t, seed), { hat: 'toque', hold: 'pan', aimR: [x, y, z] })`; walking a round: `PPRigs.tour(stops, t, speed)` and `PPRigs.stride(d)`. Hats, props and poses: the heads of `prop_panic_rigs.js` and `static/js/game/mannequin.js`.

**Animals: `Fauna`** already has sheep goat cow longhorn bull horse deer giraffe elephant lion panda pig, crow gull pigeon budgie parrot chicken duck stork heron flamingo swan pelican **penguin** vulture, all animated. In a rig: `Fauna.Herd(spec, ctx, {kind, n, area: [x0, x1, z0, z1]})`, `Fauna.Flock(...)`, `blocks: true` on the rig object (boxes only, required for animals).
Moved by your twist (this is `prop_panic_example/script.js`, run and looked at):
```js
var pen = this.pen(renderer), F = global.Fauna; pen.blocks = true;
flock.step(dt).forEach(function (m) {
  var b = birds[m.id] || (birds[m.id] = { A: F.bird('penguin', m.id), S: F.state(m.p, m.yaw, m.id) });
  F.place(b.A, b.S, m.p, time, 'stand', { yaw: m.yaw });      // or 'fly' 'run' 'swim' 'slide'; four legs: F.quad(kind, seed) and F.drive(A, S, p, dt, time)
  F.draw(pen, b.A, b.S, time, F.lod(pen, m.p));
});
```
**Arrival scene**: a 1600 x 900 canvas for ~7 s: `setup(r) -> d` (`r()` seeded dice), `draw(ctx, t, d, run)`, `title(ctx, t, d, run)`, `cues [[t, sound, vol]]`, `shakes [[t, size, secs]]`, `tagline tagAt tagY accent`. `K = AreaIntro.kit`: `seg(t, a, b)` 0-1 between two times, `lerp outCubic inCubic inOut outBack wobble clamp between(r, a, b) rng(seed) rgba(hex, a) mix glow dot additive roundRect fitSize spaced makeStars stars pine`.
**Diorama**: `k.box([x, y, z], [w, h, d], colour, {m, dec, r})`, `k.shape(t, ...)`, `k.attach(x, y, z, yaw, [parts])`, `k.player(x, z, yaw, {anim, wear})`, `k.tree k.pine`; camera `[[eye], [target], fov]`.

## 11. Traps (each one bit somebody)

1. **Never read your place's module (or `cat.BROUGHT`) from the rules.** A live server reads the finished map back from disk and your module never runs there: everything the rules need goes into `b.extra` / `b.mark`, and kinds are asked through `self.key / is_metal / size_class / tags`. Tests always build, so they will not catch this.
2. Everything in `extra` is in **world** coordinates (`b.at`), and so is all of `Twist`. Areas are thousands of units from 0: a forgotten `b.at` puts your creature in another place's sky.
3. `hud()`, `snapshot()` and what `warn()`/`on()` return reach *everybody*. Who is stamped, who is targeted: `me()` / `tell()`.
4. `setup` runs before anybody has spawned; two rounds are played here: reset every dict there, and in the client's `reset()`.
5. Players leave, are found and are carried off between two ticks: keep `pid`s, not players, and ask `self.player(pid)` each time (None: gone).
6. Never write `player.pos` yourself: `put / carry / fling` tell the browser and the bot's brain, or people rubber-band. While somebody is carried, `fling freeze resize swap become` on them do nothing (put what comes after in `then=`); nor can a frozen one be flung.
7. `put_down`, `become`, `swap`, `resize` can be refused (no room, somebody there): look at what they return and try again next tick or elsewhere. Going back from small to big needs room too.
8. Bots need the twist more than people do: without `bot_job`/`bot_seek` it plays itself against dummies. Gate with `wits` and `once`, or all eight do it in the same tick.
9. A hide spot with no real prop within 22 on its own level leaves a bot standing there as the `starter`.
10. Lone kinds are giveaways and cost seekers nothing to check: put 3+ of a kind about, and some in rooms where they do not belong.
11. The pen: closed on every side *and roofed*, its only opening the `pen_door`; hiders' spawns and hides at least 25 from its door.
12. `say(k)`: `k` may not be one of the world's own (shot, hit, wrong, became, decoy, sniff, glitter, taunt, scurry, found, last, reveal, note, banner, freeze, carry, prop, hand...): it stops with an assertion.
13. No `Math.random()` in a rig's `draw`; use `Rigs.hash(n)` and `t`. A rig's `t` is the wall clock, the same on every screen.
14. In first person nobody sees their own body: show a carried fish, a stamp, a shield in the `hud` line or the `veil` as well.
15. A wall sign or a decal reads the right way round only from the side it faces: check with a picture, from there.

## 12. The eight places: which hooks carry the twist

- **postoffice** (`deliver`): `warn`: pick a hider and a far room, keep both to yourself; `me()` gives them (and their team) the tag, `lead(room stop)` + `banner` tells seekers only the address. `run`: `room_at(p.pos) is room` -> `score`, `stop()`; `off`: late -> `show_up`. Bots: the stamped one `go`es, then `relocate`; `bot_look` 120 on the address for the seekers.
- **penguins** (`huddle`): `prop_panic_example/` is the core. Add the feeding bell as a clock (`every=(55, 70)`, `length=25`: `tick` for the flock, faster and further while `phase == "on"`), `shot` + `ray_at` + `hurt(seeker, 6, "a penguin")`, fish: `wants/act` at a bucket -> `give`, again -> `look_point` and send the flock there. `Fauna.bird('penguin')`.
- **olympus** (`gaze`): a `walker` through your rooms' stops; every 4 s 1.2 s of wind-up (in the snapshot, drawn as a fan), then everybody in the fan whom `sees(eye, p, reach)` -> `freeze(p, 4, "stone")`. Mirror: `give(p, "mirror")`; if she looks at one, `stop()`. `sky` goes green. Bots: `bot_flee` to a point she does not see.
- **gameshow** (`wheel`): draw the slice in `warn` (return its number: the wheel spins to it), apply in `on`, undo in `off`. `resize` (retry until 1.0 again), `swap(a, b, costumes=True)`, `taunted`, `speed_of` for freeze-frame (both teams), `room_at` for musical chairs, `become(p, rng.choice(keys))`. One dict per effect, not one long if.
- **yokai** (`hundred`): the old things are live props; `on` returns the awake ones' `i`; client `prop()` hops them, `pose()` gives hiders in `awake` an eye. `wants/act` opens it (a hider), bows (a seeker with `looking_at(p)` awake -> `say("glance", i=, p=)`). `move_scale` 0.4 for awake hiders. Still asleep after 6 s: `bot_suspect` 0.5. Bots `act`.
- **dollhouse** (`hand`): the room and ring in `warn`'s news; what it may grab is live. `lift(e)`, later `put_down(e, spot_in(room))`; hiders in the ring `carry(p, arc(p.pos, spot, 20), 4, then=...)`; seekers `fling`. The hand itself from the snapshot. Bots: `bot_flee` out of the ring, or stay for the ride (`wits`).
- **airport** (`xray`): the curtain's place is a function of time, the same line in the rules and the client (`this.left()`); a hider it passes that is not `is_metal` -> `show_up(p, 4)`. Bots: `dress(brain, self.is_metal)` in `warn`, else `relocate` behind it; seekers `bot_suspect` 0.15 on metal just after.
- **seaside** (`gulls`): prey = `size_class(p) == "small" and in_the_open(p, 12)`; 3 s ring (`say`), look again, then `carry(p, arc(p.pos, far_spot(p, 30, 50), 16), 4)` + `show_up`. Chips: `give(seeker, "chips")` draws the gull instead -> `fling`. Bots: `relocate(brain, lambda h: not self.open_at(h, 3, 12))` or `dress(brain, lambda k: self.size_class(k) == "big")`. `Fauna.bird('gull')`, mode `'fly'`.

## 13. What to read for what

`prop_panic_example/*` first. Then: a small place done well `maps/events/prop_panic/theatre.py` + `worlds/prop_panic/theatre.js`; outdoors and terraces `farm.py` (not its animals: some are drawn round, from before the boxes-only rule; use `Fauna`); many storeys and rooms `academy.py`, `chef.py`; dense shelves `orbital.py`, `lanes.py`; how a kind is drawn: any entry of `catalogue.py`;
every hook's own words: the docstrings of `prop_twists.py`; how the older twists look: `TWISTS.*` in `prop_panic.js`; people in scenes: `theatre.js`.
Done means: `--solo` green, `mapcheck` clean with `routes` clean, catalogue green (emblems), every phase of the twist looked at from both sides with roundshots, every room looked at from eye height, landed.
