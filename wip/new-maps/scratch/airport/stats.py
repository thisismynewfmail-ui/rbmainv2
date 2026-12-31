import os, sys, json, collections
sys.path.insert(0, os.getcwd())
from app.game.maps import solo
import importlib
for a in sys.argv[1:]:
    os.environ[solo.ENV] = a
    pkg = importlib.import_module("app.game.maps.events.prop_panic")
    d = pkg.build()
    p = d["parts"]
    kinds = collections.Counter(x["t"] for x in p)
    decs = collections.Counter(x.get("dec") for x in p if x.get("dec"))
    rec = d["markers"]["areas"][0]
    ex = rec["extra"]
    rigs = collections.Counter(r["kind"] for r in ex.get("rigs", []))
    print(a, len(p), "col", sum(1 for x in p if x.get("col")), dict(kinds), "decals", len(decs), "json KB", len(json.dumps(p))//1024)
    print("   half", rec.get("half"), "rigs", sum(rigs.values()), len(rigs), "alpha", sum(1 for x in p if x.get("a",1)<0.999), 'cams', len(rec['cameras']), "decor", len(ex.get("decor",[])), "kinds", len(ex.get("props",{})), "hides", len((rec["points"] or {}).get("hide",[])), "search", len((rec["points"] or {}).get("search",[])))
