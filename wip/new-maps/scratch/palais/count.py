import os, sys, time
sys.path.insert(0, os.getcwd())
from app.game.maps.events import whodunit
import collections
for a in ("opera","speakeasy","airship","villa","hacienda"):
    os.environ["BLOCKHAVEN_ONLY_AREAS"] = a
    t = time.time(); d = whodunit.build(); dt = time.time() - t
    ar = d["markers"]["areas"][0]
    kinds = collections.Counter(p["t"] for p in d["parts"])
    neon = sum(1 for p in d["parts"] if p.get("m") == "neon")
    gl = sum(1 for p in d["parts"] if p.get("a", 1) < 1)
    print(a, "parts", len(d["parts"]), dict(kinds), "neon", neon, "glass", gl, "rigs", len(ar["extra"].get("rigs", [])), "half", ar["half"],
          "marks", {k: len(v) for k, v in ar["points"].items()}, "%.1fs" % dt)
