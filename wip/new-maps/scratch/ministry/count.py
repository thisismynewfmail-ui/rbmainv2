import os,sys,collections,json,importlib
sys.path.insert(0,os.getcwd())
w,aid=sys.argv[1:3]
os.environ['BLOCKHAVEN_ONLY_AREAS']=aid
m=importlib.import_module('app.game.maps.events.%s'%w)
d=m.build()
a=[r for r in d['markers']['areas'] if r['id']==aid][0]
lo,hi=a['parts']
ps=d['parts'][lo:hi]
c=collections.Counter(p['t'] for p in ps)
dec=collections.Counter(p.get('dec') for p in ps if p.get('dec'))
print(aid,len(ps),'parts',sum(1 for p in ps if p.get('col')),'solid',dict(c))
print(' json',len(json.dumps(ps))//1024,'KB; rigs',len(a['extra'].get('rigs',[])),'kinds',len({r['kind'] for r in a['extra'].get('rigs',[])}),'; decals',len(dec),'text',sum(1 for k in dec if k.startswith('t~')),'glass',sum(1 for p in ps if p.get('a',1)<0.999), 'half',a['half'])
