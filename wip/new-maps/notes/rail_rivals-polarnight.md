# rail_rivals-polarnight (build): its agent's words, and the last things it did, when it was paused (after 321 steps)

I'll start by getting oriented: the branch, the guides and the paused work.

Now the work the previous builder left. I'll read all three files whole.

The foundations are solid (voxel ice, terrain, tracks, sky). Let me see what it looked like, and the reference maps rendered for comparison.

Good: I have the baseline. Now I'll read the kits I build with, properly.

Output is capped at about 30 KB per call, so I'll read in slices.

Now a newest exemplar end to end, so I match technique: `firemountain.py` first (terrain, tunnel, twist data), then the rules.

Now the client half: rigs, fauna, mannequins, the world client, and an exemplar script.

Now the tools I'll be judged by, then textures/decals and sound helpers.

Now the server's arena features I may use for the twist (dynamics, impulses, slows), and Herd's API.

I have the whole picture now. Let me check the current state's numbers and compare part/decal counts with existing maps before I settle the design.

Let me compute exact line positions so I can place everything properly.

Now the *Patience*, the centrepiece of the west half.

Parts are down to a workable range. Now the big script: first the remaining painted surfaces (rose window, vault prism, departures board, menu, charts…).

The build is through with 36 rigs. I'll check the state of the worktree, then fix the end of the script so the file closes properly before the first render.

Now the rules module. I have every hook I need in view.

Now apply the geometry fixes in one go.

## Last steps

- Bash: Check on the running check
- Bash: See who is waiting for the heavy slots
- Bash: Read the slot script as it is now
- Bash: Attribute the listed problems to the lines that make them
- Bash: Show the code behind the first group of problems
- Bash: Show the code behind the second group
- Bash: Read how the checks judge floating things, and the Vox class
- Bash: Look up the names the fixes need
- Bash: Apply the geometry fixes to the part files
- Bash: Rebuild and see whether my queued check is done
- Bash: Fix the palms' lights and prepare batched jobs
- Bash: Queue the map check with the client and map tests
- Bash: Queue the long run with bots
- Bash: Try the client half with a stand-in game around it
- Bash: Re-read the edge walls and the scatter
- Bash: Give the southern ice front shape and a frozen waterfall
