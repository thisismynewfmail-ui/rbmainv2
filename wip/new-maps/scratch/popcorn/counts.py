import os, sys, json
sys.path.insert(0, os.getcwd())
os.environ["BLOCKHAVEN_ONLY_AREAS"] = sys.argv[1]
from app.game.maps import lastlight
d = lastlight.build()
for a in d["markers"]["areas"]:
    parts = d["parts"][a["parts"][0]:a["parts"][1]]
    kinds = {}
    for p in parts:
        kinds[p["t"]] = kinds.get(p["t"], 0) + 1
    decs = {p["dec"] for p in parts if p.get("dec")}
    print(a["id"], len(parts), kinds, "decals", len(decs), "json KB", len(json.dumps(parts)) // 1024, "rigs", len(a["extra"].get("rigs", [])))
