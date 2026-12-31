# last_light-ufo: its builder's words, and the last things it did, when it was paused (after 127 steps)

I'll start by rebasing and reading the guides.

## Last steps

- Bash: grep -n '"tag"\|\.get("tag\|rise' app/game/worlds/last_light.py | head -20; sed -n 1290,1360p app/game/worlds/last_light.py; grep -n "zombie_spawn(" app/game/ma
- Bash: sed -n 395,640p app/game/bots/survival.py; grep -n "def nearest" -A45 app/game/bots/nav.py
- Bash: sed -n 1,80p app/game/worlds/infected.py; grep -n "climb\|jump\|field(" app/game/worlds/infected.py app/game/worlds/last_light.py | head -40
- Bash: sed -n 135,235p app/game/bots/nav.py; sed -n 236,330p app/game/bots/nav.py
- Bash: for a in renfaire riverboat zoo tvstation; do BLOCKHAVEN_ONLY_AREAS=$a python3 - <<'EOF' import json,os from app.game.maps import lastlight d=lastlight.build() 
- Bash: ls tools; grep -rn "ms\b.*frame\|fps" tools/*.py | head; git log --oneline claude/peaceful-davinci-qg5a5h | head -5
- Bash: git fetch -q 2>/dev/null; git rebase -q claude/peaceful-davinci-qg5a5h; git log --oneline | head -3; grep -n "HIGH =\|HIGH=" app/game/bots/survival.py; grep -rn
- Bash: git show caf54f6 --stat | head -20; grep -rn "mapcache\|map_cache" app/game --include=*.py | head; cat /tmp/claude-0/s/292981544626/scratchpad/work/count.py | h
- Bash: mkdir -p /tmp/claude-0/s/292981544626/scratchpad/work/ufo && cd /home/user/rbmainv2/.claude/worktrees/wf_c0ea01a9-366-6 && cat > app/models/areas/last_light/ufo
- Bash: cat > app/game/maps/lastlight/ufo.py <<'EOF' """Little Green Days -- the UFO festival in Dry Harrow, out where the county runs dry, the night half the little gr
- Bash: python3 - <<'EOF' p='app/game/maps/lastlight/ufo.py' s=open(p).read() old=s[s.index("def _fan(b: Area"):s.index("# =============================================
- Bash: cat >> app/game/maps/lastlight/ufo.py <<'EOF'   # ============================================================== the diner def _diner(b: Area, s: Surfaces) -> N
- Bash: python3 - <<'EOF' p='app/game/maps/lastlight/ufo.py' s=open(p).read() def rep(a,b,n=1):     global s     assert s.count(a)>=1, a     s=s.replace(a,b) if n==0 el
- Bash: cat > /tmp/claude-0/s/292981544626/scratchpad/work/ufo/count.py <<'EOF' import os,sys sys.path.insert(0,os.getcwd()) os.environ["BLOCKHAVEN_ONLY_AREAS"]="ufo" f
