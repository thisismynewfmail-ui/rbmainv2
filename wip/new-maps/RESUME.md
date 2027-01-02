# Paused: 56 new maps (8 for each of the 7 live server worlds)

Paused on request for the third time on 2027-01-02 (04:15 UTC), a few minutes after the second restart (the second pause was on
2027-01-01, 00:30 UTC). The builders had read their way in and changed next to nothing, so the maps stand where the second pause left them,
with the speed-ups landed since. Nothing in this folder is used by the game: it is the unfinished work and what is needed to carry on. Delete `wip/` when the maps are in.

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
  lines each, in `files/<world>-<id>/` exactly as they lie in the repository. All of it parses; none of it has passed its checks as a whole. (whodunit golem has no rules module yet; the
  badge emblems of 37 maps are in `patches/`, the rest still to be painted or already in the shared file.)
- **Groundwork**: all landed, including the three plug-in frameworks (`whodunit_twists.py`, `prop_twists.py`, `sky_machines.py`) with their client
  halves, and every world's guide. The Whodunit and Prop Panic framework agents reported done (their reports list what they did not verify); the Sky Sprint
  one had landed everything and was confirming commands in its guide.
- **The speed-ups are landed** (02f7a1d: `tools/mapcheck.py`, `ray_world`, the bots' `move`; same answers, proven on a dozen maps; f69caf4: `eventtests.py --solo <map> --seconds 120`
  plays just that long). Tried and dropped: a leaner path search (13% at most).

## In this folder

| | |
|---|---|
| `files/<world>-<id>/` | a map's unfinished files: `cp -r wip/new-maps/files/<world>-<id>/. .` in a worktree puts them in place |
| `patches/<world>-<id>.patch` | its changes to a shared file (its badge emblem; glassorchard: its builder's last small improvements) |
| `notes/*.md` | what every agent said, and the last things it did (`-film`: the two film-makers) |
| `scratch/<id>/` | the builders' design notes |
| `brief/`, `guide/` | the 56 concepts; the guides, now for every world |
| `scripts/` | `slot.sh` (heavy commands take turns, first come first served), `land.sh`, the workflows `build-world-maps.js` and `film.js`, `progress.py`, `contact.py` (a sheet of a map's views), `pause.py <run ids>` (after stopping the agents: ends their left-over jobs and saves everybody's work here), and the lead's equivalence tests |

## To carry on

1. `bash wip/new-maps/restore.sh <scratchpad>` if the scratchpad is gone (it rewrites the paths).
2. Nothing else comes first: go straight to the workflows. `slot.sh` already runs the faster mapcheck for worktrees that have not rebased onto it.
3. One workflow per world with `scripts/build-world-maps.js`, args `{world, name, rules, badges, maps: [{id, name}...], begun: [...], landed: [...]}`. Relay and Last Light: rules/badges
   false; the event worlds: true. Every map but the two landed ones goes in `begun`. build -> playtest -> art for each.
4. As maps land, `scripts/film.js` with `{maps: [{world, id, name}...]}` (glassorchard and whirligig straight away).
5. Look at every map (`contact.py <world> <id>`, `--intro`), fix, re-check.
6. Integrate: `python3 tools/thumbstudio/pack.py --reels`; README lines and counts per world; every full suite (relaytests, lltests, eventtests for each
   world, mapcheck whole, bottests, sitetests, shuffletests, gametests on a fresh server with `--no-bots`); delete `wip/`, remove the worktrees, commit, push.

Time: the owner was told 4 to 6 hours from a restart on this machine, 2.5 to 3.5 on more machines (they chose this machine twice). Each restart costs every builder about ten
minutes of reading in again. Give them a firmer figure once a good batch has landed.

## Worth knowing

- Last Light: exactly eight outfits per place (looks 0-7 are dealt), CLASSIC first.
- Plunder Bay creature codes are given out per map in `guide/plunder_bay.md`; its twists can use hold-E (`use`/`unuse`), `gravity`/`loot_gravity` and `extra["dry"]`.
- `mapcheck.py` prints `routes` problems without counting them in its total: read that line.
- `slot.sh` queues can run to minutes: never wrap it in a short `timeout`.
- Maps grew to 5,000-13,000 parts (older ones 1,500-6,000): watch the server's tick and the client's frame.
- `shuffletests.py` uses about 35 of an account's 40 joins per five minutes: never run it beside another suite; `gametests` `instances` needs re-running on its own server.
- Noticed, not fixed: the infected's `weave: 'vinyl'` prints gramophone records on thirteen older outfits' raincoats; riverboat, renfaire and tvstation each have
  a ninth look that is never worn; mapcheck lists route problems for the old whodunit `express`.
