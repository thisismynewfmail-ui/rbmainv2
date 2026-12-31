"""Render a scratch scene with the map's own helpers, without the whole map."""
import json, os, subprocess, sys, tempfile
ROOT = os.getcwd()
sys.path.insert(0, ROOT)

def render(parts, views, names, out, sky, ambient, rigs=None, time=1000.0, settle=0.5):
    job = {"width": 1280, "height": 720, "kind": "map", "scripts": [],
           "map": {"parts": parts, "sky": sky, "ambient": ambient, "markers": {"extra": {"rigs": rigs or []}}},
           "views": views, "names": names,
           "rigs": ["static/js/game/rigs.js", "static/js/game/fauna.js", "static/js/game/mannequin.js",
                    "static/js/worlds/blackout_relay_rigs.js", "static/js/worlds/blackout_relay/glassorchard.js"],
           "rig_time": time, "rig_settle": settle, "rig_state": {}}
    fd, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as f:
        json.dump(job, f)
    subprocess.call(["node", os.path.join(ROOT, "tools", "shots.js"), "--job", path, "--out", out])
    os.unlink(path)
