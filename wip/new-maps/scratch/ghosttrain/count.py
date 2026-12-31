import os, sys, time, json
sys.path.insert(0, '.')
from collections import Counter
for a in sys.argv[1:]:
    os.environ['BLOCKHAVEN_ONLY_AREAS'] = a
    import importlib
    m = importlib.import_module('app.game.maps.events.rail_rivals')
    t=time.time()
    d = m.build()
    ar = d['markers']['areas'][0]
    ln = ar['extra']['lanes']['a']
    import math
    L = sum(math.hypot(q[0]-p[0], q[2]-p[2]) for p,q in zip(ln, ln[1:]))
    ys=[p[1] for p in ln]
    print(a, 'parts', len(d['parts']), Counter(p['t'] for p in d['parts']).most_common(5), 'solid', sum(1 for p in d['parts'] if p.get('col')), 'rigs', len(ar['extra'].get('rigs', [])), 'lane', round(L), 'y', min(ys), max(ys), 'json', len(json.dumps(d['parts']))//1000,'k', round(time.time()-t,1),'s')
