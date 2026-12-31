import sys, random
sys.path.insert(0, '/tmp/claude-0/s/292981544626/scratchpad/work/trolls')
from proto_head import *
from rend import rend
s = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
lo = (-44.0, -48.0, -60.0)
n = (int(104/s), int(96/s), int(120/s))
g = voxels(lambda p: head(p, 'red'), lo, n, (s, s, s))
b = partition(g)
print(len(b))
PAL = {'stone': ['#8c929c', '#868c97', '#949aa3', '#8a8f9b'], 'dark': ['#5f6570', '#666c78'], 'nose': ['#a08a88', '#9a8484', '#a69290'],
       'ear': ['#8c8a90', '#928e94']}
rng = random.Random(3)
parts = []
for i0,i1,j0,j1,k0,k1,c in b:
    x0,x1 = lo[0]+i0*s, lo[0]+i1*s; y0,y1 = lo[1]+j0*s, lo[1]+j1*s; z0,z1 = lo[2]+k0*s, lo[2]+k1*s
    parts.append({'t':'box','p':[(x0+x1)/2,(y0+y1)/2+60,(z0+z1)/2],'s':[x1-x0,y1-y0,z1-z0],'c':rng.choice(PAL[c])})
# eyes, teeth
for z in (-16, 16):
    parts.append({'t':'sph','p':[27,60+6,z],'s':[15,15,15],'c':'#e8e2d0'})
    parts.append({'t':'sph','p':[33.6,60+5,z*0.94],'s':[6,6,6],'c':'#2a2430'})
for k in range(-3, 4):
    parts.append({'t':'box','p':[30,60-23.4,k*5.2],'s':[4,4.6 if k%2 else 5.4,4.4],'c':'#e6dcc0'})
parts.append({'t':'box','p':[0,-1,0],'s':[400,2,400],'c':'#3fa84a','st':1})
views = [[[150, 40, 60],[0,60,0],50], [[170, 20, 0],[0,60,0],50], [[60,80,150],[0,60,0],50]]
rend(parts, views, ['head_a','head_b','head_c'], '/tmp/claude-0/s/292981544626/scratchpad/work/trolls/p1')
