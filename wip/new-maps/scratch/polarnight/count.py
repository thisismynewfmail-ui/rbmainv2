import os, sys, json, collections
sys.path.insert(0, os.getcwd())
ids = sys.argv[1:]
for a in ids:
    os.environ['BLOCKHAVEN_ONLY_AREAS'] = a
    import importlib
    from app.game.maps.events import rail_rivals as rr, kit
    d = rr.build()
    rec = d['markers']['areas'][0]
    lo, hi = rec['parts']
    parts = d['parts'][lo:hi]
    t = collections.Counter(p.get('t') for p in parts)
    dec = {p['dec'] for p in parts if p.get('dec')}
    pay = kit.area_payload(d, a)
    print(a, len(parts), dict(t), 'solids', sum(1 for p in parts if p.get('col')), 'decals', len(dec), 'json KB', len(json.dumps(pay))//1024, 'rigs', len(rec['extra'].get('rigs', [])))
