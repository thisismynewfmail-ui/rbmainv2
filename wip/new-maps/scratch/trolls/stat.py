import sys, time, os, collections
sys.path.insert(0, '/home/user/rbmainv2/.claude/worktrees/wf_d9a437f8-324-3')
os.environ['BLOCKHAVEN_ONLY_AREAS'] = 'trolls'
from app.game.maps import relay
t=time.time(); d=relay.build(); dt=time.time()-t
a=d['markers']['areas'][0]
print('build %.2fs parts %d col %d rigs %d' % (dt, len(d['parts']), sum(1 for p in d['parts'] if p.get('col')), len((a['extra'] or {}).get('rigs') or [])), dict(collections.Counter(p['t'] for p in d['parts'])))
