"""A person with a lagging browser, moved about by a twist: does the server ever drag them back?"""
import sys, os, random, math
root, lag = sys.argv[1], int(sys.argv[2]); ROLE = sys.argv[3] if len(sys.argv) > 3 else 'hider'       # one way, in ticks
sys.path.insert(0, root); os.chdir(root)
os.environ["BLOCKHAVEN_ONLY_AREAS"] = "penguins"; os.environ["BLOCKHAVEN_FIRST_AREA"] = "penguins"
sys.argv = [sys.argv[0]]
import tools.eventtests as ev
ev.isolate()
import tools.bottests as bt
import app.game.instance as engine
from app.game.bots.runner import BotRunner
from app.game.worlds import prop_twists as pt, prop_panic as pp
clock = ev.Clock(); ev._patch(clock)
import json
class T(pt.Twist):
    kind = "t"; every = None
    want = ""
    def me(self, p): return {"room": "galley"}
    def wants(self, p): return self.want
    def act(self, p, m): self.acted = m
    def join(self, p): self.joined = True
pt.TWISTS["t"] = T; pp.TWIST_TEXT["t"] = ("w", "k")
host = bt.FakeHost("prop_panic")
for a in host.map["markers"]["areas"]: a["extra"]["twist"] = "t"
inst = host.cls(host, host.world, 7, host.map)
inst.bots = BotRunner(inst)
inbox, outbox, got = [], [], []        # (due tick, message)
tick = 0
class WS:
    def __init__(self, mine=False): self.mine = mine
    def send_json(self, payload):
        if self.mine:
            payload = json.loads(json.dumps(payload)); got.append((tick, payload)); inbox.append((tick + lag, payload))
    last_frame = 0.0
    def close(self, *a): pass
me = inst.add_player(1, "fox", {"hotbar": []}, WS(True))
other = inst.add_player(2, "owl", {"hotbar": []}, WS())
class Browser: pos = list(me.pos); vel = [0, 0, 0]; ride = None; stone = 0.0; mv = 1.0; grounded = True
b = Browser()
def at_ride():
    r = b.ride
    if not r: return None
    u = (tick - r["at"]) / 20.0 / r["for"]
    if u >= 1: return None
    along = u * r["all"]
    for p, q in zip(r["path"], r["path"][1:]):
        leg = math.dist(p, q)
        if along <= leg: return [p[i] + (q[i]-p[i])*along/max(leg,1e-6) for i in range(3)]
        along -= leg
def step(walk=(0, 0)):
    global tick
    tick += 1; clock.t += engine.TICK_DT
    for due, m in [x for x in inbox if x[0] <= tick]:
        inbox.remove((due, m))
        if m["t"] in ("correct", "tp", "spawn"): b.pos = list(m["p"]); b.vel = [0, 0, 0]
        elif m["t"] == "knock": b.vel = [b.vel[i] + m["v"][i] for i in range(3)]; b.grounded = False
        elif m["t"] == "ppx" and m["k"] == "carry" and m["id"] == me.pid:
            b.ride = dict(m, at=tick, all=sum(math.dist(p, q) for p, q in zip(m["path"], m["path"][1:])))
        elif m["t"] == "ppx" and m["k"] == "freeze" and m["id"] == me.pid: b.stone = tick + m["for"] * 20
        elif m["t"] == "ame": b.mv = m.get("mv", 1.0); b.ame = m
    sp = 0 if tick < b.stone else 22 * b.mv
    r = at_ride()
    if r: b.pos = r; b.vel = [0,0,0]
    else:
        if b.grounded: b.vel[0], b.vel[2] = walk[0] * sp, walk[1] * sp
        b.vel[1] -= 62 * 0.05
        b.pos = [b.pos[i] + b.vel[i] * 0.05 for i in range(3)]
        floor = inst._floor_at(b.pos[0], b.pos[1], b.pos[2], 3.0, 100.0)
        if floor is not None and b.pos[1] <= floor: b.pos[1] = floor; b.vel[1] = 0; b.grounded = True
        else: b.grounded = False
    outbox.append((tick + lag, {"t": "in", "p": list(b.pos), "v": list(b.vel), "y": 0.5, "pi": 0, "a": "run", "g": int(b.grounded)}))
    for due, m in [x for x in outbox if x[0] <= tick]:
        outbox.remove((due, m)); inst.handle(me, m)
    me.last_message = other.last_message = clock.t
    inst.tick()
def corrections(since): return [(t, m["p"]) for t, m in got if t > since and m["t"] == "correct"]
inst.BALANCE = False
role = ROLE
inst.start_round("penguins")
me.team, other.team = (inst.hiders, inst.seekers) if role == "hider" else (inst.seekers, inst.hiders)
inst.respawn_for_round(me); inst.respawn_for_round(other)
while inst.phase != "active": step()
tw = inst.plug
inst.bots = None
inst.round_ends = clock.t + 9999
def settle(n=20):
    for _ in range(n): step()
def show(name, ok, more=""): print("  %s %s %s" % ("PASS" if ok else "FAIL", name, more))
c = inst.area["centre"]
if inst.is_prop(me) is False: print("note: me is a seeker")
print("me is a", "hider" if inst.is_prop(me) else "seeker", "lag", lag, "ticks each way")
# 1. put
t0 = tick; to = [c[0] - 20.0, 0.0, c[2] + 20.0]; tw.put(me, to)
trace = []
for _ in range(30): step(); trace.append(math.dist(me.pos, to))
show("put: the server has them there at once and never lets go", max(trace) < 0.5, "furthest %.2f, corrections %d" % (max(trace), len(corrections(t0))))
show("put: the browser ends up there", math.dist(b.pos, to) < 0.5)
# 2. put while walking
t0 = tick
for _ in range(10): step((1, 0))
t0 = tick; to = [c[0] - 60.0, 0.0, c[2] + 10.0]; tw.put(me, to); trace = []
for _ in range(20): step((1, 0)); trace.append(me.pos[0] - to[0])
show("put while walking: carries on from there", all(-0.5 < v < 25 for v in trace) and len(corrections(t0)) == 0, "corrections %d, x from %.1f to %.1f" % (len(corrections(t0)), trace[0], trace[-1]))
# 3. fling
settle(); t0 = tick; was = list(me.pos); tw.fling(me, [20, 40, 0]); top = 0
for _ in range(60): step(); top = max(top, me.pos[1])
show("fling: up and over, no correction", top > 8 and not corrections(t0), "top %.1f, went %.1f, corrections %d" % (top, math.dist(was, me.pos), len(corrections(t0))))
# 4. carry
settle(); t0 = tick; a = list(me.pos); z = [c[0] + 20.0, 5.0, c[2] + 30.0]; landed = []
tw.carry(me, pt.arc(a, z, 14.0), 2.0, then=lambda p: landed.append(tick)); gap = []; ys = []
for _ in range(42): step((0, 1)); gap.append(math.dist(me.pos, b.pos)); ys.append(me.pos[1])
show("carry: goes along the path (server)", max(ys) > 14 and landed, "top %.1f landed %s" % (max(ys), landed and landed[0] - t0))
settle(30)
show("carry: set down at the end, both agree", math.hypot(me.pos[0]-z[0], me.pos[2]-z[2]) < 1.0 and math.dist(me.pos, b.pos) < 0.5 and me.pos[1] < 1.0, "server %s browser %s, corrections %d" % ([round(me.pos[i]-c[i],1) for i in range(3)], [round(b.pos[i]-c[i],1) for i in range(3)], len(corrections(t0))))
# 5. freeze while walking
for _ in range(8): step((0, -1))
t0 = tick; tw.freeze(me, 2.0); p0 = list(me.pos); far = 0
for _ in range(39): step((0, -1)); far = max(far, math.dist(me.pos, p0))
show("freeze: stock still", far < 0.01, "moved %.2f, corrections %d, browser off by %.2f" % (far, len(corrections(t0)), math.dist(b.pos, me.pos)))
show("freeze: cannot fire or change", not inst.can_fire(me) and inst.locked(me))
t0 = tick
for _ in range(20): step((0, -1))
show("freeze: walks off after it", math.dist(me.pos, p0) > 8 and len(corrections(t0)) <= 1, "went %.1f, corrections %d" % (math.dist(me.pos, p0), len(corrections(t0))))
# 6. freeze in mid jump
settle(); b.vel[1] = 34; b.grounded = False
for _ in range(6): step()
t0 = tick; high = me.pos[1]; tw.freeze(me, 2.0)
for _ in range(38): step()
show("freeze in mid-air: down on the floor", me.pos[1] < 0.1 and len(corrections(t0)) <= 2, "from %.1f, corrections %d" % (high, len(corrections(t0))))
settle(20)
# 7. slow and fast
T.move_scale = lambda self, p: 0.4; settle(4 + 2 * lag); t0 = tick; p0 = list(me.pos)
for _ in range(20): step((1, 0))
show("slowed: about 0.4 of the way, no corrections", 5 < me.pos[0] - p0[0] < 12 and not corrections(t0), "%.1f, me %s" % (me.pos[0] - p0[0], b.ame.get("mv")))
T.move_scale = lambda self, p: 1.8; settle(4 + 2 * lag); t0 = tick; p0 = list(me.pos)
for _ in range(20): step((-1, 0))
show("quick: no corrections", p0[0] - me.pos[0] > 25 and not corrections(t0), "%.1f" % (p0[0] - me.pos[0]))
T.move_scale = lambda self, p: None; settle(4 + 2 * lag)
# 8. E
if inst.is_prop(me):
    tw.want = "open your eye"; settle(4 + 2 * lag)
    show("wants: the browser is told", b.ame.get("e") == "open your eye" and b.ame.get("tw") == {"room": "galley"}, b.ame)
    inst.handle(me, {"t": "act", "k": "twist", "x": 5}); show("act: it is done", getattr(tw, "acted", {}).get("x") == 5)
    d0 = me.extra.get("dis"); inst.handle(me, {"t": "act", "k": "use"}); show("E goes to the twist, not to a disguise", me.extra.get("dis") == d0)
    tw.want = ""; settle(4 + 2 * lag); show("wants nothing: E is the hider's again", "e" not in b.ame)
    # 9. size
    kinds = [k for k in inst.kinds]; big = max(kinds, key=lambda k: inst.kinds[k]["size"][0])
    tw.put(me, [c[0] - 20.0, 0.0, c[2] + 20.0]); settle(20); tw.become(me, "teapot"); 
    got.clear(); r = tw.resize(me, 2.0); h = inst.hull_of(me); show("resize: the hull grows", abs(r - 2.0) < 1e-6 and abs(h[1] - 2 * inst.kinds["teapot"]["size"][1]) < 1e-6, "%s %s" % (r, h))
    show("resize: everybody is told", any(m["t"] == "ppd" and m.get("s") == 2.0 for _, m in got), [m for _, m in got if m["t"] == "ppd"][:1])
    r = tw.resize(me, 1.0); show("resize: and back", r == 1.0 and inst._disguises()[str(me.pid)] == ["teapot", me.extra["q"]], inst._disguises()[str(me.pid)])
    tw.put(me, [c[0] + 11.0 - 1.4, 1.2, c[2] - 35.0 + 4.9]); settle(4 + 2 * lag); r = tw.resize(me, 2.5); lo, hi = inst._hull(me)
    fits = inst.hull_fits(me.pos[0], me.pos[1], me.pos[2], inst.hull_of(me)); show("resize in a corner: only as far as it fits", fits, "%.2f at %s" % (r, [round(me.pos[i]-c[i],2) for i in range(3)]))
    tw.resize(me, 1.0)
# 10. gone and back
inst.on_player_ready(me); show("join: the twist hears of it", getattr(tw, "joined", False))
e = tw.live()[0]; home = list(e["p"]); tw.lift(e); show("lift: it is nowhere", not any(x is e for x in inst._decor_near(home[0], home[2], 3)) and inst.live_moved()[0][1] is None)
at = tw.spot_in(tw.rooms[1]); ok = tw.put_down(e, at, 1); n = len(inst._dyn_boxes); show("put down: in the room, solid again", ok and tw.room_at(e["p"])["name"] == "the galley" and n == len(tw.live()) and inst._dyn_boxes[0][0] == e["lo"], "%d boxes" % n)
print("stage errors", getattr(inst, "_stage_errors", {}))
