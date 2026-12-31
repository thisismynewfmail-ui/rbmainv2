import sys, math
sys.path.insert(0, '.')
from app.game.maps.events.rail_rivals.rails import fillet, mirror, length, at
from app.game.maps.events.rail_rivals.land import densify
WAY = [(-372.0, -150.0), (-296.0, -150.0), (-256.0, -104.0), (-100.0, -104.0), (-78.0, -33.4), (78.0, 33.4),
       (100.0, 104.0), (256.0, 104.0), (296.0, 150.0), (372.0, 150.0)]
A = [(round(x,4), round(z,4)) for x,z in densify(fillet(WAY, radius=34.0, step=4.0), 6.0)]
L = length(A)
print("len", L, len(A))
walk=0
prev=None
for i,(x,z) in enumerate(A):
    if prev: walk+=math.hypot(x-prev[0], z-prev[1])
    if i%3==0: print("%6.1f %5.3f  (%.1f, %.1f)  R=%.0f" % (walk, walk/L, x, z, math.hypot(x,z)))
    prev=(x,z)
