#!/usr/bin/env python3
"""contact.py <world> <id> [--intro] [--tree DIR] : one sheet of a map's views."""
import argparse, glob, os, subprocess, sys
from PIL import Image, ImageDraw
SP = "/tmp/claude-0/s/292981544626/scratchpad"
ap = argparse.ArgumentParser()
ap.add_argument("world"); ap.add_argument("id")
ap.add_argument("--intro", action="store_true"); ap.add_argument("--tree", default="/home/user/rbmainv2")
ap.add_argument("--cam", action="append", default=[]); ap.add_argument("--cols", type=int, default=3)
ap.add_argument("--w", type=int, default=640)
a = ap.parse_args()
out = "%s/work/lead/%s_%s%s" % (SP, a.world, a.id, "_intro" if a.intro else "")
os.makedirs(out, exist_ok=True)
for f in glob.glob(out + "/**/*.png", recursive=True): os.unlink(f)
cmd = [SP + "/slot.sh", "python3", "tools/shots.py", a.world, a.id, "--out", out, "--rigsettle", "0.5"]
if a.intro: cmd += ["--intros", "--times", "0.6,1.6,2.6,3.6,4.6,5.8"]
for c in a.cam: cmd += ["--cam", c]
r = subprocess.run(cmd, cwd=a.tree, capture_output=True, text=True)
files = sorted(glob.glob(out + "/**/*.png", recursive=True), key=os.path.getmtime)
if not files:
    print(r.stdout[-2000:], r.stderr[-2000:]); sys.exit(1)
ims = [Image.open(f).convert("RGB") for f in files]
h = int(a.w * ims[0].height / ims[0].width)
rows = (len(ims) + a.cols - 1) // a.cols
sheet = Image.new("RGB", (a.w * a.cols, h * rows))
d = ImageDraw.Draw(sheet)
for k, im in enumerate(ims):
    x, y = a.w * (k % a.cols), h * (k // a.cols)
    sheet.paste(im.resize((a.w, h), Image.LANCZOS), (x, y))
    d.text((x + 6, y + 4), os.path.basename(files[k])[:-4], fill=(255, 255, 0))
p = out + ".jpg"
sheet.save(p, quality=86)
print(p, len(ims), sheet.size, [l for l in (r.stdout + r.stderr).splitlines() if "rror" in l][:6])
