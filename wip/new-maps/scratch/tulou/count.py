import os, sys, json
sys.path.insert(0, os.getcwd())
from app.game.maps import relay
d = relay.build()
for a in d["markers"]["areas"]:
    lo, hi = a["parts"]
    ps = d["parts"][lo:hi]
    kinds = {}
    for p in ps:
        kinds[p["t"]] = kinds.get(p["t"], 0) + 1
    col = sum(1 for p in ps if p.get("col"))
    decs = len({p["dec"] for p in ps if p.get("dec")})
    print("%-12s parts %5d col %5d decals %3d rigs %3d json %4dkB %s" % (a["id"], hi-lo, col, decs, len((a.get("extra") or {}).get("rigs") or []), len(json.dumps(ps))//1024, kinds))
