"""Old and new body moves must end in exactly the same place."""
import os, sys, time, random, importlib, importlib.util
os.environ["BLOCKHAVEN_ONLY_AREAS"] = sys.argv[2]
sys.path.insert(0, os.getcwd())
from app.game.instance import GameInstance
from app.game.bots import body as new
src = os.popen("git show HEAD:app/game/bots/body.py").read()
spec = importlib.util.spec_from_loader("app.game.bots.body_old", loader=None); old = importlib.util.module_from_spec(spec); old.__package__ = "app.game.bots"; exec(compile(src, "old", "exec"), old.__dict__)
world, area = sys.argv[1], sys.argv[2]
mod = {"blackout_relay": "app.game.maps.relay", "last_light": "app.game.maps.lastlight"}.get(world, "app.game.maps.events." + world)
m = importlib.import_module(mod).build()
class I(GameInstance):
    def __init__(self, m):
        self.colliders = self._build_colliders(m); self.collider_grid = self._build_collider_grid(self.colliders)
inst = I(m); rec = [a for a in m["markers"]["areas"] if a["id"] == area][0]; x0, x1, z0, z1 = rec["rect"]
rng = random.Random(9); n = differ = embedded = 0; to = tn = 0.0
tops = [b for b in inst.colliders if b[1][0] - b[0][0] > 3 and b[1][2] - b[0][2] > 3]
for w in range(int(sys.argv[3]) if len(sys.argv) > 3 else 120):
    lo, hi = rng.choice(tops)
    p = [rng.uniform(lo[0] + 1, hi[0] - 1), hi[1] + 0.02, rng.uniform(lo[2] + 1, hi[2] - 1)]
    if new.blocked(new.nearby(inst, p, [0, 0, 0], 0.05), *p): embedded += 1; continue
    vel = [0.0, 0.0, 0.0]; want = [rng.uniform(-24, 24), rng.uniform(-24, 24)]
    for t in range(120):
        if t % 25 == 0: want = [rng.uniform(-30, 30), rng.uniform(-30, 30)]
        vel[0], vel[2] = want; vel[1] -= 62 * 0.05
        if rng.random() < 0.06: vel[1] = 34.0
        boxes = new.nearby(inst, p, vel, 0.05)
        a, va, b, vb = list(p), list(vel), list(p), list(vel)
        s = time.thread_time(); ra = old.move(boxes, a, va, 0.05); s2 = time.thread_time(); rb = new.move(boxes, b, vb, 0.05); s3 = time.thread_time()
        to += s2 - s; tn += s3 - s2; n += 1
        if a != b or va != vb or [getattr(ra, k) for k in ra.__slots__] != [getattr(rb, k) for k in rb.__slots__]: differ += 1
        p, vel = a, va
        if p[1] < -60: break
print("%s %s: %d moves, %d differ (%d starts inside something skipped); old %.0f us, new %.0f us" % (world, area, n, differ, embedded, to / n * 1e6, tn / n * 1e6))
