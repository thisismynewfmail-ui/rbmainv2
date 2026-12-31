# prop_panic-olympus: its builder's words, and the last things it did, when it was paused (after 125 steps)

I'll start by syncing the worktree and reading the guides.

The world guide isn't written yet, so I'll read the registry and exemplars meanwhile.

Rendering is quick. Let me look at the reference pictures.

The guide for this world is still pending, but the plug-in names are confirmed. I'll write the data module and start the map: palette, building kit, the new prop kinds, and the central masses.

## Last steps

- Bash: sed -n 636,700p static/js/engine/geometry.js; sed -n 240,330p static/js/engine/geometry.js; grep -n "add('\|reg('\|register('" static/js/engine/shapes.js | head
- Bash: sed -n 1,140p static/js/game/fauna.js; grep -n "  Fauna\.\|global.Fauna" static/js/game/fauna.js | head; tail -60 static/js/game/fauna.js
- Bash: grep -n "QUAD = {" -A6 static/js/game/fauna.js | head -20; grep -n "^    [a-z_]*: {" static/js/game/fauna.js | head -60; grep -n "Fauna.Herd(\|Fauna.Flock(\|Fau
- Bash: sed -n 1,200p static/js/game/area_intro.js; grep -n "Intro\.\w* = \|register\b" static/js/game/area_intro.js | head -40
- Bash: git rebase -q claude/peaceful-davinci-qg5a5h && git show --stat HEAD | head -20 && ls app/game/worlds | grep twist; git show HEAD -- howto_readmes | head -200
- Bash: sed -n 2030,2120p static/js/game/area_intro.js; grep -n "Intro.register('pp_" -r static/js/worlds/prop_panic/ static/js/worlds/blackout_relay/tomorrow.js static
- Bash: ls app/game/bots && sed -n 1,260p app/game/bots/nav.py
- Bash: sed -n 260,520p app/game/bots/nav.py
- Bash: grep -n "prop_panic" tools/eventtests.py | head -60; ls tools; ls /tmp/claude-0/s/292981544626/scratchpad/guide/
- Bash: sed -n 1,120p tools/eventtests.py; grep -n "def .*prop\|pp_\b\|catalogue" tools/eventtests.py | head -40
- Bash: grep -n "areas\.\|_badge\|BADGES\|SPEECH\|CANNED" app/models/event_worlds/prop_panic.py | head -60; sed -n '/^AREAS/,/^\]/p' app/models/event_worlds/prop_panic.
- Bash: sed -n '/^BADGES/,/^SPEECH/p' app/models/event_worlds/prop_panic.py; sed -n '/^SPEECH/,/^def describe/p' app/models/event_worlds/prop_panic.py | head -60; sed -
- Bash: mkdir -p /tmp/claude-0/s/292981544626/scratchpad/work/olympus && cd /home/user/rbmainv2/.claude/worktrees/wf_a49db734-9ad-3 && cat > app/models/areas/prop_panic
- Write: /home/user/rbmainv2/.claude/worktrees/wf_a49db734-9ad-3/app/game/maps/events/prop_panic/olympus.py
