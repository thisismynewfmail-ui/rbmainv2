import sys; sys.path.insert(0, "/tmp/claude-0/s/292981544626/scratchpad/work/wd")
from probe import *
from app.game.worlds import whodunit as W, whodunit_twists as wt
GF = 1.0
passed = failed = 0
def ok(name, cond, detail=""):
    global passed, failed
    if cond: passed += 1
    else: failed += 1
    print("  %s %s%s" % ("ok  " if cond else "FAIL", name, "  (%s)" % (detail,) if detail != "" else ""))
def fresh(quiet=True, bots=8):
    inst, person, web, tick, clock = bench(bots)
    if quiet:                                     # the twist stays away unless called for
        inst.twist["next"] = 1e18
    while inst.phase != "active": tick()
    inst.twist["next"] = 1e18
    inst.next_clue = 1e18
    # (nobody dies unless told to)
    for q in inst.players.values(): inst.roles[q.pid] = "innocent"
    tick(12)                                      # (the countdown's last corrections are still on the line)
    return inst, person, web, tick, clock
def msgs(web, k, since=0.0, t="wdx"): return [m for at, m in web.log if m.get("t") == t and (k is None or m.get("k") == k) and at >= since]

# ------------------------------------------------ 1. teleports on a slow line
inst, me, web, tick, clock = fresh()
c = inst.area["centre"]
at = lambda x, y, z: [c[0] + x, y, c[2] + z]
loc = lambda p: [round(p[0] - c[0], 1), round(p[1], 1), round(p[2] - c[2], 1)]
tick(20)
web.walk = at(30, 0, 40); tick(20)
t0 = clock.t; n0 = len(web.jumps)
target = at(-46, 0, 6)
inst.tw.teleport(me, target, yaw=1.0, fx="smoke")
web.walk = at(-46, 0, 30)
worst = 0.0
trail = []
for _ in range(30):
    tick(); trail.append(list(me.pos))
    worst = max(worst, abs(me.pos[0] - target[0]))
ok("a teleported person is never dragged back", worst < 1.0, "worst sideways %.2f" % worst)
ok("told once, not again and again", len(web.jumps) - n0 == 1, len(web.jumps) - n0)
steps = [math.dist(a, b) for a, b in zip(trail, trail[1:])]
ok("and they walk on from there smoothly", max(steps) < 2.6 and me.pos[2] > target[2] + 8, "max step %.2f, now %s" % (max(steps), loc(me.pos)))
tp = msgs(web, "tp", t0)
ok("everybody is told, with the smoke and the way they face", len(tp) == 1 and tp[0]["fx"] == "smoke" and tp[0]["yaw"] == 1.0, tp)
bot = next(p for p in inst.players.values() if p.brain)
inst.tw.teleport(bot, at(12, GF, -4)); tick(2)
ok("a bot is there, and plans afresh", math.dist(bot.pos, at(12, GF, -4)) < 4.0, loc(bot.pos))
web.walk = None; tick(20)
pa, pb = list(me.pos), inst.standing(bot)
inst.tw.swap(me, bot)
ok("a swap is exact", math.dist(me.pos, pb) < 0.02 and math.dist(bot.pos, pa) < 0.02)
tick(20); ok("and holds", math.dist(me.pos, pb) < 1.0, loc(me.pos))

# ------------------------------------------------ 2. held, carried, put down, slowed
web.walk = at(0, 0, 40); tick(4)
inst.tw.hold(me, 1.0); tick(6); p0 = list(me.pos); tick(10)
ok("held fast", math.dist(p0, me.pos) < 0.3 and web.me.get("held"), math.dist(p0, me.pos))
tick(30); ok("and let go by itself", math.dist(p0, me.pos) > 5.0, math.dist(p0, me.pos))
web.walk = None; tick(10); n0 = len(web.jumps)
for i in range(40):
    inst.tw.carry(me, at(-30 + i * 0.5, 6.0, 30)); tick()
ok("carried: where the carrier says, with no corrections on the way", math.dist(me.pos, at(-10.5, 6.0, 30)) < 0.1 and len(web.jumps) == n0, (loc(me.pos), len(web.jumps) - n0))
ok("their browser hears where", len(msgs(web, "carry")) >= 40)
inst.tw.let_go(me, at(-10, 0, 30)); web.pos = list(me.pos); tick(10)
ok("put down", math.dist(me.pos, at(-10, 0, 30)) < 1.0 and msgs(web, "carry")[-1]["p"] is None, loc(me.pos))
bot.pos = at(-20, 0, 30); inst.tw.carry(bot, at(-20, 9, 30)); tick(5); inst.tw.carry(bot, at(-20, 9, 30)); tick(2)
ok("a bot hangs in the air while carried", abs(bot.pos[1] - 9) < 0.01, loc(bot.pos))
inst.tw.let_go(bot); tick(20); ok("and comes down", bot.pos[1] < 1.2, loc(bot.pos))
inst.tw.golem = wt.Walker(999, me.pos)               # (its move_scale is 0.5 near it)
tick(10); ok("a slowed person's browser is told the pace", web.me.get("pace") == 0.5, web.me.get("pace"))
ok("and that they cannot jump", web.me.get("nojump") == 1)
inst.tw.golem = None; tick(10); ok("and told when it is over", "pace" not in web.me)

# ------------------------------------------------ 3. solids
inst, me, web, tick, clock = fresh()
c = inst.area["centre"]; bots = [p for p in inst.players.values() if p.brain]
door = at(0, GF, 9.8)
inst.tw.teleport(me, door); tick(12)
b1 = bots[0]; inst.tw.teleport(b1, at(0.4, GF, 9.2))
nav0 = inst._nav()
changed = inst.tw.solids("clay", True)
ok("by group, once", changed == ["clay_mid"] and inst.tw.solids("clay", True) == [])
boxes = inst.area["dynamic"]["clay_mid"]["boxes"]
ok("whoever stood in the door is put beside it", not inst._inside(me.pos, boxes) and not inst._inside(b1.pos, boxes), (loc(me.pos), loc(b1.pos)))
ok("on the floor they were on", abs(me.pos[1] - GF) < 0.1 and abs(b1.pos[1] - GF) < 0.1, (loc(me.pos), loc(b1.pos)))
nav = inst._nav()
a, b = nav.nearest(at(-6, GF, 9.8), 2), nav.nearest(at(6, GF, 9.8), 2)
way = nav.astar(a, b, 6000); straight = nav0.astar(a, b, 6000)
ok("the bots' way goes round", way[-1] == b and len(way) > 2 * len(straight) and not set(way) & nav.closed, (len(straight), len(way)))
ok("the host's own graph is untouched", type(inst.host.nav).__name__ == "NavGrid" and not hasattr(inst.host.nav, "closed"))
ok("the runner walks by it", inst.bots.nav is nav)
near = nav.nearest(at(-1.9, GF, 9.8), 2, standing=True)
ok("a body against the wall starts from its own side", nav.point(near)[0] < c[0], loc(nav.point(near)))
near = nav.nearest(at(1.9, GF, 9.8), 2, standing=True)
ok("on either side", nav.point(near)[0] > c[0], loc(nav.point(near)))
ok("nothing cut off", inst.cut_off() == [], inst.cut_off())
# a room with its other door shut as well *is* cut off, and the check says so
dyn = inst.area["dynamic"]
dyn["test_east"] = {"parts": [], "boxes": [[at(14, GF, -0.8), at(19.6, GF + 7.6, 0.8)]], "on": False, "group": "test"}
inst.dyn_on["test_east"] = False
inst.tw.solids("test", True)
ok("a room cut off is noticed", inst.cut_off() == ["the kitchen"], inst.cut_off())
ok("and nobody is sent there", not inst._reachable([m["p"] for m in inst.marks["roam"] if inst._place(m["p"]) == "the kitchen"][0]))
rows = {r[0]: r[1] for r in inst.selftest({})}
ok("and the tests fail for it", rows["The Clay House's solids never cut a room off"] is False)
inst.tw.solids(["test_east", "clay_mid"], False)
ok("all open again", inst.cut_off() == [] and not nav.closed, len(nav.closed))
del dyn["test_east"]; inst.dyn_on.pop("test_east"); inst.cut_rooms.clear()
# the trapdoor, with a person, a bot, a body and the revolver on it
inst.tw.teleport(me, at(-8, GF, 5)); tick(12); b2 = bots[1]
inst.tw.teleport(b2, at(-7, GF, 5)); inst.bodies = [{"id": 77, "p": at(-9, GF, 5), "yaw": 0, "name": "x", "at": clock.t, "by": 0, "pid": 0}]
inst.gun = {"p": at(-8, GF, 6), "at": 1e18}
t0 = clock.t; inst.tw.solids("trap", False)
ok("a person's browser is told to fall straight", len(msgs(web, "fall", t0)) == 1)
ok("what lay there has gone down with it", inst.bodies[0]["p"][1] == -6.0 and inst.gun["p"][1] == -6.0, (inst.bodies[0]["p"], inst.gun["p"]))
ok("the guests are told where the revolver is now", any(m.get("p", [0, 0, 0])[1] == -6.0 for m in msgs(web, "gun", t0)))
tick(12); ok("the bot is in the cellar", b2.pos[1] < -5.0, loc(b2.pos))
ok("the way over the hole is shut", nav.closed and not nav.walkable(*at(-8, GF, 5)), len(nav.closed))
web.pos = at(-8, -6.0, 5)                          # (the browser fell)
tick(20); ok("a person may fall that far", me.pos[1] < -5.5, loc(me.pos))
n0 = len(web.jumps); tick(10); ok("without a correction", len(web.jumps) == n0)
inst.tw.solids("trap", True); ok("shut again", nav.walkable(*at(-8, GF, 5)) and not nav.closed)
inst.gun = None

# ------------------------------------------------ 4. who is who
inst, me, web, tick, clock = fresh()
bots = [p for p in inst.players.values() if p.brain]
b1, b2, b3 = bots[:3]
web2 = Browser(clock); 
t0 = clock.t
inst.tw.faces({b1.pid: b2.pid, b2.pid: b1.pid, me.pid: b3.pid, b3.pid: me.pid})
f = msgs(web, "faces", t0)
ok("every screen is told", len(f) == 1 and f[0]["map"] == {str(b1.pid): b2.pid, str(b2.pid): b1.pid, str(me.pid): b3.pid, str(b3.pid): me.pid}, f)
ok("names as they are read", inst.name_of(b1) == b2.username and inst.name_of(me) == b3.username)
inst.handle_chat(b1, {"m": "hello there"})
said = [m for m in msgs(web, None, t0, "chat") if m.get("m") == "hello there"]
ok("the chat says who it looks like", said and said[-1]["from"] == b2.username, said and said[-1]["from"])
ok("the log keeps who it was", inst.chat_log[-1]["from"] == b1.username)
b2sus = inst._mind(b3)["sus"]; b2sus.clear()
inst.handle_chat(me, {"m": "its %s, they did it" % b2.username})
ok("naming somebody points at whoever goes by it", b1.pid in b2sus and b2.pid not in b2sus, b2sus)
inst.roles[me.pid] = "murderer"; inst._kit(me); inst.handle_slot(me, {"i": 0})
for q in bots: q.pos = at(40 + q.pid, 0, 40)
me.pos = at(20, 0, 30); b1.pos = at(20, 0, 33); b3.pos = at(26, 0, 36); b1.spawn_protect_until = 0
b2sus.clear(); t0 = clock.t
inst.stab(me, [0.0, -0.1, 1.0])
kills = [m for m in msgs(web, None, t0, "kill")]
ok("the feed says who it looked like", kills and kills[0]["v"] == b2.username and kills[0]["k"] == "", kills)
body = msgs(web, "body", t0)
ok("and so does the body, with the twist's own word on it", body and body[0]["name"] == b2.username and "tw" in body[0] and "by" not in body[0], body)
ok("a witness knows whom it saw", b2sus.get(me.pid, (0, 0))[0] >= 0.9, b2sus)
ok("the dead are themselves again", inst.name_of(b1) == b1.username)
inst.tw.faces({})
ok("afterwards it blames the face, half sure", me.pid not in b2sus or b2sus[me.pid][0] < 0.7, b2sus)
ok("names back", inst.name_of(b2) == b2.username and msgs(web, "faces")[-1]["map"] == {})
inst.tw.faces({b2.pid: b3.pid, b3.pid: b2.pid, me.pid: b2.pid}, "name")
late = inst.add_player(3, "Late", {"hotbar": []}, web2)
got = [m for _, m in web2.log if m.get("k") == "faces"]
ok("somebody who comes in late is told, and joined", got and got[-1]["what"] == "name" and any(m.get("what") == "late" for _, m in web2.log), got)
ok("and of the bodies", any(m.get("k") == "bodies" for _, m in web2.log))
gone = b3.username
inst.remove_player(b3.pid)
ok("somebody leaves: their face stays on whoever wears it", inst.name_of(b2) == gone and b3.pid not in inst.faces and inst.tw.w.counts["g_left"] == 1, inst.faces)
tick(5)

# ------------------------------------------------ 5. what is said
inst, me, web, tick, clock = fresh()
b1 = next(p for p in inst.players.values() if p.brain)
t0 = clock.t; inst.handle_chat(me, {"m": "it was Fox"}); inst.handle_chat(me, {"m": "a secret"})
lines = [m["m"] for m in msgs(web, None, t0, "chat")]
ok("the twist may change a line", "it was Owl" in lines, lines)
ok("or keep it back, and say why", not any("secret" in l for l in lines) and msgs(web, "note", t0))
inst.tw.mute = "ON AIR"; inst.twist["on"] = True; inst.twist["until"] = 1e18; inst.tw.golem = None
t0 = clock.t; inst.handle_chat(me, {"m": "hello"}); inst.handle_chat(b1, {"m": "hello from a bot"})
ok("not a word while muted", not [m for m in msgs(web, None, t0, "chat") if "hello" in m.get("m", "")] and msgs(web, "hush", t0)[0]["m"] == "ON AIR")
inst.twist["on"] = False

# ------------------------------------------------ 6. holding E
inst, me, web, tick, clock = fresh()
inst.tw.teleport(me, at(-4, GF, 8.6)); tick(14)
ok("the prompt", web.me.get("here") == ["knock on the cabinet", 1], (web.me, loc(me.pos), loc(web.pos), me.alive, inst.phase, inst.tw.golem, web.jumps[-3:]))
inst.handle(me, {"t": "act", "k": "use"}); tick(12)
ok("the bar", 0.1 <= (web.me.get("act") or {}).get("p", 0) < 1.0 and web.me["act"]["l"] == "knock on the cabinet", web.me.get("act"))
acts = inst.counts.get("g_acts", 0); tick(12)
mine = lambda: len([m for m in msgs(web, "tw") if m.get("what") == "knock" and m["id"] == me.pid])
ok("done", mine() == 1, mine())
tick(40); ok("once a press", mine() == 1, mine())
inst.handle(me, {"t": "act", "k": "unuse"}); inst.handle(me, {"t": "act", "k": "use"}); tick(24)
ok("and again on the next", mine() == 2, mine())
inst.handle(me, {"t": "act", "k": "unuse"}); inst.handle(me, {"t": "act", "k": "use"}); tick(8); inst.handle(me, {"t": "act", "k": "unuse"}); tick(12)
ok("let go early, nothing", mine() == 2 and "act" not in web.me, (mine(), web.me.get("act")))

# ------------------------------------------------ 7. a blade, a bullet and a double
inst, me, web, tick, clock = fresh()
bots = [p for p in inst.players.values() if p.brain]
for q in bots: q.pos = at(-50 + q.pid * 3, 0, 44); q.brain.waypoints = []
def armed(role):
    inst.roles[me.pid] = role; inst._kit(me); me.stowed = False
    if role == "murderer": inst.handle_slot(me, {"i": 0})
    me.pos = at(20, 0, 30); me.spawn_protect_until = 0
armed("detective")
d = inst.tw.doubles.add(bots[0].pid, at(20, 0, 40))
t0 = clock.t
ok("a shot finds the double", inst.shoot(me, [0.0, -0.15, 1.0], [me.pos[0], me.pos[1] + 5.05, me.pos[2]]) and inst.counts.get("g_struck_shot") == 1)
shot = msgs(web, "shot", t0)[0]
ok("and stops there", abs(shot["b"][2] - (c[2] + 39)) < 0.3, shot["b"])
ok("it costs nothing", me.alive and me.reload_until == 0.0 and inst.counts["misfires"] == 0)
ok("it is gone", not inst.tw.doubles.all)
armed("murderer")
inst.tw.doubles.add(bots[0].pid, at(20, 0, 33.5))
ok("a stab too", inst.stab(me, [0.0, -0.1, 1.0]) and inst.counts.get("g_struck_stab") == 1 and me.extra["wd_stab_at"] == 0.0)
inst.tw.doubles.add(bots[0].pid, at(20, 0, 48))
inst.throw(me, [0.0, 0.02, 1.0]); tick(12)
ok("and a knife in the air", inst.counts.get("g_struck_throw") == 1 and not inst.knives, inst.counts.get("g_struck_throw"))
b1 = bots[0]; b1.pos = at(20, 0, 33); b1.spawn_protect_until = 0
inst.tw.spare = lambda a, v, how: how == "stab"
me.extra["wd_stab_at"] = 0
ok("a guest can be spared", not inst.stab(me, [0.0, -0.1, 1.0]) and b1.alive)
del inst.tw.spare
wall = inst.tw.doubles.add(bots[0].pid, at(-8, GF, -12)); me.pos = at(-8, 0, -18.5)
ok("not through a wall", not inst.stab(me, [0.0, 0.0, 1.0]) and wall.id in inst.tw.doubles.all)

# ------------------------------------------------ 8. the case ends in the middle of it
inst, me, web, tick, clock = fresh()
inst.twist["next"] = clock.t
tick(3)
ok("the twist is on", inst.twist["on"] and inst.faces and inst.dyn_on == {"trap": False, "clay_mid": True}, inst.dyn_on)
sn = inst.snapshot()["ax"]["tw"]
ok("it rides the snapshots", len(sn["g"]) == 7 and len(sn["d"]) == 4 and len(sn["d"][0]) == 7, sn)
ok("and the state, and my own", inst.hud_state()["wd"]["tw"] == {"doubles": 4} and "colour" in inst.me_state(me).get("tw", {}))
ok("it is dark", inst.sight() == W.SIGHT_DIM)
state = inst.hud_state()["wd"]
ok("and on the panel", state["on"] and state["twist"] == "golem")
inst.finish_round("innocents", "time")
ok("the solids are back, the faces, the voices", inst.dyn_on == {"trap": True, "clay_mid": False} and not inst.faces and not inst.tw.mute, inst.dyn_on)
while inst.phase != "active": tick()
ok("and the next case starts clean", inst.dyn_on == {"trap": True, "clay_mid": False} and inst.detour is None and inst.bots.nav is inst.host.nav and not inst.faces)
ok("with a twist of its own", inst.tw.golem is None and inst.twist["next"] > clock.t)
tx = inst.map_payload()["markers"]["extra"]["twist_text"]
ok("the words of the rules reach the clients", tx["on"] == "THE GOLEM")
ok("and are not in the map everybody shares", "twist_text" not in inst.area["extra"])
ok("no stage threw", not getattr(inst, "_stage_errors", {}), getattr(inst, "_stage_errors", {}))
print("%d ok, %d failed" % (passed, failed))
