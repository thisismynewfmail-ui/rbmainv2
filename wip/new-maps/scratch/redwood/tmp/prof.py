"""How many parts each function of the map adds."""
import sys, os
sys.path.insert(0, os.getcwd())
os.environ["BLOCKHAVEN_ONLY_AREAS"] = "redwood"
from collections import Counter
import importlib, json
from app.game.maps.lastlight import kit as lk
cnt = Counter(); col = Counter()
orig = lk.Area.add
def add(self, *a, **k):
    f = sys._getframe(1); name = None; names=[]
    while f:
        n = f.f_code.co_name; m = f.f_globals.get("__name__","")
        if m.endswith("redwood") : names.append(n)
        f = f.f_back
    # the outermost place function under build()
    names = [n for n in names if n not in ("build","<module>")]
    key = names[-1] if names else "kit"
    sub = names[0] if names else ""
    cnt[key]+=1; cnt["   "+key+"/"+sub]+=1
    if k.get("collide", True): col[key]+=1
    return orig(self, *a, **k)
lk.Area.add = add
m = importlib.import_module("app.game.maps.events.rail_rivals").build()
for k, n in sorted(cnt.items(), key=lambda kv: -kv[1])[:60]: print("%6d  %s%s" % (n, k, "  col %d" % col[k] if k in col else ""))
print(len(m["parts"]), "json KB", len(json.dumps(m["parts"]))//1024)
