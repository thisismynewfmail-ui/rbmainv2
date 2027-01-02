# Whodunit (murder mystery) -- how to add one place, end to end

Read COMMON.md first (style, landing, looking at pictures), then this INSTEAD of rediscovering the world. Start from a whole small map that
already plays -- a house, a cellar, a trapdoor, a door that gets bricked up, a golem that picks up whoever runs. From inside your worktree:

    K=/tmp/claude-0/s/292981544626/scratchpad/guide/whodunit_skeleton
    $K/new.sh <id> <kind> "<Your Place's Name>"        # writes your four files (never over one that is there)

It is the complete minimal example of each file, and passes every check as it stands: read the four files it writes (460 lines) after this guide,
then turn them into your place, keeping it green as you go. The first commit is not the skeleton: land when it is your map.

`<kind>` is your twist's name, one word nobody else has: palais `phantoms`, cabinet `shuffle`, chess `castling`, onair `onair`, edelweiss `avalanche`,
rangmahal `powder`, golem `golem`, lair `trapdoors`. (Taken: storm tunnel masks fog overture turbulence raid statues quake sandstorm.)

Two ways to see it: `tools/shots.py` (the bare map, quick) and `$K/look.py` (the real game in a browser, the twist called up, bots about: section 8).

## 1. The game, as far as your place can tell

- Up to 16 guests, no teams. Two cases in each place, then the party moves on. A case: arrival scene (7 s, first time only), 12 s countdown
  held at the spawn, then `round_seconds` (185-190) of play, 16 s of results. Dealt in secret: 1 murderer (2 from ten guests), 1 detective
  (2 from ten), the rest innocent.
- Knife: reach 6.5, one stab kills; thrown (R) 78 u/s, every 7 s. Revolver: one shot kills, 2.6 s reload; an innocent shot disgraces the
  detective, and the gun lies there for a hero. Clues: walk within 3.2. Every few clues the case file gives a hint: *seen* (names your room), *trail*,
  *suspects*, *glimpse*. The dead watch, and talk only to the dead.
- So a good place has: rooms with **names** and two or more ways out, corners where two can be alone, places that see far, quick ways between floors,
  loops everywhere (a dead end is a death trap, and dull), somewhere to hide. A run across it is 5-9 s: half sizes of 70-90 are right.
- **The twist** comes round about three times a case. It must change what people *do*, be warned of, be fair to both sides, and leave nothing behind.

## 2. Your files

| file | must have |
|---|---|
| `app/models/areas/whodunit/<id>.py` | `AREA` {name, blurb}; `TWIST` {kind, says, place}; `BADGES`; `SPEECH` + `describe()` + `CANNED` |
| `app/game/maps/events/whodunit/<id>.py` | `HALF SKY AMBIENT GROUND FOG`, `build(b)`: the place, its marks, its solids, `b.extra` |
| `app/game/worlds/area_rules/whodunit/<id>.py` | one `@register class X(Twist)` with your `kind` |
| `static/js/worlds/whodunit/<id>.js` | painters, rigs (`<id>_*`), `WdTwists.register(kind, ...)`, sounds (`wd_<id>_*`), `AreaIntro.register('wd_<id>')`, `Thumbs.registerWorld('wd_<id>')` |
| `tools/thumbstudio/sets/whodunit/<id>.js` | the picture's set: somebody else does it, later |

Your id is in the registry already (ORDER in app/models/areas/__init__.py). All four are needed before the place is whole, but each is picked up on its own (no rules module: a place with no twist). Names join up by hand: `TWIST["kind"]` =
the class's `kind` = `b.extra["twist"]` = the script's `WdTwists.register(kind)`; `wd_<id>` = the scene, the picture. `says` is one clause (no capital, no full
stop, no place name): the world's description strings them together. (`line` and `mind` in areas/__init__.py are for other worlds: nothing here reads them.)
A badge: `(id, name, stat, thresholds, ranks (one each), what for, emblem, unit)`; its stat is your own (`wd_<kind>`). `em_wd_<id>` is **already painted**, in your slot of
static/js/engine/world_emblems.js: repaint it there if your badge is about something else; a second badge needs its own in the same slot.

## 3. The place

`build(b)` gets an ArenaArea: your own coordinates, centre (0, 0), y up, **north is -z**; `yaw` 0 looks +z, pi/2 looks +x. `b.at(x, y, z)` gives world coordinates:
use it for every point you put in `extra` yourself (marks, spawns, cameras and `rig()` are moved for you).

**Numbers.** Body 3.2 x 2.0 x 5.4 for the graph, the spawns and mapcheck (2.4 x 1.8 when it moves). Eye 5.05. Step 2.1. Jump 9.3 (a bot plans up to 8.2). Run 22 u/s, walk (Shift) 10.
Bots drop up to 34. Doors at least **5.4 wide, 7.6 high**; corridors 6; stairs 5.4+ wide between rails. The bots' grid here is **2 units** (finer than other worlds). Storeys 11 apart work well (floor 1, 12, 23;
ceilings 10-11 high; an underground 10 or more, see COMMON.md -- **the skeleton's cellar is only 6: do not copy its depth**). 2000-5600 parts, 22-36 kinds of rig, 21-84 clue spots, 18-58 rooms are what the twelve places have. Keep a flight's rise per step under 2 (`flight` does it for you).

**Marks** (`from .common import room, stair, rig, ...`):

| what | how | the rules' use of it |
|---|---|---|
| guests' spawns | `b.team_spawn("start", x, y, z, yaw)` x16+ | everybody starts together; 4 units apart, 1.2 clear all round (mapcheck); `y=None` is whatever is under it |
| a room | `room(b, "the library", x, y, z, clues=[(x, z), ...], snap=True)` | its **name** in hints, bodies and bots' talk is the nearest one (height counts double); a `roam` mark in the middle (bots wander to it, flee to it); a `clue` mark at each spot. `snap` nudges marks clear of furniture |
| a name only | `b.landmarks.append({"p": b.at(x, y, z), "name": "the secret stair"})` | a nook that is no destination |
| stairs | `stair(b, (x, y_low, z), (x, y_high, z))` | **both ends of every way between floors more than 4 apart**, on the floor 1.6-2 beyond each end: bots take stairs by these, one flight at a time |
| cameras | `b.camera(x, y, z, tx, ty, tz)` x3 | what a spectator sees with nobody to follow; also the first pictures shots.py takes |
| your own | `b.mark("cabinet", x, y, z, pair=1)` | `self.points["cabinet"]` (dicts), `self.marks("cabinet")` (points) |

Give every room 1-4 clues, well inside, at floor height, more than 10 apart (nearer ones never lie there together). Every mark of every kind has to be walkable to and back: something that is not (a mirror's face) goes in `b.extra` instead.
Say the name the way a sentence would: "seen in **the winter garden**".

**`b.extra.update({...})`**: `accent` (your colour, on the cards), `twist` (kind), `round_seconds` 185-190; optional `twist_every` [lo, hi], `twist_for`, `twist_warn` (else the class says), `twist_text`, `fall_y` + `fall_what`
(below it is death: "the sea"), and anything your rules or script want (`self.extra`, `api.extra()`). `rig()` fills `extra["rigs"]`.

**Light.** There are no lamps in the engine: everything is lit by SKY, `sun` and AMBIENT, indoors too. Night places here use AMBIENT #4a4e66 to #8a7a8e; go darker and faces vanish. `material="neon"` glows by itself; pools of light are pale neon shapes and rigs. FOG 420-700 (small underwater 230).

**The kit**: `from ..kit import ArenaArea, backdrop, carve, flight, ground, letters, perimeter, slab`, `from .common import Walls, paint_room, rail, flight_rail, ceiling, hang, chandelier, candelabra, wall_pic, flat_lamp, room, stair, rig`,
`from ..prop_panic import furniture as fx` (bed, wardrobe, table, sofa, bookcase, rug, fireplace, counter, painting...) with `stamp(b, fx.table(5, 2.6), x, z, y, quarter)`, `from ..prop_panic.rooms import covering, tiled, openings, interior`.
`Walls.add(axis, at, lo, hi, y0, y1, colour, holes, t, out)`: a hole is (from, to, bottom, top, "door" | "win" | "open"); walls along x run the full length, walls along z stop at their faces; `build` puts them up with trims and glass; `paint_room(b, walls, inner, y0, y1, colour, floor=, decal=, ceil=, floor_skip=[wells])` finds the holes itself.
`carve(rect, holes)` cuts a floor round stairwells. An underground: a hole in `ground(..., holes=[R])`, a slab at the bottom, the plinth over it. The soil round the hole is its walls, but only down to -6: for the 10-12 you want, build walls from there down yourself (and light it).

### Solids that come and go

    with b.detached() as parts:            # kept out of the static map
        b.box([...], [...], SNOW)
    b.dynamic("snow_hall", parts, on=False, group="snow")

- **A floor (hatch, bridge) starts `on=True`. Something that comes down across a way (snow, a gate) starts `on=False`** and leaves the doorway open: the bots' graph is built from what is on at the start. A door that should start shut: `on=False`, and `self.solids(key, True)` in `setup`.
- Its colliding parts must be plain **unturned boxes** (a cylinder or a quarter turn collides as its unturned box). Decoration in it: `collide=False`.
- Fill the doorway exactly side to side, thicker than the wall (1.6 on a 0.6 wall). A hatch: 6 x 6 or more, its top flush with the floor, `floor_skip` the paint under it.
- Every case starts with them as the map has them. mapcheck audits the ones that start on and never sees the rest: look at those yourself (`look.py --py "tw.solids('snow', True)"`).

### What mapcheck insists on, and how people break it

| line | fails when | cure |
|---|---|---|
| z-fighting | two box faces on one plane, facing one way, overlapping by 1 sq unit | butt solids; lay paint 0.02-0.06 proud, each layer its own height; make a post 0.1 wider than the rail |
| decor over a void | a thin non-solid sheet (floor paint, rug) hangs past what it lies on | `floor_skip` / `carve` round every well and hatch |
| lights in the air | non-solid neon touching nothing for 1.5 units | fix it to a wall, a ceiling, a fitting |
| walk-through clutter | 0.6 sq units or more of an opaque non-solid box or cylinder that a standing body would have inside it, 0.45 to 5.4 over the floor (flat on a wall is fine) | make it solid, or see-through (`alpha` < 1), or higher, or a rig |
| loose decor | a non-solid part touching nothing (0.06) | join it on. A `backdrop` "city" tower can do this by luck: other seed, other depth |
| spawns and markers | a spawn in or within 1.2 of a solid, over nothing, or 3 above the floor | move it |
| playfield | a probe every 12 units finds no floor (a crater, a chasm) | a floor under everything, if only the bottom of it (`b.void = True` for a place in the air) |
| **routes** | a mark or spawn cannot be walked to, or back | **printed, but it does not fail the run**: read the line, it must say clean. It walks a 5-unit grid from the first two spawns, jumping up to 9.0 (the bots only 8.2). Nearly always a door under 5.4, a landing with no headroom, furniture in the way, a step over 2.1 |

## 4. The rules: `class X(Twist)` (app/game/worlds/whodunit_twists.py)

A new instance is made for every case, before the roles are dealt. All hooks run in the game's own thread, 20 ticks a second, `moment` in seconds on the game's clock (`engine.now()`; never `time.time()`); only `chat` comes from the speaker's connection, so read there, do not rebuild state.
A **player** is anybody (`p.pid p.username p.pos p.vel p.yaw p.alive`; `p.brain` is None for a person); a **brain** is a bot's mind and `brain.p` its player. Hooks and helpers named `brain` want the brain, all the others the player (`suspect(bot, who)`, `believe`, `witness` take players). Mixing them up is the commonest mistake here.

**What it is like** (class attributes, all optional but `kind`):

| | |
|---|---|
| `kind`, `title` | your twist's id; what a bot calls it ("the golem is walking") |
| `every`, `lasts`, `warns` | (35, 50), 12, 5: seconds between, long, warned. The first is at 0.7 of `every`. For a 28 s twist, `every = (30, 44)` gives three a case |
| `dark` | nobody (bots, witnesses) makes anybody out past 24 units. The *screens* go dark by your script's `step()` |
| `shadows` | True: a murder during it counts for In the Shadows. False if yours hides nobody |
| `faceless` | witnesses cannot say who it was. Hide the names on screen too (`nameTag`) |
| `mute` | a text: nobody can speak while it is on, and this is what they are told. May be set on `self` during the twist |
| `badge` | a stat counted for whoever shoots the murderer while it is on (for a finer condition use `caught` + `self.score(p, badge=...)`) |
| `text` | the banner's words, if you would rather not write them in the script (which wins) |
| `tests` | rows for the tests: `(name, lambda counts: ok, lambda counts: detail)`, fed by `self.count(key)` |

**Hooks** (each does nothing until you write it):

| hook | when, and what it may do |
|---|---|
| `setup(area, extra, points)` | a new case; solids are home, nobody has a role yet. Make your state here (`self.x = ...`) |
| `live(moment)` | the countdown is over, the roles are dealt |
| `warn(moment)` / `on(moment)` | the warning goes out / it begins |
| `run(playing, dt, moment)` | every tick while it is on |
| `off(moment)` | it is over -- **or the case is**, in the middle of it. Undo everything: solids, faces, holds, carried people |
| `tick(playing, dt, moment)` | every tick of the case, on or not: what your place always does (cabinets) |
| `chat(player, text) -> text or None` | whatever the living would hear, people's and bots' |
| `move_scale(player) -> float or None` | how fast they go, asked all the time. A person's own browser is told, so nobody rubber-bands |
| `can_jump(player) -> bool` | (a bot whose way needs a hop stands still if you say no for long) |
| `what_here(player, moment) -> (kind, key, seconds, label) or None` | what holding E does where they stand; the label is the prompt ("Hold E to *label*"; 0 seconds: at a press). Asked for every person four times a second, and every tick while they hold E: keep it cheap |
| `do(player, kind, key, moment)` | the hold is done. One press, one thing done |
| `left(player)` | gone from the server |
| `noise(player, how)` | a knife swung ("stab") or thrown ("throw"), a shot ("shot"), hit or miss |
| `spare(attacker, victim, how) -> bool` | True: the blow finds its guest and nothing comes of it |
| `targets(player) -> [(key, lo, hi)]` | things of yours a knife or bullet can find (`box_at(pos)` makes one) |
| `struck(player, key, how, at) -> bool` | one was hit. The detective is not disgraced. True also gives the blow back (no reload) |
| `murder(murderer, victim)`, `caught(shooter, murderer)`, `misfire(shooter, victim)` | while it is on |
| `killed(victim, killer, weapon)` | any death, any time |
| `body(body, victim, murderer) -> dict or None` | what the screens should draw of this body, for good (`b.tw` in the script). **Never send who did it** |
| `found(player, body, moment)` | the first guest but the murderer to come within 13 of a body with a clear view. `body["by"]` is the murderer's pid, 0 for none |
| `clue(player, clue) -> str or None` | a line about it for everybody |
| `hint(kind, msg, killers)` | change what the innocents are told: `msg["sub"]` the banner's line; `msg["names"]` for "suspects", `msg["where"]` for "seen" |
| `snapshot()` | to every screen every tick -> `data(tw)`. Small: ids and rounded numbers |
| `hud()` | to every screen once a second (`self.refresh()` for at once) -> `state(tw)`, `hud(tw)`. **The place for anything a latecomer must know** (who wears which colour) |
| `me(player)` / `join(player)` | one player's own (asked four times a second, sent when it changes) -> `me(mine)` / somebody has come in: `self.tell(player, ...)` |
| `sight(a, b) -> float or None` | how far a sees b, while it is on: bots' eyes, witnesses, `onlookers` |
| `bot flee job witness believe context` | the bots: section 6 |
| `selftest(result)`, `observe()` | more for the tests than `tests` gives |

**Helpers** (on `self`):

| | |
|---|---|
| ask | `on_now coming left_of_it rng` · `guests() killers() is_murderer(p) player(pid)` · `marks(kind)` · `place(pos)` room name · `name(p)` as everybody reads it now · `speed(p) running(p)` (over 13: walking with Shift is 10) · `near(p, point, r, dy=4)` · `nearest(pos, players, reach)` · `sees(a, b)` a clear line · `onlookers(pos, but=[...])` who could make out somebody there · `ground(pos) spot_near(pos, r) route(a, b)` |
| tell | `say(what, **data)` -> `message(msg)` on every screen · `tell(p, what, **data)` · `announce(title, sub, kind="area"/"go"/"red", ms, sound, to=p)` and `note(text, to, kind)` need no script · `sound(name, at, vol)` · `event("wd_<id>_x", p, **data)` your SPEECH, to the bots · `refresh()` |
| move | `teleport(p, pos, yaw, fx="smoke")` · `swap(a, b)` · `push(p, vx, vz, vy, hold)` 30 is hard · `hold(p, seconds)` 0 lets go · `carry(p, pos)` **every tick**, then `let_go(p, pos)` · `drop(p)` · `show_knife(p)` |
| who is who | `faces({pid: seen_as_pid}, what="both"/"name"/"look")`, `faces({})`: tags, avatars, pets, chat, feed, bodies' names, bots' talk |
| solids | `solids(key, group or list, on)` · `solid_on(key) solid_keys(group)` · `pick_solids(group, n)` n at random that leave every room a way in · `cut_by(keys)` · `keep_off(keys, on)` bots go round one that is still there · `standing_on(p, keys)` |
| score | `count(key)` for tests, kept from case to case · `score(p, points, stat, badge)` (no points to a murderer mid-case) |
| `self.w` | the world itself, to read: `bodies clues case hints live_at round_ends twist counts role(p) armed(p) knife_out(p) pct("bravery") next_id` |

Moving people is done properly for you: a teleported person is not dragged back by what their browser had already sent, others see them vanish rather than streak; a solid coming down puts whoever is under it beside it; one that goes drops whoever stood on it, **straight down** (no steering for 0.45 s), with the bodies and the revolver that lay there; bots re-plan.
Falling hurts nobody. `teleport` wants a spot on a floor: marks, `standing` spots, `spot_near`.

**Things that walk**: `Walker(id, pos, yaw, speed, width, height, depth, turn)`: `.send(points)`, `.step(dt)` (True at the end of its way), `.face(point)`, `.moving`, `.data`, `.box()`, `.row(*more)` for `snapshot`. Where to: `self.route(a, b)` the way a guest would walk (doors and all), or
`Trail(self.points["walk"])`: marks with `i` and `to=[i, ...]` for a thing too big for doors: `.way(pos, to)`, `.nearest(pos)`, `.nodes`.
**Phantom guests**: `d = Doubles(self)`; `d.add(pid, pos, yaw)`, `d.step(dt, moment)` (they go from room to room by themselves), `d.targets()`, `d.rows()`, `d.pop(key)`, `d.clear()`.

## 5. The script

`WdTwists.register(kind, function (api) { return {...hooks}; })`: the hooks and all of `api` are listed at the top of static/js/worlds/whodunit_twists.js. The ones you will want:

- `text` {warn, warnSub, on, onSub, off, colour, chip, warnSound, onSound, offSound} · `reset()` a new case: forget everything · `message(msg)` your `say` · `event(msg)` what the world does (`msg.k`: swing, throw, stick, shot, body, gun, clue, hint...) · `data(tw)` · `state(tw)` · `me(mine)` · `start() end() warn()`
- `step(dt, time)` -> {dark 0..1, fog 0..1, fogColor, fogFar, ambient, veil, veilAlpha} or null · `draw(renderer, dt, time)` · `jolt()` -> [dx, dy, dz, dyaw] shakes the view · `hud(tw)` -> html after your chip · `prompt()`
- `nameTag(player)` -> {hide: true} or {colour, sub, name} · `avatarParts(player, parts, self)` -> parts · `body(renderer, b)` · `moved(msg)` -> true if you drew somebody's vanishing yourself
- `solids: { snow: { move: 'rise', secs: 1.5 } }` by key or group. Ways: `rise`, `fall`, `slide` (dir 'x+' 'x-' 'z+' 'z-'), `swing` (hinge 'x-'..., turn), `flap` (axis 'x' or 'z': a hatch's two leaves), `fade`. It is solid at once; this is only how it is seen. `solid(renderer, s, dt)` -> true draws one yourself (`s.k` 0..1 shut)

`api`, the most useful: `people()` · `movers()` / `doubles()`: `sync(rows)` in `data`, then `step` + `each(m)` (`m.p m.yaw m.walked m.speed m.more m.moving`) or `draw(renderer, dt, time, {shadow: false})` · `burst(at, {n, colours, speed, up, life, size, gravity, kind, m, a, floor})` `puff(at)` `ring(at, {to, life, colour, through})` ·
`footfalls(dt, fn)` · `tint(parts, hex, k)` `powder(player, parts, hex, k)` · `pen(renderer)` for `WdRig.person(pen, Rigs.frame(p, yaw, 1), o)` · `screen(p)` `sketch()` to draw over the view · `play(name, at, vol)` `esc(text)` (**anything a player typed or is called**) `nameOf(id)` `playerPos(id)` `on() left() solid(key) extra()` · `arena.banner(html, html, kind, ms)` `client.hud.toast(html)`.
A double's `player` in `nameTag` / `avatarParts` has `.double` (its id): a shimmer, a glint. Ready sounds: wd_poof wd_shatter wd_hush wd_sting wd_chime wd_thunder wd_rumble wd_creak wd_gust wd_scream wd_clink wd_bell_toll wd_applause wd_klaxon.

**Rigs** (moving scenery): `Rigs.register('<id>_x', function (spec, ctx) { return {radius, draw: function (pen, t) {}, update: function (dt) {}, event: function (kind, msg) {}}; })`, placed with `rig(b, "<id>_x", x, y, z, yaw, seed=1, ...)`. Points among its parameters move with the map only under `pts`, `path`, `*_path`, `*_p`, `q`; rectangles under `inside`.
`ctx`: `players() viewer() sound(name, at, vol) physics() round() twist() tw() solid(key) dark() bodies() snap() extra()` -- but shots.py's has only the first three and `round()`: write `ctx.twist && ctx.twist().on`. (`ctx.players()` have `.pos`; `api.people()` have `.p`.) Shared kinds: wd_weather (rain snow sand leaves petals embers dust), wd_candles (pts: the wicks), wd_smoke, wd_birds (bats=1), wd_clock, wd_fan, wd_walker (path, look, carry, speed, pause), wd_npc (act: play conduct sit read chop stir sweep mop wave pray dance work stoke water watch photo shake; look, thing "violin", seat, bench, top, keys, hat, scale, seed).
People are mannequins, always `WdRig.person` (ROLES HATS WEAR PROPS), never a face. A map in the tests must use at least four kinds.

**Arrival** `AreaIntro.register('wd_<id>', {name, tagline, accent, cues: [[t, sound, vol]], shakes: [[t, px, s]], tagY, tagAt, setup(rng) -> d, draw(ctx, t, d, run), title(ctx, t, d, run)})`: a 1600 x 900 canvas, about 6 s, then a ring of light opens. `run.info.name` is the name, `run.alpha` the fade. Helpers in `AreaIntro.kit`: seg lerp outCubic outBack inOut wobble mix rgba dot glow additive roundRect fitSize makeStars stars sputter buzz.
**Picture** `Thumbs.registerWorld('wd_<id>', {sky, camera: [eye, target, fov], build(parts, k)})`: `k.box(p, s, c, o)`, `k.shape(kind, p, s, c, o)`, `k.player(x, z, yaw, {anim, time, holding, wear, face})`, `k.attach(x, y, z, yaw, parts)`. A murder about to happen, in your best room. (Both files' options: riad.js.)

## 6. The bots

They already play the whole game in any place with rooms, clues and stairs marked. For your twist, in the order they are asked, a few times a second:
1. `bot(brain, role) -> bool`: take the whole turn. Asked **on or not**, so begin with `if not self.on_now: return False`. `role` is "murderer", "detective", "hero", "innocent".
2. `flee(brain, role) -> point`, or `(point, "keeping clear of the golem")`: somewhere to be before anything else.
3. `job(brain, role) -> {"at": point, "say": "going to the radio"}`: an errand, dropped if a murderer is behind them or a victim in front. `"act": True` holds E there (`what_here`/`do` as for a person), `"into": True` walks right onto the point, `"r"` how near counts, `"urgent": True` no matter what.

Then they do their own thing. Helpers: `go(brain, point, key)` (stops 2 short of it, takes the stairs), `stand(brain)`, `step_off(brain)` off a hatch under `keep_off`, `attack(brain, at)` shoot or stab at what stands there (a phantom), `doing(brain, text)` for the Bots Zone, `callout(brain, ["not again"], "key", chance, every)`, `suspect(bot, who, 0.45)`, `lead(pos)` the detectives go and look.
Suspicion: 0.45 keeps an eye on somebody, 0.7 runs from them, a detective shoots from about 0.65 (0.4-0.85 by its settings), 1.0 has seen it. `believe(bot, who, amount, how)` changes what they make of things; `witness(bot, murderer)` whom they think they saw. While `faces` are on, what they saw goes to the face's owner, half believed, when it ends.
Keep a per-bot choice in `self.w._mind(p)` (a dict, new each case), decided once a twist: `mind.get("x") != self.w.counts["twists"]`. Give them variety: not everybody flees, some are slow (`brain.skill`, `brain.t("jumpy", 0.2)`, the Bots Zone's own dials `self.w.pct("bravery")`, "eyes", "stealth", "trust", "trigger").
"Never an unfair bot": use only what a person in its place could know.

## 7. Your twist with these pieces

- **palais** `on`: `d.add(p.pid, mirror)` for 5-7 guests from `marks("mirror")` (a floor spot in front of the glass); `targets`/`struck` -> `d.pop(key)`, `say("shatter", p=r2(at))`, `return False` (the gun is empty, nobody is disgraced); `noise` tells you a murderer's wasted stab: `show_knife`. Script: `doubles.draw(..., {shadow: false})`, shimmer in `avatarParts` when `player.double` and near. Bots: in `bot`, a detective sure of X with a double of X nearer than X -> `attack(brain, double.pos)`.
- **cabinet** `tick`: `near(p, cab, 2.6)` and their own cooldown over -> `teleport(p, partner's front, yaw, fx="smoke")`. `flee`: the nearest cabinet for an innocent whose suspect is close (`who, sure = self.w.prime_suspect(p)`); use the trigger radius 2.6, since `go` stops 2 short. The shuffle: `ids = [p.pid for p in self.guests()]`, shuffle, `faces(dict(zip(ids, ids[1:] + ids[:1])))`; `off`: `faces({})`. `hint`: map `msg["names"]` through `self.name(player)`.
- **chess** every 5 s: `a, b = rng.sample(...)` of guests not held or carried, `tell(a, "castle", at=...)` to both, 1.5 s later, if both still `player(pid)`, `swap(a, b)`. Keep `self.last` for the badge: `caught` -> `score(shooter, badge="wd_castling")` within a few seconds.
- **onair** `mute = "Shh! We are live."`; script: `footfalls` -> `if (f.run) api.ring(f.p, {to: 9, through: 0.35})`, `event` swing/shot/throw -> bigger ones. Narrator: remember `(moment, place(killer.pos))`, 4 s later `announce(..., to=p)` for guests `near` a live radio. `what_here` at a set: ("off", i, 1.0, "turn the radio off"). Bots: `move_scale` 0.45 for a murderer and the careful; `job` to a radio; `lead(pos)` to those who heard.
- **edelweiss** ten or more openings `b.dynamic("snow_x", ..., on=False, group="snow")`. `warn`: `self.pick = self.pick_solids("snow", 5)`; `on`: `solids(self.pick, True)`; digging: `what_here` ("dig", key, 3.0, "dig the snow out") -> `do`: `solids(key, False)`, `sound`; slide lanes: rectangles in `extra`, `push` whoever is in one, or `teleport` them to the garden. Script: `solids: {snow: {move: 'rise', secs: 1.5}}`, `jolt`, `step` -> dark 0.3. The test row "solids never cut a room off" watches you.
- **rangmahal** `live`: deal colours; `hud`: `{"c": {pid: i}}`; `body(...)`: `{"c": colour of murderer now}`; `found`: `announce`, `event`, and `suspect(bot, p, 0.3)` for everybody of that colour. A bowl: `what_here` ("dip", i, 3.0, "wash your hands of it"), `say` it if `onlookers(pos, but=[p])`. Script: `state` keeps the colours, `avatarParts` -> `powder`, `body` draws the hand. Clouds: `sight` returns 10 through one.
- **golem** `Walker` + `Trail` in the lanes; prey: the nearest `running(p)`, or the last `noise`, within 45; `carry` each tick + `show_knife(p)`; 4 s later `let_go(p, well)`. By a body: `face(killer.pos)`. Bots: `move_scale` 0.45 near it (the skeleton is this).
- **lair** hatches `on=True`, `group="hatch_lab"`...; a wave: `keep_off(keys)` + `say("blink", keys=keys)`; 1.5 s later `solids(keys, False)`, 2.5 s later `True`. Bots on one: `if self.standing_on(p, blinking) and quick: self.step_off(brain)` in `bot`. **They fall straight down**: the shaft has to be a clear 6 x 6 column to the pool, walled where it passes a floor -- or catch them a storey down and `teleport(p, pool)`. Script: `solids: {hatch_lab: {move: 'flap', axis: 'x', secs: 0.35}}`.

## 8. Checks (always through the slot script)

    SLOT=/tmp/claude-0/s/292981544626/scratchpad/slot.sh
    $SLOT python3 tools/mapcheck.py whodunit --area <id>                 # 1 s: every line clean, routes too
    $SLOT python3 tools/eventtests.py whodunit --solo <id> --only client,map
    $SLOT python3 tools/eventtests.py whodunit --solo <id>               # + 480 s of play with 14 bots, in 10-40 s
    $SLOT python3 tools/eventtests.py whodunit --only catalogue          # your badges, emblems, speech
    $SLOT python3 tools/shots.py whodunit <id> --out DIR --cam="-15,6,14,-6,2,-6"    # (--cam= : a leading minus needs the =)
    $SLOT python3 tools/shots.py whodunit <id> --intros --times 0.8,2.0,3.2,4.6 --out DIR      and  --thumbs
    $SLOT python3 $K/look.py <id> --out DIR --when=-3,0.6,5,12 --cam="x,y,z,tx,ty,tz" --cam=eye --me="x,y,z,yaw"      # 20-50 s

`look.py` is the only thing that shows your twist as players see it, and that your script and your rules agree: the real server and client, eleven bots, the case
begun and the twist called; a picture from every --cam (map coordinates) at every --when (seconds into it; -3 is the warning), then every error in the page or on the
server. `--role murderer` deals you that; `--py "tw.teleport(me, at(-34, 0, 20), 2.4)"` runs your code in the game as the twist begins (`tw` your Twist, `me` the person, `inst` the world, `at` map coordinates). **Look at these pictures.**
With everybody building at once the browser draws only 3-6 frames a second here: what moves lags behind in the pictures, and a check of your own must wait *for* a thing, never for a number of milliseconds.

In `client` only "every script parses" runs your script; the other rows look for words in it. The play run must be green: no stage throws, no bot in the geometry, bots get about, murders, catches, clues, hints, *the twist comes round*, your `tests`, *solids never cut a room off*. Bots are dealt afresh each time: run it three times. A row that needs luck will fail one run in five: count what always happens.
There is one person in it who never moves and has no browser: rules that wait for a person will wait for ever. "tick cost" is the worst tick: the row lets 250 ms pass, but a tick is 50 ms long, so stay under 40. (`--seconds` can only make a run longer than its 480.)

## 9. Traps (all of them met)

- `off` is also the end of a case. Whoever is held, carried or masked then must be let go there.
- Bots hop. A rail 3.2 high with 5.4 of air over it is a stepping stone to them, and they will vault down your stairwell: `rail(..., screen=2.6)` so that rail + screen + 5.4 passes the ceiling. Out of doors, let it be, or 9+ high.
- An overhanging cap, a sill, a table is a ledge to the bots' graph too. A bot stuck hopping: look for what is 2-8 high beside it.
- `what_here` and `move_scale` are also asked of people who are far from anything: start with the cheap test.
- Moving somebody by writing `p.pos` works for a bot and is undone for a person: `teleport`.
- `job`/`go` stop 2 units short: trigger radius 2.6 or more, or `"into": True`.
- `pick_solids`/`cut_by` cost some milliseconds a try: at `warn`, not in `run`. In a new server's first seconds they answer nothing.
- A person's `vel` is what their browser says; stairs and jumps do not count as running unless it is over 13 flat.
- `Math.random()` in a draw flickers: use `api.hash(i)` or the time. Do not make arrays by the hundred per frame.
- `renderer.pushRaw(kind, x, y, z, rx, ry, rz, sx, sy, sz, rgb, alpha, studs, material, 0, null)`; material 0 plain, 1 metal, 2 neon, 3 glass; kinds box rbox cyl sph cone wedge torus.
- Decal names are global: `<id>_...`. A `decal` prints on the +z face; `part["dw"] = 1` prints it all over (floors).
- Never let the screen give the murderer away: not in `hud`, `say`, `body`, a score, a sound at their feet (unless that is your twist, for everybody).
- `extra` is shared by every round on the server: read it, never write to it.

## 10. Where to look

Rules: whodunit_twists.py (the base class, all of it), the old twists in whodunit.py from `_tw_overture` on (raid: holding, moving people; statues: watching them move). A whole newest place: `riad.py` + `riad.js` (houses, levels, a cistern), `opera.py` (big, theatrical), `station.py` (under water), `villa.py` (terraces), `speakeasy.js` (36 kinds of rig), `airship.py` (walks in the air).
common.py is short: read it. Something the hooks cannot do: `self.w` is the whole world, so your own file can nearly always reach it; if not, say so in your report rather than change the shared files (COMMON.md). Bots: `_bot_innocent`, `_bot_detective`, `_bot_murderer` in whodunit.py.
