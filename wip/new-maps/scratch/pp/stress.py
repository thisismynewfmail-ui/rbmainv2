"""Every helper a twist has, at random, on bots -- python3 stress.py <root> <area> <seconds>"""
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
from app.game.worlds import prop_twists as pt
clock = ev.Clock(); ev._patch(clock)

seen = {}
class Stress(pt.Twist):
    kind = "stress"
    every = (6.0, 10.0); first = (2.0, 4.0); warning = 2.0; length = 9.0
    def note_(self, k): seen[k] = seen.get(k, 0) + 1
    def warn(self, props, moment): self.note_("warn"); return {"n": len(props)}
    def warned(self, props, dt, moment): self.note_("warned")
    def on(self, props, moment): self.note_("on"); self.lasts(7.0); return {"m": 1}
    def off(self, props, moment): self.note_("off")
    def run(self, props, dt, moment):
        self.note_("run")
        r = self.rng.random()
        ppl = self.everybody()
        if not ppl: return
        who = self.rng.choice(ppl)
        if r < 0.02: self.freeze(who, self.rng.uniform(1, 4), self.rng.choice(["stone", "ice", ""])); self.note_("freeze")
        elif r < 0.03: self.thaw(who)
        elif r < 0.05: self.fling(who, [self.rng.uniform(-30, 30), self.rng.uniform(10, 40), self.rng.uniform(-30, 30)]); self.note_("fling")
        elif r < 0.07:
            to = self.far_spot(who, 10.0, 30.0)
            if to:
                self.carry(who, pt.arc(who.pos, [to[0], to[1] + self.rng.choice([0.0, 6.0]), to[2]], 12.0), self.rng.uniform(1, 4), then=lambda p: self.note_("landed")); self.note_("carry")
            else: self.note_("nowhere")
        elif r < 0.09:
            to = self.far_spot(who, 5.0, 40.0)
            if to: self.put(who, to); self.note_("put")
        elif r < 0.13 and props:
            p = self.rng.choice(props); k = self.rng.uniform(0.4, 2.5); got = self.resize(p, k); self.note_("resize" if abs(got - k) < 0.01 else "resized_less")
        elif r < 0.15 and len(props) >= 2:
            a, c = self.rng.sample(props, 2); self.swap(a, c); self.note_("swap")
        elif r < 0.18 and self.live():
            e = self.rng.choice(self.live())
            if e.get("held") or self.rng.random() < 0.5:
                room = self.rng.choice(self.rooms); at = self.spot_in(room)
                self.note_("put_down" if self.put_down(e, at, self.rng.randrange(4)) else "in_the_way")
            else: self.lift(e); self.note_("lift")
        elif r < 0.20 and props:
            p = self.rng.choice(props); k = self.rng.choice(list(self.w.kinds)); self.note_("become" if self.become(p, k) else "no_room")
        elif r < 0.22 and props: self.show_up(self.rng.choice(props), 4.0)
        elif r < 0.23: self.w.use(who, {}); self.note_("use")
    def tick(self, props, dt, moment):
        # nobody may ever be inside anything, whatever was done to them
        for p in self.everybody():
            assert all(math.isfinite(v) for v in p.pos), p.pos
        for p in props:
            if p.pid in self.w.carried: continue
            w, h, d = self.size(p)
            if p.brain is not None and not p.brain.airborne and p.extra.get("pp_size", 1) > 1.0:
                self.note_("grown_ticks")
    def spawned(self, p): self.note_("spawned")
    def left(self, p): self.note_("left")
    def found(self, p, k): self.note_("found")
    def changed(self, p, k, was): self.note_("changed")
    def moved(self, p, d, m): self.note_("moved")
    def stayed(self, p, s, m): self.note_("stayed")
    def taunted(self, p, w): self.note_("taunted"); return w * 2
    def wants(self, p): return "do it" if int(self.now) % 7 == 0 else ""
    def act(self, p, m): self.note_("act")
    def move_scale(self, p): return 0.5 if self.phase == "on" else None
    def gravity(self, p): return 0.5 if self.phase == "on" else 1.0
    def credit(self, p, m): self.note_("credit"); return True
    def snapshot(self): self.note_("snapshot"); return {"a": 1}
    def hud(self): self.note_("hud"); return {"z": 2}
    def me(self, p): self.note_("me"); return {"q": 1}
    def join(self, p): self.note_("join")
    def bot_flee(self, brain): self.note_("bot_flee"); return self.rooms[0]["stop"] if self.phase == "warn" and brain.rng.random() < 0.1 else None
    def bot_job(self, brain, mind, m):
        self.note_("bot_job")
        if self.phase == "warn" and self.once(brain) and self.wits(brain):
            return self.relocate(brain) if brain.rng.random() < 0.5 else self.dress(brain, lambda k: True)
        return False
    def bot_seek(self, brain, mind, m): self.note_("bot_seek"); return False
    def bot_spot(self, h): return -40.0 if self.open_at(h) else 0.0
    def bot_dress(self, brain, k): return 0.5 if self.is_metal(k) else 0.0
    def bot_look(self, brain, p, n): return 10.0
    def bot_suspect(self, p): return 0.1 if self.in_the_open(p) else 0.0
    def bot_urgent(self, brain): return False
    def context(self, player=None): return ["stress"]
pt.TWISTS["stress"] = Stress
from app.game.worlds import prop_panic as pp
pp.TWIST_TEXT["stress"] = ("w", "k")

host = bt.FakeHost("prop_panic")
for a in host.map["markers"]["areas"]: a["extra"]["twist"] = "stress"
inst = host.cls(host, host.world, 7, host.map)
rng = random.Random(5)
inst.bots = BotRunner(inst)
teams = inst.team_names()
inst.bots.wake({"mode": inst.mode, "round": 1, "between": True}, [bt._spec(500+i, rng, teams[i%2]) for i in range(14)])
person = inst.add_player(1, "watcher", {"hotbar": []}, None)
inst.bots.bot_cfg = host.bot_cfg; host.bot_cfg["near_radius"] = 5000
c = inst.area["centre"]; inside = 0; prev = {}; worst = 0
import time
for n in range(int(seconds / engine.TICK_DT)):
    clock.t += engine.TICK_DT
    person.last_message = clock.t
    t0 = time.thread_time(); inst.tick(); worst = max(worst, time.thread_time() - t0)
    for brain in inst.bots.brains.values():
        p = brain.p
        if p.alive and p.pid not in inst.carried and bt._inside_solid(inst, p.pos):
            if not prev.get(p.pid):
                inside += 1
                if inside <= 12:
                    x, y, z = p.pos
                    boxes = [b for b in inst._colliders_near([x-1.6,y,z-1],[x+1.6,y+5.4,z+1]) if b[1][0]>x-1.15 and b[0][0]<x+1.15 and b[1][1]>y+0.1 and b[0][1]<y+5.35 and b[1][2]>z-0.85 and b[0][2]<z+0.85]
                    print("inside: %s at (%.2f, %.2f, %.2f) air=%s doing=%s box=%s size=%s" % (p.username, x-c[0], y, z-c[2], brain.airborne, p.extra.get("bot_doing"), [([round(b[0][0]-c[0],1),round(b[0][1],1),round(b[0][2]-c[2],1)],[round(b[1][0]-c[0],1),round(b[1][1],1),round(b[1][2]-c[2],1)]) for b in boxes][:2], p.extra.get("pp_size")))
            prev[p.pid] = True
        else: prev[p.pid] = False
print("errors", getattr(inst, "_stage_errors", {}), "inside", inside, "rescues", sum(b.rescues for b in inst.bots.brains.values()), "rounds", inst.round_number, "worst ms %.1f" % (worst*1000))
print({k: v for k, v in sorted(seen.items())})
hooks = [n for n in ("warn","warned","on","off","run","spawned","left","found","changed","moved","stayed","taunted","act","credit","snapshot","hud","me","join","bot_flee","bot_job","bot_seek") if n not in seen]
print("never called:", hooks)
