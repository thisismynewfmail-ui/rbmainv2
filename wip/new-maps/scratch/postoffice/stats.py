import sys, collections
sys.path.insert(0, '.')
from app.game.maps.events import prop_panic as pp
d = pp.build()
for a in d['markers']['areas']:
    lo, hi = a['parts']
    parts = d['parts'][lo:hi]
    kinds = collections.Counter(p['t'] for p in parts)
    decs = len({p.get('dec') for p in parts if p.get('dec')})
    ex = a['extra']
    print('%-10s half=%s parts=%d %s decals=%d decor=%d kinds=%d rigs=%d hides=%d searches=%d' % (
        a['id'], a.get('half'), len(parts), dict(kinds.most_common(5)), decs, len(ex.get('decor') or []), len(ex.get('props') or {}),
        len(ex.get('rigs') or []), len(a['points'].get('hide', [])), len(a['points'].get('search', []))))
