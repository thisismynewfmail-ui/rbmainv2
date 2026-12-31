import sys, math
sys.path.insert(0, '/home/user/rbmainv2/.claude/worktrees/wf_66bcb2ee-804-3')
from app.game.maps.events.rail_rivals import rails
from app.game.maps.events.rail_rivals.land import densify
from app.game.maps.events.rail_rivals.rails import fillet, mirror
from app.game.maps.events.rail_rivals.common import depot_spot
WAY = [(-372.0,-150.0),(-286.0,-150.0),(-222.0,-112.0),(-95.0,-112.0),(-62.0,-50.0),(62.0,50.0),(95.0,112.0),(240.0,112.0),(290.0,150.0),(372.0,150.0)]
A = densify(fillet(WAY, radius=34.0, step=4.0), 6.0)
T = rails.length(A)
print('total', T)
for d in range(0, int(T)+1, 20):
    x,z,y = rails.at(A,d)
    print(d, round(d/T,3), round(x,1), round(z,1), round(math.degrees(y)))
for f,side in ((0.40,-1.0),(0.41,-1.0),(0.74,1.0),(0.745,1.0)):
    print('depot', f, side, [round(v,1) for v in depot_spot(A,f,side)])
def near(x,z):
    best=(1e9,0)
    for k in range(0,int(T*4)):
        px,pz,_=rails.at(A,k/4)
        d=math.hypot(px-x,pz-z)
        if d<best[0]: best=(d,k/4,px,pz)
    return best
for p in ((-252,-130),(-84,-95),(84,95),(262,132)):
    print(p, near(*p))
