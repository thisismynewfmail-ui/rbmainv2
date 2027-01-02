# prop_panic-gameshow (build): what its agent said, and the last things it did, when it was paused (after 45 steps)

I'll start by rebasing and reading the guides in the given order.

Now let me pick up the unfinished map and the previous builder's notes.

The previous builder got most of it written, but never rendered it as a whole. I'll put the files in place and read the design.

I'll point the previous builder's tooling at my worktree, then get a dump, stats, mapcheck and overview renders going while I read the code.

## Last steps

- Bash: Read the rooms module, second half
- Bash: See how the batch is doing
- Bash: Rooms module, part 1
- Bash: Rooms module, part 2
- Bash: Rooms module, part 3
- Bash: Rooms module, part 4
- Bash: See the first map check
- Bash: Read the scenery dock and warehouse module, first half
- Bash: Read the scenery dock and warehouse module, second half
- Bash: Read the upstairs module, first half
- Bash: Read the upstairs module, second half
- Bash: Read the grounds module, first half
- Bash: Read the grounds module, second half, and the marks
- Bash: See the rest of the map check and whether the views are rendered
- Bash: Read the twist's rules module
- Bash: Read the data module and the props module

---- before the pause before ----

# prop_panic-gameshow (build): its agent's words, and the last things it did, when it was paused (after 294 steps)

I'll start by syncing the worktree and reading the guides.

The world's guide isn't there yet, so its framework agent is still working. I'll apply my patch, then read the registry, the framework work in progress and the exemplars in the meantime.

The framework agent's worktree is `agent-a0e5e9631694e643f`. I'll read it, without changing anything, to learn the API that will land.

Git has to stay inside my own worktree, so I won't run it there again. The same framework work is saved as a patch in my worktree's `wip/`, so I'll read the API from that.

Now the client half of the framework, and the sample script.

I've got the API now. Next are the building kits and the exemplar places.

Next, the best existing places. I'll check their rendered pictures first, then read the code.

The existing interiors look dim, so I need to know how the renderer lights things before I pick the mood. I'll read the shader.

There are no shadows in this renderer, and the sky's top colour drives the indoor light. That tells me how to get a vibrant interior. Now the textures and decal system, and the rigs API.

The framework agent is working right now, with files touched a minute ago. Before I design, I'll look at the owner's reference pictures.

The reference look is clear: studded plastic, saturated colours and stepped terraces. Next I'll see what `mapcheck` insists on and get real numbers from the existing places.

The bar is about 7,400 parts, 41 rigs and 418 props for the best place. I'll list the existing prop kinds, meshes and decals so that I add only what's missing.

The framework agent has started writing the guide (an example folder just appeared). I'll check what's in it.

I have what I need to design properly now. Before writing geometry I'll put the plan on paper in my scratch folder.

Now the disguises, about 45 new things to hide as, in their own module beside the place.

All 48 kinds pass. Next comes the place itself, starting with the plan, the shell, the ducts and the grounds. Once those are right I'll furnish it room by room.

The screenshot tool needs the map's script to exist. I'll write its first real section now, the decal painters, because the look depends on them.

That rendered in under three seconds, so I can look often. I'll see if there's a contact-sheet tool so I can check several views at once.

I'll write my own version that takes a list of cameras and gives me one sheet per call.

The shell stands and the sky gives the sunset I wanted. The sheet's order is off, so I'll fix that. Then Stage One, the heart of the map.

This already has the punch I wanted. The pale patches on the right are just unfinished rooms seen through the control-gallery window. Next, the rest of the ground floor.

The sets work: the idol behind the waterfall, the starfield moon and the gift mountain all read clearly. Now upstairs and the cable ducts.

Every room has its own joke now. I'll check on the framework before I build the grounds.

The framework has landed. I'll drop the borrowed copies, commit my own files locally, and rebase onto the real thing.

The world's guide is finished. I'll read it in full now, since the rest of my work has to follow it.

The guide confirms my structure and lists the traps. I'll rename a few props so they read right after "a/an", then build the grounds: the facade, forecourt, plaza, hill and the whole backlot.

The machine is busy with other builders, so my render is waiting its turn. In the meantime I'll write the meta module and look up how bots taunt and hold still, which the rules need.

While I wait, I'll write the Wheel's rules, with one small class for each slice.

The slots are all held by long test runs, so my render keeps waiting. That leaves me time to write the moving scenery. First a quick look at the animal helper's API.

Now the moving scenery, Stage One first: the wheel, bulbs, screens, beams, audience, band, host and dancers.

Now the rigs for the dock, warehouse, upstairs, ducts and grounds.

Last scripts: the grounds' scenery, the twist's client half, and the short placeholders for the film-maker.

About thirty jobs are queued for five slots, and mine is among the oldest. I'll check, read-only, whether the slots are actually doing work, because a nested `slot.sh` call could deadlock them.

Every rig and decal name matches up, with 85 kinds of moving thing. I'll swap my old queued render for the batch, which does the checks and all the views in one slot.

While it queues, I'll paint the two badge emblems in my marked slot of the shared file.

The batch is still queued. I'll check the queue again and use the wait to prove that the place builds.

Now I'll check each framework helper I call against its real signature.

All the painters and sounds run. While the slot is pending I'll prepare the next set of views, covering every upstairs room, the ducts, and the grounds at eye height.

The batch has its slot (22 minutes of waiting). The dump may already show an error.

An easy one: `rig()` already has an argument called `kind`. My batch still holds its slot, so I'll fix this quickly and have the same batch run its steps again.

The failed batch had already finished, so I'm queueing the new one, which waits for a quick fix if a build fails. Meanwhile I'll check the code that hasn't run yet.

The rest of the unrun code looks right on reading. While I wait for a slot I'll write an offline check for flickering surfaces (two faces in the same plane), which can run on the dump with no build.

While it queues, one fix to the client: a player who joins in the middle of Musical Chairs should still see which rooms are lit.

## Last steps

- Bash: Check on the batch
- Bash: Add a dump of the built place to the batch; read the Pen
- Bash: Write and run a light smoke harness for the script
- Bash: Re-read the plan for exact coordinates
- Bash: Re-read the map's main module
- Bash: Write the second list of views
- Bash: Wait for the batch to get a slot
- Bash: Read the dump's output
- Bash: Fix the argument clash and extend the running batch
- Bash: Queue the batch again and review the unrun code
- Bash: Review the meta module and the grounds toolbox's signatures
- Bash: Write an offline check for same-plane faces
- Bash: Re-read the guide's numbers and checks
- Bash: Re-read the traps and my brief
- Bash: Light the rooms for late joiners and re-run the smoke test
- Bash: Wait for the next slot
