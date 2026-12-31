import json, math
parts=[]
def add(t,p,s,c,**k):
    d={"t":t,"p":p,"s":s,"c":c}; d.update(k); parts.append(d); return d
add("box",[0,-0.5,0],[400,1,400],"#c8a868",st=1)
shapes=[("mosaic_lean",[6,11,3],"#d8b070","mosaic_stone"),("mosaic_column",[4.6,12,4.6],"#e8dcc0",None),("mosaic_arch",[10,11,3],"#d8b070","mosaic_tile"),
 ("mosaic_vault",[14,7,14],"#ff8a2a","mosaic_tile"),("mosaic_curl",[12,10,12],"#d8b070","mosaic_stone"),("mosaic_dish",[11.5,2.6,11.5],"#fbf4e4","mosaic_sun1"),
 ("mosaic_chimney",[4,11,4],"#21c2b4","mosaic_tile"),("mosaic_cap",[7,6,7],"#d8321c","mosaic_tile"),("mosaic_fin",[8,12,1.6],"#ff8420","mosaic_tile"),
 ("mosaic_frond",[4,4,11],"#3a9a3a",None),("mosaic_shell",[14,14,8],"#ff8420","mosaic_candy"),("mosaic_wave",[10,3,1],"#fbf4e4",None)]
x=-90
for n,s,c,dec in shapes:
    y=s[1]/2+ (6 if n in("mosaic_vault","mosaic_dish","mosaic_curl") else 0)
    k={"dec":dec,"dw":1} if dec else {}
    add(n,[x,y,0],s,c,m="metal" if n in("mosaic_cap","mosaic_chimney","mosaic_shell") else "",**k)
    x+=16
# serpent bench: two waves
decs=["mosaic_sea","mosaic_candy","mosaic_fire","mosaic_leaf"]
for w in range(5):
    for q in range(4):
        add("mosaic_bench%d"%q,[-60+w*18+q*4.5+2.25,2,30],[4.5,4,10],"#ffffff",dec=decs[(w+q)%4],dw=1)
names=["tile","tileb","sea","fire","leaf","candy","plate","scale","sun1","sun2","sun3","sun4","fish","lizard","wave","ember","flower","bird","snail","stone","biscuit","tongue"]
cols={"tile":"#21a2d4","tileb":"#ff8420","scale":"#d8321c","stone":"#d8b070"}
for i,n in enumerate(names):
    add("box",[-55+(i%11)*11,6+(i//11)*11,-40],[10,10,1],cols.get(n,"#ffffff"),dec="mosaic_"+n)
m={"name":"t","parts":parts,"sky":{"top":"#4a9ad8","horizon":"#ffc492","sun":[-0.4,0.36,0.8],"clouds":0.3,"tint":"#ffe0b8"},"ambient":"#c09a90","fog":900,"ground":"#c8a868","markers":{"extra":{"rigs":[]}}}
views=[[[-50,10,45],[-50,6,0],60],[[10,10,45],[10,6,0],60],[[60,10,45],[60,6,0],60],[[-15,14,62],[-15,1,30],60],[[0,14,20],[0,11,-40],60],[[-30,3,14],[-22,12,0],70]]
job={"kind":"map","map":m,"views":views,"names":["sh%d"%i for i in range(len(views))],"width":1280,"height":720,
 "rigs":["static/js/game/rigs.js","static/js/game/fauna.js","static/js/game/mannequin.js","static/js/worlds/blackout_relay_rigs.js","static/js/worlds/blackout_relay/mosaic.js"],"rig_time":1000,"rig_settle":0.1,"rig_state":{}}
json.dump(job,open("/tmp/claude-0/s/292981544626/scratchpad/work/mosaic/shapes.json","w"))
