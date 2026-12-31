import os, sys, json, collections
sys.path.insert(0, os.getcwd())
from app.game.maps import solo
os.environ[solo.ENV] = sys.argv[1]
from app.game.maps import lastlight
d = lastlight.build()
a = [x for x in d["markers"]["areas"] if x["id"] == sys.argv[1]][0]
parts = d["parts"][a["parts"][0]:a["parts"][1]]
c = collections.Counter(p["t"] for p in parts)
dec = collections.Counter(p.get("dec") for p in parts if p.get("dec"))
print(sys.argv[1], len(parts), dict(c), "decals", len(dec), "json", len(json.dumps(parts)), "alpha", sum(1 for p in parts if p.get("a")), "col", sum(1 for p in parts if p.get("col")))
print("rigs", len(a["extra"].get("rigs", [])), "zspawn", len(a["zspawn"]), {k: len(v) for k, v in a["points"].items()})
