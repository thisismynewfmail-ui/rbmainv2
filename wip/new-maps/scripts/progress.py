"""How far every map is: its files' lines in the newest worktree or landed."""
import os, glob, subprocess, sys
sys.path.insert(0, "/home/user/rbmainv2")
from app.models import areas
MAIN = "/home/user/rbmainv2"
trees = [MAIN] + sorted(glob.glob(MAIN + "/.claude/worktrees/*"), key=os.path.getmtime)
def place(w, i):
    return {"blackout_relay": "app/game/maps/relay/%s.py", "last_light": "app/game/maps/lastlight/%s.py"}.get(w, "app/game/maps/events/%s/%%s.py" % w) % i
def lines(p):
    try: return sum(1 for _ in open(p, "rb"))
    except OSError: return 0
for w, ids in areas.ORDER.items():
    print(w)
    for i in ids:
        files = {"data": "app/models/areas/%s/%s.py" % (w, i), "map": place(w, i),
                 "rules": "app/game/worlds/area_rules/%s/%s.py" % (w, i),
                 "js": "static/js/worlds/%s/%s.js" % (w, i), "set": "tools/thumbstudio/sets/%s/%s.js" % (w, i)}
        row = []
        for k, f in files.items():
            landed = lines(os.path.join(MAIN, f))
            best = max([lines(os.path.join(t, f)) for t in trees])
            row.append("%s %d%s" % (k, best, "" if not best else ("*" if landed == best else "(%d*)" % landed if landed else "")))
        pic = os.path.exists(os.path.join(MAIN, "static/img/thumbs/%s/%s.webp" % (w, i)))
        print("   %-14s %s%s" % (i, "  ".join(row), "  PIC" if pic else ""))
print("(* landed)")
