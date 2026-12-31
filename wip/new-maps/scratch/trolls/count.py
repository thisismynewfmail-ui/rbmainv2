import sys, time, collections
sys.path.insert(0, '/home/user/rbmainv2/.claude/worktrees/wf_d9a437f8-324-3')
from app.game.maps import relay
t=time.time()
d=relay.build()
print('build', round(time.time()-t,2))
for a in d['markers']['areas']:
    lo,hi=a['parts']
    ps=d['parts'][lo:hi]
    kinds=collections.Counter(p['t'] for p in ps)
    print(a['id'], hi-lo, 'col', sum(1 for p in ps if p.get('col')), 'rigs', len((a['extra'] or {}).get('rigs') or []), dict(kinds))
