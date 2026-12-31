import os, sys, random, time
sys.path.insert(0, os.getcwd())
from app.game.maps import solo
os.environ[solo.ENV] = "yuletown"
from app.game.maps.builder import MapBuilder
from app.game.maps.lastlight import yuletown as y
from app.game.maps.lastlight.kit import Area, Surfaces
root = MapBuilder("x")
b = Area(root, "yuletown", "y", 0, 0, y.HALF, y.SKY, y.AMBIENT, y.GROUND)
rng = random.Random(0x1225); b.extra.update({}); s = Surfaces(b)
n = 0
for f in y.STAGES:
    t = time.time(); f(b, s, rng); print("%-14s %5d parts  %.2fs" % (f.__name__, len(b.parts) - n, time.time() - t)); n = len(b.parts)
print("total", n)
