import sys, json, collections
sys.path.insert(0, '.')
from app.game.maps.events import plunder_bay as pb
from app.game.maps.events import kit
data = pb.build()
for a in data['markers']['areas']:
    lo, hi = a['parts']
    parts = data['parts'][lo:hi]
    c = collections.Counter(p['t'] for p in parts)
    print(a['id'], len(parts), dict(c), 'alpha', sum(1 for p in parts if 'a' in p), 'rigs', len(a['extra'].get('rigs', [])), 'bytes', len(json.dumps(parts)))
