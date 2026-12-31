"""Find out how a bot gets inside the geometry: python3 inside.py <root> <area> <seconds>"""
import sys, os, random, math
root, area, seconds = sys.argv[1], sys.argv[2], float(sys.argv[3])
sys.path.insert(0, root); os.chdir(root)
os.environ["BLOCKHAVEN_ONLY_AREAS"] = area; os.environ["BLOCKHAVEN_FIRST_AREA"] = area
sys.argv = [sys.argv[0]]
import tools.eventtests as ev
ev.isolate()
import tools.bottests as bt
import app.game.instance as engine
from app.game.bots.runner import BotRunner
clock = ev.Clock(); ev._patch(clock)
host = bt.FakeHost("prop_panic")
inst = host.cls(host, host.world, 7, host.map)
rng = random.Random(5)
inst.bots = BotRunner(inst)
teams = inst.team_names()
inst.bots.wake({"mode": inst.mode, "round": 1, "between": True}, [bt._spec(500+i, rng, teams[i%2]) for i in range(14)])
person = inst.add_player(1, "watcher", {"hotbar": []}, None)
inst.bots.bot_cfg = host.bot_cfg; host.bot_cfg["near_radius"] = 5000
prev = {}
c = inst.area["centre"]
n = 0; hits = 0
for n in range(int(seconds / engine.TICK_DT)):
    clock.t += engine.TICK_DT
    person.last_message = clock.t
    inst.tick()
    for brain in inst.bots.brains.values():
        p = brain.p
        if p.alive and bt._inside_solid(inst, p.pos):
            was = prev.get(p.pid)
            if was and was[3]: continue
            hits += 1
            x, y, z = p.pos
            boxes = [b for b in inst._colliders_near([x-1.6,y,z-1],[x+1.6,y+5.4,z+1]) if b[1][0]>x-1.2 and b[0][0]<x+1.2 and b[1][1]>y+0.05 and b[0][1]<y+5.4 and b[1][2]>z-0.9 and b[0][2]<z+0.9]
            print("t=%.2f %s %s phase=%s pos=(%.2f,%.2f,%.2f) was=%s air=%s vy=%.1f doing=%s in=%s" % (clock.t, p.username, p.team, inst.phase, x-c[0], y, z-c[2], was and [round(v,2) for v in was[0]], brain.airborne, brain.vy, p.extra.get("bot_doing"), [([round(b[0][0]-c[0],2),round(b[0][1],2),round(b[0][2]-c[2],2)],[round(b[1][0]-c[0],2),round(b[1][1],2),round(b[1][2]-c[2],2)]) for b in boxes][:3]))
            prev[p.pid] = ([p.pos[0]-c[0], p.pos[1], p.pos[2]-c[2]], brain.airborne, brain.vy, True)
        else:
            prev[p.pid] = ([p.pos[0]-c[0], p.pos[1], p.pos[2]-c[2]], brain.airborne, brain.vy, False)
print("done", hits, "times", inst.round_number, "rounds", dict(inst.counts))
