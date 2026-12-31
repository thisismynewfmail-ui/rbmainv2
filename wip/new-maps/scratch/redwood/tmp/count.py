import sys, os
sys.path.insert(0, os.getcwd())
os.environ["BLOCKHAVEN_ONLY_AREAS"] = sys.argv[1]
from collections import Counter
import importlib, json, time
t=time.time()
m = importlib.import_module("app.game.maps.events.rail_rivals").build()
for a in m["markers"]["areas"]:
    lo,hi=a["parts"]
    ps=m["parts"][lo:hi]
    c=Counter(p["t"] for p in ps)
    studs=sum(1 for p in ps if p.get("st"))
    print(a["id"], len(ps), dict(c), "col", sum(1 for p in ps if p.get("col")), "alpha", sum(1 for p in ps if p.get("a",1)<1), "studs", studs, "json KB", len(json.dumps(ps))//1024, "rigs", len(a["extra"].get("rigs") or []), "kinds", len({r["kind"] for r in a["extra"].get("rigs") or []}), "%.1fs"%(time.time()-t))
