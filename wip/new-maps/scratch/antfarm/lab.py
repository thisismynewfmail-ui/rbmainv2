import json, subprocess, sys, math, os
ROOT = "/home/user/rbmainv2/.claude/worktrees/wf_d9a437f8-324-6"
sys.path.insert(0, ROOT)
from app.game.maps.builder import MapBuilder
SKY = {"top": "#5a6fb8", "horizon": "#3c3f78", "sun": [0.35, 0.8, 0.45], "clouds": 0.0, "tint": "#ffe8c0"}
b = MapBuilder("lab", sky=SKY, ambient="#9ab8c8")
b.box([0, -1, 0], [400, 2, 300], "#7ee8dc", studs=True)
# A: opaque plastic
b.box([-90, 16, -40], [40, 32, 40], "#1fc4c8", studs=True)
# B: opaque + decal wrapped
for i in range(2):
    for j in range(2):
        p = b.box([-50 + i * 20, 8 + j * 16, -40], [20, 16, 40], ("#1fc4c8", "#22b8c4")[i ^ j], studs=True, decal="gel_a"); p["dw"] = 1
# C: core plus shell
b.box([20, 15, -40], [36, 30, 36], "#0a7f98", material="neon")
b.box([20, 16, -40], [40, 32, 40], "#4fe8e0", material="glass", alpha=0.45, studs=True)
for k in range(14):
    a = k * 2.4
    b.sphere([20 + math.cos(a) * 19, 4 + k * 2, -40 + math.sin(a) * 19], [2.2, 2.2, 2.2], "#d8fff8", material="glass", alpha=0.6, collide=False)
# D: plastic core darker + glass shell
b.box([70, 15, -40], [36, 30, 36], "#0f8fa8")
b.box([70, 16, -40], [40, 32, 40], "#6ff0e0", material="glass", alpha=0.35, studs=True)
# E: neon base with decal
p = b.box([120, 16, -40], [40, 32, 40], "#12a0b0", material="neon", decal="gel_a"); p["dw"] = 1
# green lid
b.box([-90, 33, -40], [44, 2, 44], "#3cb043", studs=True)
b.box([20, 33, -40], [44, 2, 44], "#3cb043", studs=True)
# player-sized body
b.box([0, 2.7, 10], [3.2, 5.4, 2], "#c4281c")
b.box([-40, 2.7, 10], [3.2, 5.4, 2], "#0d69ac")
job = {"kind": "map", "width": 1280, "height": 720,
       "map": {"parts": b.parts, "sky": SKY, "ambient": b.ambient, "markers": {}},
       "rigs": [os.path.relpath("/tmp/claude-0/s/292981544626/scratchpad/work/antfarm/lab.js", ROOT)],
       "views": [[[0, 24, 70], [10, 14, -40], 60], [[-20, 5, 30], [60, 16, -40], 70]], "names": ["lab0", "lab1"]}
json.dump(job, open("/tmp/claude-0/s/292981544626/scratchpad/work/antfarm/job.json", "w"))
# register painters before the static build: rig scripts are added first
sys.exit(subprocess.call(["node", ROOT + "/tools/shots.js", "--job", "/tmp/claude-0/s/292981544626/scratchpad/work/antfarm/job.json", "--out", "/tmp/claude-0/s/292981544626/scratchpad/work/antfarm/lab"]))
