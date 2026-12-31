# Paused: 56 new maps (8 for each of the 7 live server worlds)

Everything was paused on request on 2026-12-31 while about 60 builders were at work. Nothing in this folder is used
by the game: it is the unfinished work and what is needed to carry on. Delete `wip/` when the maps are in.

## The task, in short

The owner asked for at least 8 NEW, novel maps for EACH server world (Blackout Relay, Last Light, Rail Rivals, Prop
Panic, Whodunit, Sky Sprint, Plunder Bay): vibrant, animated, intricate, no flat spaces, varied terrain, interiors and
exteriors, weather, Easter eggs, an arrival ("transition") scene each, correct geometry and collision, walkable and high
enough undergrounds, classic-Roblox textures as in `reference_images_to_start_with/`, animals from boxes only (no spheres),
Sky Sprint obstacles of NEW kinds, bots that navigate and play every map, and every map in the random rotation. They also
asked for one agent per map, a team per world at the same time, and for MORE AGENTS TO GO FASTER. The four hidden worlds are
left alone. No pull request unless asked. Push only to `claude/peaceful-davinci-qg5a5h`.

## Done, landed and pushed

- The registry of maps that bring all their own files (`app/models/areas/`, ids in ORDER), solo builds of one map,
  `--area` / `--solo` checks, the `area_rules` loader, more map slots; Rail Rivals, Plunder Bay, Sky Sprint, Blackout Relay
  and Last Light read it. README and `howto_readmes/event_worlds.txt` describe it.
- Flow fields that hold one place only; built maps cached on disk (`app/game/maps/cache.py`); map badges that count
  every map; `Zombies.wardrobe`; a marked emblem slot per new map; the thumbnail studio's per-map sets; Plunder Bay twist hooks
  for holding E, lighter gravity and dry rooms under the waterline; a head just touching a ceiling is not a wall.
- Suites run after that groundwork: site 136/136, shuffle 85/85, bots unit+chat 96/96, catalogue+client of three event worlds;
  gametests 66 passed, `instances` not re-run on its own (it hit the join limit because two suites ran at once).

No new map has landed yet.

## In this folder

| | |
|---|---|
| `patches/<world>-<id>.patch` | a map's unfinished files, as its builder left them (`git apply --3way`) |
| `patches/framework-*.patch` | the three plug-in frameworks, well advanced, not landed |
| `prompts/framework-*.md` | the full brief each framework agent was given |
| `notes/*.md` | what every agent said, and the last things it did |
| `scratch/<id>/` | designs and pieces of maps not put together yet |
| `brief/<world>/<id>.md` | the concept of each of the 56 maps |
| `guide/*.md` | the builders' guides (COMMON, relay, last_light, rail_rivals, plunder_bay, thumbstudio); the whodunit, prop_panic and sky_sprint guides are still to be written by the framework agents |
| `scripts/` | `slot.sh` (heavy commands take turns), `land.sh` (land a worktree on the branch), `build-world-maps.js` and `film.js` (the workflows), `progress.py`, `contact.py` |

Begun (have a patch): relay all 8; last_light all 8; rail_rivals all 8 (sevenhills: data only); plunder_bay bathtub,
inkwell (data only), toadstool (data only), powderkeg, serpent, lamps; sky_sprint skywhales, jellydrift, davinci,
constellations; prop_panic olympus, gameshow, airport (data only), seaside (its patch also carries a copy of the framework's
unfinished catalogue.py and grounds.py changes: land the framework first, then take only seaside.py).
Not begun: plunder_bay hulltown (a 27 KB piece in scratch), xochi; sky_sprint loom, owls, ministry, fridge; prop_panic postoffice,
penguins, yokai, dollhouse; whodunit all 8 (onair's patch is one line in app/models/modeling.py). The `penguins`, `golem` and
`loom` files inside the framework patches are throwaway test maps, not the real ones.

## To carry on

1. `bash wip/new-maps/restore.sh <scratchpad>` (only needed if the scratchpad is gone; it rewrites the paths).
2. If the old worktrees in `.claude/worktrees/` are still there, they hold the same files as the patches.
3. The three frameworks first, in parallel, because 24 builders wait on them: continue the old agents (whodunit
   ae5938419bd5d2c86, prop_panic a0e5e9631694e643f, sky_sprint ad0fc983609a5824e) or give new ones the prompt, the patch and the
   notes. They must land the framework, drop the throwaway test map, and write their world's guide. Review their patches: they were
   cut off before anybody had.
4. At the same time, one workflow per world with `scripts/build-world-maps.js` and args
   `{world, name, rules, badges, maps: [{id, name}...], begun: [ids with a patch]}`: build -> playtest -> art for each map. Relay and
   Last Light: rules/badges false; the event worlds: true. (Eight agents per workflow; seven workflows at once ran at a load of only 2-4.)
5. As maps land, `scripts/film.js` with `{maps: [{world, id, name}...]}`: a film-maker for each (arrival scene, diorama, studio picture), beside the playtest.
6. Look at every map (`contact.py <world> <id>`, `--intro`), fix, re-check.
7. Integrate: `python3 tools/thumbstudio/pack.py --reels`; README lines and counts per world; every full suite (relaytests,
   lltests, eventtests for each world, mapcheck whole, bottests, sitetests, shuffletests, gametests on a fresh server with `--no-bots`);
   delete `wip/`, remove the worktrees, commit, push.

## Worth knowing

- Last Light: exactly eight outfits per place (looks 0-7 are dealt), CLASSIC first.
- Plunder Bay creature codes are given out per map in `guide/plunder_bay.md`.
- `eventtests.py sky_sprint --solo honeycomb` had one failing row before the framework was touched.
- Noticed, not fixed: the infected's `weave: 'vinyl'` prints gramophone records on thirteen older outfits' raincoats; riverboat,
  renfaire and tvstation each have a ninth look that is never worn.
- `shuffletests.py` uses about 35 of an account's 40 joins per five minutes: never run it beside another suite.
