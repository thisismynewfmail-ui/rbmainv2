"""shoot.py <set> [cols width] -- render the named cameras of cams.txt (lines: set name x,y,z,tx,ty,tz[,fov]) and lay them on a sheet."""
import os, subprocess, sys, shutil
W = os.path.dirname(os.path.abspath(__file__))
ROOT = "/home/user/rbmainv2/.claude/worktrees/wf_3dc7c4d9-c69-8"
SLOT = "/tmp/claude-0/s/292981544626/scratchpad/slot.sh"
which = sys.argv[1]
cols = int(sys.argv[2]) if len(sys.argv) > 2 else 2
width = int(sys.argv[3]) if len(sys.argv) > 3 else 960
extra = sys.argv[4:]
cams = []
for line in open(os.path.join(W, "cams.txt")):
    line = line.split("#")[0].strip()
    if not line:
        continue
    bits = line.split()
    if bits[0] == which:
        cams.append((bits[1], bits[2]))
out = os.path.join(W, "r_" + which)
shutil.rmtree(out, ignore_errors=True)
os.makedirs(out)
cmd = [SLOT, "python3", "tools/shots.py", "sky_sprint", "constellations", "--out", out]
if "--rigsettle" not in extra:
    cmd += ["--rigsettle", "0.6"]
cmd += extra + ["--cam=" + c for _, c in cams]
r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
files = []
for i, (name, _) in enumerate(cams):
    src = os.path.join(out, "constellations_cam%d.png" % i)
    dst = os.path.join(out, name + ".png")
    if os.path.exists(src):
        os.rename(src, dst)
        files.append(dst)
err = [l for l in (r.stdout + r.stderr).splitlines() if "png" not in l]
print("\n".join(err[-25:]))
if files:
    subprocess.run(["python3", os.path.join(W, "sheet.py"), os.path.join(W, which + ".png"), str(cols), str(width)] + files, check=True)
    print(os.path.join(W, which + ".png"), len(files), "views")
