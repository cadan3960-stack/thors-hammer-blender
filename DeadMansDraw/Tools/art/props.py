"""World props, wildlife and effects. Each entry: name -> (image, pivot-from-bottom-left) ; default pivot is bottom centre."""
from rig import *
from build import planks,rect,sign,tent,window
from env import pine,noise2,STONE,REDR,SAND,quant,img
W=lambda h:autoramp(h)
WD='#7a5236'; WD2='#5a3a2a'; RIM=(255,190,130)
def C(w,h,oy=1): return Canvas(w,h,w/2,oy)
def fin(c,rim=RIM,k=.32): return c.finish(rim=rim,rim_k=k)
def barrel():
    c=C(28,36); c.poly([(-9,0),(9,0),(11.5,10),(11.5,20),(9,31),(-9,31),(-11.5,20),(-11.5,10)],W(WD),folds=(1.1,.07,0))
    for y in(5,15,26): c.poly([(-11.6,y-1.4),(11.6,y-1.4),(11.6,y+1.4),(-11.6,y+1.4)],STEEL,bias=-.12)
    c.poly([(-9,30),(9,30),(8,33),(-8,33)],W(WD),ny=.7); return fin(c)
def crate(s=28,col=WD):
    c=C(s+6,s+6); planks(c,-s/2,0,s,s,col,6,s); 
    for a in(-s/2,s/2-4): rect(c,a,0,4,s,W(col)*.8,.08)
    for a in(0,s-4): rect(c,-s/2,a,s,4,W(col)*.8,.08)
    c.capsule((-s/2+4,4),(s/2-4,s-4),1.8,1.8,W(col)*.85); return fin(c)
def wheel(c,x,y,r):
    for t in range(64): a=t/64*6.283; c.ellipse((x+r*math.cos(a),y+r*math.sin(a)),1.9,1.9,W(WD2),edge=False)
    for k in range(8): a=k*math.pi/4+.2; c.line((x,y),(x+r*math.cos(a),y+r*math.sin(a)),W(WD)[2])
    c.ellipse((x,y),2.8,2.8,STEEL,bias=-.1)
def wagon(broken=False):
    c=C(150,92); planks(c,-52,22,104,20,WD,6,3); rect(c,-54,40,108,3,W(WD2),.1); cl=W('#d4c4a0')
    if broken:
        c.poly([(-50,42),(-50,70),(-30,80),(-18,58),(-6,76),(4,48),(20,42)],cl,bias=-.1,folds=(.25,.16,0)); [c.capsule((x,42),(x+6,74-abs(x)*.2),1.2,1.2,W(WD2)) for x in(-44,-16,14)]; wheel(c,-36,14,14); c.capsule((28,2),(66,10),2,2,W(WD2)); c.ellipse((44,4),14,3.6,W(WD2)); c.ellipse((44,4),10,2,ramp('#1a1012','#1a1012'))
        return fin(c)
    c.poly([(-50,42),(-56,64),(-46,82),(-20,87),(20,87),(46,82),(56,64),(50,42)],cl,ny=.3,folds=(.22,.14,1))
    for x in(-28,0,28): c.line((x,43),(x*1.05,86),cl[1])
    wheel(c,-34,15,15); wheel(c,34,15,15); c.capsule((52,18),(70,12),1.6,1.4,W(WD2)); return fin(c)
def watertower():
    c=C(90,170)
    for x in(-26,26): c.capsule((x*1.2,0),(x,86),2.6,2.4,W(WD2))
    c.capsule((-8,0),(-8,86),2,2,W(WD2),-.1);c.capsule((10,0),(10,86),2,2,W(WD2),-.1)
    for a,b in(((-30,8),(28,46)),((30,8),(-28,46)),((-28,46),(26,84)),((28,46),(-26,84))): c.capsule(a,b,1.2,1.2,W(WD2),-.05)
    rect(c,-36,84,72,5,W(WD),.1); planks(c,-31,89,62,48,'#8a6448',6,8,True); m=(c.Y>89)&(c.Y<137)&(np.abs(c.X)<31); c.rgb[m]*=(1.12-.55*np.abs((c.X+8)/31)**2)[m][:,None]
    for y in(96,112,128): rect(c,-32,y,64,2.4,STEEL,-.15)
    c.poly([(-37,136),(37,136),(0,162)],W('#5a4248'),ny=.5,folds=(.4,.1,0)); c.capsule((20,92),(34,80),1.5,1.5,STEEL); return fin(c)
def windmill():
    c=C(60,180)
    for s in(-1,1): c.capsule((s*22,0),(s*4,150),1.8,1.3,W(WD2))
    c.capsule((0,0),(0,150),1,1,W(WD2),-.1)
    for k in range(6): y=k*24; w=22-18*y/150; w2=22-18*(y+24)/150; c.line((-w,y),(w2,y+24),W(WD2)[3]); c.line((w,y),(-w2,y+24),W(WD2)[2]); c.line((-w,y),(w,y),W(WD2)[3])
    c.poly([(-4,148),(4,148),(5,158),(-5,158)],W(WD)); c.poly([(-4,152),(-26,162),(-26,144)],W('#8a3a30')); return fin(c)
def blades():
    c=Canvas(72,72,36,36)
    for k in range(12): a=k*math.pi/6; f=lambda r,o:(r*math.cos(a+o),r*math.sin(a+o)); c.poly([f(8,-.06),f(32,-.13),f(33,.13),f(8,.1)],STEEL,bias=-.1+(k%2)*.1)
    c.ellipse((0,0),4,4,STEEL); return fin(c)
def cactus(v):
    c=C(64,96); r=ramp('#142420','#1e4030','#346042','#5a8650','#98b468'); H=(78,52,34)[v]
    def limb(p,q,w): 
        c.capsule(p,q,w,w*.9,r)
        n=int(math.hypot(q[0]-p[0],q[1]-p[1])/5)
        for k in range(n): t=(k+.5)/n; x,y=p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t; c.px(x+w*.1,y,r[0]); c.px(x-w*.55,y+2,(226,210,160)); c.px(x+w*.7,y+1,(226,210,160))
    limb((0,0),(0,H-7),7)
    if v==0: limb((-4,30),(-18,32),4.6); limb((-19,32),(-19,54),4.6); limb((4,40),(17,42),4.4); limb((18,42),(18,64),4.4)
    if v==1: limb((3,22),(14,24),4); limb((15,24),(15,38),4)
    if v==2: limb((-8,0),(-9,16),5); limb((8,0),(9,20),5); c.ellipse((0,H-2),3,2,RED)
    return fin(c)
def rock(w,h,seed,rmp):
    c=C(w+6,h+6); R=np.random.RandomState(seed); n=9; pts=[(-w/2,0)]+[(-w/2*math.cos(math.pi*k/n)*(.9+.2*R.rand()),h*math.sin(math.pi*k/n)**.7*(.82+.22*R.rand())) for k in range(1,n)]+[(w/2,0)]
    m=c._pmask(pts); nz=noise2(c.h,c.w,seed,3,4); top=np.where(m.any(0),c.h-m.argmax(0),0)[None]-1; d=top-(c.h-1-np.arange(c.h))[:,None]
    v=.56+nz*.09-c.X/w*-.18+.28*np.exp(-d/3.)-.3*(d/h)-.16*(np.abs(noise2(c.h,c.w,seed+1,5,6))<.1); c._put(m,v,rmp); return fin(c)
def bush(seed,rmp,w=40,h=24):
    c=C(w+10,h+10); R=np.random.RandomState(seed)
    for k in range(18): x=R.uniform(-w/2+6,w/2-6); y=R.uniform(3,h*.7*(1-abs(x/w))); c.ellipse((x,y),R.uniform(4,8),R.uniform(3,6),rmp,edge=False,bias=-.12+y/h*.2)
    for k in range(40): x=R.uniform(-w/2,w/2);y=R.uniform(2,h*.8*(1-abs(x/w)*1.2)); c.px(x,y,rmp[4]) ;c.px(x+1,y-1,rmp[1])
    return fin(c)
def grass(seed,rmp,h=12):
    c=C(30,h+6); R=np.random.RandomState(seed)
    for k in range(22): x=R.uniform(-11,11); b=x*.25+R.uniform(-2,2); H=R.uniform(h*.4,h); [c.px(x+b*(t/H)**2,t,rmp[min(3,int(t/H*4))]) for t in np.arange(0,H,.7)]
    return c.finish(outline=None,inner=1)
def deadtree(seed,h=90):
    c=C(110,h+30); R=np.random.RandomState(seed); r=ramp('#1a1418','#322830','#50424a','#746468','#9a8a86')
    def br(x,y,a,l,w,d):
        x2,y2=x+l*math.cos(a),y+l*math.sin(a); c.capsule((x,y),(x2,y2),w,w*.68,r)
        if d and w>.7: 
            for k in range(2+(d>2)): br(x2,y2,a+R.uniform(-.95,.95),l*R.uniform(.55,.8),w*.62,d-1)
    br(0,0,1.57+R.uniform(-.12,.12),h*.34,6,4); c.poly([(-10,0),(-5,8),(5,8),(11,0)],r); return fin(c,(190,190,220))
def pinetree(h,seed):
    c=C(int(h*.6)+10,h+8); pine(c,0,0,h,h*.52,ramp('#0e1e1c','#1a3a30','#2c5a40','#4a7c4c','#86a860'),W(WD2),seed); return fin(c,(210,220,210),.2)
def fire(f):
    c=C(36,40); R=np.random.RandomState(f); c.capsule((-10,2),(9,5),2.2,2,W(WD2)); c.capsule((10,2),(-9,5),2.2,2,W(WD2))
    for k in range(9): a=k/9*6.28; c.ellipse((13*math.cos(a),2+2*math.sin(a)),2.6,2,W('#6a6068'))
    F=ramp('#9a2414','#d8481a','#f0882a','#fccc4c','#fff6c0')
    for (w,b) in((8,0),(5,.25),(2.6,.5)): 
        l=(24-w*.5)*(.8+.3*R.rand()); s=R.uniform(-4,4); c.poly([(-w,4),(-w*.8,9),(s*.4-w*.3,13),(s,4+l),(w*.5,12),(w,8),(w*.8,4)],F,bias=b-.05,edge=False)
    return c.finish(outline=None,inner=1)
def grave(v):
    c=C(40,46); r=W('#7c7884')
    if v==0: c.poly([(-9,0),(9,0),(9,20),(6,26),(0,28),(-6,26),(-9,20)],r,ny=.3); [c.line((-5,18-k*4),(5-k,18-k*4),r[1]) for k in range(3)]
    elif v==1: rect(c,-2,0,4,30,W(WD)); rect(c,-10,18,20,4,W(WD),.1)
    elif v==2: c.poly([(-12,0),(12,0),(10,6),(-10,6)],r,ny=.6); c.poly([(-7,6),(7,6),(5,34),(0,40),(-5,34)],r); c.line((-2,26),(2,26),r[0]); c.line((0,22),(0,30),r[0])
    elif v==3: c.poly([(-10,0),(8,0),(12,18),(2,26),(-7,24)],r,ny=.2); c.line((-2,24),(1,12),r[0]); c.line((1,12),(-3,4),r[0])
    c.ellipse((0,0),15,4,W('#5a4a44')); return fin(c,(190,200,220))
def coffin(open_=False):
    c=C(44,78); c.poly([(-9,0),(9,0),(16,50),(9,70),(-9,70),(-16,50)],W('#5a3c2c'),folds=(.6,.07,0))
    if open_: c.poly([(-6,3),(6,3),(12,50),(7,66),(-7,66),(-12,50)],ramp('#0a060a','#181014','#2a1a1e'))
    else: c.line((0,20),(0,58),GOLD[2]); c.line((-6,48),(6,48),GOLD[2])
    return fin(c,(170,210,210))
def poster():
    c=C(70,76); [rect(c,x,0,4,62,W(WD2)) for x in(-26,22)]; planks(c,-30,22,60,42,WD,7,4); pa=W('#d8c090')
    for x,y,r in((-24,28,0),(-3,34,0),(12,26,0)): rect(c,x,y,16 if x!=12 else 13,24,pa,.05); c.ellipse((x+8-(x==12)*1.5,y+13),4,4,W('#7a5a44')); c.line((x+3,y+21),(x+12,y+21),pa[0]); c.line((x+4,y+4),(x+11,y+4),RED[2])
    c.poly([(-34,62),(34,62),(28,70),(-28,70)],W(WD2),ny=.6); return fin(c)
def signpost():
    c=C(60,64); rect(c,-2,0,4,56,W(WD2)); c.poly([(-22,40),(18,40),(25,46),(18,52),(-22,52)],W(WD),cyl=.2); c.poly([(22,24),(-16,24),(-23,30),(-16,36),(22,36)],W(WD),cyl=.2); [c.line((-16,y),(14,y),W(WD)[0]) for y in(46,30)]; return fin(c)
def lamp():
    c=C(24,96); rect(c,-1.6,0,3.2,76,ramp('#1a1620','#2c2634','#463e4c')); rect(c,-4,0,8,5,ramp('#1a1620','#2c2634','#463e4c')); c.poly([(-5,76),(5,76),(7,88),(-7,88)],ramp('#8a5010','#d8881e','#ffc850','#fff0b0')); c.poly([(-8,88),(8,88),(0,95)],ramp('#1a1620','#2c2634','#463e4c')); return fin(c)
def lantern():
    c=C(18,26); c.poly([(-5,3),(5,3),(5,14),(-5,14)],ramp('#8a5010','#d8881e','#ffc850','#fff0b0')); rect(c,-6,0,12,3.4,STEEL,-.1); c.poly([(-6,14),(6,14),(0,20)],STEEL,bias=-.1); c.line((0,20),(0,25),STEEL[1]); return fin(c)
def chest(o):
    c=C(40,34); planks(c,-15,0,30,15,WD,5,2); [rect(c,x,0,3.4,15,GOLD,-.15) for x in(-15,-1.7,11.6)]
    if o: c.poly([(-15,15),(15,15),(14,27),(-14,27)],ramp('#1a0e10','#2e1a18','#4a2a22')); c.ellipse((0,15),12,3,GOLD)
    else: c.poly([(-16,15),(16,15),(13,24),(-13,24)],W(WD),ny=.5); rect(c,-1.7,12,3.4,7,GOLD,.1)
    return fin(c)
def furniture():
    O={}
    c=C(200,54); planks(c,-94,0,188,38,'#5a3026',12,4,True); rect(c,-97,37,194,6,W('#8a5434'),.12); [rect(c,-94+k*37.6,4,3,32,W('#3a1e1a')) for k in range(6)]; rect(c,-94,0,188,4,W('#3a1e1a')); rect(c,-92,8,184,2,GOLD,.05); [c.poly([(x-2,43),(x+2,43),(x+2,49),(x,53),(x-2,49)],W(k)) for x,k in((-70,'#3a6a4a'),(-62,'#8a4a2a'),(50,'#3a6a4a'),(58,'#b89a5a'))]; O['bar']=c
    c=C(170,90); planks(c,-80,0,160,84,'#3e2420',9,5,True); c.flat([(-40,20),(40,20),(40,78),(-40,78)],(60,76,92)); [c.line((-38+k*14,24),(-26+k*14,74),(92,112,128)) for k in range(5)]; rect(c,-43,17,86,4,W('#8a5434')); 
    R=np.random.RandomState(2)
    for y in(14,38,60):
        for s in(-1,1): rect(c,-78 if s<0 else 44,y,34,3,W('#8a5434'),.1); [c.poly([(q-2,y+3),(q+2,y+3),(q+2,y+10),(q+.8,y+15),(q-.8,y+15),(q-2,y+10)],W(R.choice(['#3a6a4a','#8a4a2a','#b89a5a','#5a3a6a','#a83a2a']))) for q in range(-74 if s<0 else 48,-46 if s<0 else 76,6)]
    O['barshelf']=c
    c=C(60,34); c.ellipse((0,24),25,4,W('#8a5434')); rect(c,-2.4,2,4.8,20,W(WD2)); c.poly([(-11,0),(11,0),(3,5),(-3,5)],W(WD2)); c.poly([(6,26),(10,26),(10,32),(6,32)],W('#3a6a4a')); rect(c,-12,26,5,4,W('#d8c8a0')); O['table']=c
    c=C(24,44); rect(c,-8,0,2.4,40,W(WD2)); rect(c,6,0,2.4,18,W(WD2)); rect(c,-8,17,17,3,W(WD),.1); [rect(c,-8,y,3,3,W(WD)) for y in(24,31,37)]; O['chair']=c
    c=C(86,62); planks(c,-36,0,72,50,'#4a2620',8,6); rect(c,-39,48,78,4,W('#7a4430'),.1); rect(c,-34,24,68,6,W('#e8e0cc'),.1); [rect(c,-32+k*4.6,26,1.8,4,ramp('#0c080c','#16101a')) for k in range(14)]; rect(c,-26,34,52,10,W('#7a3a2a')); O['piano']=c
    c=C(110,86); planks(c,-48,0,96,80,WD2,9,7,True); 
    for y in(4,24,44,64): rect(c,-50,y,100,3,W(WD),.1); R=np.random.RandomState(y); x=-44; 
    for y in(4,24,44,64):
        x=-45; R=np.random.RandomState(y)
        while x<40: w=R.randint(6,13); h=R.randint(7,15); rect(c,x,y+3,w,h,W(R.choice(['#a85a3a','#c8b080','#4a6a6a','#8a8a5a','#7a4a5a','#d8c8a0']))); x+=w+R.randint(1,5)
    O['shelf']=c
    c=C(110,40); planks(c,-50,0,100,28,WD,10,8,True); rect(c,-53,27,106,5,W('#9a6a44'),.12); rect(c,24,32,14,6,W('#4a4a52')); rect(c,-34,32,10,3,W('#d8c8a0')); O['counter']=c
    c=C(86,48); rect(c,-38,0,4,38,W(WD2)); rect(c,34,0,4,26,W(WD2)); rect(c,-36,10,72,5,W(WD)); c.poly([(-36,15),(36,15),(36,23),(-36,25)],W('#d8ccb4'),ny=.4); c.poly([(-10,15),(36,15),(36,26),(-12,26)],W('#8a3a34'),ny=.3,folds=(.4,.1,0)); c.ellipse((-27,26),8,4,W('#ece4d4')); O['bed']=c
    c=C(120,100); rect(c,-54,0,108,92,ramp('#0c0a12','#15121c','#1f1a28')); [rect(c,-54+k*9,0,2.6,92,STEEL,-.12) for k in range(13)]; rect(c,-56,44,112,3.4,STEEL,-.05); rect(c,-57,90,114,5,STEEL,-.1); rect(c,20,38,10,12,STEEL,.05); O['cell']=c
    c=C(90,70); planks(c,-40,0,80,64,WD2,8,3); [c.capsule((-30,8+k*18),(28,12+k*18),2.2,1.2,STEEL,-.05) or c.capsule((-36,5+k*18),(-22,9+k*18),3,2.2,W('#8a4a2a')) for k in range(3)]; O['gunrack']=c
    c=C(74,44); planks(c,-32,0,64,28,'#5e3a2a',8,9); rect(c,-34,28,68,4,W('#8a5a3a'),.1); rect(c,-20,32,14,2.4,W('#e8dcc0')); c.poly([(10,32),(16,32),(15,40),(11,40)],GOLD); O['desk']=c
    c=C(50,78); planks(c,-20,0,40,72,'#8a7a64',8,2,True); rect(c,-16,36,32,32,ramp('#26303c','#3a4a58','#56707c')); [rect(c,-16,y,32,2,W('#8a7a64')) for y in(46,57)]; [rect(c,x,y,3.4,6,W(k)) for x,y,k in((-13,48,'#a84a3a'),(-7,48,'#4a7a8a'),(0,48,'#c8b060'),(8,48,'#5a8a5a'),(-12,59,'#c8b060'),(-4,59,'#8a5a8a'),(6,59,'#a84a3a'),(-10,38,'#5a8a5a'),(3,38,'#4a7a8a'))]; O['cabinet']=c
    c=C(40,92); rect(c,-12,0,24,30,ramp('#14121a','#24202c','#3a3444')); rect(c,-8,6,16,10,ramp('#c84a14','#f0942a','#ffd870')); rect(c,-15,30,30,4,STEEL,-.2); rect(c,-3.4,34,6.8,58,ramp('#14121a','#24202c','#3a3444')); O['stove']=c
    c=C(44,40); rect(c,-16,0,32,34,ramp('#16181e','#2a2e38','#434a58','#666e7c')); c.ellipse((0,18),6,6,STEEL); c.ellipse((0,18),2,2,GOLD); O['safe']=c
    c=C(150,30); c.ellipse((0,11),70,9,W('#7a2a2c')); c.ellipse((0,11),60,6.6,W('#a8743c')); c.ellipse((0,11),54,5.4,W('#7a2a2c')); O['rug']=c
    c=C(70,36); c.ellipse((0,20),30,3.4,W(WD)); [rect(c,x-1.6,22,3.2,8,BONE,.1) for x in(-26,-13,0,13,26)]; [c.ellipse((x,32),1.6,2.6,ramp('#f0942a','#ffd870','#fff6c0')) for x in(-26,-13,0,13,26)]; O['chandelier']=c
    c=C(56,40); planks(c,-24,0,48,30,'#c89a4a',6,3); [c.line((-22+k*5,3),(-20+k*5,27),(240,206,120)) for k in range(9)]; [rect(c,x,0,1.6,30,W('#8a5a2a')) for x in(-12,10)]; O['hay']=c
    c=C(40,60); rect(c,-2,0,4,26,W(WD2)); [c.ellipse((0,38),r,r,q) for r,q in((17,W('#d8ccb0')),(12.5,RED),(8,W('#d8ccb0')),(4,RED))]; O['target']=c
    c=C(40,34); [c.capsule((-15,4+k*0),(15,4),0.1,.1,STEEL) for k in range(1)]; c.poly([(-15,6),(15,6),(18,24),(-18,24)],STEEL,bias=-.14,folds=(.3,.1,0)); [c.ellipse((x,4),4,4,STEEL,bias=-.1) for x in(-10,10)]; c.ellipse((0,25),15,4,W('#6a5a48')); c.ellipse((5,27),4,3,GOLD); O['minecart']=c
    c=C(260,16); [rect(c,-126+k*18,0,11,4,W(WD2)) for k in range(14)]; rect(c,-130,4,260,3,STEEL,-.1); O['rail']=c
    c=C(28,140); [rect(c,x,0,3,138,W(WD)) for x in(-10,7)]; [rect(c,-10,6+k*11,20,2.6,W(WD),.14) for k in range(12)]; O['ladder']=c
    c=C(110,40); [rect(c,-48+k*31,0,4,30,W(WD2)) for k in range(4)]; [rect(c,-52,y,104,3.6,W(WD),.06) for y in(10,22)]; O['fence']=c
    c=C(70,34); [rect(c,x,0,4,28,W(WD2)) for x in(-26,22)]; c.capsule((-30,26),(30,26),2.2,2.2,W(WD)); O['hitch']=c
    c=C(74,26); planks(c,-32,2,64,16,WD,6,5); rect(c,-30,15,60,3,ramp('#284a5a','#4a7a8a','#8ab8c0'),.1); [rect(c,x,0,5,19,W(WD2)) for x in(-33,28)]; O['trough']=c
    c=C(56,74); [c.ellipse((-16+k*6.4,4+r*6-.0),4.4,3.6,STONE*1.35,edge=True) for r in range(4) for k in range(6)]; rect(c,-20,22,3.6,34,W(WD2)); rect(c,16,22,3.6,34,W(WD2)); c.poly([(-27,54),(27,54),(0,70)],W('#6a4440'),ny=.5); c.line((0,54),(0,32),W(WD)[3]); c.poly([(-4,24),(4,24),(5,32),(-5,32)],W(WD)); O['well']=c
    c=C(50,26); c.capsule((-18,6),(18,6),6,6,W(WD2)); c.ellipse((18,6),3.4,6,W('#a88a5a')); O['log']=c
    c=C(34,24); c.poly([(-10,0),(10,0),(8,14),(-8,14)],W(WD2)); c.ellipse((0,14),8.4,3,W('#b89a66')); O['stump']=c
    c=C(36,26); c.ellipse((0,8),8,6.6,BONE); c.capsule((-6,11),(-15,17),2,.8,BONE); c.capsule((6,11),(15,17),2,.8,BONE); c.poly([(-4,6),(4,6),(2.6,-1),(-2.6,-1)],BONE); [c.ellipse((x,8),1.6,1.6,ramp('#100a0c','#100a0c')) for x in(-3.4,3.4)]; O['skull']=c
    c=C(130,110); [c.poly([(-60,0),(-60,60),(-40,90),(0,104),(40,90),(60,60),(60,0)],STONE*1.25,folds=(.2,.12,0))]; c.poly([(-34,0),(-34,62),(34,62),(34,0)],ramp('#040306','#08060c','#0e0a12')); [rect(c,x,0,7,66,W(WD)) for x in(-38,31)]; rect(c,-44,62,88,9,W(WD),.08); O['mine']=c
    c=C(150,110); m=c._pmask([(-70,0),(-66,50),(-40,86),(0,100),(44,84),(68,46),(72,0)]); c._put(m,.5+noise2(c.h,c.w,5,4,5)*.12-c.X*.002,REDR); c.poly([(-36,0),(-34,40),(-16,62),(10,66),(32,46),(36,0)],ramp('#060306','#0c060a','#160c10')); O['cave']=c
    c=C(36,16); c.poly([(-12,0),(12,0),(8,6),(-10,7)],W('#6a5a46')); c.ellipse((-4,6),5,4,W('#8a7656')); O['bedroll']=c
    c=C(28,12); c.poly([(-9,0),(9,0),(9,8),(-9,8)],W('#4e6a4a')); c.line((-7,5),(7,5),GOLD[3]); rect(c,-2,7,4,2,GOLD); O['ammobox']=c
    c=C(40,60); planks(c,-16,0,32,24,WD,6,4); planks(c,-13,24,26,22,WD,6,7); [rect(c,-16,y,32,3,W(WD2)) for y in(0,21)]; [rect(c,-13,y,26,3,W(WD2)) for y in(24,43)]; c.line((-6,12),(6,12),RED[3]); O['tntcrate']=c
    return {k:fin(v) for k,v in O.items()}
def platforms():
    O={}
    for w in(64,96,144,208):
        c=Canvas(w+8,40,w/2+4,28); planks(c,-w/2,-8,w,10,WD,5,w); rect(c,-w/2-2,0,w+4,2.6,W(WD),.18)
        for x in range(int(-w/2)+8,int(w/2),44): c.poly([(x,-8),(x+4,-8),(x+4,-22),(x,-22)],W(WD2),bias=-.1)
        O[f'plat_wood_{w}']=(fin(c),28)
        for nm,r in(('red',REDR),('stone',STONE*1.15),('sand',SAND)):
            c=Canvas(w+8,48,w/2+4,38); R=np.random.RandomState(w); b=[(w/2-x,-8-22*abs(math.sin(math.pi*x/w))**.6*(.7+.5*R.rand())) for x in range(0,w+1,8)]; m=c._pmask([(-w/2,2),(w/2,2)]+b); c._put(m,.55+noise2(c.h,c.w,w,3,5)*.10+c.Y*.011+.25*(c.Y>-1)-.15*(np.abs(noise2(c.h,c.w,w+1,4,6))<.1),r); O[f'plat_{nm}_{w}']=(fin(c),38)
    c=Canvas(264,70,132,46); [rect(c,-130+k*9,-4,8,6,W(WD),.06*((k%3)-1)) for k in range(29)]
    for x in range(-128,129,2): c.px(x,26-10*math.cos(x/128*3.14)*-1-10,(150,116,76)); c.px(x,25-10*math.cos(x/128*3.14)*-1-10,(90,62,44))
    [c.line((x,2),(x,16+10*math.cos(x/128*3.14)),(110,80,56)) for x in range(-126,129,18)]; O['bridge']=(fin(c),46); return O
def critters():
    O={}; 
    def crow(f):
        c=C(24,20,8); r=ramp('#08070c','#16141e','#2a2836','#4a4a5e'); w=(8,3,-6,0)[f]; c.ellipse((0,0),5,2.6,r,-.1); c.ellipse((5,1.4),2,1.8,r); c.px(7.4,1,(220,160,60)); c.poly([(-2,1),(2,1),(-3,w),(-5,w*.7)],r); c.poly([(-5,0),(-9,-1),(-8,1)],r); return c.finish()
    for f in range(4): O[f'crow_{f}']=crow(f)
    def quad(body,leg,p,kind,f,n,down=False):
        big=kind=='deer'; c=C(76,70); r=W(body); LN=16 if big else 9; top=LN+8; ph=cyc(f,n); run=p=='run'; idle=p=='idle'
        if down: c.ellipse((0,6),16,6,r); c.capsule((14,7),(23,4),4,2.6,r); [c.capsule((x,4),(x+9,1),1.7,1.2,r,-.1) for x in(-12,-6,6)]; return fin(c)
        bob=math.sin(ph*2)*(2.4 if run else .5); 
        def lg(x,o,b): 
            a=0 if idle else math.cos(ph+o)*(13 if run else 5); l=0 if idle else max(0,math.sin(ph+o))*(7 if run else 3); k,ft=ik((x,top+bob),(x+a,1+l),LN*.62,LN*.62,-1 if x<0 else 1); c.capsule((x,top+bob),k,3 if big else 2.6,1.6,r,b); c.capsule(k,ft,1.6,1.1,r,b)
        lg(-11,1.6,-.15); lg(10,1.2,-.15); c.ellipse((0,top+2+bob),16,6.8 if big else 6,r); c.ellipse((0,top-1+bob),12,3.4,W('#d8c8a0') if big else r,edge=False)
        if big:
            g=p=='idle' and f in(2,3); nx,ny=(20,top-2) if g else (19,top+21+bob); c.capsule((12,top+4+bob),(nx,ny),4.4,2.8,r); c.capsule((nx,ny+1),(nx+7,ny-2),3,1.8,r); c.px(nx+2,ny+2,(16,8,10)); c.capsule((nx-2,ny+3),(nx-5,ny+6),1.2,.8,r)
            for s in(0,3): c.line((nx-1+s,ny+3),(nx-3+s*2,ny+13),BONE[2]); c.line((nx-2+s,ny+8),(nx+3+s,ny+11),BONE[3])
            c.capsule((-15,top+5+bob),(-18,top+2+bob),1.8,1.4,W('#ece0c8'))
        else:
            c.capsule((11,top+4+bob),(18,top+7+bob),5,3.8,r); c.capsule((19,top+7+bob),(26,top+4+bob-(f%2)*(p=='bite')),2.6,1.5,r); c.poly([(15,top+10+bob),(18,top+10+bob),(16,top+15+bob)],r); c.px(20,top+8+bob,(255,210,80)); c.capsule((-14,top+4+bob),(-26,top+(7 if run else 0)+bob),3,1.4,r)
            if p=='bite': c.line((21,top+2),(26,top+1),(240,230,220))
        lg(-13,0,.03); lg(12,2.8,.03); return fin(c)
    for k,b in(('deer','#a06c40'),('wolf','#6a6672')):
        for p,n in(('idle',4),('walk',6),('run',6),('bite',2)): 
            if k=='deer' and p=='bite': continue
            for f in range(n): O[f'{k}_{p}_{f}']=quad(b,0,p,k,f,n)
        O[f'{k}_dead_0']=quad(b,0,'x',k,0,1,True)
    for f in range(4):
        c=Canvas(26,26,13,13); R=np.random.RandomState(8); [c.line((11*math.cos(a+f*.4)*q,11*math.sin(a+f*.4)*q),(11*math.cos(a+f*.4+b)*q2,11*math.sin(a+f*.4+b)*q2),c0) for a,b,q,q2,c0 in[(R.uniform(0,6.28),R.uniform(.8,2.6),R.uniform(.5,1),R.uniform(.5,1),[(138,100,52),(184,148,76),(90,60,32)][R.randint(3)]) for _ in range(34)]]; O[f'tumble_{f}']=c.finish()
    return O
def fx():
    O={}; F=ramp('#c8401a','#f08a2a','#ffcc50','#fff2b0','#ffffff')
    for f,(l,w) in enumerate(((26,9),(34,12),(18,7))):
        c=Canvas(46,34,5,17); R=np.random.RandomState(f); pts=[]
        for k in range(14): a=k/14*6.283; q=(l if abs(a)<.3 or a>6 else w)*(1 if k%2==0 else .42)*R.uniform(.85,1.1); pts.append((q*math.cos(a)+3,q*math.sin(a)*.85))
        c.poly(pts,F,bias=-.05); c.poly([(x*.55+1,y*.5) for x,y in pts],F,bias=.35,edge=False); O[f'muzzle_{f}']=(c.finish(outline=None,inner=1),(5,17))
    for f in range(5):
        c=Canvas(36,36,18,18); R=np.random.RandomState(3); r=(4,8,11,13,14)[f]; S=ramp('#5e565e','#857c80','#aba29e','#d0c8be'); [c.ellipse((R.uniform(-1,1)*r*.7,R.uniform(-1,1)*r*.7),r*R.uniform(.3,.6)*(1-f*.1),r*R.uniform(.3,.6)*(1-f*.1),S,edge=False) for _ in range(8-f)]; O[f'puff_{f}']=(c.finish(outline=None,inner=1),(18,18))
    for f in range(7):
        c=Canvas(120,120,60,60); R=np.random.RandomState(f+20); r=(14,34,48,54,54,50,44)[f]; A=ramp('#3a2a2e','#5a4440','#7a6258') if f>3 else (F if f<2 else ramp('#4a1e18','#a83a18','#ee8428','#ffd060','#fff2b0'))
        [c.ellipse((q*r*math.cos(a)*.8,q*r*math.sin(a)*.8+f*2),r*.34*(1-.1*max(0,f-2)),r*.34*(1-.1*max(0,f-2)),A,edge=False,bias=.2*(1-q)) for q,a in[(R.rand()**.6,R.uniform(0,6.28)) for _ in range(26-f*2)]]; O[f'boom_{f}']=(c.finish(outline=None,inner=1),(60,60))
    def glow(n,p):
        y,x=np.mgrid[0:n,0:n]; d=np.hypot(x-n/2+.5,y-n/2+.5)/(n/2); v=np.clip(1-d,0,1)**p; st=np.floor(v*14+np.tile(BAYER,(n//4,n//4))*.9+.4)/14; a=np.full((n,n,4),255,np.uint8); a[...,3]=np.clip(st,0,1)*255; return Image.fromarray(a,'RGBA')
    O['glow']=(glow(128,1.5),(64,64)); O['glow_s']=(glow(32,1.3),(16,16))
    a=np.full((96,128,4),255,np.uint8); y,x=np.mgrid[0:96,0:128]; v=np.clip(1-np.abs(y-48)/(4+x*.34),0,1)*np.clip(1-x/128,0,1); a[...,3]=np.clip(np.floor(v*12+np.tile(BAYER,(24,32))*.8+.4)/12,0,1)*255; O['cone']=(Image.fromarray(a,'RGBA'),(0,48))
    c=Canvas(15,15,7.5,7.5); [c.line((-d*6,-e*6),(d*6,e*6),(255,255,240)) for d,e in((1,0),(0,1))]; c.ellipse((0,0),2,2,F,bias=.4); O['glint']=(c.finish(outline=None),(7.5,7.5))
    c=Canvas(7,5,3,2); c.capsule((-1.6,0),(1.6,0),1.1,1.1,GOLD); O['casing']=(c.finish(outline=None),(3,2))
    c=Canvas(20,8,10,4); c.poly([(-8,-1),(2,-1.5),(8,0),(2,1.5),(-8,1)],STEEL); rect(c,-8,-1.6,5,3.2,W(WD2)); O['knife']=(c.finish(),(10,4))
    c=Canvas(20,14,8,6); c.capsule((-5,0),(4,0),2.6,2.6,RED,edge=True); c.line((4,0),(8,4),(220,210,180)); c.px(9,5,(255,220,100)); O['dynamite']=(c.finish(),(8,6))
    c=Canvas(14,10,7,4); rect(c,-5,-3,10,6.6,W('#e8dcc0')); c.line((-3,0),(3,0),RED[3]); O['card']=(c.finish(),(7,4))
    for k,col in(('coin',GOLD),):
        c=Canvas(12,12,6,6); c.ellipse((0,0),4.6,4.6,col); c.line((0,-2),(0,2),col[1]); O['coin']=(c.finish(),(6,6))
    c=C(20,20); c.ellipse((0,6),7,6.4,W('#b08a54')); c.poly([(-3,11),(3,11),(4.4,15),(-4.4,15)],W('#b08a54')); c.line((-3,11.4),(3,11.4),LEATH[1]); c.px(0,6,GOLD[4]); O['moneybag']=(fin(c),None)
    c=Canvas(130,130,65,65); y,x=c.Y,c.X; m=np.hypot(x,y)<46; c._put(m,.86-np.hypot(x-10,y-10)/210,ramp('#e0802e','#f4a444','#fcc860','#ffe696','#fff8d0'),False); O['sun']=(c.finish(outline=None,inner=1),(65,65))
    c=Canvas(64,64,32,32); m=np.hypot(c.X,c.Y)<25; n=noise2(64,64,4,4,4); c._put(m,.8-np.hypot(c.X+6,c.Y-6)/110-.13*(n>.6),ramp('#6a7c9c','#94a8c0','#c0d0dc','#e6eef0','#ffffff'),False); O['moon']=(c.finish(outline=None,inner=1),(32,32)); return O
def all_props():
    P={k:(v,None) for k,v in furniture().items()}; a=lambda n,i:P.__setitem__(n,(i,None))
    a('barrel',barrel());a('crate',crate());a('crate_big',crate(42,'#86603e'));a('wagon',wagon());a('wagon_broken',wagon(True));a('watertower',watertower());a('windmill',windmill()); P['blades']=(blades(),(36,36))
    for k in range(3): a(f'cactus{k}',cactus(k)); a(f'rock{k}',rock((26,44,74)[k],(14,26,44)[k],k+3,REDR)); a(f'rockg{k}',rock((26,44,74)[k],(14,26,44)[k],k+9,STONE*1.4)); a(f'grass{k}',grass(k,ramp('#5a3a20','#8a6434','#b8934c','#dcc078'),10+k*3)); a(f'fern{k}',grass(k+5,ramp('#16301e','#2c5230','#4e7a3e','#7ea650'),12+k*4)); a(f'pine{k}',pinetree((96,132,176)[k],k+2)); a(f'deadtree{k}',deadtree(k+4,(70,96,120)[k]))
    a('bush',bush(3,ramp('#3a2c1a','#64502a','#8e7a3e','#b4a258','#d8cc80')));a('bushg',bush(5,ramp('#10241a','#1e402a','#36603a','#5a844a','#8cac60')))
    for f in range(4): a(f'fire_{f}',fire(f)); a(f'grave{f}',grave(f))
    a('coffin',coffin());a('coffin_open',coffin(True));a('poster',poster());a('signpost',signpost());a('lamp',lamp());a('lantern',lantern());a('chest',chest(0));a('chest_open',chest(1));a('tent',tent('#c8b48a'));a('tent_red',tent('#8a4434'))
    for k,(i,p) in platforms().items(): P[k]=(i,(i.width/2,p))
    for k,i in critters().items(): P[k]=(i,(i.width/2,13) if k.startswith('tumble') else (i.width/2,8) if k.startswith('crow') else None)
    P.update(fx()); return P
