import os, sys, time
sys.path.insert(0, os.getcwd())
os.environ["BLOCKHAVEN_ONLY_AREAS"] = sys.argv[1]
sys.argv = [sys.argv[0]]
import tools.bottests as bottests
bottests.isolate()
host = bottests.FakeHost("whodunit")
g = host.nav
print("nodes", g.size, "edges", len(g.out_to), "build_ms", round(g.build_ms))
start = g.nearest(host.map["markers"]["areas"][0]["spawns"]["start"][0]["p"], 2)
t = time.time()
seen = bytearray(g.size); seen[start] = 1; todo = [start]; n = 1
off, to = g.out_off, g.out_to
while todo:
    v = todo.pop()
    for k in range(off[v], off[v + 1]):
        u = to[k]
        if not seen[u]:
            seen[u] = 1; n += 1; todo.append(u)
print("reached", n, "bfs ms", round((time.time() - t) * 1000, 1))
