"""Icons for the newer pages and pockets."""
from things import *
def icons():
    O={}; GREEN=M('#3f8a6a','metal',0,1,light=2); red=M('#b8281c','cloth',.12,.12); pap=M('#e8d8b0','plaster',.1,light=1.1)
    def n(name,f,**k): m=Model(); f(m); O['ic_'+name]=(bake(m,24,24,12,2,pitch=.10,l=(-.34,.62,.70),outline=1,amb=.22,**k),(24,24),2)
    def trophy(m): m.rod((0,8,0),(0,18,0),3,7,GOLD,ro=.5); m.tube((0,18,0),7.4,7.4,.8,GOLD); [m.part() and m.arc((e*7.4,14,0),3.2,.9,3.15,GOLD) for e in(-1,1)]; m.part(); m.rod((0,3,0),(0,8,0),1.6,1.4,GOLD); m.part(); m.box((0,1.8,0),(5.4,1.8,4),W(WD2,light=1.7),ro=.5); m.ball((0,13.4,6),(1.8,1.8,.8),red)
    n('trophy',trophy)
    def shovel(m): m.limb((-6,18,0),(2,8,0),1.2,1.2,W(WD)); m.part(); m.limb((-8.6,18.6,0),(-4.4,20.4,0),1.3,1.3,W(WD2,light=1.7)); m.part(); m.poly((4.6,4.6,0),[(-3.6,4),(3.6,4),(4,-1),(0,-5.4),(-4,-1)],.8,STEEL,rotz(.64),ro=.5); m.limb((2,8,.6),(4,5.4,.8),1.3,.7,STEEL)
    n('shovel',shovel)
    n('gold',lambda m:[(m.part(),m.box((x,y,z),(5.2,2.3,3),GOLD,ro=.8)) for x,y,z in((-5,3,2),(5.6,3,1),(.2,7.8,1.6),(.4,12.6,1))][:3])
    def deed(m): m.box((0,10.5,0),(8,9.4,.6),pap,rotz(-.08),ro=.3); m.part(); m.poly((0,10.4,1),[(-4.6,-1),(0,4.4),(4.6,-1)],.5,red,ro=.2); m.box((0,7.6,1),(3.2,2.4,.5),W(WD),ro=.2); m.box((0,6.8,1.5),(.9,1.5,.3),INK); [m.limb((-5,17-k*1.6,.8),(4.6-k*2,16.6-k*1.6,.8),.3,.3,INK) for k in range(2)]; m.part(); m.ball((5,3.6,1.6),(2.5,2.5,.8),red)
    n('deed',deed)
    def lock(m): m.box((0,7.6,0),(6.6,6,3.4),BRASS,ro=1.1); m.part(); m.arc((0,13.4,0),4.4,1.4,1.62,STEEL,rotz(0)); [m.limb((e*4.4,13.4,0),(e*4.4,11,0),1.4,1.4,STEEL) for e in(-1,1)]; m.part(); m.ball((0,8.6,3.6),(1.7,1.7,.7),INK); m.limb((0,8,3.6),(0,5,3.6),.9,1.2,INK)
    n('lock',lock)
    def compass(m): F=((1,0,0),(0,0,1),(0,-1,0)); m.tube((0,10,0),9,9,2,BRASS,F,ro=1); m.part(); m.tube((0,10,2),7.4,7.4,.5,pap,F); m.part(); m.poly((0,10,3),[(-1.5,0),(0,6.4),(1.5,0)],.4,red,rotz(-.6)); m.poly((0,10,3),[(-1.5,0),(1.5,0),(0,-6.4)],.4,STEEL,rotz(-.6)); m.ball((0,10,3.4),1.1,GOLD)
    n('compass',compass)
    def bag(m): c=M('#b8945a','cloth',.5,light=1.4); m.ball((0,7.6,0),(7.8,7,6),c); m.rod((0,12,0),(0,17,0),3,4.6,c,blend=2); m.part(); m.tube((0,14,0),3.2,3.2,.8,ROPE); m.part(); m.limb((-1.7,10,6),(1.7,10,6),.6,.6,INK); [m.arc((0,y,5.9),1.8,.5,1.7,INK,rotz(a)) for y,a in((9.3,1.57),(6.2,-1.57))]; m.limb((0,12.2,5.2),(0,3.6,5.2),.45,.45,INK)
    n('bag',bag)
    def train(m): bl=M('#39405a','metal',.05,.7,light=2); m.tube((2,10,0),4.6,4.6,7,bl,((0,1,0),(1,0,0),(0,0,-1)),ro=.6); m.part(); m.box((-7,11,0),(3.4,7,5),M('#a42c20','metal',.05,.5,light=1.8),ro=.6); m.part(); m.rod((6,14,0),(6,20,0),1.5,3.2,bl); m.part(); m.box((-6.6,18.4,0),(4.6,1,5.6),bl); [m.part() and (m.arc((x,4,4),2.8,1,3.15,BRASS),m.ball((x,4,4.6),1.2,BRASS)) for x in(-7,0,7)]; m.part(); m.ball((9.6,10,2),(1.4,2,2),LAMP)
    n('train',train)
    def horse(m): b=M('#7a4a2c','hide',.12,light=1.7); m.limb((-4,2,0),(-1,13,0),6,4.4,b); m.limb((-1,14,0),(7,10,0),4.2,2.4,b,blend=2); m.part(); [m.limb((-2+e,17,e*2),(-1.6+e,20.4,e*2.4),1.2,.3,b) for e in(0,1)]; m.part(); [m.ball((-5-k*.7,16-k*3,1),(2.4,2.6,2),M('#241a1c','hair',.4,light=2)) for k in range(5)]; m.ball((2,14.4,3.4),(.8,.8,.5),INK); m.ball((8.2,9.4,1.8),(.6,.6,.5),INK)
    n('horse',horse)
    def hour(m): [m.part() and m.tube((0,y,0),6.4,6.4,1.1,W(WD2,light=1.7)) for y in(2,19)]; m.part(); g=M('#a8c0c8','metal',0,1,light=1.5); m.rod((0,3,0),(0,10.4,0),5,1,g,ro=1); m.rod((0,10.4,0),(0,18,0),1,5,g,ro=1); m.part(); m.ball((0,5,2.6),(3.4,2.2,2.6),GOLD); [m.part() and m.limb((e*5.6,2,2),(e*5.6,19,2),.7,.7,BRASS) for e in(-1,1)]
    n('hour',hour)
    return O
