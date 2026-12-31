import sys, json, time
sys.path.insert(0, '.')
import importlib
for w in ("plunder_bay", "whodunit", "rail_rivals"):
    t = time.time()
    m = importlib.import_module("app.game.maps.events.%s" % w)
    d = m.build()
    print(w, round(time.time() - t, 1), "s")
    rows = []
    for a in d["markers"]["areas"]:
        lo, hi = a["parts"]
        parts = d["parts"][lo:hi]
        rows.append((hi - lo, a["id"], sum(1 for p in parts if p.get("col")), len(json.dumps(parts)) // 1024, len((a.get("extra") or {}).get("rigs") or [])))
    rows.sort(reverse=True)
    for r in rows[:12]:
        print("   ", r)
