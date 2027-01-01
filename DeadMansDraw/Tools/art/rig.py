"""Procedural character rig: a pose (joint targets) + a look (costume) -> one pixel-art frame, facing right."""
import math, copy
import numpy as np
from raster import *

SKIN=ramp('#4a2420','#7d4430','#b36b46','#d9976a','#f0bd8c')
SKIN_D=ramp('#26130f','#4a281c','#70402a','#94603e','#b98056')
SKIN_P=ramp('#463c48','#7c6c74','#ac9c9c','#cfc4bd','#ece6da')
STEEL=ramp('#23222e','#474a58','#757c88','#aab2b8','#e6ebe6')
LEATH=ramp('#1a0d10','#351b17','#552d1e','#77452a','#a26c3e')
RED=ramp('#3a0812','#6e0f18','#a51a1e','#d0332a','#ee6247')
GOLD=ramp('#4a2810','#8a5416','#c98a22','#f0c04a','#fff0a0')
BONE=ramp('#54402f','#8f7455','#c4a87c','#e6d3a6','#fbf1d4')

DEF=dict(h=1.0,bulk=1.0,skin=SKIN,hat='cowboy',hatc=autoramp('#3b2f38'),band=RED,coat='duster',coatc=autoramp('#3a3038'),
 lining=autoramp('#4a1c22'),shirt=autoramp('#7a6a5a'),vest=autoramp('#4a3a34'),pants=autoramp('#3a2e30'),boots=LEATH,glove=LEATH,
 mask=None,neck=None,beard=None,beardc=autoramp('#4a3226'),hair=None,badge=False,belt=True,holster=True,armor=0,extra=(),rim=(255,178,112),brim=12)

def ik(hip,foot,a,b,bend):
    dx,dy=foot[0]-hip[0],foot[1]-hip[1]; d=min(math.hypot(dx,dy),a+b-.01); d=max(d,abs(a-b)+.01)
    base=math.atan2(dy,dx); c=(a*a+d*d-b*b)/(2*a*d); k=base+bend*math.acos(max(-1,min(1,c)))
    knee=(hip[0]+a*math.cos(k),hip[1]+a*math.sin(k))
    base2=math.atan2(hip[1]-foot[1],hip[0]-foot[0])
    ft=(hip[0]+d*math.cos(base),hip[1]+d*math.sin(base))
    return knee,ft

P0=dict(hip=(0,30.3),lean=0,ff=(4,0),bf=(-4,0),ffa=0,bfa=0,fa=(-100,20),ba=(-85,25),head=0,swing=(0,0),rot=0,pivot=(0,0),arms=True,
        breath=0,holstered=True,blink=False,crouch=0,hatoff=None,down=False)

def draw(look,pose,size=(136,120),origin=(72,24),outline=True):
    L=dict(DEF);L.update(look);P=dict(P0);P.update(pose)
    H=L['h'];B=L['bulk'];c=Canvas(*size,*origin)
    pr,pv=math.radians(P['rot']),P['pivot']
    def R(p):
        x,y=p[0]-pv[0],p[1]-pv[1]; 
        return (pv[0]+x*math.cos(pr)-y*math.sin(pr),pv[1]+x*math.sin(pr)+y*math.cos(pr))
    def S(p): return R((p[0]*(.55+.45*H),p[1]*H))
    hipx,hipy=P['hip']; le=math.radians(P['lean'])
    def T(u,v): # torso space: u across (+front), v up from hip
        v=v+P['breath']*(v/20); return (hipx+u*math.cos(le)+v*math.sin(le), hipy-u*math.sin(le)+v*math.cos(le))
    TS=lambda u,v:S(T(u,v))
    coat=L['coat']; sw1,sw2=P['swing']
    hemY=max(6.5 if coat in('duster','tail') else 2, 0)
    # ---- coat back panel
    def hem(u,v,sw):  # cloth point hanging from the torso base, pushed by swing
        return S((hipx+u*B+sw, v))
    if coat in('duster','tail'):
        long=hemY+ (0 if coat=='duster' else 5)
        c.poly([TS(-7.5*B,14),TS(6*B,14),hem(6.5,long+2,sw1*.5),hem(0,long-1,sw2*.9),hem(-10,long,sw2)],L['lining'],bias=-.16,folds=(1.1,.10,0))
    # ---- far arm
    def arm(sh,angs,rmp,bias,r=2.7):
        a=math.radians(angs[0])+le*-0.3; e=(sh[0]+9.5*math.cos(a),sh[1]+9.5*math.sin(a))
        f=a+math.radians(angs[1]); h=(e[0]+9*math.cos(f),e[1]+9*math.sin(f))
        c.capsule(S(sh),S(e),r*B,(r-.3)*B,rmp,bias); c.capsule(S(e),S(h),(r-.3)*B,(r-.7)*B,rmp,bias)
        c.capsule(S(h),S((h[0]+1.6*math.cos(f),h[1]+1.6*math.sin(f))),2.0,1.7,L['glove'] if L['glove'] is not None else L['skin'],bias)
    sleeve=L['coatc'] if coat in('duster','tail','jacket','dress','shawl') else L['shirt']
    if P['arms'] : arm(T(-2.5*B,17),P['ba'],sleeve,-.16)
    # ---- legs
    def leg(f,fa,hx,bias):
        hp=(hipx+hx,hipy); k,ft=ik(hp,(f[0],f[1]+4),13.5,13.5,1)
        c.capsule(S(hp),S(k),3.9*B,3.2*B,L['pants'],bias); c.capsule(S(k),S(ft),3.1*B,2.4,L['pants'],bias)
        top=(ft[0]+(k[0]-ft[0])*.55,ft[1]+(k[1]-ft[1])*.55)
        c.capsule(S(top),S(ft),3.1,2.7,L['boots'],bias)
        a=math.radians(fa); g=lambda x,y:S((ft[0]+x*math.cos(a)-y*math.sin(a),ft[1]+x*math.sin(a)+y*math.cos(a)))
        c.poly([g(-3,1),g(2.4,1.4),g(6.6,-1.6),g(7,-4),g(-3,-4)],L['boots'],bias,ny=.5)
        c.line(g(-3,-3.6),g(6,-3.6),L['boots'][0])
    if coat!='dress':
        leg(P['bf'],P['bfa'],-1.8*B,-.14); leg(P['ff'],P['ffa'],1.8*B,.02)
    else:
        b=P['ff'][0]*.5; f=P['bf'][0]*.5
        c.poly([S((P['ff'][0]-3,0)),S((P['ff'][0]+5,0)),S((P['ff'][0]+3,5)),S((P['ff'][0]-3,5))],L['boots'])
        c.poly([TS(-5*B,3),TS(5*B,3),hem(8.5,12,sw1*.4),hem(11+max(b,0),1,sw1*.6),hem(0,0,sw2*.5),hem(-12+min(f,0),1,sw2)],L['coatc'],folds=(.95,.16,sw2*.3))
    # ---- torso
    if coat=='apron': c.poly([TS(-6*B,0),TS(6.2*B,0),TS(7*B,10),TS(6*B,20),TS(-6*B,20),TS(-7*B,10)],L['shirt'])
    else: c.poly([TS(-5.6*B,-1),TS(5.8*B,-1),TS(6.9*B,9),TS(6.2*B,19),TS(2,21),TS(-5.6*B,20),TS(-6.8*B,10)],L['vest'] if coat not in('dress','shirt') else (L['coatc'] if coat=='dress' else L['shirt']))
    if coat not in('dress','shirt','apron'):
        c.poly([TS(1.2,21),TS(5.2,20),TS(4.8,11),TS(3.2,10)],L['shirt'],edge=False)
        for v in(4,7): c.px(*TS(3.6,v),L['band'][3] if L['band'] is not None else GOLD[3])
    if coat=='apron':
        c.poly([TS(-1,18),TS(5.6*B,18),TS(6.8*B,8),TS(6.6*B,0),hem(6.5,13,sw1*.4),hem(-4,13,sw2*.4),TS(-3,4)],L['coatc'],bias=.05,folds=(.9,.06,0))
    if coat=='dress': c.poly([TS(1,21),TS(4.5,20),TS(5,13),TS(3,13)],L['shirt'],edge=False)
    if L['armor']:
        c.poly([TS(-5*B,3),TS(6.4*B,2),TS(8*B,10),TS(7*B,18),TS(1,20),TS(-5*B,18)],STEEL,bias=-.08,cyl=.95)
        for u,v in((5.5,5),(6.2,15),(-3,5),(-3,15),(1,17),(1,4)): c.px(*TS(u*B,v),STEEL[4]); c.px(*TS(u*B+.9,v-1),STEEL[0])
        c.line(TS(-4*B,10),TS(7*B,10),STEEL[1])
    if L['belt'] and coat!='dress':
        c.poly([TS(-5.9*B,-1.6),TS(6.1*B,-1.6),TS(6.1*B,1.2),TS(-5.9*B,1.2)],LEATH,bias=.08,ny=.3)
        for u in range(-4,5,2): c.px(*TS(u*B,-.3),GOLD[2])
        c.px(*TS(4.2*B,-.3),GOLD[4]);c.px(*TS(5*B,-.3),GOLD[3])
    # ---- coat front
    if coat in('duster','tail'):
        long=hemY+(0 if coat=='duster' else 5)
        c.poly([TS(-7*B,19.5),TS(-1,21.5),TS(1.2,18),TS(-.6*B,8),TS(-1.2*B,-2),hem(-1.0,long+1,sw1*.55),hem(-10.5,long+.5,sw2),TS(-7.3*B,3)],L['coatc'],folds=(.85,.11,sw2*.35))
        c.poly([TS(5.2*B,19.5),TS(7*B,18),TS(7.6*B,8),TS(7.2*B,-2),hem(8.6,long+2.5,sw1*.7),hem(5.6,long+3,sw1*.55),TS(5.4*B,2)],L['coatc'],bias=-.05,folds=(.9,.08,1))
        c.poly([TS(-2.5,21.5),TS(1.6,20.5),TS(2.0,15),TS(-.4,16)],L['coatc'],bias=.16)
    elif coat=='jacket':
        c.poly([TS(-7*B,20),TS(0,21.5),TS(1.6,17),TS(.2,-3),TS(-7.4*B,-3)],L['coatc'],folds=(.8,.07,0))
        c.poly([TS(4.8*B,20),TS(7*B,18),TS(7.5*B,8),TS(7*B,-3),TS(5*B,-2)],L['coatc'],bias=-.05)
    elif coat=='poncho':
        c.poly([TS(-3,22),TS(4,22),TS(9*B,10),TS(10*B+sw1*.2,-1),TS(0,-5),TS(-10*B+sw2*.4,-2),TS(-8*B,11)],L['coatc'],folds=(.8,.12,0))
        for v in(1,3.4): c.line(TS(-9*B,v),TS(9*B,v),L['band'][3])
    elif coat=='shawl':
        c.poly([TS(-7*B,20),TS(0,22),TS(6.5*B,19),TS(7.2*B,11),TS(1,8),TS(-8*B,9)],L['lining'],bias=.1,folds=(.9,.1,0))
    if L['badge']:
        b=TS(4.2*B,14.5)
        for dx,dy in((0,0),(1,0),(-1,0),(0,1),(0,-1),(1,-2),(-1,-2)): c.px(b[0]+dx,b[1]+dy,GOLD[3])
        c.px(b[0],b[1],GOLD[4])
    if 'bandolier' in L['extra']:
        for i in range(9):
            q=TS(-5*B+i*1.25*B,18-i*1.9); c.px(*q,LEATH[2]);c.px(q[0],q[1]-1,LEATH[1]); 
            if i%2==0: c.px(q[0],q[1]+1,GOLD[3])
    if L['holster'] and coat!='dress':
        q=T(-.5*B,-1); c.poly([S((q[0]-2,q[1]+1)),S((q[0]+2.4,q[1]+1)),S((q[0]+1.6,q[1]-9)),S((q[0]-1.2,q[1]-9))],LEATH,bias=.1)
        if P['holstered']:
            g=(q[0]-.5,q[1]+1); c.capsule(S(g),S((g[0]-2.2,g[1]+3.4)),1.3,1.5,LEATH,bias=.25); c.px(*S((g[0]+.6,g[1]+.7)),STEEL[4]);c.px(*S((g[0]-.6,g[1]+1)),STEEL[3])
    # ---- head
    ha=le*.35+math.radians(P['head']); hc=T(1.2,26.5); 
    def HD(u,v): return S((hc[0]+u*math.cos(ha)+v*math.sin(ha),hc[1]-u*math.sin(ha)+v*math.cos(ha)))
    sk=L['skin']
    if L['hair'] is not None and 'long' in L['extra']:
        c.poly([HD(-5,4),HD(1,5),HD(-1.5,-3),HD(-3,-10),HD(-7+sw2*.2,-9)],L['hair'],folds=(1.1,.12,0))
    c.capsule(TS(.6,20),S((hc[0]-.3,hc[1]-3)),2.6,2.5,sk,-.15)
    c.poly([HD(-4.4,4),HD(4,4.4),HD(4.6,1),HD(5.4,-.6),HD(4.5,-1.5),HD(4.2,-4),HD(1.8,-5.4),HD(-2,-4.4),HD(-4.3,-1)],sk,cyl=.9,ny=.1)
    if L['hair'] is not None:
        c.poly([HD(-5,5),HD(.5,5.2),HD(-.6,2),HD(-1.8,.5),HD(-2.4,-3),HD(-5,-2.5)],L['hair'],bias=-.02)
        if L['hat']=='none': c.poly([HD(-5.2,2),HD(-5,6),HD(-1,7.6),HD(3.4,6.8),HD(5,4),HD(1,3.6),HD(-2,2)],L['hair'],ny=.5)
        if 'bun' in L['extra']: c.ellipse(HD(-5.4,4.4),2.8,2.6,L['hair'])
    # eyes/brow in hat shadow
    sh=sk[0]*.75
    if L['hat']!='none': 
        for u in np.arange(-1.5,4.6,.5): c.px(*HD(u,2.8),sk[1])
    if not P['blink']:
        c.px(*HD(3.1,1.2),(242,236,214)); c.px(*HD(2.2,1.2),sh)
        if 'glow' in L['extra']: c.px(*HD(3.1,1.2),(150,230,220))
    else: c.px(*HD(3.1,1.0),sh);c.px(*HD(2.2,1.0),sh)
    c.px(*HD(2.4,2.1),sh);c.px(*HD(3.4,2.1),sh)
    if L['beard']=='full': c.poly([HD(-2.2,-.5),HD(1.5,-1.4),HD(4.8,-1.6),HD(4.8,-5),HD(2.6,-8.4),HD(-.6,-7),HD(-2.8,-3)],L['beardc'],folds=(1.4,.1,0))
    elif L['beard']=='must': c.poly([HD(1.4,-1.2),HD(5.4,-1.2),HD(5.4,-3.4),HD(4.2,-2.6),HD(2.2,-2.7),HD(1.2,-4)],L['beardc'],bias=.05)
    elif L['beard']=='goatee': c.poly([HD(2,-3.6),HD(4.6,-3.6),HD(4,-7.4),HD(2.6,-7)],L['beardc']); c.line(HD(2.6,-1.9),HD(4.8,-1.9),L['beardc'][1])
    elif L['beard']=='stubble':
        for u,v in((0,-3),(1,-4),(2,-4),(3,-4),(4,-3),(2,-3),(-1,-2),(1,-3)): c.px(*HD(u,v),sk[1])
    elif L['mask'] is None: c.px(*HD(3.4,-2.4),sk[0]); c.px(*HD(4.2,-2.4),sk[1])
    if 'glasses' in L['extra']:
        for d in(2,3,4): c.px(*HD(d,1.2),(190,220,220))
        c.line(HD(-2,1.6),HD(1.4,1.6),GOLD[2])
    if 'patch' in L['extra']: c.px(*HD(3.1,1.2),(14,8,10));c.px(*HD(2.2,1.2),(14,8,10));c.px(*HD(3,.3),(14,8,10));c.line(HD(1.8,2.2),HD(-4,3.4),(14,8,10))
    if 'scar' in L['extra']: c.line(HD(1.6,.6),HD(2.8,-3),(214,120,100))
    if 'helm' in L['extra']:
        c.poly([HD(-5,3),HD(5.4,3),HD(5.8,-1),HD(5,-5.6),HD(1,-6.4),HD(-4.6,-4)],STEEL,cyl=.95); c.line(HD(1,1),HD(5.4,1),(10,8,14)); c.px(*HD(3.4,1),(255,150,70)); c.px(*HD(4.4,1),(255,190,90))
        for v in(-2,-4): c.px(*HD(3,v),STEEL[0]);c.px(*HD(4.6,v),STEEL[0])
    if L['mask'] is not None: # bandana over the lower face
        c.poly([HD(-4.6,-.6),HD(0,-.2),HD(5.6,.2),HD(5.2,-4),HD(2.6,-7.6),HD(-1,-6),HD(-4,-4)],L['mask'],folds=(1.2,.12,0))
        c.poly([HD(-4.4,-.6),HD(-3.4,-3.4),HD(-8-sw2*-.25,-5),HD(-7+sw2*.2,-2.4)],L['mask'],bias=-.08)
    if L['neck'] is not None:
        c.poly([TS(-3.5,22.5),TS(4.6,22.2),TS(5.4,19.6),TS(3.2,15.6),TS(0,18.8),TS(-4,19.6)],L['neck'],bias=.05,folds=(1.2,.1,0))
        c.poly([TS(-3.4,21.6),TS(-7+sw2*.3,18.6),TS(-8+sw2*.35,21.2)],L['neck'],bias=-.05)
    # ---- hat
    hx=L['hat'];hr=L['hatc']
    if P['hatoff']: 
        ho=P['hatoff']; HB=HD; HD=lambda u,v:S((ho[0]+u*math.cos(ho[2])-v*math.sin(ho[2]),ho[1]+u*math.sin(ho[2])+v*math.cos(ho[2])))
    b=L['brim']
    if hx=='cowboy':
        c.poly([HD(-5.6,4),HD(5.6,4),HD(5,9),HD(3.6,12.2),HD(1.4,11.2),HD(-1.5,12.6),HD(-4.6,11),HD(-5.4,8)],hr,ny=.35,folds=(.7,.05,0))
        c.line(HD(.2,11),HD(1,8),hr[0])
        c.poly([HD(-5.9,4),HD(5.9,4),HD(5.6,6.2),HD(-5.7,6.2)],L['band'] if L['band'] is not None else LEATH,ny=.1)
        c.poly([HD(-b,5.8),HD(-b+2.5,4),HD(-4,2.9),HD(4,2.9),HD(b-2.5,3.9),HD(b,5.4),HD(b-2,5.5),HD(5,4.6),HD(-5,4.7),HD(-b+2,6.4)],hr,bias=.06,ny=.55)
        if 'notch' in L['extra']: c.px(*HD(3.5,8.8),(12,6,10)); c.px(*HD(4.3,8.8),(12,6,10)); c.px(*HD(-b+3,5),(12,6,10))
    elif hx=='flat':
        c.poly([HD(-5.4,4),HD(5.4,4),HD(5.2,9.4),HD(-5.2,9.4)],hr,ny=.3); c.poly([HD(-5.6,4),HD(5.6,4),HD(5.5,5.8),HD(-5.5,5.8)],L['band'],ny=.1)
        c.poly([HD(-b,4.6),HD(-b+1,3.2),HD(b-1,3.2),HD(b,4.6),HD(b-1,5),HD(-b+1,5)],hr,bias=.08,ny=.5)
    elif hx=='bowler':
        c.ellipse(HD(0,5),5.6,6.2,hr); c.poly([HD(-5.6,4),HD(5.6,4),HD(5.6,5.6),HD(-5.6,5.6)],L['band']); c.poly([HD(-8,5),HD(-7,3.2),HD(7,3.2),HD(8,5),HD(6,4.4),HD(-6,4.4)],hr,bias=.08,ny=.5)
    elif hx=='top':
        c.poly([HD(-5.2,4),HD(5.2,4),HD(5.8,17),HD(-5.8,17)],hr,cyl=.95,ny=.1); c.poly([HD(-5.3,4),HD(5.3,4),HD(5.4,7),HD(-5.4,7)],L['band'])
        c.poly([HD(-9.5,5.4),HD(-8,3.2),HD(8,3.2),HD(9.5,5.4),HD(7,4.8),HD(-7,4.8)],hr,bias=.08,ny=.5); c.poly([HD(-6,16.2),HD(6,16.2),HD(5.6,17.8),HD(-5.6,17.8)],hr,bias=.14,ny=.6)
    elif hx=='veil':
        c.ellipse(HD(-.5,5),6,4.6,hr); c.poly([HD(-11,5.6),HD(-9,3.4),HD(9,3.4),HD(11,4.6),HD(6,5.2),HD(-6,5.4)],hr,bias=.1,ny=.5)
        c.poly([HD(3,7),HD(6.4,11),HD(1.5,9.4),HD(-4,10.5),HD(-1,7)],L['band'],ny=.4)
        for u in range(-3,7):
            for v in range(-6,4):
                if (u+v)%2==0 and (u<6): c.px(*HD(u,v),hr[1])
    elif hx=='bonnet':
        c.poly([HD(-6.5,-3),HD(-7,4),HD(-3,8),HD(3,8),HD(6.5,5),HD(4,3.4),HD(-1,3),HD(-2.5,-3)],hr,ny=.35,folds=(.9,.09,0))
    elif hx=='cap':
        c.ellipse(HD(-.3,4),5.5,4.6,hr); c.poly([HD(2,4.6),HD(8,3.4),HD(7.6,2.6),HD(1,3)],hr,bias=-.1)
    if 'quill' in L['extra']: c.line(HD(-3,6),HD(-8,13),BONE[3]);c.line(HD(-4,6),HD(-8.6,12),BONE[2])
    if 'coffin' in L['extra']:
        pass
    # ---- near arm
    if P['arms']: arm(T(-.6*B,17.5),P['fa'],sleeve,.06,3.0)
    elif coat!='poncho': c.ellipse(TS(-.6*B,17),3.5*B,3.4*B,sleeve,bias=.05)
    return c.finish(outline=(18,11,20) if outline else None,rim=L['rim'],rim_k=.42)

def arm_sprite(look,far=False):
    """Extended gun arm, drawn pointing right, shoulder at origin; rotated by the engine while aiming."""
    L=dict(DEF);L.update(look);B=L['bulk']; c=Canvas(40,18,6,9); bias=-.14 if far else .05
    sl=L['coatc'] if L['coat'] in('duster','tail','jacket','dress','shawl') else L['shirt']
    c.capsule((0,0),(9,-1.6),3.0*B,2.6*B,sl,bias); c.capsule((9,-1.6),(17,0),2.6*B,2.1*B,sl,bias)
    c.capsule((18,0),(20.5,.2),2.1,2.0,L['glove'] if L['glove'] is not None else L['skin'],bias)
    return c.finish(rim=L['rim'],rim_k=.35)

# ------------------------------------------------------------------ poses
def lerp(a,b,t): return a+(b-a)*t
def cyc(i,n): return 2*math.pi*i/n
def anims():
    A={}
    A['idle']=[dict(breath=b,swing=(b*.8,-b),fa=(-98-b*2,18),ba=(-82,24+b*2),blink=i==5) for i,b in enumerate((0,.4,.9,1,.6,.1))]
    w=[]
    for i in range(8):
        p=cyc(i,8); q=p+math.pi
        f=lambda p:(math.cos(p)*9,max(0,math.sin(p))*4.5)
        fa=lambda p:-math.sin(p)*14 if math.sin(p)>0 else (10 if math.cos(p)>.6 else (-18 if math.cos(p)<-.6 else 0))
        w.append(dict(hip=(0,29+abs(math.sin(p))*.9),lean=3,ff=f(p),bf=f(q),ffa=fa(p),bfa=fa(q),fa=(-92-math.cos(p)*24,20),ba=(-88+math.cos(p)*24,22),swing=(math.cos(p)*1.6,-2.4-math.sin(2*p)*1.2)))
    A['walk']=w; r=[]
    for i in range(8):
        p=cyc(i,8); q=p+math.pi
        f=lambda p:(math.cos(p)*14-1,max(0,math.sin(p))*11+(3 if math.cos(p)<-.5 and math.sin(p)>-.2 else 0))
        fa=lambda p:-42 if math.cos(p)<-.4 else (14 if math.cos(p)>.6 else -8)
        r.append(dict(hip=(0,27.2+abs(math.sin(p+.5))*2.6),lean=15,ff=f(p),bf=f(q),ffa=fa(p),bfa=fa(q),fa=(-96-math.cos(p)*52,72),ba=(-92+math.cos(p)*52,72),head=-8,swing=(-4+math.cos(p)*2,-11-math.sin(2*p)*2.2)))
    A['run']=r
    A['turn']=[dict(lean=-4,ff=(5,0),bf=(-5,0),swing=(4,5),hip=(0,27.5)),dict(lean=2,ff=(3,0),bf=(-3,0),swing=(2,3))]
    A['jump']=[dict(hip=(0,24),lean=8,ff=(5,0),bf=(-5,0),fa=(-130,20),ba=(-120,20),swing=(1,0)),dict(hip=(0,30),lean=6,ff=(5,7),bf=(-5,2),bfa=-40,ffa=-10,fa=(-40,50),ba=(-150,30),swing=(-2,-5)),dict(hip=(0,31),lean=5,ff=(6,11),bf=(-4,5),bfa=-35,ffa=-10,fa=(-30,50),ba=(-150,30),swing=(-2,-4))]
    A['fall']=[dict(hip=(0,31),lean=2,ff=(5,8),bf=(-5,3),bfa=-20,ffa=5,fa=(10,40),ba=(170,-40),swing=(3,-7)),dict(hip=(0,31),lean=0,ff=(5,5),bf=(-5,1),bfa=-10,fa=(20,40),ba=(160,-40),swing=(5,-9))]
    A['land']=[dict(hip=(0,20),lean=14,ff=(7,0),bf=(-6,0),fa=(-60,30),ba=(-120,20),swing=(5,-7)),dict(hip=(0,25),lean=7,ff=(6,0),bf=(-5,0),swing=(2,-3))]
    A['crouch']=[dict(hip=(-2,16.5+b),lean=16,ff=(8,0),bf=(-7,0),bfa=-20,fa=(-70,60),ba=(-60,40),head=-10,swing=(3,-7)) for b in(0,.4)]
    A['cwalk']=[dict(hip=(-1,17+abs(math.sin(cyc(i,6)))*.8),lean=18,ff=(2+math.cos(cyc(i,6))*8,max(0,math.sin(cyc(i,6)))*3),bf=(-2-math.cos(cyc(i,6))*8,max(0,-math.sin(cyc(i,6)))*3),fa=(-70,60),ba=(-60,40),head=-12,swing=(2,-7)) for i in range(6)]
    A['dodge']=[dict(hip=(2,20),lean=40,ff=(9,0),bf=(-8,2),bfa=-40,fa=(-20,30),ba=(-60,40),swing=(-3,-9))]+[dict(hip=(0,14),lean=60,ff=(8,6),bf=(2,5),fa=(-60,80),ba=(-60,80),head=25,rot=-a,pivot=(3,15),swing=(6,-4)) for a in(70,160,250)]+[dict(hip=(-1,16),lean=24,ff=(8,0),bf=(-6,0),fa=(-60,30),ba=(-100,20),swing=(2,-10)),dict(hip=(0,23),lean=12,ff=(6,0),bf=(-6,0),swing=(1,-6))]
    A['hurt']=[dict(hip=(-2,27.5),lean=-16,ff=(6,0),bf=(-6,0),fa=(-20,40),ba=(-170,-20),head=-12,swing=(4,4)),dict(hip=(-1,28),lean=-8,ff=(5,0),bf=(-5,0),fa=(-50,40),ba=(-130,-10),swing=(2,1))]
    A['die']=[dict(hip=(-2,26),lean=-18,ff=(6,0),bf=(-6,0),fa=(20,30),ba=(170,-20),head=-14,swing=(4,5)),
      dict(hip=(-5,20),lean=-30,ff=(6,0),bf=(-4,0),fa=(40,20),ba=(150,-20),head=-18,swing=(5,6),hatoff=(-16,56,.5)),
      dict(hip=(-8,13),lean=-52,ff=(7,0),bf=(0,0),fa=(60,10),ba=(160,-10),head=-10,swing=(5,7),hatoff=(-26,40,1.1)),
      dict(hip=(-8,6),lean=-76,ff=(12,0),bf=(8,0),fa=(80,10),ba=(170,0),head=0,swing=(8,8),hatoff=(-36,18,1.9)),
      dict(hip=(-6,4.5),lean=-88,ff=(18,1),bf=(15,0),ffa=40,bfa=50,fa=(178,4),ba=(190,0),head=4,swing=(9,9),hatoff=(-38,5,2.6),down=True)]
    A['interact']=[dict(lean=6,fa=(-50,30)),dict(lean=10,fa=(-25,15),hip=(0,28)),dict(lean=8,fa=(-35,20))]
    A['kneel']=[dict(hip=(-2,17),lean=20,ff=(8,0),bf=(-8,1),bfa=-50,fa=(-60,20),ba=(-70,30),head=14,swing=(3,-6)),dict(hip=(-2,16.5),lean=24,ff=(8,0),bf=(-8,1),bfa=-50,fa=(-66,24),ba=(-70,30),head=18,swing=(3,-6))]
    A['climb']=[dict(hip=(1,29),lean=3,ff=(4,8 if i%2 else 2),bf=(2,2 if i%2 else 8),fa=(70 if i%2 else 40,20),ba=(40 if i%2 else 70,20),swing=(0,-2+i%2)) for i in range(4)]
    A['victory']=[dict(fa=(-60,70)),dict(fa=(10,80),head=4),dict(fa=(30,76),head=8),dict(fa=(30,78),head=8,breath=.5)]
    A['draw']=[dict(fa=(-112,26),lean=2),dict(fa=(-132,50),lean=4,hip=(0,28)),dict(fa=(-70,60),lean=2,hip=(0,27.5),holstered=False)]
    A['stance']=[dict(hip=(0,27),lean=2,ff=(8,0),bf=(-8,0),fa=(-112-b*3,30+b*4),ba=(-64,-10),head=3,swing=(1+b*3,-3-b*4),breath=b*.5) for b in(0,.3,.7,1,.6,.2)]
    A['handsup']=[dict(fa=(62+b,24),ba=(100+b,-20),lean=-3) for b in(0,4)]
    A['cower']=[dict(hip=(-2,17+b),lean=30,ff=(6,0),bf=(-7,0),fa=(50,90),ba=(60,80),head=20) for b in(0,.5)]
    A['talk']=[dict(breath=.3,fa=(-60,40)),dict(breath=.6,fa=(-40,55),head=-3),dict(breath=.4,fa=(-70,40),head=3),dict(breath=.1)]
    A['throw']=[dict(lean=-10,fa=(150,20),ff=(6,0),bf=(-6,0)),dict(lean=14,fa=(-10,10),ff=(8,0),bf=(-8,0))]
    A['melee']=[dict(lean=-8,fa=(110,20),ff=(5,0),bf=(-7,0)),dict(lean=20,fa=(-30,5),ff=(11,0),bf=(-8,0),hip=(3,26)),dict(lean=14,fa=(-70,10),ff=(9,0),bf=(-8,0),hip=(2,26))]
    A['sit']=[dict(hip=(-3,18),lean=-2+b,ff=(10,0),bf=(8,0),fa=(-60,50),ba=(-50,50),swing=(0,-4)) for b in(0,1)]
    A['ride']=[dict(hip=(0,20+b),lean=6+b*2,ff=(5,2),bf=(3,2),fa=(-50,20),ba=(-55,24),swing=(2,-8-b*2)) for b in(0,1,2,1)]
    return A
NOARM=('idle','walk','run','jump','fall','land','crouch','cwalk','ride','stance','turn')
