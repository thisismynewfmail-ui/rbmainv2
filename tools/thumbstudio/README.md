# The thumbnail studio

Every server's card picture and every map's picture, rendered offline as
key art. Each shot is a whole place built round a moment of play. The map's
own set is grown out to the horizon: ground, a layered backdrop, dressing,
sky and weather. Players stand in it in real catalogue items, with company
skin (`#ffdd45`), posed mid-round: shots fired, explosions, beams, pets
mid-leap.

The site uses the pictures in three places:

- world cards
- the world page's hero and locations gallery
- the profile's *Now playing* and favourites

The join shuffle (`static/js/ui/shuffle.js`) spins through the same
pictures. It starts on the server's card and lands on the map the server is
about to drop the player into.

## Running it

```bash
node tools/thumbstudio/render.js
```

That renders everything at final quality, a shot for every world and every
map, then packs the site's pictures. A shot takes 20 to 30 seconds on four CPU
cores.

```bash
node tools/thumbstudio/render.js --only last_light
```

That renders one world: its card and every map.

```bash
node tools/thumbstudio/render.js --only last_light:town --preview
```

That gives a quick look at one map at half size, in about ten seconds. The
picture is `out/last_light/town.preview.png`. A preview (or a `--debug`
picture) is never packed.

```bash
node tools/thumbstudio/render.js --only last_light:town
```

That renders one map at final quality and packs its one picture,
`static/img/thumbs/last_light/town.webp`. The reel sheet is left alone, so
maps drawn side by side never touch the same file.

```bash
python3 tools/thumbstudio/pack.py --reels
```

That makes every world's reel sheet again out of the packed pictures. Run it
once when new maps' pictures are in.

```bash
python3 tools/thumbstudio/sheet.py last_light --cols 4 --out /tmp/last_light.png
```

That builds a contact sheet of what has been rendered, for review.

### Options

| Option | What it does |
| --- | --- |
| `--only LIST` | The shots to render: worlds, or `world:map`, or `world:card`, with commas between. |
| `--preview` | Half size and rough. |
| `--full` | With `--preview`, keep full size. |
| `--no-pack` | Leave `static/img/thumbs` alone. |
| `--jobs N` | How many browsers render at once. The default is 2. |
| `--ss N` | The supersampling factor. Final quality uses 2. |
| `--debug grid` | Draws the ground grid and the map's stand-ins (`S0`, `S1`, ...) over the shot. |
| `--debug plan` | The same overlay seen from straight above. |
| `--probe` | Lists each map's stand-ins without rendering. |

### What you need

It needs Node, Playwright's Chromium, Python 3 and Pillow. It needs no GPU
and no running game server. `export_items.py` exports the catalogue and the
world list. `render.js` serves the repository to headless Chromium, which
uses software WebGL2. `studio.html` loads the engine, the site's own
dioramas and the key art's renderer, `image_out_mat/studio.js`. The map's own
script and its own set file, if it has them, are loaded when it is shot.

## How a shot is made

`renderShot` in `director.js` makes each shot in these steps.

1. **The game's own set.** It builds the map's diorama, the same
   `Thumbs.registerWorld` scene the world page draws. `capture()` records
   the diorama's players, infected and hiders as stand-ins instead of
   drawing them.
2. **The ground.** `SetExpand.ground` takes the map's recipe
   (`sets/<world>/<map>.js`, or its entry in `sets/<world>.js`) and lays these
   down:
   - the map's ground out to the horizon, or the sea for a map at sea, or
     open sky far below for a course hung in the sky (`abyss`)
   - patches that break the ground up
   - the recipe's hand-built signature pieces (`sig`)
3. **The cast.** `worlds/<world>.js` is the world's direction. It deals
   wardrobes from `looks.js` and poses each player with `rig.js`: running,
   aiming and firing, swinging, leaping, pointing. Each player brings a pet.
   It adds the mode's effects from `fx.js`: tracers, muzzle flashes,
   rockets, explosions, beams, confetti, cannonballs, carried flags.
4. **The camera.** `frameShot` frames the cast. It swings round them to
   find faces, backs off until everyone fits, keeps the lens out of walls
   and water, and shifts the lens to put the horizon near the top of the
   frame.
5. **The world.** `SetExpand.world` fills what the lens sees:
   - backdrop layers across exactly the visible arc
   - dressing on the visible ground, kept off the line to every face
   - players in the background, out of focus
   - the sky's own things: moon, stars, clouds, balloons and birds
   - the weather
   The recipe's `finish` runs last, with everybody in place.
6. **Light and render.** `lighting()` turns the set's sky into the
   studio's sun, key light, rim light, fill and haze. The studio renders the
   shot with soft shadows, depth of field and bloom, then grades it.

`pack.py` then writes these files into `static/img/thumbs/<world>/`:

| File | What it holds |
| --- | --- |
| `card.webp` | The card at 1280x720. |
| `card-640.webp` | The card at 640x360. |
| `<map>.webp` | Each map at 960x540. |
| `reel.webp` | The shuffle's reel sheet: every frame at 480x270, stacked. |
| `reel.json` | The order of the frames in `reel.webp`. |

`app/models/worlds.py` (`thumb_url`, `thumb_small`, `reel_sheet`) serves
them to the pages. A world or map without a picture falls back to its live
diorama.

## A map's recipe

A recipe is `SetRecipes[world][map]`. The first maps' are together in
`sets/<world>.js`. A map that brings its own files has one of its own,
`sets/<world>/<map>.js`, and nothing else has to be edited for it:

```js
(function (global) {
  'use strict';
  var SR = global.SetRecipes = global.SetRecipes || {};
  SR.last_light = SR.last_light || {};
  SR.last_light.icederby = {
    ground: '#dfe8f0', patches: ['#cfdce8', '#eef4fa'],
    layers: [{ kind: 'snowpine', dist: [30, 90], count: 14, k: 1.6, space: 8 }],
    dress: ['drift', 'snowman'], weather: 'snow',
    shot: { centre: [0, 0, 6], camera: { az: 24, elev: 24, fit: true } },
    sig: function (K, B, S, at) { /* the signature pieces */ }
  };
})(window);
```

| Key | What it says |
| --- | --- |
| `ground`, `patches`, `studs` | The ground's colour, the patches' colours, whether it has studs. `false` means no ground, as in the sky courses. |
| `water` | `{y, col}`: the sea carried to the horizon in place of ground. |
| `abyss` | `{col, y}`: open sky far below a course in the sky. |
| `sig(K, B, S, at)` | The signature pieces, built by hand with the set kit. `at` has the action's `centre`, the ground's `y` and a seeded random, `r`. |
| `shot` | The camera and the cast by hand: see below. |
| `finish(K, B, S, at)` | The finishing touches, once everybody is in place and the camera is framed. |
| `direct(S, shot, opts)` | Direction of the map's own, in place of the world's. |
| `layers` | Backdrop rings: `{kind, dist: [near, far], count, k, wings, y \| yRel, yJitter, grow, space, opt}`. |
| `dress`, `density`, `dressOpt` | Small things scattered over the ground the camera sees. |
| `crowd` | Background players. |
| `clouds`, `balloons`, `birds`, `moon`, `stars` | The sky's own things. |
| `weather` | `rain`, `snow`, `embers`, `fireflies`, `dust`, `leaves`, `sparkle` or `ash`. |
| `sky` | The sky: `{top, horizon, sun, clouds, tint}`. |
| `fog` | The haze: `{color, start, end, max}`. |
| `night` | Lights the backdrop's windows and lamps. |
| `exposure` | Brightens an interior lit only by its own lamps, as a multiplier. |
| `centre` | Where the action is. |
| `expansive: false` | A tight shot for an interior. |
| `keepCamera` | Use the diorama's own camera exactly. |
| `look` | `{worldLight, worldSaturation, aperture, cfg}`: how the set is lit and developed. |
| `seed` | Any other number deals the outfits, the gear, the spots and the dressing again. |

The kinds a layer or dressing can use are listed in `SetExpand.KINDS` in
`sets/expand.js`. They are built from three kits:

| Kit | What it has |
| --- | --- |
| `kit.js` | Nature: trees, rocks, hills, mountains, mesas, cliffs, water. |
| `kit_towns.js` | Towns and industry: houses, towers, cars, factories, rails, cranes. |
| `kit_more.js` | Everything else: ships, islands, sky islands, the fair, graves, the moon, ruins, rooms and furniture. |

A set can show the map's own moving scenery and people, drawn by the game's
own code:

- `S.rig('kind', spec, {t, settle, events, ctx})` draws one of the map's rigs,
  as registered in its script, `spec.p` being where in the set.
- `S.pen(function (pen, t) { ... })` hands over a rigs pen, so
  `Mannequin.draw(pen, Rigs.frame([x, y, z], yaw), {...})` puts a person there.

A shot that needs a hand-placed camera or cast says so in its recipe's `shot`
(a few of the older ones are in the world's `SHOTS` table, in
`worlds/<world>.js`). It can set any of these:

| Key | What it sets |
| --- | --- |
| `centre` | Where the action is. |
| `skip` | Stand-ins to leave out, by their indices. |
| `slots` | Extra stand-ins: `{at, yaw, anim, team}`. |
| `camera` | `frameShot` options: `az`, `elev`, `elevExact`, `swing`, `fit`, `margin`, or `eye`, `target`, `fov`, `shiftY`. |
| `count` | How many players in all. |
| `blast` | `false` for no explosion. |
| `front`, `rocket` | In Last Light: how many of the infected are brought in close, and `false` for no rocket. |

## The files

| File | What it is |
| --- | --- |
| `render.js` | The driver: export, serve, render in parallel, pack. |
| `studio.html` | Loads the engine, the dioramas, the renderer and the studio. |
| `export_items.py` | Writes `build/items.js` (the catalogue plus world gear) and `build/worlds.js` (every world's maps). |
| `rig.js` | Posing: avatars by item id, held gear, aimed arms, pets. |
| `fx.js` | The effects. |
| `looks.js` | Wardrobes per team and role, and pets. |
| `director.js` | Capture, the scene model, framing, light and the render. |
| `sets/kit*.js`, `sets/expand.js` | The set kit and the two set-building passes. |
| `sets/<world>.js` | The recipes of the world's first maps. |
| `sets/<world>/<map>.js` | The recipe of a map that brings its own files. |
| `worlds/<world>.js` | Each world's direction. |
| `pack.py` | Packs the renders into WebPs and the reel sheet. |
| `sheet.py` | Contact sheets for review. |

The renders go to `out/` and the exports to `build/`. Both are ignored by git.
Only the packed pictures in `static/img/thumbs/` are committed.
