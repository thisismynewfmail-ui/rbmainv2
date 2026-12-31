# Last Light (co-op zombie survival) -- how its places work

Place module: `app/game/maps/lastlight/<id>.py` with HALF (280.0 normal), SKY, AMBIENT, GROUND (hex), FOG (420-720),
`build(b: Area)`. Data module: `app/models/areas/last_light/<id>.py`: only `AREA = {"name", "blurb"}` (blurb in the voice of
the last_light areas in app/models/worlds.py, ending on what the lure does). Script: `static/js/worlds/last_light/<id>.js`:
rigs `<id>_*`, sounds `ll_<id>_*`, `AreaIntro.register('<id>', ...)` (here the scene id is just the id),
`Thumbs.registerWorld('ll_<id>', ...)`, and the infected's clothes: `Zombies.wardrobe('<id>', [ { shirt: ..., ... }, ... ])` with
EXACTLY EIGHT outfits, the classic look (Zombies.dress.CLASSIC) first: the server deals looks 0-7, a ninth is never worn; looks 2, 5
and 8 are drawn on the female body. See the header of static/js/engine/zombies.js: accepted literally in that form by the tests; the
array's closing `]` on a line of its own and no other line in it starting with `]`; do not use weave 'vinyl' (it is gramophone records).
No rules module: these places have no twist; the mode's drama is the horde, the lure and the place.

Exemplars, newest and best: lastlight/renfaire.py + renfaire.js, riverboat.py + .js, tvstation.py + .js, caverns.py, zoo.py.
Kit: lastlight/kit.py (Area, Surfaces, building, house, flight, supply_ammo/med, barrel_spot, set_lure, landmark, rig,
camera, boundary, skyline...), plus app/game/maps/events/kit.py and relay/kit.py helpers (tier_stack, ellipse_rects, mound,
ridge, channel, pine, tree...). README "Last Light".

## The game on every place
- Up to 24 survivors hold out against endless waves; every 5th wave a Tank; 11 special infected (Leapers pounce, Brutes
  charge straight, Burrowers come up from the ground, Spitters pool acid, Screamers call more...). Die and you watch until
  the next wave; when everybody falls the round ends; three tries per place.
- A walled-in world of about 560 x 560 (HALF 280; `boundary`), everything beyond dressed (treeline, skyline, sea).
- SAFE ROOM: the building everybody deploys in, 16 pads (`b.safe_spawn`), ammunition, a first-aid cabinet, 3+ exits, a
  strong roof or upper floor; usually off-centre, never a dead end.
- Supplies: >= 6 ammo, >= 4 med, >= 8 fuel barrels (`barrel_spot`) at places worth fighting for, spread out so
  the team has to move.
- >= 26 zombie spawns (`b.zombie_spawn(x, z, tag)`) all round and in interesting holes, >= 40 units from the safe room's pads;
  infected must be able to walk from every one to everywhere survivors can stand (they path on the same graph as bots:
  5-6 unit wide ways, no jumps needed; anything survivors can climb the infected need a walkable way up to as well).
- THE LURE: one noise-maker (`b.set_lure(x, y, z, name, verb, sound, focus)`), which pulls the horde to `focus` for a while: put
  the focus in a killing ground designed for it (stands, galleries, barrels) and make the lure THE great set piece of the
  place (its rig answers the event). The sound must be registered by your script.
- >= 12 landmarks (aim for 16-20), each `b.landmark(x, z, name, use)` with letters: s strong point to hold, h hang about
  between waves, e worth a look, c something to climb, r trouble while a wave is on, p high ground beside it. The
  bots explore, hold, climb and loiter by these: give them variety.
- Fights need: several strong points with two exits each, loops for kiting (no long dead ends), high perches with
  stairs, chokepoints AND open grounds, 6+ enterable furnished buildings, an underground or tunnel, verticality of 20+ units.
- It must be scary-fun, never gory: the infected are goofy blocky people in the place's own costumes. Moody light but
  READABLE: pools of coloured light, lit windows, neon; the ground pale enough to see a horde against it.
- Cameras x3-5 (postcards), `b.extra` as the exemplars do (rigs are listed by b.rig).

## Checks (all must be clean)

    $SLOT python3 tools/mapcheck.py lastlight --area <id>
    $SLOT python3 tools/lltests.py --solo <id> --seconds 200      # catalogue, map, walk, play with bots
    $SLOT python3 tools/shots.py last_light <id> ...

Read the play report: infected spawn far enough, reach people and die; bots visit many landmarks; nobody sticks.
