# prop_panic-yokai (build): what its agent said, and the last things it did, when it was paused (after 46 steps)

I'll start by orienting myself: rebase, read the guides, and pick up the paused builder's files.

## Last steps

- Bash: Read the map module part 3
- Bash: Read the map module part 4
- Bash: Read the map module part 5
- Bash: Look at the first mapcheck results
- Bash: Read the map module part 6
- Bash: Read the map module part 7
- Bash: Read the map module part 8
- Bash: Look at mapcheck's findings
- Bash: Read the map module part 9
- Bash: Read the map module part 10
- Read: /tmp/claude-0/s/292981544626/scratchpad/work/yokai/s2.jpg
- Bash: Read the rules and data modules
- Bash: Read the client script part 1
- Bash: Read the client script part 2
- Bash: Read the client script part 3
- Bash: Read the client script part 4

---- before the pause before ----

# prop_panic-yokai (build): its agent's words, and the last things it did, when it was paused (after 313 steps)

I'll start by rebasing and reading the guides in the order given.

The world guide for prop_panic does not exist yet. I'll check for the related plug-in work in progress and read the registry.

The world framework is not landed yet, so I'll read its brief and draft patch to design against its interface.

The task list belongs to the lead, so I'll leave it alone. Next I'll read the framework agent's current files (without git) to see what state the plug-in is in.

The plug-in draft is well advanced (last edit 2 minutes ago). I'll read it in full since my map's rules stand on it.

The base class covers everything my twist needs. Now the catalogue, grounds, example map and rules from the draft.

The plug-in API is clear now. Next: the world's own rules, then the kits (grounds, rooms, furniture, events kit).

Now the base helpers (flight, carve, etc.), the catalogue format, and the newest exemplar maps.

Now the exemplars. I'll read academy.py (multi-storey, undergrounds) end to end for technique.

Let me look at the decal painter API and the names of built-in decals, plus the theatre script for the style.

Now the nav grid limits and what mapcheck insists on.

The picture is forming. Let me check the remaining tooling: solo tests, the shots runner, and how invisible/open edges are handled elsewhere.

I have what I need from the code base. Let me check whether the framework landed or its guide appeared meanwhile, then write the design sheet.

The framework agent is writing the guide right now. I'll start building the place itself against the draft interface. First, the design sheet with exact numbers.

Now the module itself. First piece: docstring, palette, plan, and the forty new disguises.

All 41 disguises fit their hulls. Fixing the few visible coplanar bits, then writing the building helpers and the land itself.

Next piece: the land, the edges, the far view.

Now the houses: shells, floors, stairs, roofs, porch.

Let me overlay the framework draft in my worktree (temporarily, to be reverted before landing) so I can build and look at the first masses.

Now the client script's first part: sounds and the decal painters (every screen, scroll, mural and label is drawn here).

Now a quick tool to paint every decal onto one sheet, so I can check them with my own eyes.

The decals read beautifully. Now a first look at the masses before I furnish anything.

The silhouette works: the front already reads as a face, exactly as planned. Now furnishing. First the furniture and the main house's rooms.

Gardens, terrace and the hill next.

It builds. 17,172 parts is too heavy, though; let me see where they go before trimming.

Too many, but first let me look at everything; I'll trim with my eyes open.

The machine is crowded; I'll give renders longer and write the moving scenery meanwhile. Let me check how far this one is.

While the queue moves, I'll write the moving scenery, the biggest part of the client script.

The pictures are in. Let me look.

This is already the silhouette I wanted: pagoda, zigzag gates, drum hall, stepped gardens. Now the map-side rig list, then the twist's two halves.

Slots are contended, so I'll keep long commands in the background and write the rules module now.

While it waits, let me read the exact client API my twist half will use.

Now the twist's client half, the two emblems, and plain placeholders for the arrival scene and diorama.

Slots are scarce, so I'll bundle a whole round (build, mapcheck, my own prop and floating checks, many cameras) into single background jobs.

While that waits for its slot, let me check the framework's state and read anything new in its guide.

The world guide has appeared, and the framework has landed (23:59). Reading the guide in full now.

The rest of the guide was cut off in that output, so I'll read it in smaller pieces.

Round 1 is still queued, so I'll stop my own task, take the overlay out, rebase onto the landed framework, and restart against the real thing.

Framework landed and my worktree is clean on top of it. Now let me see exactly where the parts go before trimming to budget.

Waits are over 10 minutes per slot now, so I have to batch hard. Let me see the queue and meanwhile work from the source directly.

About 100 jobs are queued for 5 slots. I'll set up a small ticket system, so that whichever of my queued entries gets a slot runs all the work I have prepared by then.

Everything is back in my head now. While the ticket waits, I'll prune the props deliberately, room by room (825 is far too many for a fair hunt), and check how many parts each kind costs.

While that queue moves, I'll test the rigs without a browser: run every rig's draw against a fake pen to catch exceptions, bad parameters and runaway part counts.

All 91 rigs run clean (no exceptions, no NaN). Let me check on the queue.

The harness pays off already. Let me see which helpers exist in my script's scope.

The silhouette, the lobby through the porch and the open-air bath are what I wanted. While the queue moves, I'll prepare an emblem sheet and fix the cameras that sat inside roofs.

Using the wait to harden the twist against the guide's traps (held props that could not land, hop speed, hop sounds for awake hiders).

## Last steps

- Bash: Dump my rig list and find the scripts a page loads
- Bash: Run every rig against a fake renderer
- Bash: Check the slot queue
- Bash: Second ticket for the prepared jobs
- Bash: Third ticket for the prepared jobs
- Bash: Run the twist's client half through a fake hour
- Bash: List helpers in my script
- Bash: Move the shared helpers to the script's own scope and retest
- Read: /tmp/claude-0/s/292981544626/scratchpad/work/yokai/s2.jpg
- Bash: Check the slot queue
- Bash: Prepare an emblem sheet and fix the postcard camera
- Bash: Harden the twist and retest the client half
- Bash: Add hiding-place and lone-kind checks to my QA
- Bash: Prepare pictures of the twist in progress
- Bash: Confirm push and pushRaw agree on rotations
- Bash: Wait for the QA job's result
