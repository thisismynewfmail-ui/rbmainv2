import sys, math, os
sys.path.insert(0, os.getcwd())
from app.game.maps.events import sky_sprint as ss
data = ss.build()
for a in data["markers"]["areas"]:
    pts = a["points"]; r = sorted(pts.get("route") or [], key=lambda m: m["i"])
    L = sum(math.dist(p["p"], q["p"]) for p, q in zip(r, r[1:]))
    ys = [m["p"][1] for m in r]
    ex = a["extra"]
    lo, hi = a["parts"]
    kinds = {k: len(v) for k, v in ex.items() if isinstance(v, list) and k not in ("twist_every", "rigs")}
    print("%-12s half %s marks %3d len %5.0f y %4.0f..%4.0f cps %d parts %5d dyn %3d rigs %3d sec %s twist %s\n      %s" % (
        a["id"], a["half"], len(r), L, min(ys), max(ys), len(pts["cp"]), hi - lo, len(a["dynamic"]), len(ex.get("rigs") or []),
        ex.get("round_seconds"), ex.get("twist"), kinds))
