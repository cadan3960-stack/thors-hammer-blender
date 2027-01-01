"""Sculpted firearms, baked as tintable grey layers: m0-2 metal with each barrel, g grip and stock, e1-3 engraving, d leather wrap.
Coordinates are in 'gun units' (revolver barrel ~66 long); K converts them to model units so material detail has the right scale."""
from body import *
K=.25; IDB=3,37
GM=Mat('#80808c','metal',.03,.62,rim=.0,contrast=1.45,cool=(34,32,54),warm=(255,250,240),light=1.95,ck=.3,wk=.3,n=10)
GD=Mat('#484852','metal',.03,.7,rim=.0,contrast=1.4,cool=(30,28,48),warm=(255,250,240),light=1.8,ck=.3)
GB=Mat('#141216','none',0,0,0)
GW=Mat('#a8a8a8','wood',.13,.5,rim=0,contrast=1.3,cool=(44,40,60),warm=(255,252,244),light=1.5,ck=.25,wk=.2)
EN=Mat('#ffffff','engrave',.05,.6,rim=0,dark=.55,contrast=1.2,cool=(90,80,80)); LW=Mat('#a8a8a8','leather',.16,.25,rim=0,contrast=1.3,light=1.5,cool=(44,40,60)); BN=Mat('#f2ead8','none',0,.3,0,light=1.05)
v=lambda x,y,z=0:A_((x*K,y*K,z*K))
def P_(pts): return [(x*K,y*K) for x,y in pts]
def bar(m,x0,x1,y,r0,r1,mat,z=0,sq=0,**k): m.rod(v(x0,y,z),v(x1,y,z),r0*K,r1*K,mat,x=(0,1,0),sq=sq,ro=.06,**k)
def screw(m,x,y,z,r=1.5): m.ball(v(x,y,z),(r*K,r*K,.5*K),GM); m.box(v(x,y,z+.5),(r*K,.22*K,.2*K),GB,(nrm((1,.6,0)),nrm((-.6,1,0)),(0,0,1)),op=2)
REV=dict(
 frontier=dict(bl=66,br=4.6,cy=(12,9.6),rod=1,sq=0,grip='plow'),
 iron=dict(bl=58,br=6.4,cy=(15,12),lug=1,sq=2.5,grip='square',strap=1),
 ranger=dict(bl=80,br=4.9,cy=(13,10.4),lug=1,sq=0,grip='plow',rib=1),
 outlaw=dict(bl=84,br=5.8,cy=(16,12.6),lug=1,sq=2.5,grip='bird',rib=1,strap=1),
 antique=dict(bl=72,br=5.3,cy=(15,11.2),load=1,sq=3,grip='plow',cap=1))
def revolver(q,b,en=0,wrap=0):
    m=Model(); bl=q['bl']*(1,1.20,.70)[b]; br=q['br']; a,cr=q['cy']; top=7
    def gv(x): # barrel engraving follows the metal
        return EN
    m.part(); bar(m,22,22+bl,top,br*1.06,br*.94,GM,sq=q['sq']); bar(m,20,27,top,br*1.28,br*1.2,GM,sq=q['sq']); bar(m,22+bl-5,22+bl+3,top,br*.56,br*.56,GB,op=1)
    if b==1: bar(m,22+bl-9,22+bl,top,br*1.28,br*1.28,GM); [bar(m,22+bl-7.6+j*2.6,22+bl-6.8+j*2.6,top,br*1.4,br*1.4,GB,op=2,on=GM) for j in range(3)]
    if b==2:
        for j in range(3): m.ball(v(22+bl-6-j*6.5,top+br*.2,br),(1.5*K,1.5*K,2*K),GB,op=1)
    m.part(); m.poly(v(22+bl-5,top+br-.6),P_([(-4.5,0),(3,0),(3,5),(1.2,5.6)]),.9*K,GM,ro=.05)
    if q.get('rib'): m.part(); m.box(v(22+bl*.5-3,top+br+.5),((bl*.5-5)*K,1.1*K,1.5*K),GM,ro=.05); [m.box(v(26+j*3.2,top+br+1.7),(.5*K,.5*K,2*K),GD,op=2) for j in range(int((bl-12)/3.2))]
    if q.get('lug'): m.part(); bar(m,22,22+bl*.66,top-br-2.0,2.9,2.7,GM); m.ball(v(22+bl*.66,top-br-2.0),(2.2*K,2.7*K,2.6*K),GD)
    elif q.get('load'): m.part(); bar(m,20,20+bl*.60,top-br-2.3,1.7,1.5,GM); m.poly(v(26,top-br-3),P_([(-6,2),(10,2),(7,-3.5),(-3,-4)]),2.2*K,GM,ro=.15); m.ball(v(20+bl*.6,top-br-2),2.5*K,GD)
    else: m.part(); bar(m,22,22+bl*.58,top-br-1.3,2.0,1.9,GM,z=1.4); m.ball(v(22+bl*.58+.5,top-br-1.6,1.4),(1.6*K,2.5*K,2.2*K),GD)
    # frame: recoil shield, top strap, lower frame
    m.part(); m.poly(v(0,0),P_([(-13,12),(-5,13.6),(-4,-6.5),(22,-7.5),(25,-3),(25,3),(27,-9.5),(-12,-8)][:3]+[(-4,-9),(-13,-7),(-15.5,2)]),4.6*K,GM,ro=.3)
    m.ball(v(-5.5,4),(4.2*K,10.2*K,8.2*K),GM,blend=.25)
    m.box(v(8,top+cr*.72+.9 if not q.get('strap') else top+cr*.72+1.2),(16.5*K,(1.5 if not q.get('strap') else 2.1)*K,3.4*K),GM,ro=.12,blend=.1) if not q.get('load') else None
    m.box(v(8,-8.2),(18*K,2.4*K,4.0*K),GM,ro=.25,blend=.3); m.box(v(23.5,0),(2.6*K,10*K,4.2*K),GM,ro=.2,blend=.2)
    # cylinder
    m.part(); cy=3.6; x0,x1=8-a*.9,8+a*.9; bar(m,x0,x1,cy,cr,cr*.985,GM); m.part()
    for j in range(6):
        t=math.pi/2+j*math.pi/3+.52; yy,zz=cy+math.sin(t)*cr*1.06,math.cos(t)*cr*1.06
        m.limb(v(x0+a*.62,yy,zz),v(x1+4,yy,zz),2.5*K,2.7*K,GM,op=1,blend=.06)
        t+=.52; m.ball(v(x0+3.4,cy+math.sin(t)*cr,math.cos(t)*cr),(1.7*K,1.1*K,1.1*K),GB,op=1)
    bar(m,x0-1.8,x0-.2,cy,cr*.9,cr*.9,GB); bar(m,x1,x1+1.2,cy,cr*.5,cr*.5,GD)
    if q.get('cap'): [m.ball(v(x0-1.6,cy+math.sin(j*1.047)*cr*.62,math.cos(j*1.047)*cr*.62),(1.8*K,1.3*K,1.3*K),Mat('#d0b070','metal',0,.6,0) if 0 else GM) for j in range(6)]
    # hammer, trigger, guard
    m.part(); m.poly(v(-10,10),P_([(-3.2,-3),(3,-2),(3.4,3.6),(-1.5,5),(-4.4,11.5),(-9.5,12.2),(-8.6,9.4),(-5.2,6)]),1.5*K,GM,ro=.12); [m.box(v(-18.3+j*1.5,21.6-j*.4),(.3*K,.9*K,2*K),GD,op=2) for j in range(4)]
    m.part(); m.arc(v(3.5,-10.2),8.6*K,1.25*K,1.75,GM,((1,0,0),(0,-1,0),(0,0,-1)),sq=.92); m.part(); m.limb(v(3.4,-9),v(1.4,-15.5),1.2*K,.8*K,GM); m.limb(v(3.4,-9),v(5,-7),1.3*K,1.4*K,GM,blend=.1)
    m.part(); screw(m,-9,5,8.0 if 0 else 4.9); screw(m,17,-8.2,4.1); screw(m,-3,-7,4.6,1.3); m.part(); m.ball(v(-6.5,5.4,6.8),(3.2*K,4*K,1.9*K),GM,blend=.05)   # loading gate
    # grip
    m.part(); g=q['grip']
    if g=='bird': c=[(-13,5,6.0),(-13,-6,5.6),(-17,-17,6.2),(-25,-25,6.6)]
    elif g=='square': c=[(-13,5,6.3),(-12,-7,6.2),(-15,-19,7.0),(-20,-30,7.8)]
    else: c=[(-13,5,5.8),(-13,-7,5.7),(-17,-19,6.6),(-24,-30,7.8)]
    for (x,y,r),(x2,y2,r2) in zip(c,c[1:]): m.limb(v(x,y),v(x2,y2),r*K*.92,r2*K*.92,GW,blend=.5)
    m.box(v(-10,-6),(9*K,10*K,20*K),GW,op=2) if 0 else None
    m.limb(v(c[1][0]+1,c[1][1]-1,5.9),v(c[2][0],c[2][1]+3,6.2),.2*K,.2*K,GW); m.ball(v(c[1][0]-1.5,c[1][1]-4,5.5),(2.1*K,2.1*K,.9*K),GM); m.ball(v(c[1][0]-1.5,c[1][1]-4,6.2),(1.0*K,1.0*K,.6*K),GD)
    if g!='bird': x,y,r=c[-1]; d=nrm((c[-1][0]-c[-2][0],c[-1][1]-c[-2][1],0)); m.part(); m.ball(v(x,y)+d*K*3.4,(4.2*K,7.2*K,5.4*K),GM,(d,nrm((-d[1],d[0],0)),(0,0,1)),blend=.0)
    m.part(); 
    for (x,y,r),(x2,y2,r2) in zip(c[:2],c[1:3]): m.limb(v(x-r*.72,y-1),v(x2-r2*.80,y2-1),1.9*K,1.9*K,GM,blend=.2)    # backstrap
    if wrap: wrapping(m,[v(x,y) for x,y,_ in c[1:]],[r*K*1.02 for *_,r in c[1:]],v(c[-1][0]-2,c[-1][1]-3,5))
    if en: engraving(m,en,bl,top,br,v(-6,1),q,end=22+bl*.64)
    return m
def wrapping(m,pts,rs,ch):
    m.part(); d=pts[-1]-pts[0]
    for k in range(7):
        t=.02+k*.125; p=pts[0]+(pts[1]-pts[0])*min(1,t*2) if t<.5 else pts[1]+(pts[2]-pts[1])*(t*2-1); r=rs[0]+(rs[2]-rs[0])*t; n=nrm(d); m.part(); m.tube(p,r,r*1.02,.30,LW,basis(n+A_((.10*(-1)**k,.1,0)),(1,0,0)),ro=.2)
    m.part(); m.limb(pts[1],ch,.1,.1,LW); m.limb(ch,ch+A_((-.5,-1.7,.1)),.12,.12,LW); m.limb(ch+A_((-.5,-1.7,.1)),ch+A_((-.9,-3.3,.1)),.42,.16,BN)
def engraving(m,n,bl,top,br,c,q,x0=26,end=999):
    """Raised pale scrollwork: 1 vine, 2 rope and sunburst, 3 skulls and bones."""
    m.part(); z=br*.93*K; cyl=q.get('cy') if q else None
    L=min(x0+bl-16,end-8)
    if n==1:
        x=x0
        while x<L: 
            y=top*K; m.arc(v(x+3,top+.4)+A_((0,0,z)),.62,.13,2.2,EN,((1,0,0),(0,(-1)**int(x),0),(0,0,1))); m.ball(v(x+6.4,top)+A_((0,0,z)),(.3,.16,.12),EN); x+=7
        for k in range(3): m.arc(c+A_((.1,.55-k*.1,1.18)),.35+k*.42,.11,2.5,EN,((math.cos(k),math.sin(k),0),(-math.sin(k),math.cos(k),0),(0,0,1)))
    elif n==2:
        x=x0
        while x<L: m.limb(v(x,top-1.7)+A_((0,0,z)),v(x+3.4,top+1.9)+A_((0,0,z)),.15,.15,EN); m.limb(v(x,top+1.9)+A_((0,0,z)),v(x+3.4,top-1.7)+A_((0,0,z)),.12,.12,EN); x+=4.6
        for k in range(10): a=k*.628; m.limb(c+A_((math.cos(a)*.5,.4+math.sin(a)*.5,1.2)),c+A_((math.cos(a)*1.35,.4+math.sin(a)*1.35,1.2)),.15,.06,EN)
        m.ball(c+A_((0,.4,1.15)),(.4,.4,.2),EN)
    else:
        x=x0+2
        while x<L: 
            p=v(x,top)+A_((0,0,z)); m.limb(p-A_((.55,.3,0)),p+A_((.55,.3,0)),.11,.11,EN); m.limb(p-A_((.55,-.3,0)),p+A_((.55,-.3,0)),.11,.11,EN); m.ball(p+A_((0,.08,.05)),(.36,.4,.25),EN); [m.ball(p+A_((e*.15,.05,.25)),(.1,.12,.2),GB,op=2,on=EN) for e in(-1,1)]; x+=10
        p=c+A_((0,.5,1.1)); m.ball(p,(1.0,1.0,.35),EN); m.box(p-A_((0,.95,0)),(.5,.5,.28),EN,ro=.15,blend=.2); [m.ball(p+A_((e*.38,-.05,.35)),(.27,.3,.3),GB,op=2,on=EN) for e in(-1,1)]; m.ball(p+A_((0,-.5,.35)),(.12,.2,.3),GB,op=2,on=EN); [m.box(p+A_((e*.25,-1.15,.3)),(.05,.35,.3),GB,op=2,on=EN) for e in(-1,0,1)]
LONG=dict(
 double=dict(bl=92,br=4.3,kind='dbl',stock='full',fore=(20,52)), sawed=dict(bl=46,br=4.6,kind='dbl',stock='pistol',fore=(20,42)),
 heavy=dict(bl=98,br=5.9,kind='pump',stock='full',fore=(40,72)), hunting=dict(bl=100,br=3.5,kind='bolt',stock='full',fore=(16,66)),
 lever=dict(bl=88,br=3.8,kind='lever',stock='straight',fore=(18,52)), long=dict(bl=116,br=3.7,kind='bolt',stock='cheek',fore=(16,74),scope=1))
def longgun(q,b,en=0,wrap=0):
    m=Model(); bl=min(q['bl']*(1,1.12,.8)[b],130); br=q['br']; kd=q['kind']; top=6.5
    m.part(); zs=(br*.96,-br*.96) if kd=='dbl' else (0,)
    for z in zs: bar(m,14,14+bl,top,br*1.12,br*.96,GM,z=z,sq=2.5 if kd=='lever' else 0); bar(m,14+bl-5,14+bl+3,top,br*.64,br*.64,GB,z=z,op=1)
    if kd=='dbl': m.part(); m.box(v(14+bl*.5,top+br*.75),(bl*.5*K,.9*K,1.5*K),GM,ro=.05); bar(m,13,18,top,br*1.3,br*1.25,GM,z=zs[0])
    if b==1: bar(m,14+bl-9,14+bl,top,br*1.34,br*1.34,GM,z=zs[0]); [bar(m,14+bl-7.4+j*2.4,14+bl-6.7+j*2.4,top,br*1.5,br*1.5,GB,z=zs[0],op=2,on=GM) for j in range(3)]
    if b==2: bar(m,14+bl-5,14+bl,top,br*1.25,br*1.3,GM,z=zs[0])
    m.part(); m.limb(v(14+bl-4,top+br),v(14+bl-4,top+br+3.4),.9*K,.7*K,GM); m.ball(v(14+bl-4,top+br+4),1.3*K,GM)
    if kd in('lever','pump'):
        m.part(); bar(m,16,12+bl*.86,top-br-3.0,3.1,3.0,GM); m.ball(v(12+bl*.86,top-br-3),(1.6*K,3*K,3*K),GD)
        for x in((.52,.84) if kd=='lever' else (.80,)): m.part(); m.box(v(12+bl*x,top-3.2),(1.7*K,(br+4.6)*K,4.3*K),GM,ro=.25)
    # receiver
    m.part(); rx=v(1,2.6); h=7.6 if kd!='bolt' else 5.2
    m.box(rx,(18*K,h*K,(6.8 if kd=='dbl' else 4.9)*K),GM,ro=.45); m.box(v(-13,0),(6*K,5*K,4.2*K),GM,(nrm((1,.22,0)),nrm((-.22,1,0)),(0,0,1)),ro=.4,blend=.5)
    zf=(6.8 if kd=='dbl' else 4.9)
    m.part(); screw(m,-8,4,zf); screw(m,11,-.5,zf); m.poly(v(1,2.4,zf-.2),P_([(-11,-3.6),(7,-4),(12,0),(7,4),(-11,3.6),(-14,0)]),.5*K,GM,ro=.06)
    if kd=='lever': m.part(); m.box(v(7,5.4,zf),(5.5*K,1.9*K,.5*K),GB,op=1); m.box(v(6,5.2,zf-.9),(4.6*K,1.6*K,.4*K),GD); m.poly(v(-13,10),P_([(-2,-4),(3,-3),(2.4,3),(-1,4.4),(-5,8.6),(-8.6,8.2),(-6,5)]),1.3*K,GM,ro=.1)
    if kd=='pump': m.part(); m.box(v(7,5,zf),(6.5*K,2.5*K,.6*K),GB,op=1); m.box(v(6,5,zf-.9),(6*K,2.2*K,.4*K),GD); bar(m,18,42,top-br-3.0,1.3,1.3,GD,z=3.8)
    if kd=='dbl':
        for z in(1,-1): m.part(); m.poly(v(-13,9.5,z*3.2),P_([(-3,-4),(3,-3),(3,2.5),(-.5,4.5),(-4,9.6),(-8.4,10),(-7.4,7.4),(-4.4,4)]),1.4*K,GM,ro=.1)
        m.part(); m.limb(v(-6,10.4),v(3,10.8),1.2*K,.9*K,GM)
    if kd=='bolt':
        m.part(); bar(m,-16,10,8.6,2.9,2.9,GM); bar(m,-20,-15,8.6,3.5,2.9,GD); m.part(); m.limb(v(-9,8.6,2.5),v(-11.5,2.6,7.5),1.2*K,1.0*K,GM); m.ball(v(-12,1.4,8.2),2.5*K,GM); m.box(v(3,8.6,3),(5*K,1.6*K,.6*K),GB,op=1)
    # lever or guard, trigger
    m.part()
    if kd=='lever': m.arc(v(-9.5,-8.8),8.4*K,1.25*K,3.1,GM,((1,0,0),(0,-1,0),(0,0,-1)),sq=.74); m.arc(v(4,-7.8),5.6*K,1.15*K,1.9,GM,((1,0,0),(0,-1,0),(0,0,-1))); m.limb(v(8,-5),v(14,-3.6),1.3*K,1.3*K,GM,blend=.1)
    else: m.arc(v(0,-6.0),8.2*K,1.15*K,1.7,GM,((1,0,0),(0,-1,0),(0,0,-1)),sq=.86)
    m.part(); tx=4 if kd=='lever' else 0
    for d in((0,4) if kd=='dbl' else (0,)): m.limb(v(tx+d,-4),v(tx+d-2,-11),1.1*K,.7*K,GM)
    if q.get('scope'):
        m.part(); bar(m,-18,38,17.4,3.0,3.0,GM); m.part(); bar(m,27,42,17.4,3.4,5.2,GM); bar(m,38,44,17.4,4.2,4.2,GB,op=1); bar(m,-23,-12,17.4,4.6,3.6,GM); m.part(); m.limb(v(8,17.4),v(8,23),2.4*K,2.2*K,GD); m.limb(v(8,17.4),v(8,17.4,6.5),2.3*K,2.2*K,GD)
        for x in(-4,21): m.part(); m.box(v(x,13),(2.0*K,4.4*K,2.6*K),GM,ro=.1); bar(m,x-2.2,x+2.2,17.4,3.9,3.9,GM)
    # wood
    m.part(); s=q['stock']
    if s=='pistol': 
        for (x,y,r),(x2,y2,r2) in zip([(-14,2,5.6),(-17,-7,5.6),(-23,-16,6.4)],[(-17,-7,5.6),(-23,-16,6.4),(-27,-20,6.6)]): m.limb(v(x,y),v(x2,y2),r*K,r2*K,GW,blend=.5)
        m.part(); m.ball(v(-28.5,-21.5),(2.5*K,6.6*K,5*K),GM,basis(nrm((.7,-.72,0))))
    else:
        dr=0 if s=='straight' else 1; pts=[(-15,1,5.3,4.4),(-25,-3-dr,5.0,4.2),(-40,-5,7.8,4.6),(-62,-8,11.4,5.0)]
        for (x,y,r,z),(x2,y2,r2,z2) in zip(pts,pts[1:]): m.rod(v(x,y),v(x2,y2),(r*K,z*K),(r2*K,z2*K),GW,x=(0,1,0),ro=.3,blend=.55)
        for (x,y,r,z) in pts[1:3]: m.ball(v(x,y),(r*K*1.02,r*K*1.02,z*K*1.02),GW,blend=.5)
        if s=='cheek': m.rod(v(-36,4),v(-56,3.4),(3*K,4.2*K),(3*K,4.2*K),GW,x=(0,1,0),ro=.5,blend=.5)
        m.part(); m.box(v(-63.4,-8.2),(1.6*K,11.6*K,4.8*K),GM,(nrm((1,.14,0)),nrm((-.14,1,0)),(0,0,1)),ro=.25); m.part(); m.ball(v(-46,-15.5,0),(1.3*K,1.3*K,1*K),GD); m.ball(v(-44,-6,4.5),(1.8*K,1.8*K,.8*K),GM)
    m.part(); f0,f1=q['fore']; f1=min(f1,14+bl*.7)
    if kd=='pump':
        m.rod(v(f0,top-br-3.2),v(f1,top-br-3.2),(5.4*K,5.2*K),(5.4*K,5.2*K),GW,x=(0,1,0),ro=.4); [m.arc(v(x,top-br-3.2),5.4*K,.22,3.14,GW,((0,1,0),(0,0,1),(1,0,0)),op=1) for x in range(int(f0)+4,int(f1)-2,4)]
    else:
        lo=top-br-(3.4 if kd!='lever' else 3.0); m.rod(v(f0,lo),v(f1,lo+.9),(4.4*K,(7 if kd=='dbl' else 4.9)*K),(3.1*K,(5.4 if kd=='dbl' else 3.9)*K),GW,x=(0,1,0),ro=.4); m.part(); m.ball(v(f1,lo+.9),(1.7*K,3.5*K,(5.8 if kd=='dbl' else 4.2)*K),GM)
        for j in range(5): m.limb(v(f0+7+j*3.4,lo-2,4.3 if kd!='dbl' else 6.6),v(f0+10+j*3.4,lo+1.5,4.6 if kd!='dbl' else 6.9),.09,.09,GW,op=1)
    if wrap:
        if s=='pistol': wrapping(m,[v(-16,-5),v(-20,-12),v(-25,-18)],[5.7*K,6.2*K,6.5*K],v(-28,-20,5))
        else:
            for k in range(7): x=-31-k*2.5; r=(5.9+k*.62)*K; m.part(); m.tube(v(x,-3.8-k*.35),(r,4.9*K),(r*1.01,4.9*K),.30,LW,basis((1,.12*(-1)**k,0),(0,1,0)),ro=.18)
            m.part(); ch=v(-38,-13,4); m.limb(ch,ch+A_((-.2,-1.5,0)),.1,.1,LW); m.limb(ch+A_((-.2,-1.5,0)),ch+A_((-.4,-3.0,0)),.4,.15,BN)
    if en: q2=dict(cy=None); engraving(m,en,bl*.62 if kd!='dbl' else bl*.8,top,br+(br*1.0 if kd=='dbl' else 0),v(0,1.6),q2,end=14+bl*.74,x0=(f1+4 if kd in('dbl','bolt','lever') else 18)); 
    return m
ALL={**{k:('r',q) for k,q in REV.items()},**{k:('l',q) for k,q in LONG.items()}}
def build(n,b=0,en=0,wrap=0): t,q=ALL[n]; return (revolver if t=='r' else longgun)(q,b,en,wrap)
# canvas in gun units: pivot (68,38) of 224 x 74
CW,CH,CX,CY=226,76,70,40
def shot(m,ppg,ids=True,**k):
    """ppg: pixels per gun unit."""
    q=dict(l=(.18,.74,.64),rimk=0,ink=(14,9,16),outline=1,amb=.10,key=.56,fill=.10,pitch=.06,edge=.5); q.update(k); return bake(m,CW*K,CH*K,CX*K,CY*K,ppu=ppg/K,ids=ids,**q)
def layers(n,ppg,ss=3,outline=1):
    """{layer: image}. Metal layers keep the outline so grips and stocks can be tinted on their own."""
    o={}
    def pick(im,I,m,mats):
        a=np.array(im); k=np.isin(I,[m.mi[id(x)] for x in mats if id(x) in m.mi]); a[~k]=0; return Image.fromarray(a)
    for b in range(3):
        m=build(n,b); im,I=shot(m,ppg,ss=ss,outline=outline); w=np.array(im); w[np.isin(I,[m.mi[id(GW)]])]=0; o[f'm{b}']=Image.fromarray(w)
        if b==0: o['g']=pick(im,I,m,[GW])
    for e in(1,2,3): m=build(n,0,e); im,I=shot(m,ppg,ss=ss,outline=0); o[f'e{e}']=pick(im,I,m,[EN])
    m=build(n,0,0,1); im,I=shot(m,ppg,ss=ss,outline=outline); w=np.array(im); k=np.isin(I,[m.mi[id(LW)],m.mi[id(BN)]]); nb=np.zeros_like(k); nb[1:]|=k[:-1]; nb[:-1]|=k[1:]; nb[:,1:]|=k[:,:-1]; nb[:,:-1]|=k[:,1:]; nb&=(I<0)&(w[...,3]>0); w[~(k|nb)]=0; o['d']=Image.fromarray(w); return o
