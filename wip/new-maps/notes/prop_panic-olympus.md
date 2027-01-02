# prop_panic-olympus (build): what its agent said, and the last things it did, when it was paused (after 34 steps)

I'll start by rebasing and reading the guide files.

Builds fine. Let me start a mapcheck and a render in the background while I read all the code.

## Last steps

- Bash: Compare the pieces with the assembled files
- Bash: Check old picture sizes
- Bash: Compare the pieces with the assembled files
- Bash: Point helper scripts at my worktree and build the map once
- Bash: Start mapcheck and overview render in background, read the head piece
- Bash: Read the kinds piece
- Bash: Read the kit piece
- Bash: Read the ground and heap pieces
- Bash: Read nook, finish, labours, units pieces
- Bash: Read upstairs, temple, agora pieces
- Bash: Read salon, gardens, wave, muses pieces
- Bash: Read forge and aisle pieces
- Bash: Read maze and hermes pieces
- Bash: Read terrace, cellar, strips, rigs, marks pieces
- Bash: Read upstairs piece
- Bash: Read temple and agora pieces

---- before the pause before ----

# prop_panic-olympus (build): its agent's words, and the last things it did, when it was paused (after 428 steps)

I'll start by rebasing and reading the guide files.

The guide has landed. I'll read the rest of it in pieces and check the shared branch.

The framework is on the shared branch now, so my temporary commit can go. My own files are untracked, so rebasing past that one commit loses nothing of mine. I'll check that first.

The branch is clean on the landed framework now. Next I'll build everything written so far and see how far it is from complete.

It builds: 16,830 parts, which is more than twice the guide's budget. Before tuning the look I'll measure where they come from.

The queue is long, about 35 jobs waiting, so I'll batch views. Meanwhile I'll cut the part count where nobody would see it. First the kit functions that make the most parts.

Now the economies: longer rail pieces, bigger floor and ceiling tiles, fewer posts, wider prints on low trims.

The fix for the overflow is raised letters as shapes of their own: a small stroke alphabet that needs no atlas cells and stays crisp at any distance. I'll list every print in use, then build it.

While that renders I'll write the marks: spawns, rooms, hiding and search places, cameras. First the helpers' exact signatures and the floor heights I need.

Now the marks chunk: four gorgon crates, the shield stands, spawns, rooms, hiding and search places, cameras and the gaze's data.

The queue has about 25 jobs in it, so I'll write while it drains. Next is the rules module: Medusa, her cycle of looks, the shields, and how the bots play it.

Now the two emblems, in my slot only, drawn in the same inked style as the rest.

Both jobs are still queued, so on to the script. I need the rig, mannequin and animal signatures exact, so I'll read the headers.

Now the moving scenery. First what's out beyond the cloud and over the roof: Atlas, Sisyphus, Icarus, the sun chariot, the storm, drifting cloud.

The big batch of pictures is done, so I'll look at those now.

While that waits I can dry-run every rig in Node with a stub renderer: errors, NaNs and part counts, no GPU and hardly any CPU.

## Last steps

- Bash: See the coffer painter and where it is used
- Bash: Painted rooms, varied ceilings, brighter cellar palette, skulls with eyes
- Bash: Hermes' outside and roof, cellar, hill, vines, and all rig placements
- Bash: Queue one batch: map check and 25 views
- Bash: See what the solo test demands of the script
- Bash: Dry-run all rigs against a stub renderer
- Bash: Fix the geyser's zero height and wait for the batch
- Bash: Dry-run Medusa's client half against a stub
- Bash: Check the batch
- Bash: Recount parts by maker
- Bash: Update the script's header and the theatre box chairs
- Bash: Throttle Medusa's path finding
- Bash: Keep Medusa out of the walls when there is no path
- Bash: Add signposts and two posters, rebuild
- Bash: Check how the headless test reads my counts
- Bash: Queue the place's own test run
