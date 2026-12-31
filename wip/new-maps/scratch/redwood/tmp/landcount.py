import sys, os
sys.path.insert(0, os.getcwd())
from collections import Counter
import app.game.maps.events.rail_rivals.redwood as rw
land = rw._land()
layers = {}
for j in range(land.nz):
    for i in range(land.nx):
        for row in land._stack(i, j, rw.MOSS):
            layers.setdefault(row, set()).add((i, j))
turf = strata = cave = 0
c = Counter()
for (y0, y1, colour, t), cells in layers.items():
    n = len(rw._merge(cells))
    if t: turf += n
    else: strata += n
    c[(t, y1 - y0 > 2.0)] += n
print("layers", len(layers), "turf", turf, "strata", strata, c)
