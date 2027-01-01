#!/usr/bin/env python3
"""See a Whodunit place's twist as a player would: the real server, the real client, a round full of bots.

Run from inside your worktree, through the slot script::

    $SLOT python3 /tmp/claude-0/s/292981544626/scratchpad/guide/whodunit_skeleton/look.py <id> --out DIR \
        --cam="x,y,z,tx,ty,tz" --cam="..." --when 0.5,4,10            # seconds into the twist (-3: during the warning)
        --me="x,y,z,yaw"        # where to stand and which way to look (yaw 0 is +z, 1.57 is +x)
        --py "code"             # run in the game when the twist begins: inst, tw, me, c (the centre), at(x, y, z)
        --role murderer         # what you are dealt (innocent, detective, murderer)

It starts a server of its own on a throwaway database, joins it, lets the bots in, starts the case, calls the
twist, takes a picture from every --cam (map coordinates; "eye" for your own eyes) at every --when, and says
what went wrong in the page or on the server.  Pictures: DIR/<when>_<cam>.png.  About a minute.
"""
import argparse, json, os, random, socket, subprocess, sys, threading, time, traceback
ROOT = os.getcwd(); sys.path.insert(0, ROOT)
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("area"); ap.add_argument("--out", required=True); ap.add_argument("--cam", action="append", default=[])
ap.add_argument("--when", default="0.6,5,12"); ap.add_argument("--me", default=""); ap.add_argument("--py", default="")
ap.add_argument("--role", default="innocent"); ap.add_argument("--bots", type=int, default=11)
a = ap.parse_args(); sys.argv = [sys.argv[0]]
os.environ["BLOCKHAVEN_ONLY_AREAS"] = os.environ["BLOCKHAVEN_FIRST_AREA"] = a.area

def port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]
PORT, GPORT = port(), port()
import tools.bottests as bottests
from app import config
bottests.isolate()
config.HTTP_PORT = PORT; config.ACME_WEBROOT.mkdir(parents=True, exist_ok=True)
from app import bootstrap, webapp
from app.http import server as http_server
from app.game import registry, host as game_host
quiet, sys.stdout = sys.stdout, open(os.devnull, "w")
plain = http_server.serve(None, "127.0.0.1", PORT); bootstrap.seed(); sys.stdout = quiet
registry.register_backend("whodunit", config.INTERNAL_BIND, GPORT)
gh = game_host.GameHost("whodunit", GPORT, PORT)
gh.check_sleepers = lambda: None
gh.nav.build_async()
threading.Thread(target=gh.serve, daemon=True).start()
plain.attach(webapp.create_app())
threading.Thread(target=plain.serve_forever, kwargs={"poll_interval": 0.2}, daemon=True).start()
page = subprocess.Popen(["node", os.path.join(HERE, "look.js"), str(PORT), a.out], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
def ask(**msg):
    page.stdin.write(json.dumps(msg) + "\n"); page.stdin.flush()
    line = page.stdout.readline()
    if not line: raise SystemExit("the browser went away")
    return json.loads(line)
ask(do="join")
inst = gh.instances[0]; me = next(p for p in inst.players.values() if p.brain is None)
from app.game.bots.runner import BotRunner
COLS = ["#c4281c", "#0d69ac", "#f5cd30", "#4b974b", "#a34b9b", "#e8803a", "#2a2a2e", "#f2f3f3"]
NAMES = "Rosa Otto Mina Jakub Hana Pavel Vera Leo Ada Hugo Iris Emil Nora Karl Zoe".split()
rng = random.Random(4)
with inst.lock:
    if inst.bots is None: inst.bots = BotRunner(inst)
    for i in range(min(a.bots, len(NAMES))):
        s = bottests._spec(800 + i, rng, "ffa"); s["name"] = NAMES[i]; c, d = COLS[i % 8], COLS[(i * 3 + 2) % 8]
        s["avatar"]["colors"] = {"torso": c, "left_leg": d, "right_leg": d, "left_arm": c, "right_arm": c, "head": "#f5cd30", "hips": d}
        inst.bots.add(s, quiet=False)
    inst.phase_until = 0
while inst.phase != "active" or not gh.nav.ready: time.sleep(0.05)
with inst.lock:
    others = [p for p in inst.players.values() if p is not me]
    if a.role != inst.role(me):
        # whoever was dealt it is dealt mine
        for p in others:
            if inst.role(p) == a.role: inst.roles[p.pid] = inst.role(me); inst._kit(p); break
        inst.roles[me.pid] = a.role; inst._kit(me); inst._tell_role(me)
    me.spawn_protect_until = 1e18                      # (nobody murders the photographer)
    if a.me:
        v = [float(t) for t in a.me.split(",")]
        inst.teleport(me, [v[0] + inst.area["centre"][0], v[1], v[2] + inst.area["centre"][2]], v[3] if len(v) > 3 else None)
whens = sorted(float(w) for w in a.when.split(","))
warn = inst._twist_times()[2] if inst.twist["kind"] else 0.0
if not inst.twist["kind"]: print("(no twist on this place: extra['twist'] is not set)")
cx, _cy, cz = inst.area["centre"]
cams = [c if c == "eye" else [[v[0] + cx, v[1], v[2] + cz], [v[3] + cx, v[4], v[5] + cz]] for c in a.cam for v in [[0] * 6 if c == "eye" else [float(t) for t in c.split(",")]]] or ["eye"]
lead = max(0.0, -whens[0]) + 0.5
began = time.monotonic() + 4.0 + (max(lead, warn) if warn else lead)       # (4 s: the card with your role has gone)
with inst.lock: inst.twist["next"] = began; inst.round_ends = began + 600
def picture(w):
    for i, cam in enumerate(cams): print("  ", ask(do="shot", cam=cam, name="%s_%d" % (("%g" % w).replace("-", "warn"), i))["file"])
ran = False
for w in whens:
    while time.monotonic() < began + w: time.sleep(0.02)
    if w >= 0 and not ran:
        ran = True
        if a.py:
            g = {"inst": inst, "tw": inst.tw, "me": me, "c": inst.area["centre"], "at": lambda x, y, z: [cx + x, y, cz + z]}
            try:
                with inst.lock: exec(a.py, g)
            except Exception: traceback.print_exc()
    print("%+.1f s into it, %s" % (w, "on" if inst.twist["on"] else "off")); picture(w)
end = ask(do="end")
print("twist %s: on %d time(s); counts %s" % (inst.twist["kind"], inst.counts["twists"], {k: v for k, v in inst.counts.items() if v}))
print("errors on the server:", getattr(inst, "_stage_errors", None) or "none")
print("errors in the page:", "none" if not end["errors"] else "\n  " + "\n  ".join(end["errors"][:8]))
sys.stdout.flush(); page.stdin.close()
try: page.wait(timeout=20)
except subprocess.TimeoutExpired: page.kill()
os._exit(1 if end["errors"] or getattr(inst, "_stage_errors", None) else 0)
