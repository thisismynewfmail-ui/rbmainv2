#!/usr/bin/env python3
"""look.py <sheet name> [--cols 2] [--w 800] [--rigsettle s] [--state json] cam cam ... -> one contact sheet"""
import os, subprocess, sys
from PIL import Image, ImageDraw
BASE = '/tmp/claude-0/s/292981544626/scratchpad/work/boneyard'
WT = '/home/user/rbmainv2/.claude/worktrees/wf_c0ea01a9-366-3'
args = sys.argv[1:]
name = args.pop(0)
cols, w, settle, state, time = 2, 800, '0.3', '', '1000'
cams = []
while args:
    a = args.pop(0)
    if a == '--cols': cols = int(args.pop(0))
    elif a == '--w': w = int(args.pop(0))
    elif a == '--rigsettle': settle = args.pop(0)
    elif a == '--state': state = args.pop(0)
    elif a == '--time': time = args.pop(0)
    else: cams.append(a)
out = f'{BASE}/cams/{name}'
os.makedirs(out, exist_ok=True)
for f in os.listdir(out): os.unlink(os.path.join(out, f))
cmd = ['/tmp/claude-0/s/292981544626/scratchpad/slot.sh', 'python3', 'tools/shots.py', 'last_light', 'boneyard', '--out', out, '--rigsettle', settle, '--rigtime', time]
if state: cmd += ['--rigstate', state]
cmd += ['--cam=' + c for c in cams]
r = subprocess.run(cmd, cwd=WT, capture_output=True, text=True)
err = [l for l in (r.stderr + r.stdout).splitlines() if 'boneyard_cam' not in l]
if err: print('\n'.join(err[-20:]))
h = int(w * 9 / 16)
rows = (len(cams) + cols - 1) // cols
sheet = Image.new('RGB', (cols * w, rows * h))
for i in range(len(cams)):
    p = f'{out}/boneyard_cam{i}.png'
    if not os.path.exists(p): continue
    im = Image.open(p).convert('RGB').resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((8, 6), f'{i}: {cams[i]}', fill=(255, 255, 255))
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(f'{BASE}/{name}.png')
print(f'{BASE}/{name}.png')
