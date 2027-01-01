# Paused: 56 new maps (8 for each of the 7 live server worlds)

Paused on request for the second time on 2027-01-01 (00:30 UTC), about 85 minutes after the first restart. Nothing in this
folder is used by the game: it is the unfinished work and what is needed to carry on. Delete `wip/` when the maps are in.

## The task, in short

The owner asked for at least 8 NEW, novel maps for EACH server world (Blackout Relay, Last Light, Rail Rivals, Prop
Panic, Whodunit, Sky Sprint, Plunder Bay): vibrant, animated, intricate, no flat spaces, varied terrain, interiors and
exteriors, weather, Easter eggs, an arrival ("transition") scene each, correct geometry and collision, walkable and high
enough undergrounds, classic-Roblox textures as in `reference_images_to_start_with/`, animals from boxes only (no spheres),
Sky Sprint obstacles of NEW kinds, bots that navigate and play every map, and every map in the random rotation. They also
asked for one agent per map, a team per world at the same time, and for MORE AGENTS TO GO FASTER. Offered separate cloud
sessions (more machines) once, they chose to go on here. The four hidden worlds are left alone. No pull request unless asked.
Push only to `claude/peaceful-davinci-qg5a5h`.

## Where it stands

- **Landed and in the rotation**: blackout_relay glassorchard, last_light whirligig. Each still has the plain placeholder arrival scene and
  diorama its builder left, no studio picture, no playtest and no art pass.
- **The other 54**: all begun and most of the way through the build step (place, moving scenery, rules, badge emblem): 4,000 to 10,000
  lines each, in `files/<world>-<id>/` exactly as they lie in the repository. All of it parses; none of it has passed its checks as a whole.
- **Groundwork**: all landed, including the three plug-in frameworks (`whodunit_twists.py`, `prop_twists.py`, `sky_machines.py`) with their client
  halves, and every world's guide. The Whodunit and Prop Panic framework agents reported done (their reports list what they did not verify); the Sky Sprint
  one had landed everything and was confirming commands in its guide.
- **`patches/lead-faster-checks.patch`** (not landed): makes the machine three to six times cheaper to work on, see below. Do this first.

## In this folder

| | |
|---|---|
| `files/<world>-<id>/` | a map's unfinished files: `cp -r wip/new-maps/files/<world>-<id>/. .` in a worktree puts them in place |
| `patches/<world>-<id>.patch` | its changes to a shared file (its badge emblem; glassorchard: its builder's last small improvements) |
| `notes/*.md` | what every agent said, and the last things it did (`-film`: the two film-makers) |
| `scratch/<id>/` | the builders' design notes |
| `brief/`, `guide/` | the 56 concepts; the guides, now for every world |
| `scripts/` | `slot.sh` (heavy commands take turns, first come first served), `land.sh`, the workflows `build-world-maps.js` and `film.js`, `progress.py`, `contact.py` (a sheet of a map's views), `savewip.py`, and the lead's equivalence tests |

## To carry on

1. `bash wip/new-maps/restore.sh <scratchpad>` if the scratchpad is gone (it rewrites the paths).
2. **Land the speed-ups first** (`git apply --3way wip/new-maps/patches/lead-faster-checks.patch` in the lead worktree). The machine's 4 CPUs were the
   bottleneck: load 30+, up to 46 jobs queued, ten-minute waits. The patch has three parts:
   - `tools/mapcheck.py`: 14.7 s -> 3.2 s of CPU on a big map. Same report on prop_panic academy, plunder_bay shoals, sky_sprint honeycomb, lastlight tvstation,
     rail_rivals nightmarket; lastlight popcorn gave the same findings (the map was being edited in between). Still to compare, with `scripts/mapcheck-compare.sh`: maps with
     faults to report (attic, hulltown, dollhouse, yuletown as they are in `files/`, and whodunit express).
   - `app/game/instance.py` `ray_world`: 4-8 times faster, identical on 12,500 rays over five maps (`raytest.py`). Arena and Sky Sprint hand over their switchable and moving
     solids through `_switched_near`.
   - `app/game/bots/body.py` `move`: 6-7 times faster, identical on 40,660 moves over five maps (`bodytest.py`).
   Then run the play tests of a few worlds, land, and point `slot.sh` at `mc_shim.py` for worktrees that have not rebased. Profile a bot match again: what is next?
3. One workflow per world with `scripts/build-world-maps.js`, args `{world, name, rules, badges, maps: [{id, name}...], begun: [...], landed: [...]}`. Relay and Last Light: rules/badges
   false; the event worlds: true. Every map but the two landed ones goes in `begun`. build -> playtest -> art for each.
4. As maps land, `scripts/film.js` with `{maps: [{world, id, name}...]}` (glassorchard and whirligig straight away).
5. Look at every map (`contact.py <world> <id>`, `--intro`), fix, re-check.
6. Integrate: `python3 tools/thumbstudio/pack.py --reels`; README lines and counts per world; every full suite (relaytests, lltests, eventtests for each
   world, mapcheck whole, bottests, sitetests, shuffletests, gametests on a fresh server with `--no-bots`); delete `wip/`, remove the worktrees, commit, push.

Time: the estimate given to the owner was 3 to 4 hours, possibly 5. With the CPUs as full as they were, it would have been a good deal more; give them a new
figure once the speed-ups are in and the load is known.

## Worth knowing

- Last Light: exactly eight outfits per place (looks 0-7 are dealt), CLASSIC first.
- Plunder Bay creature codes are given out per map in `guide/plunder_bay.md`; its twists can use hold-E (`use`/`unuse`), `gravity`/`loot_gravity` and `extra["dry"]`.
- `mapcheck.py` prints `routes` problems without counting them in its total: read that line.
- `slot.sh` queues can run to minutes: never wrap it in a short `timeout`.
- Maps grew to 5,000-13,000 parts (older ones 1,500-6,000): watch the server's tick and the client's frame.
- `shuffletests.py` uses about 35 of an account's 40 joins per five minutes: never run it beside another suite; `gametests` `instances` needs re-running on its own server.
- Noticed, not fixed: the infected's `weave: 'vinyl'` prints gramophone records on thirteen older outfits' raincoats; riverboat, renfaire and tvstation each have
  a ninth look that is never worn; mapcheck lists route problems for the old whodunit `express`.
