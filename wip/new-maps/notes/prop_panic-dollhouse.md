# prop_panic-dollhouse (build): what its agent said, and the last things it did, when it was paused (after 42 steps)

I'll start by syncing the worktree and reading the guides.

Now the work-in-progress files and notes from the previous builder.

The pieces are all there. Let me check that the scratch pieces equal the saved files, then read the map module end to end.

Now the rules, the data and the client script.

## Last steps

- Bash: sed -n 330,620p app/game/maps/events/prop_panic/dollhouse.py
- Bash: sed -n 620,960p app/game/maps/events/prop_panic/dollhouse.py
- Bash: sed -n 960,1300p app/game/maps/events/prop_panic/dollhouse.py
- Bash: sed -n 1300,1690p app/game/maps/events/prop_panic/dollhouse.py
- Bash: sed -n 1690,2080p app/game/maps/events/prop_panic/dollhouse.py
- Bash: sed -n 2080,2620p app/game/maps/events/prop_panic/dollhouse.py
- Bash: sed -n 2083,2330p app/game/maps/events/prop_panic/dollhouse.py
- Bash: sed -n 2330,2640p app/game/maps/events/prop_panic/dollhouse.py
- Bash: cat app/game/worlds/area_rules/prop_panic/dollhouse.py; echo; echo =======; cat app/models/areas/prop_panic/dollhouse.py
- Bash: sed -n 1,420p static/js/worlds/prop_panic/dollhouse.js
- Bash: sed -n 420,900p static/js/worlds/prop_panic/dollhouse.js
- Read: /home/user/rbmainv2/.claude/worktrees/wf_18d98fa0-c71-6/static/js/worlds/prop_panic/dollhouse.js
- Read: /home/user/rbmainv2/.claude/worktrees/wf_18d98fa0-c71-6/static/js/worlds/prop_panic/dollhouse.js
- Bash: wc -l static/js/worlds/prop_panic/dollhouse.js && git log --oneline -40 | cat
- Read: /home/user/rbmainv2/.claude/worktrees/wf_18d98fa0-c71-6/static/js/worlds/prop_panic/dollhouse.js
- Bash: SLOT=/tmp/claude-0/s/292981544626/scratchpad/slot.sh; time $SLOT python3 tools/mapcheck.py prop_panic --area dollhouse 2>&1 | tail -40; uptime

---- before the pause before ----

# prop_panic-dollhouse (build): its agent's words, and the last things it did, when it was paused (after 306 steps)

I'll start by syncing the worktree and reading the guides.

Now I have the full picture of the engine, the rules and the plug-in shape. While the framework lands I'll apply its patch locally (uncommitted) for testing, and write my design down.

The framework has landed. I'll remove my local copy of the patch and rebase onto the real thing.

That is already striking. Now the outdoor places, starting with the giant toddler in the garden.

This is coming together beautifully. Let me look at the remaining places before fixing what I've noticed.

Excellent bones. Now a round of fixes and richer surfaces, then the bots' marks, rooms and rig placements.

Another builder landed the same fix a moment earlier, so I'll drop mine and carry on.

The rigs build. Next is the twist's client half, so I'll re-read my own rules file to match its messages exactly.

The twist message `hand` is one of the world's own names, so it has to be renamed. I'll check a few client internals (clock, carried riders, lifted props) before I write the client half.

Now a small tool that moves any spawn without 1.2 clear to the nearest point that has it, the emblems, and the shelf fix.

While those two jobs wait for the machine, I'll run every rig in plain node (many moments in time, idle/warn/on, somebody standing close) to catch exceptions and count parts.

The queue is long, so I'll use the wait to add what's still missing from the design (the chewed corner, the height chart, brick on the leaves). First I'll re-read those parts of my own code.

The plan shows an empty strip of rug, 160 units long, behind the Little One. That is exactly the kind of flat space this map must not have, so I'll look at the whole ground plan for others.

The pictures are in. I'll go through them one by one.

The Little One reads wonderfully, but their front faces away from the sun, so the white stripes go grey and the skin goes drab. I'll check whether the renderer's `emissive` value can lift them.

`emissive` is live after all: it mixes the lit colour back toward the base colour, without pulsing. I'll check how static map parts and rigs can pass it.

Before designing the fillers I need to see these regions and every room at eye height. I'll queue one large batch of views and write code while it waits.

The event tests have started passing rows. Now I'll write the new ground.

## Last steps

- Read: /tmp/claude-0/s/292981544626/scratchpad/work/dollhouse/out3/dollhouse_cam6.png
- Read: /tmp/claude-0/s/292981544626/scratchpad/work/dollhouse/out3/dollhouse_cam7.png
- Read: /tmp/claude-0/s/292981544626/scratchpad/work/dollhouse/out3/dollhouse_cam8.png
- Read: /tmp/claude-0/s/292981544626/scratchpad/work/dollhouse/out3/dollhouse_cam9.png
- Bash: Read the shader's lighting and materials
- Bash: See how emissive is passed for static parts
- Bash: Size up the tree for a scratch copy
- Bash: Make a scratch copy of the tree and point my build at it
- Bash: Recall my helpers and the kinds with their sizes and counts
- Bash: Find where the many tiles and titles come from
- Bash: Read the edge of the room and the roof
- Bash: Photograph every room and the empty stretches
- Bash: Re-read the palace code for what stands north of the bed
- Bash: Recall the kit signatures I will build with
- Bash: Measure the ruck and the strip where the ark goes
- Bash: Check catalogue.extend and my painter helpers
