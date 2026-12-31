# blackout_relay-popup: its builder's words, and the last things it did, when it was paused (after 105 steps)

I'll start by rebasing and reading the guides.

Exemplars and engine are clear. Before designing, let me check bots' brain constraints and a couple of helper details I'll rely on (invisible walls, `gable`, light parts).

I have everything I need. Now the design is settled in my head; let me write the core: terrain engine, castle, maze, lair and burrow first, then look at it.

The contour-paper terrain already reads beautifully. Now let me write the full set of places in one go, then look at each from eye height.

## Last steps

- Bash: Check view distance default and audio API
- Write: /home/user/rbmainv2/.claude/worktrees/wf_d9a437f8-324-1/app/game/maps/relay/popup.py
- Bash: Create data module and preview contour grid
- Bash: Fix plinth limiter and preview again
- Bash: Write JS stub and render first blockout
- Bash: Create view wrapper and render first blockout
- Read: /tmp/claude-0/s/292981544626/scratchpad/work/popup/a_0.png
- Read: /tmp/claude-0/s/292981544626/scratchpad/work/popup/a_1.png
- Read: /tmp/claude-0/s/292981544626/scratchpad/work/popup/a_2.png
- Bash: Test four sky palettes
- Bash: Montage sky tests
- Read: /tmp/claude-0/s/292981544626/scratchpad/work/popup/skies.png
- Bash: Trim file to the terrain section and update layout constants
- Bash: Append paper-craft helpers, castle, gate, letters, flats, lair
