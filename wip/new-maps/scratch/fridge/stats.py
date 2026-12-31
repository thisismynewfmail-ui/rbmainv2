import sys, math
sys.path.insert(0, '.')
from app.game.maps.events import sky_sprint as m
d = m.build()
for a in d['markers']['areas']:
    r = sorted(a['points'].get('route', []), key=lambda k: k['i'])
    L = sum(math.dist(p['p'], q['p']) for p, q in zip(r, r[1:]))
    ys = [k['p'][1] for k in r]
    n = a['parts'][1] - a['parts'][0]
    ex = a['extra']
    print('%-12s parts %5d route %3d len %5.0f y %.0f..%.0f cps %d rigs %3d round %s half %s fall %s' % (a['id'], n, len(r), L, min(ys), max(ys), len(a['points'].get('cp', [])), len(ex.get('rigs', [])), ex.get('round_seconds'), a['half'], ex.get('fall_y')))
