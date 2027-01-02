# Building a new map -- what every builder needs to know

The game: a Roblox-style first/third-person browser shooter. Server is pure Python 3
stdlib, client is vanilla JS + WebGL. No assets, no build step: every shape is a part
(box, cylinder, wedge...) in a Python map module, every moving thing is a "rig" in a map's
own JS file, every picture is drawn in code. Each "server world" plays one of its maps at a
time and rolls a new one when a round ends.

You own ONE new map. The owner of the game asked for this, in their words: maps that are
"VIBRANT AND AMAZING", "EXTREMELY STUNNING, DYNAMIC, ANIMATED, AND EXTREMELY INTRICATELY
DESIGNED", "BUILD MEMORIES IN THE USER", "NO FLAT SPACES", "varied terrain, different
locations/areas/interiors/exteriors/weather/effects, Easter eggs", "AVOID COMMON OR GENERIC
CONCEPTS", "ALL GEOMETRY AND COLLISION MUST BE CORRECT", "MAKE SURE UNDERGROUND AREAS ARE
WALKABLE AND NOT TOO LOW", "CORRECT TEXTURES MATCHING THE EXAMPLE IMAGES" (classic Roblox:
studded plastic floors, bright saturated colours, chunky block shapes, stepped terraces),
"animals built from squares/rectangles only, no spheres", "ENSURE CORRECT BOT NAVIGATION",
and "EACH new area must not only MATCH but EXCEED the other areas already included". Hold
yourself to that: the best existing map of your world is the floor, not the ceiling.

## Your files (nobody else edits them; you edit nobody else's)

| file | what |
|---|---|
| `app/models/areas/<world>/<id>.py` | what the website and the bots' chat know: `AREA`, `TWIST`, `BADGES`, `SPEECH`... (read app/models/areas/__init__.py) |
| the place (path in your world's guide) | the map module: palette, `HALF`, `SKY`, `AMBIENT`, `GROUND`, `FOG`, `build(b)` |
| `app/game/worlds/area_rules/<world>/<id>.py` | event worlds only: the twist / obstacles the map brings |
| `static/js/worlds/<world>/<id>.js` | its rigs, arrival scene, world-page picture, sounds, decal painters, twist's client half |
| `tools/thumbstudio/sets/<world>/<id>.js` | its set for the picture studio (a later agent on your team does this one) |

Your map is already listed in `app/models/areas/__init__.py` ORDER: it joins the rotation, the
map vote, the website and the badges as soon as its files exist. Do NOT edit shared files. If
you find a real bug in a shared file, make the smallest fix, land it on its own at once, and say
so in your report. (New badges are the one shared edit: each emblem is painted in
static/js/engine/world_emblems.js inside the slot marked with your map's id.)

## Who does what

A BUILDER makes the map and lands it; then a PLAYTESTER checks and fixes it while a FILM-MAKER makes its arrival scene, its
world-page diorama and its studio picture; last an ART DIRECTOR lifts its look and life. The film-maker's part of the script is
everything under the line `  // ==== arrival and picture ====` at its end (the builder leaves short placeholders there).
Never commit anything under wip/ (it is the lead's).

## How to work

1. **Read**: this file, your world's guide, your brief, then the exemplars your guide names --
   really read one or two of the best newest maps (.py and .js) end to end; they are your style
   and technique reference. Look at 3-4 pictures in
   reference_images_to_start_with/game_world_examples/ (Read shows images).
2. **Design on paper first** (in your head or a scratch file under
   /tmp/claude-0/s/292981544626/scratchpad/work/<id>/): the hook in one sentence; an ASCII plan like the
   ones that open every map module (keep it as the module docstring); 8-12 distinct named places,
   at least 3 of them proper interiors you can walk through; at least 4 different ground heights
   you travel through plus something underneath or overhead; the routes and what each is good for
   in THIS game mode; the moving things; the weather; the Easter eggs (3+); the arrival scene.
   Your brief is the starting point, not a cage: keep its hook and improve everything else.
3. **Build in passes, looking every time**: terrain and masses -> structures and interiors ->
   detail, props, signs -> rigs and effects -> arrival scene -> checks. After every pass render
   and LOOK at the pictures with the Read tool, from above and from a player's eye height (eye is
   5 units above the feet) along every route. Fix what looks empty, flat, repetitive, floating,
   clipped or ugly. Expect 6-10 rounds of looking; the first version is never the masterpiece.
4. **Check** (commands below) until everything is clean, then **land**.
5. **Report** honestly: what is there, what you checked with results, what is not perfect.

Budget yourself: read efficiently, write big files in a few large pieces, batch several camera
views in one render. Do not stop early either: finish everything your guide lists.

## Numbers

- A body is 3.2 wide, 5.4 tall, 2 deep. Doorways >= 5 wide x 8 high (big ones for crowds: 8+ x 9+).
  Headroom >= 8 everywhere people walk, >= 10 in tunnels and undergrounds, and light them well:
  an underground must read clearly on screen (lamps, neon strips, glowing things), never a black hole.
- Step-up 2.1 (use risers of 0.8-1.6); jump rises 9.3 (bots 8.2), a flat running jump clears ~20-24
  for people, plan bot jumps <= 14. Run 22 units/s. Falls do not hurt unless the world says so.
- Bots walk a grid graph (4-unit spacing in most worlds): corridors, stairs, ramps, bridges and
  doors need >= 5-6 clear units of width or bots will not use them. Every way up needs a walkable way
  down and the other way round unless it is a deliberate one-way drop.
- Only axis-aligned solids collide exactly (quarter turns about y are fine). Parts rotated by any
  other angle are drawn but do NOT collide: pair a rotated look with invisible/aligned colliders or
  keep them out of reach. Cylinders, spheres and cones collide as slightly smaller shapes.
- Never two coplanar overlapping faces (z-fighting): separate by >= 0.06. Nothing may float: every
  prop rests on something, every lamp hangs from something, every sign has a wall. Nothing solid may
  sit in a doorway or on a stair. Decorative bits thinner than a step on the floor: `collide=False`.
- Parts: 1500-6000 per map is normal here; more is fine if frames stay cheap (instanced boxes are
  cheap, thousands of cylinders less so). Rigs: draw few parts each, cull nothing by hand, no
  allocation-heavy work per frame.

## Look

- Bright saturated colours, clear contrast between floor, walls and trim; studded floors
  (`studs=True` where the kits do it); big readable silhouettes; every facade has depth (frames,
  sills, trims, awnings, gutters), every room is furnished for its story, every surface that would be
  a bare flat colour bigger than ~20 units gets a pattern, edge, step, planting or prop.
- NO flat empty ground: terraces, banks, kerbs, channels, planters, pavings with borders, mounds.
  The ground beyond the play area is dressed too (backdrop: hills, sea, skyline...), so no camera
  ever sees the edge of the world.
- Use the decal painters (`Textures.registerPainter` in your JS, `decal=` on a part) for signs, murals,
  posters, patterns: write your own, with real words and jokes that fit the place.
- Sky, ambient, fog and sun are the mood: pick them deliberately, test that people and enemies still
  read well against them. Night maps need light pools and rim colour, not murk.
- Motion everywhere: at least 12 kinds of moving things if you can (the best maps have 15-25):
  machinery, water, cloth, crowds, animals, vehicles, weather, light. Some of it big: one moving
  thing people will talk about.
- People are faceless mannequins with the world's own helper (your guide names it); say "they".
- ANIMALS: boxes only (`Fauna` helpers or your own from boxes) -- no spheres, cylinders or cones on an
  animal -- textured with painted decals/patches, legs that walk, heads that turn.
- Novel beats generic: ask of every element "would I expect this?" and if so, twist it.

## Rigs, sounds, arrival, picture (all in your one JS file)

- `Rigs.register('<your prefix>_name', function (rig, api) {...})`: copy the shape from the newest maps'
  scripts. Prefix every kind with your map's id (or a short unique prefix) so names never clash with
  another map's. Rigs are decoration: clients draw them from the wall clock, they never collide.
  Anything that must be solid is a part in the .py; anything solid that MOVES needs the rules.
- `AreaIntro.register(...)`: the arrival scene, ~6-7 seconds, played whenever the server moves to your
  map. It must be a little film of its own: its own set built for it (not just the map), camera
  moves, a gag or a wonder, sound cues, the title card in the map's style. Look at three existing ones
  first and make yours unlike them. This is the "transition slide" the owner asked for.
- `Thumbs.registerWorld(...)`: the small live diorama for the world page.
- Sounds: `GameAudio.register(name, fn)`: synthesised, short, not annoying in a loop.
- Everything must be deterministic from the clock/seed; no Math.random at draw time that flickers.

## Commands (ALWAYS through the slot script: ~35 agents share 4 CPUs)

    SLOT=/tmp/claude-0/s/292981544626/scratchpad/slot.sh
    $SLOT python3 tools/mapcheck.py <map> --area <id>                 # geometry: must end clean
    $SLOT python3 tools/shots.py <world> <id> --out <dir> --rigsettle 0.5   # the map's own cameras + overviews
    $SLOT python3 tools/shots.py <world> <id> --out <dir> --cam "x,y,z,tx,ty,tz" --cam "..."   # your own views
    $SLOT python3 tools/shots.py <world> <id> --intros --out <dir>    # stills of the arrival scene
    $SLOT python3 tools/shots.py <world> <id> --thumbs --out <dir>    # the world-page diorama
    (plus the world's own test, in its guide)

The processors are the bottleneck, not you. So: EVERYTHING that computes for more than a few seconds goes through the slot script, your
own test scripts, loops and node benches too; batch many views into one render; mapcheck and the client tests are cheap now (seconds), bot
matches are not: play short ones (`--seconds 120`) while you iterate and one full one at the end; do not start the same long run twice;
never wrap the slot script in a short `timeout` (waiting for a slot counts) -- run long things in the background and read on meanwhile.
A bot match is not repeatable run to run: a row that counts a rare event (somebody pulls a brake lever...) can miss by luck; run it
once more before you chase it.

Use your own --out directory: /tmp/claude-0/s/292981544626/scratchpad/work/<id>/. View coordinates are the
map's own (its centre is 0,0). Batch many --cam in ONE call (starting up costs more than a view).
Renders are software GL: a picture takes a second or two; that is normal. Do not run whole-world
suites; the lead does that at the end.

## Landing

From inside your own worktree:

    /tmp/claude-0/s/292981544626/scratchpad/land.sh "Blackout Relay: The Pop-Up Kingdom"

It commits everything in your worktree, rebases on the shared branch, checks that Python and JS parse
and the registry imports, and fast-forwards the shared branch. Exit 3 = conflict, it tells you what to
do. Land a first complete, playable, clean version, then keep improving and land again: small steps
protect your work. Never push, never touch /home/user/rbmainv2 directly, never use git stash or
reset on anything but your own worktree. Leave no scratch files in the repo.

## Style of the code

Match the maps around you: a docstring with the story and the ASCII plan, a palette block, named
rectangles for places, small functions per place, comments that explain why. Plain words. No mention
of AI, models or tools in anything you commit. No real brands, no real living people, no lyrics or
text copied from anywhere.
