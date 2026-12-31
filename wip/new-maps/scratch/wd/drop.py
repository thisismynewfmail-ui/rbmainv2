import sys; sys.path.insert(0, "/tmp/claude-0/s/292981544626/scratchpad/work/wd")
from probe import *
inst, person, web, tick, clock = bench()
while inst.phase != "active": tick()
seen = 0
while seen < 3:
    tick()
    if inst.twist["on"]:
        seen += 1
        two = [inst.players[p] for p in inst.tw.dropping[0]]
        print("twist", seen, [(p.pid, p.brain is not None, [round(v, 1) for v in p.pos], p.brain and p.brain.airborne) for p in two])
        for k in range(8):
            tick(5)
            print("   +%.2fs" % ((k + 1) * 0.25), [( [round(v - c, 1) for v, c in zip(p.pos, inst.area["centre"])], p.alive, p.brain and p.brain.airborne, round(p.brain.vy, 1) if p.brain else None, inst.tw.held and inst.tw.held[0] == p.pid) for p in two])
        while inst.twist["on"]: tick()
        if inst.phase != "active":
            while inst.phase != "active": tick()
print("errors", getattr(inst, "_stage_errors", {}))
