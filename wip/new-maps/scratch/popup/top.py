import sys
sys.path.insert(0,'.')
from app.game.maps.relay import popup as p
pg = p.page()
print('max', max(max(c) for c in pg.lv), 'min', min(min(c) for c in pg.lv))
print('      '+''.join(str((i*5)//100) if i%4==0 else ' ' for i in range(p.NU)))
print('      '+''.join(str((i*5//10)%10) if i%2==0 else ' ' for i in range(p.NU)))
for j in range(p.NZ):
    print('%5d '%(p.Z0+j*5) + ''.join('#' if (i,j) in pg.built else (str(pg.lv[i][j]) if pg.lv[i][j]>0 else ('.' if pg.lv[i][j]==0 else ('~' if pg.lv[i][j]==-1 else '='))) for i in range(p.NU)))
n=0
for lev in range(1,10):
    for theme in ('hill','castle'):
        cells={(i,j) for i in range(p.NU) for j in range(p.NZ) if pg.lv[i][j]>=lev and pg.theme[i][j]==theme and (i,j) not in pg.built}
        r=p.rects_of(cells); n+=len(r)
print('rects per half', n)
