import sys; sys.path.insert(0, "/tmp/claude-0/s/292981544626/scratchpad/work/wd")
from probe import *
inst, person, web, tick, clock = bench()
c = inst.area["centre"]
loc = lambda p: [round(p[0] - c[0], 1), round(p[1], 1), round(p[2] - c[2], 1)]
while inst.phase != "active": tick()
while not inst.twist["on"]: tick()
p = inst.players[1]
for k in range(12):
    tick(4)
    b = p.brain
    print("%.1f" % (k * 0.2), loc(p.pos), "goal", b.goal, "dest", b.dest and loc(b.dest), b.dest_key, "way", [loc(w) for w in b.waypoints[:4]], "|", p.extra.get("bot_doing"), "|", b.role, inst.role(p), "typing", b.typing_until > clock.t, "afk", b.afk_until > clock.t)
nav = inst._nav()
print(type(nav).__name__, "closed", len(nav.closed), "keys", {k: len(v) for k, v in nav.keys.items()})
s = nav.nearest(p.pos, 2, standing=True)
print("start", s, loc(nav.point(s)), s in nav.closed, "deg", nav.out_off[s + 1] - nav.out_off[s])
