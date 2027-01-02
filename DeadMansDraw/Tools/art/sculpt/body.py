"""Sculpted people. figure(look,pose) builds a posed, clothed 3D character; the same model is baked for the in-game sprite,
the dialogue bust, the duel close-up and the title hero, so every picture of a character agrees with every other.
Model space: +x is where the character walks, +y up, +z towards the viewer. The figure is turned towards the viewer by `yaw`."""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
import sculpt as SC
A_=np.array
def D(a): return math.radians(a)
def frame(yaw,lean=0,roll=0):
    """(forward, up, side) for a part turned `yaw` degrees to the viewer and leaning forwards `lean` radians."""
    c,s=math.cos(D(yaw)),math.sin(D(yaw)); f=A_((c*math.cos(lean),-math.sin(lean)*c,s)); u=nrm((math.sin(lean),math.cos(lean),0)); f=nrm(f-u*np.dot(f,u)); return f,u,np.cross(f,u)
SLOTS={0:((0,3),()),5:((0,3),(6,9))}
def transform(m,R,piv=(0,0,0),move=(0,0,0),start=0,scale=1):
    """Rigidly move (and uniformly scale) every form added since `start`."""
    R=A_(R,float); piv=A_(piv,float); move=A_(move,float)
    for a in m.p[start:]:
        pts,vec=SLOTS.get(int(a[0]),((0,),(3,6,9)))
        for o in pts: a[8+o:11+o]=R@(a[8+o:11+o]-piv)*scale+piv+move
        for o in vec: a[8+o:11+o]=R@a[8+o:11+o]
def rotz(a): c,s=math.cos(a),math.sin(a); return ((c,-s,0),(s,c,0),(0,0,1))
# ------------------------------------------------------------------ materials
_c={}
def M(base,tex='cloth',bump=.16,spec=.0,rim=1,**k):
    key=(base,tex,bump,spec,rim,tuple(sorted(k.items())))
    if key not in _c: _c[key]=Mat(base,tex,bump,spec,rim,**k)
    return _c[key]
def cloth(c,**k): return M(c,'cloth',k.pop('bump',.34),k.pop('spec',.02),**k)
def leather(c,**k): return M(c,'leather',.12,.34,**k)
def metal(c,**k): return M(c,'metal',.03,.9,contrast=1.5,light=2.1,**k)
def hairm(c,**k): return M(c,'hair',.22,.22,**k)
def skinm(c): return M(c,'skin',.05,.10,dark=.30,light=1.62,cool=(70,18,40),warm=(255,214,160),n=9)
GOLD=metal('#c8902e'); STEEL=metal('#8d97a6'); IRON=M('#566072','metal',.05,.55,contrast=1.15,light=1.55); BRASS=metal('#b07a34'); SILVER=metal('#b9bfca')
INK=M('#120c14','none',0,0,.2); WHITE=M('#eee4ce','none',0,.2,0,dark=.55,light=1.1,contrast=.7); LIP=M('#7e3a30','skin',.03); GLOW=Mat(np.tile(A_((190,255,232.)),(3,1)),emit=1); EMBER=Mat(np.tile(A_((255,170,70.)),(3,1)),emit=1)
LEATH='#6b3d22'; LDARK='#3a2219'; RED='#b3181c'
DEF=dict(h=1.0,bulk=1.0,skin='#c98a62',hat='cowboy',hatc='#3b2f38',band='#7a2a20',coat='duster',coatc='#3a3038',lining='#3c161c',shirt='#8a7a68',shirtx='cloth',vest='#4a3a34',pants='#3a2e30',
 boots=LDARK,glove=None,neck=None,mask=None,beard=None,beardc='#3a281f',hair='#3a281f',eye='#4a6a72',badge=False,belt=LEATH,holster=True,brim=12.5,age=0,fem=False,extra=(),rim=(255,160,84),yaw=56,hyaw=47)
P0=dict(hip=(0,30.3),lean=0,ff=(4,0),bf=(-4,0),ffa=0,bfa=0,fa=(-100,20),ba=(-85,25),head=0,swing=(0,0),rot=0,pivot=(0,0),arms=True,breath=0,holstered=True,blink=False,hatoff=None,down=False,swap=True,talk=0,mood=0,hands=None,prop=None)
def ik(h,f,a,b,bend=1):
    dx,dy=f[0]-h[0],f[1]-h[1]; d=max(min(math.hypot(dx,dy),a+b-.02),abs(a-b)+.02); base=math.atan2(dy,dx); k=base+bend*math.acos(max(-1,min(1,(a*a+d*d-b*b)/(2*a*d))))
    return (h[0]+a*math.cos(k),h[1]+a*math.sin(k)),(h[0]+d*math.cos(base),h[1]+d*math.sin(base))

# ------------------------------------------------------------------ head
def head(m,L,c,F,P):
    """c: head centre. F: (fwd,up,side). Roughly 9.6 units chin to crown."""
    f,u,s=F; B=(f,u,s); fem=L['fem']; X=L['extra']; sk=skinm(L['skin']); q=lambda x,y,z=0:c+f*x+u*y+s*z
    lady=fem and P.get('open')   # the close-up portraits of women get their own, finer head
    m.part(); ja=3.1 if fem else 3.6
    m.ball(q(-.5,1.4),(4.5,4.5,3.9),sk,B)
    m.ball(q(.9,-1.7),(3.2,3.1,2.35) if lady else (3.3,3.4,ja-.35),sk,B,blend=1.5); m.ball(q(2.75,-3.95) if lady else q(2.5,-4.0),(1.15,.95,.8) if lady else (1.5,1.3,1.55 if not fem else 1.05),sk,B,blend=1.3)
    for z in(-1,1):
        m.ball(q(2.75,-.75,z*2.0) if lady else q(2.75,-.5,z*2.05),(1.0,.9,1.0) if lady else (1.15,1.0,1.1),sk,B,blend=1.0)                       # cheekbone
        m.limb(q(-.4,-2.3,z*2.45),q(2.1,-3.85,z*.8),.8,.62,sk,blend=1.1) if lady else m.limb(q(-.6,-2.9,z*ja*.86),q(1.9,-4.0,z*1.5),.95,.9,sk,blend=.9)             # jaw line
        m.ball(q(3.55,.9,z*1.65),(.95,.8,1.05) if not P.get('open') else (.62,.95,1.15),sk,B,op=1,blend=.55)                    # eye socket
        wo=.42 if P.get('open') else 0; lady or m.limb(q(3.75-wo*.7,1.75+wo,z*.5),q(3.25-wo*.7,1.95+wo,z*2.6),.5-wo*.3,.42-wo*.3,sk,blend=.5)               # brow ridge
        m.ball(q(-.75,-.1,z*3.75),(.95,1.35,.42),sk,B,blend=.25); m.ball(q(-.6,-.1,z*4.15),(.45,.75,.22),sk,B,op=1,blend=.15)
    m.limb(q(3.7,1.2),q(4.85,-.8),.30,.42,sk,blend=.5) if lady else m.limb(q(3.75,1.3),q(5.15,-.75),.42,.62,sk,blend=.45); m.ball(q(4.85,-.95),(.55,.46,.5),sk,B,blend=.4) if lady else m.ball(q(5.1,-.95),(.72,.6,.72),sk,B,blend=.4)
    for z in(-1,1): m.ball(q(4.4,-1.15,z*.55),(.45,.36,.3),sk,B,blend=.3) if lady else m.ball(q(4.55,-1.15,z*.72),(.58,.48,.42),sk,B,blend=.3); m.ball(q(4.72,-1.38,z*.3),(.24,.13,.15),INK,B,op=2,on=sk) if lady else m.ball(q(4.9,-1.5,z*.36),(.3,.2,.2),INK,B,op=2,on=sk)
    m.limb(q(3.85,-2.6,-.5),q(3.85,-2.6,.5),.38,.38,sk,blend=.7) if lady else m.limb(q(4.0,-2.55,-1.0),q(4.0,-2.55,1.0),.42,.42,sk,blend=.4)
    # mouth
    op=P['talk']; lip=M('#8a2c34','skin',.02,.3,dark=.5,light=1.15) if lady else M('#9a3038','skin',.02,.2) if fem else LIP
    m.part()
    if lady:
        for z in(-1,1): m.limb(q(4.24,-2.38,z*.14),q(3.78,-2.58,z*1.0),.23,.10,lip,blend=.12)
        m.limb(q(4.12,-2.92-op*.6,-.45),q(4.12,-2.92-op*.6,.45),.29,.29,lip,blend=.12)
    else: m.limb(q(4.28,-2.45,-.85),q(4.28,-2.45,.85),.26,.26,lip,blend=.12); m.limb(q(4.12,-2.95-op*.6,-.7),q(4.12,-2.95-op*.6,.7),.28,.28,lip,blend=.12)
    m.box(q(4.3,-2.6-op*.3),(.35,.05+op*.36,.72),INK,B,op=2) if lady else m.box(q(4.35,-2.72-op*.3),(.35,.10+op*.42,1.0),INK,B,op=2)
    # eyes
    m.part()
    for z in(-1,1):
        if 'patch' in X and z>0: continue
        WH=M('#8c7060','none',0,0,0,dark=.5,light=1.05,contrast=.6) if P.get('small') else WHITE; e=q(2.95+(.30 if P.get('open') else 0),.62,z*1.72); nar=.10+P['mood']*.25+(0 if fem else .18)+((.34 if not fem else -.02) if P.get('open') else 0)
        if not P['blink']: m.ball(e+f*.02+u*.02,1.40,sk,B); m.box(e+f*.9+u*(.0-P['mood']*.05),(1.1,.78-nar*.5,1.35),sk,(nrm(f),u,s),op=1,ro=.25)   # lids first: a shell with a slit, then the eye set into it
        m.ball(e,1.26,GLOW if 'glow' in X else WH,B)
        if P['blink']: m.ball(e+f*.05,1.34,sk,B)
        else:
            ir=GLOW if 'glow' in X else M(L['eye'],'none',0,.2,0,dark=.5,contrast=.7); g=f*.98; lk=nrm(f+s*.10+u*-.02)
            m.ball(e+lk*1.08,(.5,.60,.60),ir,(lk,u,np.cross(lk,u)),op=2,on=WH)
            if 'glow' not in X: [m.ball(e+lk*1.2,(.4,.31,.31),INK,(lk,u,np.cross(lk,u)),op=2,on=o_) for o_ in(WH,ir)]
            m.limb(e+f*1.16+u*(.72-nar*.5)-s*.95,e+f*1.16+u*(.72-nar*.5)+s*.95,.20 if lady else .15 if fem else .11,.17 if lady else .13 if fem else .11,INK)
            if lady: m.limb(e+f*1.05+u*(.70-nar*.5)+s*z*.9,e+f*.75+u*(1.0-nar*.5)+s*z*1.35,.14,.05,INK)   # lashes
        if not P['blink'] and 'glow' not in X and not P.get('small'): m.ball(e+nrm(f+u*.35+s*.35)*1.24,(.2,.16,.16),Mat(np.tile(A_((255,250,236.)),(3,1)),emit=1),B)
    # brows
    hr=hairm(L['beardc'] if L['hair'] is None else L['hair'],); m.part()
    for z in(-1,1): bo=.52 if P.get('open') else 0; [m.limb(q(4.0,2.55-P['mood']*.5,z*.62),q(3.75,3.0-P['mood']*.2,z*1.75),.17,.17,hr),m.limb(q(3.75,3.0-P['mood']*.2,z*1.75),q(3.1,2.62,z*2.75),.17,.07,hr)] if lady else m.limb(q(4.1,1.75+bo-P['mood']*.2+(.2 if fem else 0),z*.65),q(3.55,2.15+bo+(.15 if fem else 0),z*2.6),.24 if fem else .40,.16 if fem else .26,hr)
    if L['age']:
        for z in(-1,1): m.limb(q(4.25,-1.3,z*1.25),q(3.55,-2.9,z*1.75),.13,.1,sk,op=1,blend=.2); m.limb(q(3.9,-.25,z*.9),q(3.5,-.2,z*2.3),.1,.1,sk,op=1,blend=.15)
    # hair and beard
    if L['hair'] is not None:
        m.part(); h=M(rgbhex(rgb(L['hair'])*(.5 if L['hat']=='none' and not L['age'] else .7)),'hair',.26,.30,light=1.5) if lady else hairm(L['hair'])
        m.ball(q(-1.0,1.9),(4.75,4.75,4.3),h,(u,f,s)); m.ball(q(5.3,-.9),(4.5,4.0,6.4),sk,B,op=1,blend=.5) if False else None
        for z in(-1,1): m.limb(q(.2,2.2,z*3.75),q(.3,-.9,z*3.8),.75,.42,h,blend=.3)
        if 'long' in X:
            sw=P['swing'][1]*.25; m.cloth(q(-2.2,2.5),q(-3.6+sw,-10.5),h,f,(2.6,3.8),(1.7,3.2),mid=-f*1.1,th=.8,amp=.45,n=9,ph=1,solid=1,blend=.6)
        elif L['hat']!='none' and not fem: m.cloth(q(-1.9,1),q(-2.5,-3.6),h,f,(2.8,3.7),(1.7,2.7),th=.5,amp=.25,n=11,solid=1,blend=.5)
        if 'bun' in X: m.ball(q(-5.3,2.2),(2.3,2.5,2.5),h,(u,f,s),blend=.5); m.arc(q(-4.6,1.9),2.1,.3,3.1,GOLD,(u,s,f))
        if L['hat']=='none':
            w=.5 if fem else 0
            m.ball(q(-1.3,2.3),(4.75,4.6+w*.6,4.45),h,(f,u,s),blend=.6)
            bun='bun' in X; N=30; part=0.0 if bun else 1.5; hl=M(rgbhex(rgb(L['hair'])*((.86 if L['age'] else .66) if lady else 1)),'hair',.22,.34,light=1.7 if lady else 1.9); hd=M(rgbhex(rgb(L['hair'])*((.5 if L['age'] else .34) if lady else .74)),'hair',.22,.16)
            for k in range(N):      # fine locks combed away from the parting, every third one a darker or lighter strand
                z0=-4.0+8.0*(k+.5)/N; d=z0-part; sg=1 if d>=0 else -1; e=min(1,abs(d)/4.2); j=((k*7)%5-2)*.07; r=.34+.10*((k*3)%4)/3; top=6.95+w-.30*e+j*.6
                if bun: pts=[q(2.75-.5*e,4.5-1.7*e,part+sg*(.15+3.2*e)),q(1.6-.6*e,top-.5-2.1*e*e,part+sg*(.2+4.1*e)),q(-.8,top-.1-3.1*e*e,part+sg*(.2+4.6*e)),q(-3.6,top-1.9-1.9*e*e,sg*3.3*e),q(-5.2,2.5+j*3,sg*1.2*e)]
                else: pts=[q(3.05-.75*e+j*3,4.1-1.1*e+j,part+d*.84),q(2.0-.5*e,top-.35-1.1*e*e,part+d*1.0),q(.2,top+.05-1.9*e*e,part+d*1.10),q(-3.2,top-1.5-1.6*e*e,part*.6+d*1.02),q(-5.0,top-5.0-.8*e+j*4,part*.4+d*.86),q(-4.3,-2.4+j*5,d*.72+part*.3)]
                rs=[r*.45,r,r*1.05,r,r*.85,r*.5]; [m.limb(a_,b_,ra,rb,(h,hl,hd)[k%3],blend=.30) for a_,b_,ra,rb in zip(pts,pts[1:],rs,rs[1:])]
            for z in(-1,1):
                for k in range(3): m.limb(q(1.3-k*.55,3.0,z*3.75),q(1.0-k*.5,-.6-(1-bun)*.5*k,z*(3.9-.05*k)),.42,.22,(h,hd,hl)[k],blend=.25)
        if lady:
            hl=M(rgbhex(rgb(L['hair'])*.88),'hair',.24,.34,light=1.7); hd=M(rgbhex(rgb(L['hair'])*.46),'hair',.24,.18); loose='long' in X
            for z in(-1,1):        # waves that frame the face, longer when the hair is worn down
                for k in range(7):
                    a=k/6; y1=(-8.5-a*1.2) if loose else (-2.0-a*1.4+(k%2)*.7); x0=2.3-a*3.4; pts=[q(x0,3.4-a*.4,z*3.5)]; n=7 if loose else 4
                    for i in range(1,n+1): t=i/n; pts.append(q(x0-t*(.9 if loose else .6)+.30*np.sin(t*7+k),3.4+(y1-3.4)*t,z*(3.95+.42*np.sin(t*(8 if loose else 6)+k*.5)+(.35 if loose else 0)*t)))
                    for i,(a_,b_) in enumerate(zip(pts,pts[1:])): m.limb(a_,b_,.52-.05*i*(7/n)*.6,.50-.05*(i+1)*(7/n)*.6,(h,hl,hd)[k%3],blend=.25)
                m.ball(q(-.1,-2.1,z*3.9),(.3,.42,.3),GOLD,B)
            if 'bun' in X and L['hat']=='none':
                bc=q(-2.6,6.9); m.ball(bc,(2.5,2.1,2.5),h,(f,u,s),blend=.4)
                for k in range(9): t0=k*math.pi*2/9; g=lambda t,r,y: bc+f*(math.cos(t)*r)+s*(math.sin(t)*r)+u*y; m.limb(g(t0,2.3,-1.0),g(t0+.9,1.9,1.1),.55,.5,(h,hl,hd)[k%3],blend=.3); m.limb(g(t0+.9,1.9,1.1),g(t0+1.9,.5,2.0),.5,.35,(h,hl,hd)[k%3],blend=.3)
                m.limb(bc-f*3.2+u*1.9-s*1.4,bc+f*3.0+u*.3+s*1.8,.16,.12,GOLD); m.ball(bc+f*3.1+u*.3+s*1.9,(.45,.45,.45),GOLD,B)
        # keep the face clear of the hair volume
        m.ball(q(5.5,-.9),(4.0,4.1,3.2 if lady else 3.55),sk,B,op=2,on=h)
    bd=L['beard']; hb=M(L['beardc'],'hair',.24,.2); m.part()
    if bd in('full','stache_beard'):
        m.ball(q(2.3,-3.5),(2.6,2.6,3.35),hb,(u,f,s)); m.ball(q(5.0,-2.55),(1.3,.55,1.25),sk,B,op=1,blend=.3)
        m.cloth(q(2.6,-4.0),q(3.0,-7.9-(2.6 if 'longbeard' in X else 0)),hb,f,(2.2,2.9),(1.1,1.3),th=.5,amp=.35,n=9,solid=1,blend=.9)
        for z in(-1,1): m.limb(q(.4,-.6,z*3.65),q(1.6,-3.1,z*3.2),.55,1.0,hb,blend=.5)
    if bd in('must','full','stache_beard','goatee','handle'):
        d=1.9 if bd in('must','handle') else 1.3
        for z in(-1,1):
            m.limb(q(4.75,-1.95,z*.25),q(4.1,-2.35,z*1.5),.52,.48,hb,blend=.25); m.limb(q(4.1,-2.35,z*1.5),q(3.55,-2.35-d,z*2.0),.46,.16,hb,blend=.3)
            if bd=='handle': m.limb(q(3.6,-3.3,z*2.0),q(3.5,-2.6,z*3.0),.24,.1,hb,blend=.2)
    if bd=='goatee': m.cloth(q(3.5,-3.5),q(3.9,-6.9),hb,f,(1.0,1.15),(.45,.4),th=.4,amp=.2,n=6,solid=1)
    if bd in('stubble','stache_beard') or bd=='must' and L.get('rough'):
        st=M(rgbhex(rgb(L['skin'])*.52+rgb(L['beardc'])*.18),'skin',.06,0)
        m.ball(q(2.2,-4.3),(3.5,2.15,3.9),st,B,op=2,on=sk)
    # accessories
    m.part()
    if 'patch' in X: bl=leather('#1c1418'); m.ball(q(3.35,.7,1.75),(1.0,1.15,1.35),bl,B); m.arc(q(-.4,1.6),4.5,.2,3.14,bl,(f,nrm(s+u*.25),nrm(np.cross(f,nrm(s+u*.25)))),sq=.93)
    if 'glasses' in X:
        gl=M('#9fc4c8','metal',0,1.2,0,light=2); 
        for z in(-1,1): m.ball(q(4.15,.55,z*1.65),(.14,1.0,1.05),gl,B); m.arc(q(4.2,.55,z*1.65),1.08,.17,3.14,GOLD,(s,u,-f)); m.limb(q(4.0,.7,z*2.7),q(-.6,.9,z*4.0),.15,.15,GOLD)
        m.limb(q(4.35,.8,-.6),q(4.35,.8,.6),.17,.17,GOLD)
    if 'scar' in X: sc=M('#d07a62','skin',.03,.1); m.limb(q(4.3,2.3,1.0),q(3.9,-.1,2.1),.3,.26,sc,op=2,on=sk); m.limb(q(3.9,-.1,2.1),q(3.2,-2.3,2.3),.28,.22,sc,op=2,on=sk)
    if 'helm' in X:
        st=IRON; m.part(); m.tube(q(.7,-1.1),(4.6,4.7),(4.95,4.75),4.9,st,B,ro=.8,sq=.6); m.box(q(5.2,.75),(1.6,.36,3.3),INK,B,op=1,ro=.1)
        for z in(-1,1): m.ball(q(4.3,.75,z*1.55),.44,EMBER,B)
        m.part(); m.box(q(5.35,-1.6),(.35,3.1,.45),STEEL,B)
        for z in(-1,1):
            m.limb(q(5.2,1.55,z*.2),q(4.0,1.55,z*3.7),.36,.36,STEEL)
            for k in range(3): m.limb(q(5.35,-2.2-k*.9,z*1.1),q(4.9,-2.2-k*.9,z*2.4),.16,.16,INK,op=2)
            for y in(-5.1,3.0): m.ball(q(4.4,y,z*3.0),.42,BRASS,B)
    if L['mask'] is not None:
        mk=M(L['mask'],'cloth',.34); m.part(); m.ball(q(.9,-2.6),(4.6,3.0,4.05),mk,B); m.cloth(q(2.2,-1.7),q(2.0,-8.6),mk,f,(3.4,3.5),(1.0,1.2),th=.4,amp=.5,n=8,ph=.6,solid=1,blend=.7); m.limb(q(3.6,-.5),q(5.0,-1.1),.9,1.0,mk,blend=.6)
        kn=q(-4.2,-2.3); m.ball(kn,1.0,mk,B); sw=P['swing'][1]
        for j,z in enumerate((-.6,.7)): m.cloth(kn,kn-f*(3.6-sw*.10)+u*(-3.4-j*1.2-sw*.1)+s*z,mk,u,(.55,.5),(1.3,.4),th=.3,amp=.3,n=4,solid=1,blend=.3)
def rgbhex(c): return '#%02x%02x%02x'%tuple(int(min(255,max(0,v))) for v in c)
def hat(m,L,c,F,P):
    f,u,s=F; B=(f,u,s); hx=L['hat']; h=M(L['hatc'],'cloth',.05,.06); bd=leather(L['band']) if L['band'] else leather(LEATH); q=lambda x,y,z=0:c+f*x+u*y+s*z; b=L['brim']; X=L['extra']
    if hx=='none': return
    m.part()
    if hx in('cowboy','gambler'):
        cr=7.3 if hx=='cowboy' else 6.2; m.tube(q(-.2,3.0+cr/2),(5.2,4.85),(4.5,3.7),cr/2+.5,h,B,ro=1.0,sq=.35); m.ball(q(.9,4.2+cr),(4.4,2.3,1.15),h,(f,u,s),op=1,blend=.9)
        for z in(-1,1): m.ball(q(3.1,2.3+cr*.9,z*3.95),(2.2,2.6,1.35),h,B,op=1,blend=1.0)
        m.part(); m.tube(q(-.15,3.95),(5.35,4.95),(5.2,4.75),.85,bd,B,ro=.25); m.box(q(1.6,4.0,4.75),(.8,.7,.3),SILVER,B); 
        m.part(); m.brim(q(.1,2.75),b*.86,b*.84,.46,2.7 if hx=='cowboy' else 1.5,1.25,h,B,wob=.45); 
        m.arc(q(0,2.9),0.1,.1,.1,h,B)
        if 'notch' in X: m.ball(q(2.6,7.7,3.9),.62,INK,B,op=2); m.ball(q(-b*.72,3.0,b*.5),(1.3,2,.9),h,B,op=1)
        if 'quill' in X:
            fe=M('#d8c8a8','hair',.2); m.cloth(q(-2.2,4.2,4.6),q(-7.5,12.5,4.2),fe,f,(.5,.25),(1.5,.2),mid=f*-.8,th=.2,solid=1,amp=.1); m.limb(q(-2.2,4.2,4.9),q(-7.2,12.2,4.6),.16,.1,INK)
        if 'teeth' in X:
            for k in range(7): a=-.9+k*.42; m.limb(q(5.3*math.cos(a),4.2,5.0*math.sin(a)),q(5.5*math.cos(a),3.0,5.2*math.sin(a)),.34,.1,M('#e6dcc0','none',0,.2))
    elif hx=='flat':
        m.tube(q(0,5.4),(5.1,4.8),(4.9,4.6),2.9,h,B,ro=.5); m.part(); m.tube(q(0,3.9),(5.3,5.0),(5.25,4.95),.9,bd,B); m.part(); m.brim(q(0,2.75),b*.9,b*.88,.45,.5,.6,h,B)
    elif hx=='bowler':
        m.ball(q(0,3.6),(5.2,5.2,4.9),h,B); m.part(); m.tube(q(0,3.7),(5.4,5.1),(5.3,5.0),.85,bd,B); m.part(); m.brim(q(0,2.75),7.6,7.4,.5,2.6,.7,h,B)
    elif hx=='top':
        m.tube(q(-.1,8.9),(4.9,4.6),(5.5,5.1),6.3,h,B,ro=.5); m.part(); m.tube(q(-.05,4.6),(5.15,4.85),(5.25,4.95),1.5,M(L['band'],'cloth',.1,.3),B); m.box(q(1.6,4.7,4.9),(1.0,1.1,.35),GOLD,B,ro=.1); m.box(q(1.6,4.7,5.2),(.5,.6,.35),INK,B,op=2)
        m.part(); m.brim(q(0,2.75),9.3,8.9,.5,2.6,1.0,h,B)
        m.limb(q(-3.9,14.6,2.6),q(-4.6,10.4,2.4),.28,.1,INK,op=2)
    elif hx=='veil':
        m.ball(q(-.3,4.0),(5.0,2.9,4.7),h,B); m.part(); m.brim(q(.2,3.1),10.5,10.2,.4,1.2,1.3,h,B,wob=.7); m.part()
        ro=M('#9a1f45','leaf',.35,.1); ce=q(2.6,5.7,3.4)
        for k in range(6): a=k*1.047; m.ball(ce+(f*math.cos(a)+u*math.sin(a))*1.15,(1.0,1.0,.8),ro,B,blend=.15)
        m.ball(ce+s*.5,.95,ro,B); lf=M('#2e4a34','leaf',.2); m.ball(ce-f*2.4-u*.6,(1.5,.6,.5),lf,B); m.ball(ce+f*2.2-u*1.0,(1.4,.6,.5),lf,B)
        for k in range(3): m.cloth(q(-2.5,5,2.6),q(-8.5-k*1.4,8.5+k*1.6,2.0+k*.5),M('#2a2230','hair',.3),u,(.5,.3),(1.2,.3),mid=u*1.8,th=.2,solid=1)
        vm=M('#3b3148','none',0,0,.3)
        for i in range(0,11,3 if P.get('small') else 1):      # lace veil: a diagonal net hung from the brim
            for d in(-1,1): a=-1.5+i*.3; a2=a+d*.55; m.limb(q(6.0*math.cos(a),2.6,5.6*math.sin(a)),q(5.5*math.cos(a2),-4.2,5.1*math.sin(a2)),.10,.10,vm)
    elif hx=='bonnet':
        m.ball(q(-2.5,1.5),(4.5,5.6,5.3),h,B); m.part(); m.arc(q(1.5,.9),5.0,.85,2.45,M(L['hatc'],'cloth',.5),(s,u,-f)); m.arc(q(2.5,.9),5.5,.6,2.4,M(L['hatc'],'cloth',.5),(s,u,-f)); m.limb(q(1.8,-3.6,2.6),q(3.2,-5.6,0),.4,.5,cloth(L['band'])); m.ball(q(3.6,-5.9),(.8,.9,1.6),cloth(L['band']),B)
    elif hx=='cap':
        m.ball(q(-.5,2.9),(5.2,3.9,4.8),h,B); m.ball(q(-.6,6.3),(.8,.5,.8),h,B,blend=.3); m.part(); m.brim(q(3.2,2.6),5.4,4.4,.4,1.0,1.6,h,B)
    elif hx=='fur':
        fu=M(L['hatc'],'leaf',1.0,0); m.ball(q(-.4,3.9),(5.7,4.0,5.3),fu,B); m.cloth(q(-4.6,2.5,1.0),q(-7.2,-7.5,1.5),M('#8a6a44','leaf',.6),f,(1.7,1.6),(1.1,1.0),th=.5,solid=1); 
        for k in range(3): m.tube(q(-5.4-k*.75,-.8-k*2.5,1.2),1.8,1.7,.45,M('#33241c','leaf',.5),basis(A_((-.25,-1,0)),f))

# ------------------------------------------------------------------ hands, arms, legs
def hand(m,w,d,bend,F,mat,pose='relax',k=1.0):
    """w wrist, d direction of the forearm, bend: palm curl direction."""
    d=nrm(d); b=nrm(A_(bend)-d*np.dot(bend,d)); t=np.cross(d,b); q=lambda a,c,e=0:w+(d*a+b*c+t*e)*k
    m.ball(q(1.1,0),(1.45*k,.95*k,1.45*k),mat,(d,b,t),blend=.5)
    c=dict(relax=.55,fist=1.5,grip=1.25,open=.05,point=.0)[pose]
    for i in range(4):
        e=-1.05+i*.7; cc=c if not(pose=='point' and i==0) else 0; p0=q(2.1,-.05,e); a1=cc*.55; a2=cc*1.35; p1=p0+(d*math.cos(a1)+b*math.sin(a1))*1.05*k; p2=p1+(d*math.cos(a2)+b*math.sin(a2))*1.0*k
        m.limb(p0,p1,.45*k,.42*k,mat,blend=.18); m.limb(p1,p2,.42*k,.34*k,mat,blend=.1)
    th=q(.9,.35,-1.25); m.limb(th,th+(d*.9+b*(.35+c*.4)-t*.35)*1.35*k,.5*k,.38*k,mat,blend=.25)
def arm(m,L,sh,e,w,sl,F,gl,near,pose='relax',bend=None,B=1.0):
    f,u,s=F; X=L['extra']; r=2.62*(.5+.5*B)*(.86 if L['fem'] else 1); m.part()
    coated=L['coat'] in('duster','tail','jacket'); g_=1.10 if coated else 1.0; inn=-s*(1 if near else -1); up_=nrm(e-sh); m.ball(sh+A_((0,.35,0)),(r*1.22*g_,r*1.10*g_,r*1.12*g_),sl,(f,u,s),blend=1.6); m.limb(sh+inn*1.9+A_((0,1.0,0)),sh,r*.95,r*1.08*g_,sl,blend=1.8); m.limb(sh,e,r*1.12*g_,r*.84*g_,sl,blend=1.1); m.ball(sh+(e-sh)*.45+f*.35,(r*1.10*g_,r*1.5,r*1.06*g_),sl,basis(up_,f),blend=.9); m.ball(e-nrm(w-sh)*.1,(r*.95*g_,)*3,sl,blend=.7); m.limb(e,w-nrm(w-e)*.5,r*.92*g_,r*(.86 if coated else .70),sl,blend=.6)
    d=nrm(w-e); b0=basis(d,f)
    for k in range(3): c=e+d*(k*1.3-1.0); m.arc(c,r*.86,.2,1.3,sl,(np.cross(d,b0[2]),b0[2],d) if near else (b0[2],b0[0],d),blend=.3)    # sleeve creases at the elbow
    if L['coat'] in('duster','tail','jacket'):
        m.part(); m.rod(w-d*3.5,w-d*.1,r*1.0,r*1.16,sl,x=f,ro=.35); 
        for k in(0,1): m.ball(w-d*(1.1+k*1.1)+nrm(s*(1 if near else -1)+f*.5)*r*.95,.32,BRASS,(f,u,s))
    elif L['coat'] in('shirt','apron','vestonly'): m.part(); m.rod(w-d*1.9,w-d*.2,r*.78,r*.8,sl,x=f,ro=.25)
    m.part(); mt=leather(L['glove']) if L['glove'] else skinm(L['skin'])
    if L['glove']: m.rod(w-d*.9,w+d*.5,1.55,1.25,mt,x=f,ro=.2,blend=.2)
    hand(m,w+d*.1,d,bend if bend is not None else f*.8+A_((0,.2,0)),F,mt,pose,1.02 if not L['fem'] else .86)
def leg(m,L,h,k,a,fa,F,B):
    f,u,s=F; p=M(L['pants'],'cloth',.24); m.part(); g=(.5+.5*B); m.limb(h,k,3.75*g,2.75*g,p); m.limb(k,a,2.75*g,2.15*g,p,blend=.9); d=nrm(a-k); n=nrm(f-d*np.dot(f,d))
    for j in range(2): m.arc(k+d*(j*1.5-.6),2.7*g,.26,1.2,p,(np.cross(n,d),n,-d),blend=.4)   # knee folds
    # boot
    bt=leather(L['boots']); m.part(); ra=D(fa); ff=f*math.cos(ra)+A_((0,1,0))*math.sin(ra); uu=nrm(A_((0,1,0))-ff*ff[1]); ss=np.cross(ff,uu); R=(ff,uu,ss); q=lambda x,y,z=0:a+ff*x+uu*y+ss*z
    top=a+(k-a)*.56; m.limb(a,top,2.15,2.85*g,bt,blend=.2); m.rod(top-d*.2+d*-.6,top-d*-.6,3.05*g,3.0*g,bt,x=f,ro=.3)
    for j in range(3): m.arc(a+(k-a)*(.07+j*.09),2.35,.2,1.5,bt,(np.cross(n,d),n,-d),blend=.35)
    m.ball(q(.5,-1.5),(3.1,2.0,2.0),bt,R,blend=.9); m.ball(q(3.9,-2.45),(2.9,1.35,1.75),bt,R,blend=1.0); so=leather('#1d1214'); m.part(); m.box(q(3.4,-3.68),(3.7,.34,1.65),so,R,ro=.25); m.box(q(-1.7,-3.35),(1.35,.75,1.45),so,R,ro=.2)
    if 'spurs' in L['extra']: m.part(); m.arc(q(-.6,-1.9),2.5,.24,1.7,SILVER,(ss,-ff,uu)); sp=q(-4.0,-1.9); m.ball(sp,(.9,.9,.22),SILVER,R); [m.limb(sp,sp+(ff*math.cos(j*1.05)+uu*math.sin(j*1.05))*1.5,.2,.1,SILVER) for j in range(6)]
def revolver_grip(m,p,F,mat):
    f,u,s=F; m.part(); m.box(p+u*.5,(1.0,.9,.7),STEEL,F,ro=.2); m.limb(p+u*1.1-f*.3,p+u*3.4-f*2.3,.95,1.15,mat,blend=.2); m.ball(p+u*1.9+f*.1,(.55,.5,.4),STEEL,F); m.limb(p+u*1.3-f*1.2,p+u*2.6-f*1.9,.3,.2,STEEL)

# ------------------------------------------------------------------ whole figure
def figure(look,pose,anim=''):
    L=dict(DEF);L.update(look);P=dict(P0);P.update(pose); m=Model(); B=L['bulk']; X=L['extra']; le=D(P['lean']); H=A_((P['hip'][0],P['hip'][1],0.)); lie=abs(P['lean'])>70
    F=frame(L['yaw'] if not lie else 20,le); f,u,s=F; fl=frame(30); sw1,sw2=P['swing']; fem=L['fem']; br=P['breath']; coat=L['coat']; G=(.5+.5*B)
    T=lambda x,y,z=0:H+f*x+u*(y+br*y/20)+s*z
    shirt=M(L['shirt'],L['shirtx'],.24,light=1.5); vest=M(L['vest'],'cloth',.16,.05); cm=M(L['coatc'],'leather' if 'hide' in X else 'cloth',.22,.16 if 'hide' in X else .03,light=1.45,ck=.34,wk=.16); lin=cloth(L['lining'],contrast=.9); sw=8.3*(.9 if fem else 1)*G; cyc=anim in('walk','run','cwalk')
    # ---- legs
    nf,ff_=(P['ff'],P['bf']) if (cyc or not P['swap']) else (P['bf'],P['ff']); na,fa_=(P['ffa'],P['bfa']) if (cyc or not P['swap']) else (P['bfa'],P['ffa'])
    if coat!='dress':
        for (ft,fa,z) in((ff_,fa_,-2.75*G),(nf,na,2.75*G)):
            k,an=ik((H[0],H[1]),(ft[0],ft[1]+4),13.6,13.6); off=A_((-.5*z,0,.86*z)); lift=lambda q,w:A_((q[0],q[1],0.))+off*w
            splay=1.45 if not cyc else 1.0; kz=A_((.35,0,.9))*(.9 if not cyc else .4); leg(m,L,lift((H[0],H[1]),1),lift(k,1.1)+kz*abs(z)*.25,lift(an,splay),fa,frame(52 if z>0 else 30),B)
        m.part(); pm=M(L['pants'],'cloth',.3); m.ball(T(-.2,.6),(4.3*G,3.9,5.5*G),pm,F,blend=.6)
    # ---- torso
    m.part(); under=shirt if coat in('shirt','apron','dress') else vest
    if coat=='dress': under=cm
    w0=(4.3*G,5.5*G); w1=(5.0*G,sw*.93)
    if fem: w0=(3.5*G,4.2*G); w1=(4.3*G,sw*.84)
    belly=1.25 if 'belly' in X else 1
    m.tube(T(0,4.2),(4.5*G*belly,5.7*G*belly),(w0[0]*belly,w0[1]*belly),4.6,under,F,ro=1.0); m.tube(T(.1,12.4),(w0[0]*belly,w0[1]*belly),w1,5.0,under,F,ro=1.4,blend=1.3); m.ball(T(0,17.4),(4.3*G,3.4,sw*.92),under,F,blend=1.6)
    if fem:
        for z in(-1,1): m.ball(T(3.2*G,13.6,z*2.2),(2.0,2.2,2.1),under,F,blend=1.3)
    if coat in('duster','tail','jacket','vestonly','apron','shirt'):
        m.part()
        if under is vest: # shirt front in the V of the vest
            m.poly(T(3.2*G,15.2),[(-3.0,5.0),(3.0,5.0),(2.2,2.5),(0,-3.8),(-2.2,2.5)],3.2,shirt,(s,u,-f),op=2,on=vest)
            for z in(-1,1): m.limb(T(4.5*G,19.0,z*2.5),T(5.5*G,11.6,z*.15),.5,.4,vest,blend=.15)
            for k in range(4): m.ball(T(5.15*G*belly,10.3-k*2.4,0),.48,BRASS,F)
            m.limb(T(5.25*G*belly,10.4,0),T(5.1*G*belly,2.2,0),.13,.13,INK,op=2,on=vest)
            if 'chain' in X: m.arc(T(4.9*G*belly,7.6,2.4),2.5,.24,1.4,GOLD,(s,-u,f)); 
        else:
            for k in range(6): m.ball(T(5.1*G*belly if k<4 else 4.6*G,17-k*2.7,0),.38,BRASS if coat!='apron' else WHITE,F)
            m.limb(T(5.2*G*belly,18,0),T(4.9*G*belly,2,0),.16,.16,INK,op=2,on=shirt)
        for z in(-1,1): m.poly(T(2.9*G,19.6,z*1.9),[(-1.9,1.3),(1.7,1.5),(1.9,-.9),(.3,-1.9),(-1.7,-.7)],.7,shirt,(s*z,nrm(u+f*.3),nrm(np.cross(s*z,u+f*.3))),ro=.3)  # collar
        if 'brace' in X:
            for z in(-1,1): m.cloth(T(1.5*G,19.6,z*3.6),T(4.6*G*belly,3,z*2.9),leather(LEATH),s,(.75,.3),(.7,.3),mid=f*2.6*G*belly,th=.3,solid=1)
    if coat=='apron':
        ap=M(L['coatc'],'leather' if 'hide' in X else 'cloth',.08,.05); m.part(); m.cloth(T(1.0*G,16),T(1.2*G,2),ap,f,(4.5*G*belly,sw*.62),(5.0*G*belly,6.1*G),th=.4,open0=0,amp=.2,n=7); m.ball(T(-5.8*G,9),(5.2*G,14,12),ap,F,op=1)
        m.cloth(T(.8,2.5),A_((H[0]+2.5+sw1*.3,13.5,1.2)),ap,f,(5.4*G*belly,6.5*G),(6.2*G,7.3*G),th=.4,amp=.5,n=8,open0=0)
        for z in(-1,1): m.limb(T(4.5*G,15.5,z*3.4),T(.5,20.3,z*3.0),.5,.5,ap)
        m.part(); m.box(T(5.4*G*belly,6.3,0),(.4,1.5,2.4),ap,F)
    if L['armor'] if 'armor' in L else 0:
        m.part(); m.tube(T(.4,11.5),(5.4*G,6.3*G),(5.9*G,sw*.98),6.6,IRON,F,ro=1.2,sq=.3); m.limb(T(6.6*G,18,0),T(5.9*G,5.4,0),.5,.5,STEEL,blend=.4)
        for z in(-1,1):
            for y in(6.3,11.5,16.6): m.ball(T(5.0*G,y,z*4.0*G),.5,BRASS,F)
            m.limb(T(6.1*G,13.8,z*.6),T(4.5*G,13.2,z*5.4*G),.28,.28,STEEL); m.ball(T(5.9*G,9.8,2.5*z),(.5,.9,.9),INK,F,op=1,blend=.3)
        m.part(); m.ball(T(5.2*G,9.0,2.2),(1.3,.75,.75),INK,F,op=2)
    # ---- neck, scarf
    hc=T(1.5,26.6); ha=le*.35+D(P['head']); hl=le if lie else ha; HF=frame(L['hyaw'] if not lie else 10,hl); m.part(); m.limb(T(.2,19),hc-HF[1]*2.6-HF[0]*.9,2.35 if not fem else 1.75,2.3 if not fem else 1.7,skinm(L['skin']))
    def scarf(c):
        nk=M(c,'cloth',.20,.05,contrast=1.1,light=1.9,dark=.34); m.part(); R=frame(L['yaw'],le-.16); m.ball(T(.9,20.5),(5.5*G,1.9,5.9*G),nk,R); m.ball(T(1.2,22.0),(4.5,1.5,4.7),nk,R,blend=.45)
        m.cloth(T(4.7*G,20.8),T(6.5*G,13.0),nk,s,(5.2,1.8),(.6,.5),mid=f*1.2,th=.4,amp=.6,n=7,ph=.7,solid=1,blend=1.0)
        m.limb(T(4.9,20.4,-3.2),T(6.5,17.0,0),.3,.2,nk,op=1,blend=.5); m.limb(T(4.9,20.4,3.2),T(6.5,17.4,0),.3,.2,nk,op=1,blend=.5)
        for j,z in enumerate((.9,-.5)):
            k=T(-4.3*G,20.8,z); m.ball(k,1.1,nk,F,blend=.4); m.cloth(k,(k-f*(3.3-sw2*.18)+A_((0,-4.2-j*1.3-sw2*.28,0)) if not lie else k+s*(3+j)+u*(2.5-j))+s*z,nk,s,(.8,.5),(1.35,.35),th=.3,amp=.35,n=4,solid=1,blend=.3)
    # ---- coat
    swing=lambda x,y,k:A_((H[0]+x+k,y,0.))
    if coat in('duster','tail','jacket'):
        m.part(); m.cloth(T(-.5,20.2),T(-.3,1.2),cm,f,(4.5*G,sw*.92),(5.5*G*belly,6.8*G*belly),mid=u*0,th=.55,amp=.38,n=9,ph=.5,open0=.50,open1=.66)
        m.ball(T(-1.1,18.7),(4.7*G,2.9,sw*1.06),cm,F,blend=1.4); [m.limb(T(-.6,21.6,z*2.6),T(-.7,18.9,z*sw*.92),1.7*G,2.2*G,cm,blend=1.5) for z in(-1,1)]; m.ball(T(5.2*G,20.2,0),(4.6*G,6.5,2.5),cm,F,op=1,blend=.4) if False else None
        if coat!='jacket':
            hem=6.3 if coat=='duster' else 9.5; dr=-sw2; lift=max(0,-sw2)*.34; bot=swing(-1.6+sw2*.62,hem+lift+br*.3,0)+A_(P.get('wind',(0,0,0)),float); rag=2.8 if 'rag' in X else 1.3; fs=frame(L['yaw'])[0] if not lie else f
            if lie: bot=T(-1.2,-17.5)
            lk=0 if lie else 1
            m.part(); m.cloth(T(-.3,2.6),bot,cm,fs,(5.5*G,6.8*G),(9.0*G if not lie else 3.4*G,13.2*G if not lie else 8.6*G),mid=(-abs(sw2)*.10-.6,-.8,0),th=.5,amp=1.7,n=9,ph=.8+sw1*.10,open0=.50,open1=1.02,hem=rag,back=(3.4+max(0,-sw2)*.42)*lk)
            m.part(); m.cloth(T(-.3,2.9),bot+(A_((0,.6,0)) if not lie else u*.6+f*.3),lin,fs,(4.8*G,6.1*G),(8.3*G if not lie else 2.9*G,12.5*G if not lie else 8.0*G),mid=(-abs(sw2)*.10-.6,-.8,0),th=.3,amp=1.7,n=9,ph=.8+sw1*.10,open0=.56,open1=1.06,back=(3.3+max(0,-sw2)*.42)*lk)
        else: m.part(); m.cloth(T(-.3,2.4),T(-.5+sw1*.1,-3.0),cm,f,(5.6*G*belly,6.9*G*belly),(6.1*G*belly,7.5*G*belly),th=.5,amp=.45,n=9,open0=.62,open1=.85)
        m.part() # lapels and collar
        for z in(-1,1):
            m.poly(T(4.0*G,15.4,z*4.0*G),[(-1.0,5.2),(1.1,4.6),(2.1,2.3),(.8,1.4),(1.1,-.5),(-.9,-6.5),(-1.5,-1)],.42,cm,(nrm(s*z-f*.42),u,nrm(np.cross(s*z-f*.42,u))),ro=.2)
        if L['neck'] is None or 'highcollar' in X: m.cloth(T(-1.1,19.2),T(-1.8,22.9 if 'highcollar' in X else 21.9),cm,f,(3.9*G,4.7*G),(4.1*G,5.1*G),th=.45,open0=1.05,open1=1.25)
        if 'cape' in X: m.part(); m.cloth(T(-.6,20.8),T(-1.2,11.6),cm,f,(4.3*G,sw*.95),(6.6*G,sw*1.42),th=.5,amp=.6,n=10,open0=.6,open1=.72,hem=.5)
        if 'pockets' in X or coat=='duster': m.part(); m.box(T(2.2*G,4.6,6.3*G),(1.9,.5,.6),cm,frame(L['yaw']+48,le),ro=.2); m.ball(T(3.0*G,4.4,6.5*G),.35,BRASS,F)
    elif coat=='poncho':
        m.part(); m.cloth(T(0,21.2),T(-.4+sw1*.2,1.6),cm,f,(3.6,4.6),(8.2*G,11.2*G),mid=-u*0+A_((0,2.2,0)),th=.5,amp=.95,n=9,ph=.3,hem=1.4,solid=1)
        st=M(L['band'],'cloth',.2)
        for y,h in((4.6,.5),(6.4,.25),(9.5,.25)): m.box(T(0,y),(14,h,14),st,F,op=2,on=cm)
    elif coat=='dress':
        hem=A_((H[0]-.8+sw2*.35,1.0,0)); stp=abs(P['ff'][0]-P['bf'][0])*.20; m.part(); m.cloth(T(0,3.4),hem,cm,frame(36)[0],(3.7*G,4.5*G),(9.2*G+stp,9.8*G),mid=(-.3,2.2,0),th=.5,amp=1.35,n=12,ph=.4+sw1*.12,hem=.3,solid=1,back=2.0)
        m.part(); m.cloth(T(-2.4,3.6),T(-5.2,-6),cm,f,(2.6,4.0),(3.6,5.6),th=.5,amp=.7,n=8,solid=1,mid=-f*1.2)  # bustle
        tr=M(L['shirt'],'cloth',.35); m.part(); m.cloth(hem+A_((.15,2.1,0)),hem+A_((0,-.1,0)),tr,frame(36)[0],(9.3*G+stp,9.9*G),(9.6*G+stp,10.2*G),th=.4,amp=1.5,n=24,ph=.4,back=2.0)
        m.part(); m.tube(T(0,4.0),(3.9*G,4.6*G),(3.85*G,4.5*G),.8,leather(L['band'] or LEATH),F); m.tube(T(.2,20.4),2.2,2.0,1.1,tr,F); 
        for k in range(5): m.ball(T(4.5*G-.13*abs(k-2)-(0.9 if k>3 else 0),17.5-k*2.5),.36,SILVER,F)
        if 'bow' in X: [m.ball(T(4.4,18.9,z*1.1),(.6,.8,1.2),tr,F) for z in(-1,1)]
        ft=max(P['ff'][0],P['bf'][0]); m.part(); m.ball(A_((ft+2.6,.9+max(P['ff'][1],0),1.4)),(2.6,1.1,1.4),leather(L['boots']),fl)
    if coat=='shawl' or 'shawl' in X: sh=M(L['lining'],'cloth',.5); m.part(); m.cloth(T(-.2,20.9),T(.2,10.8),sh,f,(3.6*G,5.0*G),(6.3*G,8.9*G),th=.5,amp=.7,n=11,hem=1.2,solid=1,open0=.15,open1=.5)
    if L['neck'] is not None: scarf(L['neck'])
    if 'tie' in X: tm=cloth('#1c161e'); m.part(); [m.poly(T(4.5,18.2,z*1.3),[(-1.3,.5),(1.3,1.0),(1.3,-1.0),(-1.3,-.5)],.5,tm,(s*z,u,np.cross(s*z,u))) for z in(-1,1)]; m.ball(T(4.9,18.2),.55,tm,F)
    # ---- belts
    if L['belt'] and coat not in('dress','poncho'):
        bl=leather(L['belt']); m.part(); r=(5.0*G*belly,6.1*G*belly); m.tube(T(.1,2.6),r,r,1.05,bl,F,ro=.25); m.part(); m.box(T(r[0]+.25,2.6),(.5,1.7,2.0),GOLD,F,ro=.3); m.box(T(r[0]+.7,2.6),(.5,.85,1.1),INK,F,op=2,on=GOLD)
        if L['holster']: # cartridge belt slung over the near hip
            g=leather(LEATH if L['belt']==LEATH else L['belt']); m.part(); gb=frame(L['yaw'],le); tilt=nrm(u+s*.20); ss=nrm(np.cross(f,tilt)); m.tube(T(.1,.6),(5.4*G*belly,6.7*G*belly),(5.3*G*belly,6.6*G*belly),1.15,g,(f,tilt,ss),ro=.25)
            for k in range(13):
                a=-1.2+k*.235
                if abs(a-1.45)<.16: continue
                m.limb(T(.1,.6)+f*math.cos(a)*5.65*G*belly+ss*math.sin(a)*6.95*G*belly-tilt*.9,T(.1,.6)+f*math.cos(a)*5.65*G*belly+ss*math.sin(a)*6.95*G*belly+tilt*1.0,.36,.30,BRASS)
            hp=T(.3,-1.3,7.3*G*belly); hd=nrm(-u*1.0+f*-.10+s*.10); HB=basis(-hd,f); m.part(); m.tube(hp+hd*3.2,(1.2,.9),(2.1,1.35),4.5,g,HB,ro=.5,sq=.5); m.box(hp-hd*.6,(2.0,.5,1.2),g,HB,ro=.3); m.limb(hp+hd*4.4-HB[0]*1.9+HB[2]*.4,hp+hd*4.4+HB[0]*1.9+HB[2]*.4,.42,.42,leather(LDARK)); m.ball(hp+hd*1.6+HB[2]*1.5,.5,SILVER,F)
            if P['holstered']: revolver_grip(m,hp-hd*1.0,(HB[0],HB[1],HB[2]),M('#8a4a26','wood',.06,.4))
    if 'bandolier' in X:
        bl=leather(LEATH); m.part(); n=17; prev=None; rx,rz=5.9*G*belly,sw*.94
        for k in range(n):
            t=k/(n-1); z=(-.86+1.72*t); y=19.0-14.6*t; x=math.sqrt(max(0,1-z*z))*rx*(1.06-.06*t)+.5; p=T(x,y,z*rz)
            if prev is not None: m.limb(prev,p,1.0,1.0,bl,blend=.15)
            prev=p; nx=nrm(f*max(.1,1-abs(z))+s*z); m.limb(p+nx*.95-u*.9,p+nx*.95+u*1.1,.40,.33,BRASS)
    if L['badge']:
        m.part(); c=T(5.2*G,15.2,3.9*G); R=frame(L['yaw']+24,le); m.ball(c,(.35,1.0,1.0),GOLD,R)
        for k in range(5): a=D(90+72*k); m.limb(c,c+(R[1]*math.sin(a)+R[2]*math.cos(a))*1.85,.62,.22,GOLD); m.ball(c+(R[1]*math.sin(a)+R[2]*math.cos(a))*2.0,.34,GOLD,R)
    # ---- head
    head(m,L,hc,HF,P)
    if P['hatoff']: o=P['hatoff']; hat(m,L,A_((o[0],o[1]+(0 if o[2]<2.5 else 2.5),3.)),frame(24,-o[2]),P)
    else: hat(m,L,hc+(HF[1]*.85-HF[0]*.35 if P.get('open') and L['hat'] not in('bonnet','fur') else 0),HF,P)
    # ---- arms
    sl=cm if coat in('duster','tail','jacket','dress') else shirt; out=P.get('out') or (A_((-.30,0,.95)),A_((.42,0,-.9)))
    def joints(near):
        z=sw*.96 if near else -sw*.96; sh=T(-.4,17.0,z); a=D(P['fa' if near else 'ba'][0])-le*.3; b=a+D(P['fa' if near else 'ba'][1]); o=out[0 if near else 1]; hang=max(0,-math.sin(a)); k=.34*hang
        e=sh+nrm(A_((math.cos(a),math.sin(a),0))+o*k)*9.6; w=e+nrm(A_((math.cos(b),math.sin(b),0))+o*(k*.35)+(A_((0,0,.30)) if not near else 0))*8.6; return sh,e,w
    hp=P['hands'] or ('relax','relax'); far=joints(False); near=joints(True)
    if coat=='poncho': 
        for i,j in((0,near),(1,far)): d=nrm(j[2]-j[1]); m.part(); hand(m,j[2],d,f,F,leather(L['glove']) if L['glove'] else skinm(L['skin'])) if P['arms'] or i else None; (m.limb(j[0]-A_((0,1.5,0)),j[1],2.7,2.3,shirt,blend=.6),m.limb(j[1],j[2],2.3,1.8,shirt,blend=.6)) if P['arms'] or i else None
    else:
        if P['arms']: arm(m,L,*far,sl,F,None,False,hp[1],B=B); arm(m,L,*near,sl,F,None,True,hp[0],B=B)
        else: m.part(); m.ball(near[0],(2.9*G,2.9*G,2.6*G),sl,F); m.ball(far[0],(2.9*G,2.9*G,2.6*G),sl,F)
    if P['rot']: transform(m,rotz(D(P['rot'])),(*P['pivot'],0))
    if lie:  # settle on the ground
        low=min(a[9]-(max(a[20:23]) if a[0]==1 else a[14] if a[0]==0 else 0) for a in m.p if a[0] in(0,1)); transform(m,I3,move=(0,-low+.4,0))
    m.L=L; m.near,m.far=near,far; m.hc=hc; m.HF=HF; return m
def sprite(look,pose,anim='',w=150,h=112,ox=78,oy=22,**k):
    """Returns (image, pivot_px) with the pivot at the character's feet."""
    L=dict(DEF);L.update(look); sc=L['h']; m=figure(look,dict(pose,small=True),anim); pp=SC.PPU*sc; im=bake(m,w,h,ox,oy,ppu=pp,rim=L['rim'],**k); return im,(ox*pp,oy*pp)

FACE=dict(l=(.42,.20,.89),amb=.33,key=.70,fill=.14,shadow=.36,ao=.42)
def bust(look,pose=None,w=None,ppu=None,**k):
    """Head and shoulders turned towards the viewer, framed the same way for everybody; 128 pixels square."""
    L=dict(DEF);L.update(look); bare=L['hat'] in('none','cap','bonnet','fur'); w=w or (19.5 if bare else 23.5); dy=w*(.46 if bare else .43); ppu=ppu or 128/w
    p=dict(mood=.15,open=True); p.update(pose or {}); m=figure(dict(look,yaw=66,hyaw=64),p,'idle'); q=dict(FACE,outline=2,rim=m.L['rim']); q.update(k); return bake(m,w,w,w/2-m.hc[0]-.2,-(m.hc[1]-dy),ppu=ppu,**q)
