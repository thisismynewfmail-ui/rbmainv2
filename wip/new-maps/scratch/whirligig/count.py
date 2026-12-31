import os, sys, time
os.environ["BLOCKHAVEN_ONLY_AREAS"] = "whirligig"
sys.path.insert(0, "/home/user/rbmainv2/.claude/worktrees/wf_c0ea01a9-366-7")
t = time.time()
from app.game.maps import lastlight
d = lastlight.build()
a = [x for x in d["markers"]["areas"] if x["id"] == "whirligig"][0]
p = d["parts"][a["parts"][0]:a["parts"][1]]
from collections import Counter
print("parts", len(p), Counter(q["t"] for q in p), "solid", sum(1 for q in p if q.get("col")), "%.1fs" % (time.time() - t))
dec = {q["dec"] for q in p if q.get("dec")}
print("decals", len(dec), "text", len([x for x in dec if x.startswith("t~")]))
print("rigs", len(a["extra"].get("rigs", [])), "zspawn", len(a["zspawn"]), "marks", len(a["landmarks"]), {k: len(v) for k, v in a["points"].items()})
