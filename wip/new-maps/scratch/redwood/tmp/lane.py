import sys, os, math
sys.path.insert(0, os.getcwd())
from app.game.maps.events.rail_rivals.rails import fillet, length, at
from app.game.maps.events.rail_rivals.land import densify
WAY = [(-372.0, -150.0), (-200.0, -150.0), (-160.0, -92.0), (-108.0, -84.0), (-72.0, -45.0), (72.0, 45.0),
       (126.0, 96.0), (198.0, 96.0), (262.0, 150.0), (372.0, 150.0)]
A = densify(fillet(WAY, radius=46.0, step=4.0), 6.0)
L = length(A)
print("length", round(L,1), "points", len(A))
for f in [i/20 for i in range(21)]:
    x,z,y = at(A, L*f)
    print("%.2f  d=%.0f  (%.1f, %.1f) yaw %.0f" % (f, L*f, x, z, math.degrees(y)))
def frac_at_x(x0):
    d=0
    for (x1,z1),(x2,z2) in zip(A,A[1:]):
        if x1<=x0<=x2: 
            k=(x0-x1)/(x2-x1); seg=math.hypot(x2-x1,z2-z1); return (d+seg*k)/L, z1+(z2-z1)*k
        d+=math.hypot(x2-x1,z2-z1)
for x in (-292,-232,-205,-190,-175,-160,-134,-108,-90,-62,-44,0,44,62,95,126,160,185,198,214,240,262,276,294,316):
    f,z=frac_at_x(x); print("x=%d f=%.3f z=%.1f" % (x,f,z))
