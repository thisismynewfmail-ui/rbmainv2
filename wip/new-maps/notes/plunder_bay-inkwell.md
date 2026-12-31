# plunder_bay-inkwell: its builder's words, and the last things it did, when it was paused (after 121 steps)

I'll start by syncing with the base branch and reading the guides.

Now the twists module: the base class and the exemplars.

Now I have a solid understanding of the engine and conventions. Let me set up a work scratch area and check the remaining helper APIs (mannequins, fauna) before designing.

Now I have a full design in mind. Let me write down the design plan in a scratch file, then build the terrain and the ink-line engine first to prove the look.

## Last steps

- Bash: cat /tmp/claude-0/s/292981544626/scratchpad/brief/plunder_bay/bathtub.md /tmp/claude-0/s/292981544626/scratchpad/brief/plunder_bay/toadstool.md; for f in hullto
- Bash: grep -n "renderer.far\|\.far =" -r static/js | head; grep -n "far" tools/shots.js | head; cat app/game/instance.py | grep -n "PLAYER_SIZE\|EYE_HEIGHT\|^GRAVITY"
- Bash: cat /tmp/claude-0/s/292981544626/scratchpad/guide/plunder_bay.md; ls -la /tmp/claude-0/s/292981544626/scratchpad/guide/; cat /tmp/claude-0/s/292981544626/scratc
- Bash: grep -n "viewDistance" -r static/js/game/*.js static/js/ui/*.js | head; cat static/js/game/settings.js | sed -n 1,60p
- Bash: grep -n "\"rect\"\|'rect'\|area_rect\|clamp" app/game/worlds/arena.py app/game/instance.py static/js/game/arena.js static/js/game/client.js static/js/game/physi
- Bash: cat > /tmp/claude-0/s/292981544626/scratchpad/work/inkwell/stats.py <<'EOF' import os, sys, time sys.path.insert(0, os.getcwd()) area = sys.argv[1] os.environ["
- Bash: grep -n "def skirt" -A 30 app/game/maps/events/calamity_coast/town.py; sed -n 930,1010p app/game/instance.py; grep -n "bounds\|outside\|leave" app/game/worlds/a
- Bash: sed -n 1,120p static/js/engine/audio.js; grep -n "register: \|GameAudio.register\|prototype.tone\|prototype.noise\|later" static/js/engine/audio.js | head -20
- Bash: grep -n "^def \(rect\|slab\|plate\|carve\|room_walls\|flight\|wall\|kerb\|step_paint\|face_sign\|strip_light\|hazard_rim\|crenels\)" -A 42 app/game/maps/ironval
- Bash: sed -n 1,140p static/js/engine/geometry.js | head -200; grep -n "Geometry\.\|meshes\.\|out\.\w* = " static/js/engine/geometry.js | head -60; grep -n "SHAPES\|re
- Bash: sed -n 1,90p static/js/game/mannequin.js; grep -n "global.Mannequin = " -A 20 static/js/game/mannequin.js; grep -n "global.PBFolk" -B2 -A 12 -r static/js/worlds
- Bash: sed -n 1,80p static/js/game/fauna.js; grep -n "global.Fauna = " -A 25 static/js/game/fauna.js; sed -n 2087,2242p README.md
- Bash: mkdir -p /tmp/claude-0/s/292981544626/scratchpad/work/inkwell/out && cat > /tmp/claude-0/s/292981544626/scratchpad/work/inkwell/DESIGN.txt <<'EOF' THE UNFINISHE
- Write: /home/user/rbmainv2/.claude/worktrees/wf_27917a92-7b0-2/app/models/areas/plunder_bay/inkwell.py
