import os, sys, time, json
sys.path.insert(0, os.getcwd())
for a in sys.argv[1:]:
    os.environ["BLOCKHAVEN_ONLY_AREAS"] = a
    import importlib
    from app.game.maps import lastlight
    from collections import Counter
    t=time.time()
    d = lastlight.build()
    for r in d["markers"]["areas"]:
        lo, hi = r["parts"]
        ps = d["parts"][lo:hi]
        c = Counter(p["t"] for p in ps)
        n = sum(1 for p in ps if p.get("col"))
        decs = {p.get("dec") for p in ps if p.get("dec")}
        print(r["id"], "parts", len(ps), "colliders", n, dict(c), "decals", len(decs), "alpha", sum(1 for p in ps if "a" in p),
              "rigs", len(r["extra"].get("rigs", [])), "kb", len(json.dumps(ps))//1024, "%.1fs" % (time.time()-t))
