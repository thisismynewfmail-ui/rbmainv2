import os,sys
sys.path.insert(0,os.getcwd())
os.environ["BLOCKHAVEN_ONLY_AREAS"]="ufo"
from app.game.maps.lastlight import ufo
from app.game.maps.lastlight.kit import Area
from app.game.maps.builder import MapBuilder
import types, inspect
root=MapBuilder("x")
import app.game.maps.lastlight.ufo as U
counts=[]
for name,fn in list(vars(U).items()):
    if name.startswith("_") and inspect.isfunction(fn) and fn.__module__==U.__name__ :
        sig=list(inspect.signature(fn).parameters)
        if sig and sig[0]=="b":
            def wrap(fn=fn,name=name):
                def w(b,*a,**k):
                    n=len(b.parts); r=fn(b,*a,**k); counts.append((name,len(b.parts)-n)); return r
                return w
            setattr(U,name,wrap())
orig=U.Land.build
def lb(self,b):
    n=len(b.parts); orig(self,b); counts.append(("LAND",len(b.parts)-n))
U.Land.build=lb
a=Area(root,"ufo","x",0,0,U.HALF,U.SKY,U.AMBIENT,U.GROUND,fog=U.FOG)
U.build(a)
from collections import Counter
tot=Counter()
num=Counter()
for n,c in counts: tot[n]+=c; num[n]+=1
for n,c in tot.most_common(60): print("%-22s %5d  x%d"%(n,c,num[n]))
print("total",len(a.parts))
