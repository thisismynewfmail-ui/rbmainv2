"""Render a loose list of parts with the engine: rend(parts, views, names, out)"""
import json, os, subprocess, tempfile
WT = '/home/user/rbmainv2/.claude/worktrees/wf_d9a437f8-324-3'
SLOT = '/tmp/claude-0/s/292981544626/scratchpad/slot.sh'
SKY = {"top": "#3a5ea8", "horizon": "#ffc9a4", "sun": [0.3, 0.42, 0.86], "clouds": 0.35, "tint": "#ffe0c0"}
def rend(parts, views, names, out, sky=None, ambient="#8a92b8", w=1280, h=720):
    job = {"kind": "map", "width": w, "height": h, "scripts": [], "views": views, "names": names,
           "map": {"parts": parts, "sky": sky or SKY, "ambient": ambient, "markers": {}}}
    fd, path = tempfile.mkstemp(suffix='.json')
    with os.fdopen(fd, 'w') as f: json.dump(job, f)
    subprocess.call([SLOT, 'node', WT + '/tools/shots.js', '--job', path, '--out', out])
