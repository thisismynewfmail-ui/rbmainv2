import os, sys, collections
os.environ["BLOCKHAVEN_ONLY_AREAS"]="powderkeg"
sys.path.insert(0, os.getcwd())
from app.game.maps.events import plunder_bay
d=plunder_bay.build()
parts=d["parts"]
a=d["markers"]["areas"][0]
ox,oz=a["centre"][0],a["centre"][2]
print("total",len(parts))
kinds=collections.Counter(p["t"] for p in parts); print(kinds)
from app.game.maps.events.plunder_bay import powderkeg as pk
tops=collections.Counter()
for p in parts:
    if p["t"]=="box" and p.get("st"):
        tops[(round(p["p"][1]+p["s"][1]/2,2), round(p["s"][1],2))]+=1
for k,v in sorted(tops.items()): print(k,v)
