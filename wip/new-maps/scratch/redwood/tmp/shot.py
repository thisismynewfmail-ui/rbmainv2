"""Scratch renderer: shots of the map with parts filtered (no crowns, a cut-away...).
usage: shot.py OUT [--cut Y] [--nocrown] [--rigs] [--time T] name=x,y,z,tx,ty,tz[,fov] ..."""
import sys, os, json, subprocess, tempfile
sys.path.insert(0, os.getcwd())
os.environ["BLOCKHAVEN_ONLY_AREAS"] = "redwood"
args = sys.argv[1:]
out = args.pop(0)
cut = None; nocrown = False; rigs = False; rtime = 1000.0; settle = 0.5; state = {}; size=(1280,720)
views = []
while args:
    a = args.pop(0)
    if a == "--cut": cut = float(args.pop(0))
    elif a == "--nocrown": nocrown = True
    elif a == "--rigs": rigs = True
    elif a == "--time": rtime = float(args.pop(0))
    elif a == "--settle": settle = float(args.pop(0))
    elif a == "--state": state = json.load(open(args.pop(0)))
    elif a == "--size": size = tuple(int(v) for v in args.pop(0).split("x"))
    else:
        name, rest = a.split("=")
        views.append((name, [float(v) for v in rest.split(",")]))
from app.game.maps.events import rail_rivals, kit
data = rail_rivals.build()
payload = kit.area_payload(data, "redwood")
ox, _, oz = payload["markers"]["centre"]
import app.game.maps.events.rail_rivals.redwood as rw
parts = payload["parts"]
if nocrown:
    leaf = set(rw.LEAF)
    parts = [p for p in parts if p["c"] not in leaf]
if cut is not None:
    keep = []
    for p in parts:
        lo, hi = p["p"][1] - p["s"][1] / 2, p["p"][1] + p["s"][1] / 2
        if lo >= cut: continue
        if hi > cut and "r" not in p:
            p = dict(p); p["s"] = [p["s"][0], cut - lo, p["s"][2]]; p["p"] = [p["p"][0], (lo + cut) / 2, p["p"][2]]
        keep.append(p)
    parts = keep
payload["parts"] = parts
job = {"width": size[0], "height": size[1], "kind": "map", "map": payload, "names": [v[0] for v in views],
       "views": [[[v[0] + ox, v[1], v[2] + oz], [v[3] + ox, v[4], v[5] + oz], v[6] if len(v) > 6 else 65] for _, v in views]}
if rigs:
    job["rigs"] = ["static/js/game/rigs.js", "static/js/game/fauna.js", "static/js/game/mannequin.js",
                   "static/js/worlds/rail_rivals_rigs.js", "static/js/worlds/rail_rivals/redwood.js"]
    job["rig_time"] = rtime; job["rig_settle"] = settle
    for who in state.get("players", []):
        who["pos"] = [who["pos"][0] + ox, who["pos"][1], who["pos"][2] + oz]
    job["rig_state"] = state
print("parts", len(payload["parts"]), "colliders", sum(1 for p in payload["parts"] if p.get("col")))
fd, path = tempfile.mkstemp(suffix=".json", dir=os.path.dirname(os.path.abspath(__file__)))
os.fdopen(fd, "w").write(json.dumps(job))
subprocess.call(["node", "tools/shots.js", "--job", path, "--out", out])
os.unlink(path)
