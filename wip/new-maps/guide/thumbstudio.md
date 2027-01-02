# One map's studio picture, end to end

Every map has a picture on the website: key art, rendered offline by `tools/thumbstudio/`. You make
one for one map, in ONE file of your own: `tools/thumbstudio/sets/<world>/<id>.js` (its *set*). The
studio finds it by its name; no list has to be edited. What you land is that file and the packed
picture, `static/img/thumbs/<world>/<id>.webp`. Nothing else.

## 1. The commands

From inside your worktree, always through the slot script:

    SLOT=/tmp/claude-0/s/292981544626/scratchpad/slot.sh
    $SLOT node tools/thumbstudio/render.js --only last_light:icederby --preview --full     # a look: 960x540, rough
    $SLOT node tools/thumbstudio/render.js --only last_light:icederby --preview --full --debug grid   # + coordinates
    $SLOT node tools/thumbstudio/render.js --only last_light:icederby --preview --full --debug plan   # from straight above
    $SLOT node tools/thumbstudio/render.js --only last_light:icederby                      # the real thing, and packs it

| command | picture lands in | time alone (longer when the slots are busy) |
|---|---|---|
| `--preview --full` | `tools/thumbstudio/out/<world>/<id>.preview.png` (never packed) | 5-10 s |
| `--debug grid`, `--debug plan` | the same file | 5-10 s |
| final | `tools/thumbstudio/out/<world>/<id>.png` and packed: `static/img/thumbs/<world>/<id>.webp` | 20-35 s |

View the PNGs with the Read tool. `out/` and `build/` are ignored by git. `--probe` instead of `--preview`
prints how many people the diorama has and writes all their coordinates to `out/probe.json`. The
command prints `FAILED ...` with the file and line, and exits 1, when your set throws; lines starting
with `!` are warnings (an unknown item, kind or rig). A syntax error only shows as `Unexpected token`: run
`node --check` on your file for the line.

NEVER run render.js without `--only <world>:<id>`, and never `pack.py` with `--reels` or a whole world:
the reel sheets (`reel.webp`, `reel.json`) are made once at the very end, by the lead.

The steps:

1. **Know the place.** Read the map's brief/docstring, look at it (`tools/shots.py <world> <id> --out ...`), read
   the `Rigs.register` list in `static/js/worlds/<world>/<id>.js`. Choose ONE moment and ONE landmark: what would
   make somebody press Play? Usually it is the map's hook happening to somebody.
2. **See the diorama** the picture starts from (`Thumbs.registerWorld('<prefix>_<id>', ...)` in the map's script):
   render `--preview --full --debug plan` and `--debug grid` before writing anything.
3. **Write the set** from the skeleton below; preview; LOOK; fix. Expect 8-15 rounds: they are cheap.
4. **Final**, look again at full size and at 230 px wide (that is how it is shown in the gallery).
5. **Land**: `land.sh "The Ice Derby's picture"` with only the set file and the .webp in `git status`.

## 2. A complete minimal set

```js
/* The Ice Derby: its set for the thumbnail studio.  The moment: the rink's
   resurfacer has got loose and is ploughing through the infected while the
   team fires from the ice, the stands full behind them. */
(function (global) {
  'use strict';
  var SR = global.SetRecipes = global.SetRecipes || {};
  SR.last_light = SR.last_light || {};               // <- your world
  var ICE = '#dff0fa', RED = '#d8303a', BLUE = '#2a6ad8', GOLD = '#ffc83a';

  SR.last_light.icederby = {                          // <- your map's id
    // ---- the place, out to the horizon
    ground: '#c8d8e8', patches: ['#b8cade', '#e4eef8'],
    layers: [
      { kind: 'snowpine', dist: [50, 110], count: 14, k: 1.7, space: 9 },
      { kind: 'mountain', dist: [180, 320], count: 5, k: 2.6, opt: { col: '#7a8aa8', snow: true }, space: 50 }
    ],
    dress: ['drift', 'snowpine'], density: 0.4, crowd: 0, weather: 'snow',
    sky: { top: '#2a3f8a', horizon: '#ffb48a', sun: [0.5, 0.25, -0.6], clouds: 0.4, tint: '#ffe0c0' },
    fog: { color: '#d8c8d8', start: 90, end: 520, max: 0.4 },
    look: { worldSaturation: 0.9 },

    // ---- who stands where, and the lens
    shot: {
      centre: [0, 0, 6], skip: [0, 1, 2],
      slots: [{ at: [-5, 0, 8], yaw: 0.3 }, { at: [0, 0, 11], yaw: 0.1 }, { at: [6, 0, 7], yaw: -0.4 }],
      count: 4, blast: false, rocket: false,
      camera: { az: 118, elevExact: 17, swing: 8, margin: 0.07 }
    },

    // ---- the signature pieces: run first, before anybody is placed
    sig: function (K, B, S, at) {
      // the boards round the rink, with their adverts
      for (var i = 0; i < 9; i++) {
        B.at(-32 + i * 8, at.y, 34, Math.PI, 1);
        B.box(0, 0, 0, 7.9, 3.6, 0.6, i % 2 ? '#f4f8ff' : RED, { dec: i % 2 ? K.sign(['PUCK STOPS HERE', 'NO DIVING', 'ICE COLD COLA'][i % 3], '#f4f8ff', '#1a3a8a', 2.2) : null });
      }
      // the stands behind them, and a crowd of the maps' own mannequins
      for (var row = 0; row < 4; row++) B.at(0, at.y, 40 + row * 4, 0, 1).box(0, 0, 0, 74, 2 + row * 2.4, 4, row % 2 ? '#3a4a7a' : '#4a5a92', { st: 1 });
      S.pen(function (pen, t) {
        for (var n = 0; n < 44; n++) {
          var r = n % 4, f = Rigs.frame([-33 + Math.floor(n / 4) * 6.4 + (r % 2) * 3, at.y + 2 + r * 2.4, 40 + r * 4], Math.PI);
          Mannequin.draw(pen, f, Mannequin.merge({ hat: ['beanie', 'bucket', 'cap', undefined][n % 4], hatColour: n % 3 ? RED : BLUE },
                                                 Mannequin.cheer(t + n * 0.37, n)));
        }
      });
      // the map's own moving thing, drawn by the map's own code
      S.rig('icederby_zamboni', { p: [2, at.y, 22], yaw: 2.6 });
      // floodlights and bunting over the ice
      K.bunting(B.parts, [-34, 17, 36], [34, 17, 36], 3, [RED, '#ffffff', BLUE, GOLD]);
      // somebody of your own, dressed and posed by hand
      S.actor({ at: [2, at.y + 5.2, 22], yaw: 2.6, action: 'cheer',
                look: { body: 'female', items: { shirt: 'shirt_xm22_fair_isle', pants: 'pants_xm22_snow_pants',
                                                 hat: 'hat_snow_cap', hair: 'hair_ponytail', face: 'face_grin' } } });
    },

    // ---- the last touches: everybody is in place and the camera is framed
    finish: function (K, B, S, at) {
      S.add(FX.sparkle([2, at.y + 1.5, 26], { color: '#e8f8ff', count: 16, radius: 5, seed: 4 }));
    }
  };
})(window);
```

(`SetRecipes[world][id]` must be exactly your world and id. `S`, `K`, `B`, `FX`, `Rig`, `Looks`, `Rigs`, `Mannequin`, `Fauna`,
`Textures`, `Zombies` are all there. Use `at.r()` for chance, never Math.random: the same set must give the same picture.)

## 3. How a picture is put together

In this order, which is what the hooks hang on:

1. The map's script is loaded and its **diorama** is built. Its boxes are the start of the set. Its people are NOT drawn: each
   `k.player` / `k.survivor` / `k.zombie` / prop with googly eyes is noted as a *stand-in* (S0, S1, ... in `--debug grid`).
2. `ground`, `water`, `patches`, then your **`sig`**.
3. The **world's direction** (`tools/thumbstudio/worlds/<world>.js`) replaces every stand-in by a player in real catalogue
   clothes, with gear, a pose, shots and a pet; frames the camera; adds more players until there are `count`.
4. `layers`, `dress`, `crowd`, the sky's things, weather -- fitted to what the lens sees.
5. Your **`finish`**.
6. Light, render, grade.

Coordinates are the DIORAMA's (its own origin, y up, usually ground at 0), not the map's. A person is 5.4 tall and 2-3 wide and
faces +z at `yaw` 0; the yaw that faces from a to b is `Rig.yawTo(a, b)`. Angles in radians, except the camera's (degrees).

What the direction makes of the stand-ins (so you know what to put in `slots`):

| world | who | what they do |
|---|---|---|
| blackout_relay | `team: 'red'/'blue'`, `anim: 'idle'/'run'/'jump'` | idle ones aim and fire at the nearest enemy, runners run; a slot with `holding: {}` runs the enemy flag home under its beacon (also framed: it wants 11 studs of air over it) |
| rail_rivals | the same | the same, no flag. Put the carts in the diorama or draw your map's/`rr` rig |
| plunder_bay | the same | swordsmen swing, the first runner carries a chest spilling gold, a cannonball flies over |
| sky_sprint | the same | everybody runs or leaps the way most stand-ins face; one bonks the one ahead |
| prop_panic | `slots` are seekers | they pop and throw at the hiders: the diorama's props with googly eyes |
| whodunit | first slot: detective; last: culprit; the rest guests | the culprit swings a knife at a guest, footprints glowing behind; the detective fires; guests point or bolt |
| last_light | `slots` are survivors | they fire at the infected, which are the diorama's `k.zombie`/`k.horde`, in the map's wardrobe; the nearest `front` (6) are brought in close, one gets a rocket |

## 4. Every key of a recipe

| key | what |
|---|---|
| `ground` | colour of the land out to the horizon; `false`: none (sky courses) |
| `patches`, `studs: false`, `groundY` | discs of other colours on it; no studs; its height (default: the top of the diorama's biggest flat slab) |
| `water: {y, col, a, deep}` | the sea to the horizon INSTEAD of ground (`y` a little under the diorama's floor) |
| `abyss: {col, y}` | open sky far below (y: -240) for a course in the sky, with `ground: false` |
| `layers: [{...}]` | the backdrop, near to far: `kind`; `dist: [near, far]` studs BEYOND the action; `count`; `k` size; `space` elbow room; `grow: true` bigger with distance; `wings: true` flanks both sides of the frame instead; `y` or `yRel`, `yJitter`; `turn`, `jitter` (yaw); `onFloor: true`; `opt: {...}` for the kind |
| `dress: [kinds]`, `density` (1), `dressK` (1), `dressOpt` | small things scattered over open ground at ground height, kept off people; list a kind twice for twice as many |
| `crowd` (3) | the world's own players in the far background, out of focus |
| `clouds`, `cloudY` (60), `cloudSpread` (60), `cloudK` (3), `cloudCol` | puffy clouds beyond the action |
| `balloons`, `birds`, `birdCol`, `moon: {side, h, k, col}`, `stars: n`, `starCol` | the sky's own things |
| `weather` | `rain` `snow` `embers` `fireflies` `dust` `leaves` `sparkle` `ash` |
| `sky: {top, horizon, sun: [x, y, z], clouds: 0..1, tint}` | over the diorama's own; see Light |
| `fog: {color, start, end, max}` | haze: `max` 0.3 is clear air, 0.6 thick |
| `night: true` | the backdrop's windows and lamps are lit (`opt: {lit: 0..1}` per layer) |
| `centre: [x, y, z]` | where the action is (or `shot.centre`) |
| `shot: {...}` | the cast and the camera by hand: next section |
| `sig(K, B, S, at)` | your set pieces. `at` = `{centre, y: ground height, base, r: seeded random}` |
| `finish(K, B, S, at)` | last touches, when faces and lens are known |
| `direct(S, shot, opts)` | throw the world's direction away and place everybody yourself (`S.actor`..., then `S.frameShot({...})`) |
| `expansive: false` | a tight shot for an interior (no horizon trick) |
| `keepCamera: true` | the diorama's own camera, exactly |
| `exposure: 1.4` | lift an interior lit only by its lamps |
| `look: {worldSaturation (0.72), worldLight (0.8), aperture (3.2; 0 = all sharp), cfg}` | see Light |
| `seed: 2` | deals outfits, gear, spots and scatter again: the quick cure for an unlucky arrangement |

`shot`:

| key | what |
|---|---|
| `centre` | middle of the action; players within ~26 studs are the *key* cast the camera frames |
| `skip: [0, 2]` | stand-ins of the diorama to leave out |
| `slots: [{at: [x, y, z], yaw, anim, team}]` | more stand-ins, cast as in the table above |
| `count` | players in all (7; prop_panic 3, last_light/whodunit 5): fewer and bigger beats many and small |
| `blast: false` | no explosion. In last_light also `rocket: false` and `front: n` |
| `camera` | `az` bearing the lens stands on, in degrees round the action (0 = on the +z side looking to -z, 90 = +x side); `elev` height angle, at least (27-30); `elevExact`; `swing` it may turn this many degrees either way to find faces (0 with `az`, else 30); `margin` (0.12), `marginTop`, `marginBottom` air round the cast; `closest` (16 studs); `fov`; `horizon` (0.8: high in the frame; 0.4: lower, more sky); `pull` |
| `camera: {eye, target, fov, shiftY}` | or exactly this lens (`--debug grid` prints the current one along the bottom: start from it) |

## 5. Building things

`B` is a builder: `B.at(x, y, z, yaw, k)` sets a local frame (z is its front), then

    B.box(x, y0, z, w, h, d, colour, opts)          // stands ON y0
    B.add(mesh, x, y, z, w, h, d, colour, opts)     // centred on y
    B.point(x, y, z)                                // that local point in the set

`opts`: `r: [pitch, yaw, roll]`, `st: 1` studs, `m: 'metal' | 'neon' | 'glass' | 'grass' | 'bright'`, `a` 0..1 see-through, `glow` 0..3 extra
light in a neon, `dec` a print on its +z face (any painter by name, or `K.sign('TEXT', bg, fg, width / height)`), `dw: 1` print it all
over, `noShadow: 1`. A raw part is `S.env.parts.push({t, p, s, c, r, m, a, st, dec, glow, noShadow, set: 1})`.

Meshes (`t`), each filling its w x h x d box: box rbox cyl sph hemi cone wedge torus (flat ring) capsule disc hexprism tri quad star heart gem
teardrop egg pumpkin bell bowl cask cog arch flag feather leaf flower cloud flame snowflake horseshoe doubloon balloon tree arrow bolt
sparkle rainbowarc pinwheel wing cape horn hook shield blade bone skullface mask tentacle icicle fan bat trumpet carrot gingerman mitten
stocking candycorn bowtie ribbon ... (any mesh of engine/shapes.js).

`K` is the set kit. `r` is `at.r`; `k` a size (1 = natural beside a person):

- colours: `K.pick(r, list)` `K.shade(hex, -1..1)` `K.mix(a, b, t)` `K.rng(seed)`
- nature `(B, x, y, z, k, r, ...)`: `pine(..cols)` `conifer(..col, snow)` `oak(..col)` `autumnTree` `palm` `deadTree(..col)` `bush(..col)` `rock(..col)` `boulders(..col)`
  `grass(..col)` `flowers(..cols)` `reeds` `cactus` `mushroom(..col, glow)` `crystals(..col)` `lilypad` `foam` `iceberg` `mesa(..col)` `seaStack(..col)` `columnRuin(..col)`
- land `(B, x, y, z, k, col)`: `hill` `mountain(.., snow)` `dune`; `cliff(B, x, y, z, yaw, k, col, h)` `butte(B, x, y, z, w, h, d, r, col)`
- water: `water(parts, cx, y, cz, w, d, col, {a, deep})`
- towns `(B, x, y, z, yaw, k, r, opts)`: `townhouse {w, d, floors, wall, lit, door, roof: 'flat', roofCol}` `tower {w, d, h, wall, lit, litCol, beacon}` `church(.., wall)` `car(.., col)` `truck(.., col)`
  `falseFront {w, wall, sign, signBg, signFg, lit}` `factory {wall, lit}` `containers` `blueHouse` `pagoda(.., col)`; `clockTower(B, x, y, z, yaw, k, wall)` `streetlamp(.., yaw, k, lit)`
  `powerPole(.., yaw, k)` `barricade(.., yaw, k)` `cone(B, x, y, z, k)` `bench(B, x, y, z, yaw)` `billboard(.., yaw, k, text, bg, fg)` `road(B, x, y, z, yaw, len, w, {col, lineCol, line, kerb})`
  `fence(B, x, y, z, yaw, len, {col, h, gap})` `wall(B, x, y, z, yaw, len, h, col, {d, st, cap})` `windows(B, w, y0, floors, perFloor, h, z, lit, r)`
- frontier, industry, rail: `windmill(.., yaw, k)` `waterTower(B, x, y, z, k)` `wagon(.., yaw, k)` `hayBale(.., yaw, k)` `barrel(B, x, y, z, k, r, col)` `crate` `crates` `tumbleweed(B, x, y, z, k, r)`
  `track(B, x, y, z, yaw, len)` `signal(.., yaw, k, col)` `silo(B, x, y, z, k, col)` `tank` `derrick(B, x, y, z, k)` `crane(.., yaw, k)` `pipes(B, x, y, z, yaw, len, k)`
- sea: `galleon(.., yaw, k, r, {hull, stripe, sail, flag, lit})` `rowboat(.., yaw, k, col)` `dock(B, x, y, z, yaw, len, w)` `lighthouse(B, x, y, z, k, lit)` `island(B, x, y, z, k, r, {sand, green, palms})`
  `cannon(.., yaw, k)` `chest(.., yaw, k, open)`
- sky and space: `skyIsland(B, x, y, z, k, r, {top, rock, tree, leaf})` `cloud(B, x, y, z, k, r, col)` `balloon(.., k, r, cols)` `airship(.., yaw, k, col)` `rainbow(.., yaw, k)` `moon(B, x, y, z, k, col)`
  `stars(parts, centre, radius, n, r, col)` `planet(B, x, y, z, k, col, ringColour)` `crater(B, x, y, z, k, col)` `dome(.., k, lit)` `antenna(.., yaw, k)`
- fair and night: `tent(B, x, y, z, k, r, cols)` `stall(.., yaw, k, r, cols)` `ferris(.., yaw, k)` `lantern(B, x, y, z, k, col)` `torch(B, x, y, z, k)` `campfire(B, x, y, z, k)`
  `stringLights(parts, a, b, sag, cols, glow)` `bunting(parts, a, b, sag, cols)` `grave(.., yaw, k, r)` `ironFence(B, x, y, z, yaw, len)` `pumpkin(B, x, y, z, k, r, lit)` `snowman(B, x, y, z, k)` `snowDrift`
- rooms: `room(B, x, y, z, yaw, w, d, h, {wall, trim, floorCol, windows: n, glass, glassLit, side: 'left' | false, floor: false})` (a cutaway: the back wall and one side)
  `rug(B, x, y, z, yaw, w, d, col, col2)` `sofa(.., yaw, k, col)` `armchair` `table(B, x, y, z, yaw, w, d, h, col, cloth)` `chair(B, x, y, z, yaw, col)` `bookshelf(.., yaw, k, r, w, h)`
  `fireplace(.., yaw, k, lit)` `floorLamp(B, x, y, z, k, lit)` `chandelier(B, x, y, z, k)` `painting(B, x, y, z, yaw, w, h, col)` `plant(B, x, y, z, k, r)` `shelfGoods(B, x, y, z, yaw, w, r)`
  `columns(B, x, y, z, yaw, n, gap, h, col)` `stepPyramid(.., yaw, k, col)`

Kinds for `layers` and `dress` (their options go in `opt` / `dressOpt`): pine conifer snowpine oak autumn palm deadTree bush rock boulders grass flowers reeds
cactus mushroom crystals hill mountain mesa dune cliff iceberg townhouse tower church clockTower streetlamp powerPole car truck barricade cone bench
billboard falseFront windmill waterTower wagon hay barrel crate crates tumbleweed signal factory silo tank derrick crane containers galleon rowboat
lighthouse island seaStack cannon chest skyIsland cloud balloon airship tent stall ferris torch campfire lantern grave pumpkin crater dome antenna
pagoda columnRuin pyramid blueHouse snowman drift lilypad plant floorLamp armchair sofa bookshelf shelves columns lollipop gumdrop gear chessPiece dice
beanstalk bat note fence pipes rug table chair. **A kind of your own**: `SetExpand.KINDS.icederby_net = function (B, x, y, z, yaw, k, r, o) { B.at(x, y, z, yaw, k); ... };`
(and `SetExpand.TALL.icederby_net = 6` if it is taller than 4, so it is kept from in front of people). That is the best backdrop: the map's own shapes.

**The map's own things.** The best pictures show what only this map has, and it is already written:

    S.rig('icederby_zamboni', { p: [x, y, z], yaw: 1.2, ...what the .py gives it }, { t: 1012.5, settle: 4, events: [[2, 'lure']], ctx: {...} })
    S.pen(function (pen, t) { pen.part(Rigs.frame([x, y, z], yaw), 'box', [0, 1, 0], [2, 2, 2], '#fff', { m: 'neon' }); })

`S.rig` runs that rig for `settle` seconds up to the clock `t` and draws it where it has got to, so pick `t` for the moment you want
(read the rig: a cycle of 26 s at its climax is `t: 26 * 40 + 3.2`); `events` are `[seconds before, kind, msg]`, what the game would have
told it. Everything a rig gets as a point (`p`, `area`, `points`, `x0`...) is in the set's coordinates. World-wide rigs work too. Both return the
parts they made, so you can still scale, move or recolour them. (A rig that only stirs when somebody is near wants a viewer:
`{ ctx: { viewer: function () { return { eye: [x, y, z], dir: [0, 0, 1] }; } } }`.) A diorama's piece in your way: walk `S.env.parts` backwards in `sig` and
splice it out (parts without `.set` are the diorama's).

## 6. People

**Players** are avatars in company yellow, dressed from the real catalogue:

    S.actor({ at: [x, y, z], yaw, action, target: [x, y, z], gear: 'use_rifle', fire: true, look: {...}, pet: true, key: true, team: 'red' })

- `action`: `aim` (planted, both eyes down the sights at `target`), `run`, `jump` (`height`, `cheer: true`), `swing`, `carry`, `throwing`, `cheer`, `point`. `phase: -1` swaps the legs.
- `fire: true`: muzzle flash and tracer to `target` (`hit`: where it lands, with sparks; `color`; `flash` size).
- `gear`: any held item: `use_pistol use_shotgun use_smg use_rifle use_sniper use_rocket use_sword use_medkit use_buildhammer pp_popper pp_glitter pp_sniff wd_knife wd_revolver ss_glove pb_chest pb_idol`
  and ~120 festive ones (`use_xm22_snowball_gatling`, `use_ny22_confetti_cannon`, `use_jl23_hot_dog_launcher`...). A prop of your own: `Rig.ITEMS.my_prop = { id: 'my_prop', slot: 'usable', data: { parts: [{ t, p, s, c }] } }`
  (+z runs out of the fist down the arm), `Rig.LONG_GUNS.my_prop = 1` to hold it in both hands.
- `look`: `S.dress('survivors')` deals the next outfit of a wardrobe (`relay_red relay_blue survivors rail_red rail_blue sprint_red sprint_blue pirate_red pirate_blue seek_red seek_blue guests culprit`),
  or your own: `{ body: 'male' | 'female', items: { shirt, pants, hat, hair, face, belt, back } }`, item ids. To find them, after one render:

      python3 -c "import json; t = open('tools/thumbstudio/build/items.js').read(); d = json.loads(t[t.index('{'):t.rindex('}') + 1]); [print(v['slot'], k, '--', v['name']) for k, v in sorted(d.items())]" | grep -i 'hat .*pirate'

  Team worlds: reds in red, blues in blue, or nobody can tell who is who.
- `spec: {...}` overrides the pose itself: `armL`/`armR` `{target: [x, y, z]}` or `{swing, roll}` (0 hangs, -1.57 straight ahead, -3 up), `legs: [left, right]`, `lean: [forward, side]`, `chest: [yaw, pitch, roll]`,
  `look: [x, y, z]` (where the face turns), `sit: true`, `skin`.
- `key: false`: a background figure: not framed, not protected, not focused on. `after(parts, S)`: run when they stand (`parts.muzzle`, `parts.headCentre`, `parts.hand(-1)`).
- In `sig` the camera is not framed yet; players put there join the framing. In `finish` they do not.

**Pets**: `pet: true` (or a key: `ember_hero ember_sport ember_scarf pixel_jet pixel_king luna_witch luna_dapper mochi_fairy mochi_sailor mochi_pearls fern_frog fern_rain`) with an actor, if there is room; or by hand
`S.pet({ species: 'ember' | 'pixel' | 'luna' | 'mochi' | 'fern', items: { hat: 'pet_hat_crown' }, act: 'run', t: 0.4, at: [x, y, z], yaw, look: [x, y, z] })` (acts: idle run jump cheer ready cover_ears wave dance pounce heart ... `Pet.actions()`).

**The infected**: `S.zombie({ kind: 'common', variant: 0..7, pos: [x, y, z], yaw, anim: 1, flags: 0, seed: 0.3, memory: null, born: -9 }, '<area>')`; kinds `common runner bloater bomber leaper brute spitter screamer riot captain hive tank`, `anim` 0 walk 1 run 2 attack 3 leap 4 scream 10 charge 14 slam.

**The maps' people** (crowds, crews, bands) are the faceless mannequins, exactly as in the game: `Mannequin.draw(pen, Rigs.frame([x, y, z], yaw, scale), o)` inside `S.pen`.
`o`: `la`, `ra` arm swing, `lx`, `rx` out to the side, `aimL`/`aimR`, `ll`, `rl` legs, `lean`, `sit: 'chair'`, `hat` (akubra cork cowboy cap visor sunhat bucket beanie headband tophat bowler boater hardhat peaked chef beret bandana), `hatColour`,
`kit: ['apron', 'scarf', 'vest', ...]`, `hold` (beer mug camera binoculars phone bag flag footy toast, or a function), and the moves: `Mannequin.merge({...}, Mannequin.cheer(t, seed))` with `walk run idle cheer clap wave sip talk`. The world's helper
(LastLightFolk, RelayFolk, PPRigs.person, PBFolk, SkySprintFolk) is loaded too. Your map's people rigs are easiest of all through `S.rig`.

## 7. Effects

`S.add(FX....)`, any time (they never throw a shadow and always read over the set):
`tracer(from, to, {color, width, reach})` `muzzle(at, dir, {size})` `impact(at, normal, {size, puff})` `explosion(at, {radius, ground, smoke, debris, wind})` `rocket(from, to, {at})` `laser(a, b, {color, width})`
`beam(at, {height, width, color})` (a column of light) `ring(at, radius, color, {fill})` (a pool of light on a floor) `cannonball(from, to, {at, arc})` `smoke(at, {count, size, color, dir})` `dust(at, dir, {color})`
`confetti(at, {count, radius, colors})` `glitter(at, {count, radius})` `coins(at, {count, radius})` `sparkle(at, {color, count, radius})` `carriedFlag` `homeFlag`; `seed` in all; `FX.mark({t, p, s, c, m, a})` makes any part an effect.

In `finish`, ask before you put one down: `S.blastSpot(centre, rmin, rmax, radius, {gap, keyOnly: true})` a spot on the floor, in frame, clear of every face -- or null; `S.clearOf(p, gap, true)`, `S.inFrame(p, margin)`, `S.sees(p)`,
`S.screen(p)` -> `{x, y}` 0..1 from the top left, `S.floor(x, z, nearY)`, `S.spot(around, rmin, rmax)`; `S.people` (each `{at, key, parts}`), `S.camera`.

## 8. Light, colour, lens

- The light comes from `sky`: `sun` is the direction TO the sun (y 0.2 = low and warm, 0.8 = noon), `tint` its colour, `top`/`horizon` the fill. Dark `top` and `horizon` make it a night by themselves: cool moonlight,
  brighter neon; the people keep a key light over the camera's shoulder and a rim, so they always read.
- Lamps do not light their surroundings: neon glows and blooms, no more. Fake the pool: `FX.ring(at, 7, '#ffd27a', {fill: 0.25})` on the floor under it, a lit wall as a lighter box.
- The set is drawn calmer than the people on purpose (`worldSaturation` 0.72, `worldLight` 0.8). A world meant to be a riot of colour wants `look: { worldSaturation: 0.9-1.0 }`; or type your colours a notch brighter.
- `look.cfg` is the developing, over the defaults: `grade: {exposure 1, contrast 1.06, saturation 1.06, vignette 0.26, lift: [r, g, b], gain: [r, g, b]}`, `bloom: {threshold 1.05, strength 0.26}`, `neon: 2.1`, `rim: {strength 0.75, color: [r, g, b]}`,
  `shafts: {strength: 0.5, threshold: 0.8, color: [1, 0.8, 0.5]}` (sun rays: only with the sun in front of the lens). Previews have rougher shadows and no depth of field; everything else is as it will be.

## 9. Size and safe area

960 x 540, 16:9, never cropped. It is shown about 230 px wide in the world page's gallery (zoomed 6% on hover) and up to 820 px in the join shuffle, where the
top and bottom 17% are shaded while it spins, the map's name sits on a chip over the bottom left corner, and two small chips over the top corners. So:

- faces, the landmark's telling part and the joke inside x 5-95 %, y 17-85 %; nothing that matters bottom left;
- the nearest players at least 1/5 of the frame high (100 px), or they are specks in the gallery;
- no words smaller than 30 px high.

## 10. What makes the good ones good

I looked at the ones we have. Those that work (blackout_relay/tomorrow, rail_rivals/nightmarket, rail_rivals/firemountain, sky_sprint/honeycomb, sky_sprint/musicbox) share this:

1. **One thing you could only see on this map, huge** -- a flying-saucer tower, a wall of honeycomb, lava down to a railway -- a third of the frame or more, whole enough to be named in half a second.
2. **A high three-quarter camera** (17-30 degrees up) with the horizon in the top fifth: you see the floor plan of the fun, and layers: foreground cast, landmark, town, hills, sky in haze.
3. **Two strong colours and a neutral** (pink and teal on grey; honey and sky blue), and the teams' red and blue on top. The dressing repeats them.
4. **4 to 8 players mid-action, faces to us**, in two groups looking at each other, spread across the middle; nobody hidden behind a post, all with hats you can read.
   Two sides that face each other are shot from the SIDE: put the lens 60-90 degrees off the line between them (`az`), or one of them is all backs.
5. **A diagonal** (a road, a track, a tracer) leading in from a lower corner, and **one hot spot**: a blast, a beam, neon.
6. Ground broken up by paths, patches and props; nothing empty bigger than a hand.

And what spoils the weak ones, so avoid it: the action far away and tiny (whodunit/opera); too dark to read (last_light/caverns); something big and dull across the middle (last_light/renfaire's red awning, nightmarket's blank tower);
dressing that does not belong (cars and rain in prop_panic/chef's kitchen; barrels standing on the sea in typhoon); an explosion or a flag's beacon in front of the faces (typhoon again: `blast: false`, or another `seed`).

A bar to beat: /tmp/claude-0/s/292981544626/scratchpad/guide/thumbstudio_example.png is a trial set for the Renaissance fair, one file of 60 lines (thumbstudio_example.js beside it): the map's own joust and dragon through
`S.rig`, 51 mannequins cheering through `S.pen`, the awning spliced out, the camera brought down to 20 degrees. It is not in the repo and is not to be landed.

## 11. Traps

- **Look at the picture every time.** Most mistakes are obvious in it and invisible in the code.
- The diorama's own scenery is in your picture, even what was only built for its own camera: splice out what is in the way.
- `wings` stand close to the lens at both edges and may swallow whoever stands there (only key players are protected; the infected, the hiders and the crowd are not). Use thin ones, or none.
- People stand on what is under them (a surface at least 0.9 wide, near `at`'s y). A slot in mid-air or inside a wall is not checked, and a key player the lens cannot see is dropped
  silently: count the people in the picture. The render's line ends in e.g. `(28/28)`, the points of the key cast and the stage the lens took in; a smaller first number means somebody is out of frame.
- With `water` there is no ground, but `dress` still scatters things at ground height, on the sea: only floating kinds, or `density: 0`.
- Under a roof the camera keeps the diorama's angle and the sun stops at the ceiling: build a cutaway (`K.room`, or no ceiling), `expansive: false`, `exposure`.
- Two faces in one plane flicker into noise: 0.06 apart, as in the maps.
- A see-through or neon thing between the lens and a face is a smear: keep beams, glass and smoke behind people.
- One picture holds about 250 different prints (faces, clothes, signs, decals); past that the first ones are painted over. Do not draw forty posters nobody can read.
- `S.rig` draws the full near-by detail; a rig made of thousands of parts, or a hundred mannequins with kit, costs seconds in every render. A few thousand parts in all is fine.
- The final has depth of field: the far background goes soft. If the landmark is behind the action and must be crisp, `look: { aperture: 1.2 }`.
- Do not commit anything in `out/`, a reel sheet, or another map's picture. `git status` before you land: one `.js`, one `.webp`.
