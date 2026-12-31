import os, sys, time
sys.path.insert(0, os.getcwd())
area = sys.argv[1]
os.environ["BLOCKHAVEN_ONLY_AREAS"] = area
from collections import Counter
from app.game.maps.events import plunder_bay as pb
t=time.time()
d = pb.build()
print(area, "parts", len(d["parts"]), "build %.2fs" % (time.time()-t))
print(Counter(p["t"] for p in d["parts"]))
rigs = d["markers"]["areas"][0]["extra"].get("rigs", [])
print("rigs", len(rigs), Counter(r["kind"] for r in rigs).most_common(60))
import json
print("json KB", len(json.dumps(d["parts"]))//1024)
