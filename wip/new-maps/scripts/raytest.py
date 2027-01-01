"""Old and new ray casts must say exactly the same, and how fast each is."""
import os, sys, time, random, math, importlib
os.environ["BLOCKHAVEN_ONLY_AREAS"] = sys.argv[2]
sys.path.insert(0, os.getcwd())
import app.game.instance as E
from app.game.instance import GameInstance, ray_aabb
world, area = sys.argv[1], sys.argv[2]
mod = {"blackout_relay": "app.game.maps.relay", "last_light": "app.game.maps.lastlight"}.get(world, "app.game.maps.events." + world)
m = importlib.import_module(mod).build()
class I(GameInstance):
    def __init__(self, m, extra):
        self.colliders = self._build_colliders(m); self.collider_grid = self._build_collider_grid(self.colliders)
        self._ray_levels = sorted({k[1] for k in self.collider_grid}); self._ray_cells = {}; self.extra = extra
    def _switched_near(self, lo, hi): return self.extra
def old(self, origin, direction, max_dist):
    best = max_dist
    end = [origin[i] + direction[i] * max_dist for i in range(3)]
    lo = [min(origin[i], end[i]) for i in range(3)]; hi = [max(origin[i], end[i]) for i in range(3)]
    for box_lo, box_hi in list(self._colliders_near(lo, hi)) + self.extra:
        if (origin[0] < box_lo[0] and direction[0] <= 0) or (origin[0] > box_hi[0] and direction[0] >= 0): continue
        hit = ray_aabb(origin, direction, box_lo, box_hi)
        if hit is not None and 0.0 <= hit < best: best = hit
    return best
rec = [a for a in m["markers"]["areas"] if a["id"] == area][0]; x0, x1, z0, z1 = rec["rect"]
rng = random.Random(3)
sw = [([x0 + 50, 0, z0 + 50], [x0 + 60, 20, z0 + 90])]
inst = I(m, sw)
rays = []
for k in range(int(sys.argv[3]) if len(sys.argv) > 3 else 4000):
    o = [rng.uniform(x0, x1), rng.uniform(-20, 60), rng.uniform(z0, z1)]
    kind = k % 8
    if kind == 0: d = rng.choice([[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0], [0, -1, 0]]); d = [float(v) for v in d]
    elif kind == 1: d = [rng.choice([-1, 1]) * math.sqrt(0.5), 0.0, rng.choice([-1, 1]) * math.sqrt(0.5)]
    else:
        a = rng.uniform(0, 6.283); e = rng.uniform(-0.4, 0.4); d = [math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]
    if kind == 2: o = [round(o[0] / 16) * 16.0, o[1], round(o[2] / 16) * 16.0]          # on the lines between squares
    if kind == 3: o = [round(o[0] / 16) * 16.0, o[1], round(o[2] / 16) * 16.0]; d = [rng.choice([-1, 1]) * math.sqrt(0.5), 0.0, rng.choice([-1, 1]) * math.sqrt(0.5)]
    if kind == 4 and inst.colliders:                                                        # from a solid's own face
        lo, hi = rng.choice(inst.colliders); o = [rng.choice([lo[0], hi[0]]), rng.uniform(lo[1], hi[1]), rng.choice([lo[2], hi[2]])]
    rays.append((o, d, rng.choice([8.0, 40.0, 120.0, 300.0, 900.0])))
t = time.thread_time(); A = [old(inst, *r) for r in rays]; t1 = time.thread_time(); inst.ray_world(*rays[0]); [inst.ray_world(*r) for r in rays]; t2 = time.thread_time(); B = [inst.ray_world(*r) for r in rays]; t3 = time.thread_time()
bad = [(a, b, r) for a, b, r in zip(A, B, rays) if a != b]
print("%s %s: %d solids, %d rays, %d differ; old %.0f us, new %.0f us (first time %.0f us)" % (world, area, len(inst.colliders), len(rays), len(bad), (t1 - t) / len(rays) * 1e6, (t3 - t2) / len(rays) * 1e6, (t2 - t1) / len(rays) * 1e6), bad[:2])
