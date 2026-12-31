import sys, os, time
sys.path.insert(0, os.getcwd())
os.environ["BLOCKHAVEN_ONLY_AREAS"]="bigthings"
from app.game.maps import lastlight
from collections import Counter
t=time.time()
d=lastlight.build()
a=d["markers"]["areas"][0]
ps=d["parts"][a["parts"][0]:a["parts"][1]]
print("build %.2fs parts %d colliders %d" % (time.time()-t, len(ps), sum(1 for p in ps if p.get("col"))))
c=Counter(p["t"] for p in ps)
print(dict(c))
print("decals", len({p["dec"] for p in ps if p.get("dec")}), "signs", len({p["dec"] for p in ps if p.get("dec","").startswith("t~")}))
