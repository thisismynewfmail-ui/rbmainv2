import os, sys, json, collections
sys.path.insert(0, os.getcwd())
from app.game.maps import solo
for a in sys.argv[1:]:
    os.environ[solo.ENV]=a
    from app.game.maps.events import whodunit as w
    d = w.build()
    p = d["parts"]
    kinds = collections.Counter(x["t"] for x in p)
    decs = collections.Counter(x.get("dec") for x in p if x.get("dec"))
    rec = d["markers"]["areas"][0]
    rigs = collections.Counter(r["kind"] for r in rec["extra"].get("rigs",[]))
    print(a, len(p), "col", sum(1 for x in p if x.get("col")), dict(kinds), "decals", len(decs), "json KB", len(json.dumps(p))//1024)
    print("   half", rec.get("half"), "rigs", sum(rigs.values()), len(rigs), "dw", sum(1 for x in p if x.get("dw")), "alpha", sum(1 for x in p if x.get("a",1)<0.999), "roam", len(rec["points"].get("roam",[])), "clue", len(rec["points"].get("clue",[])), "stair", len(rec["points"].get("stair",[])))
