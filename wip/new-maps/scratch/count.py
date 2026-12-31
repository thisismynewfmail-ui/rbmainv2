import os,sys,collections
sys.path.insert(0,os.getcwd())
aid=sys.argv[1]
os.environ['BLOCKHAVEN_ONLY_AREAS']=aid
from app.game.maps import relay
d=relay.build()
a=[r for r in d['markers']['areas'] if r['id']==aid][0]
lo,hi=a['parts']
ps=d['parts'][lo:hi]
T={'box':12,'cyl':72,'sph':432,'cone':32,'wedge':8,'torus':360,'hemi':800,'gem':112,'hexprism':60,'teardrop':288,'icicle':100,'spiral':2820,'horn':518,'tentacle':732,'star':76,'disc':380,'bell':416,'bowl':640,'flare':352}
c=collections.Counter(p['t'] for p in ps)
print(aid,len(ps),'parts',sum(1 for p in ps if p.get('col')),'solid', sum(T.get(k,500)*v for k,v in c.items()),'tris',dict(c))
import json
print('json',len(json.dumps(ps))//1024,'KB','rigs',len(a['extra'].get('rigs',[])), 'decals', len({p.get('dec') for p in ps if p.get('dec')}))
