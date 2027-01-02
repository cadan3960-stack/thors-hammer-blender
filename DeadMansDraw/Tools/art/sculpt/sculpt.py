"""Python front end for sculpt.cpp: build a Model out of soft forms, then bake() it to pixel art.
Units are game units; PPU pixels are baked per unit. Everything is original geometry defined in code."""
import os, math, ctypes, subprocess, hashlib, colorsys
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); PPU=2
def _lib():
    src=os.path.join(HERE,'sculpt.cpp'); h=hashlib.md5(open(src,'rb').read()).hexdigest()[:10]; d=os.path.join(HERE,'__pycache__'); os.makedirs(d,exist_ok=True); so=f'{d}/sculpt_{h}.so'
    if not os.path.exists(so):
        tmp=f'{so}.{os.getpid()}'; subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',tmp,src]); os.replace(tmp,so)
    return ctypes.CDLL(so)
LIB=None
TEX=dict(none=0,cloth=1,leather=2,wood=3,metal=4,hair=5,stone=6,skin=7,plaid=8,leaf=9,hide=10,ribbed=11,engrave=12,plaster=13)
def rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
def ramp(base,n=8,dark=.16,light=1.75,cool=(34,18,62),warm=(255,206,140),ck=.42,wk=.26):
    """Hue-shifted ramp: shadows sink into violet ink, lights climb towards sunset."""
    b=rgb(base) if isinstance(base,str) else np.array(base,float); light=max(1.12,min(light,250/max(b.max(),1))); out=[]; m=(n-1)*.52
    for i in range(n):
        if i<m: k=i/m; c=b*(dark+(1-dark)*k**1.15); c=c*(1-(1-k)*ck)+np.array(cool)*(1-k)*ck*.55
        else: k=(i-m)/(n-1-m); c=np.minimum(255,b*(1+(light-1)*k)+k*14); c=c*(1-k*wk)+np.array(warm)*k*wk
        out.append(c)
    return np.array(out)
class Mat:
    def __init__(s,base,tex='none',bump=0,spec=0,rim=1,emit=0,contrast=1.15,var=0,n=8,**k): s.base=base;s.r=base if isinstance(base,np.ndarray) else ramp(base,n,**k); s.v=(TEX[tex],bump,spec,rim,emit,contrast,var)
    def row(s): a=np.zeros(40,np.float32); a[0]=len(s.r); a[1:1+len(s.r)*3]=s.r.ravel(); a[31:38]=s.v; return a
I3=((1,0,0),(0,1,0),(0,0,1))
def nrm(v): v=np.array(v,float); l=np.linalg.norm(v); return v/l if l>1e-9 else np.array((0,1,0.))
def basis(y,x=(1,0,0)):
    """Frame whose y axis follows y and whose x axis is as close to x as possible."""
    y=nrm(y); x=np.array(x,float); x=x-y*np.dot(x,y)
    if np.linalg.norm(x)<1e-3: x=np.array((0,0,1.))-y*y[2]
    x=nrm(x); return (x,y,np.cross(x,y))
class Model:
    def __init__(s): s.p=[];s.m=[];s.mi={};s.grp=0;s.seed=0;s.defaults={}
    def mat(s,m):
        if id(m) not in s.mi: s.mi[id(m)]=len(s.m); s.m.append(m)
        return s.mi[id(m)]
    def part(s): s.grp+=1; return s.grp
    def _add(s,t,mat,pr,blend=0,op=0,grp=None,ts=1,seed=None,on=None):
        s.seed+=1; a=np.zeros(40,np.float32); a[0]=t;a[1]=s.mat(mat);a[2]=blend;a[3]=op;a[4]=s.grp if grp is None else grp;a[5]=ts;a[6]=(s.seed*.618)%1+.01 if seed is None else seed; a[7]=0 if on is None else s.mat(on)+1; pr=np.concatenate([np.ravel(np.array(q,float)) for q in pr]); a[8:8+len(pr)]=pr; s.p.append(a)
    def limb(s,a,b,r1,r2,mat,**k): s._add(0,mat,(a,b,r1,r2),**k)
    def ball(s,c,r,mat,b=I3,**k): s._add(1,mat,(c,*b,(r,r,r) if np.isscalar(r) else r),**k)
    def box(s,c,h,mat,b=I3,ro=.3,**k): s._add(2,mat,(c,*b,h,min(ro,min(h)*.98)),**k)
    def tube(s,c,r0,r1,h,mat,b=I3,ro=.2,shell=0,sq=0,**k): r0=(r0,r0) if np.isscalar(r0) else r0; r1=(r1,r1) if np.isscalar(r1) else r1; s._add(3,mat,(c,*b,r0,r1,h,ro,shell,sq),**k)
    def rod(s,a,b,r0,r1,mat,x=(1,0,0),**k): a=np.array(a,float);b=np.array(b,float); s.tube((a+b)/2,r0,r1,np.linalg.norm(b-a)/2,mat,basis(b-a,x),**k)
    def brim(s,c,rx,rz,th,curl,droop,mat,b=I3,wob=0,**k): s._add(4,mat,(c,*b,rx,rz,th,curl,droop,wob),**k)
    def cloth(s,a,b,mat,fwd,r0,r1,mid=(0,0,0),th=.35,amp=0,n=9,ph=0,open0=0,open1=0,hem=0,solid=0,back=0,**k): s._add(5,mat,(a,b,mid,fwd,r0,r1,th,amp,n,ph,open0,open1,hem,solid,back),**k)
    def arc(s,c,R,r,half,mat,b=I3,sq=1,**k): s._add(6,mat,(c,*b,R,r,half,sq),**k)
    def poly(s,c,pts,depth,mat,b=I3,ro=.2,**k): assert len(pts)<=8,len(pts); s._add(7,mat,(c,*b,depth,ro,len(pts),np.array(pts,float).ravel()),**k)
LIGHT=dict(l=(.34,.60,.72),amb=.25,key=.66,fill=.14,rimk=1.0,rim=(255,168,96),outline=1,dither=.10,shadow=.62,ao=.8,edge=.62,ink=(10,6,14))
def bake(m,w,h,ox,oy,pitch=.05,ppu=None,ss=3,ids=False,**lt):
    """w,h and the origin are in units; returns an RGBA image w*ppu by h*ppu."""
    global LIB
    if LIB is None: LIB=_lib()
    ppu=ppu or PPU; q=dict(LIGHT); q.update(lt); W,H=int(round(w*ppu)),int(round(h*ppu)); P=np.stack(m.p).astype(np.float32); M=np.stack([x.row() for x in m.m]).astype(np.float32)
    pp=np.array([ppu,ox,oy,W,H,ss,pitch,*q['l'],q['amb'],q['key'],q['fill'],q['rimk'],*q['rim'],q['outline'],q['dither'],q['shadow'],q['ao'],q['edge'],*q['ink'],0],np.float32); out=np.zeros((H,W,4),np.uint8)
    f=lambda a:a.ctypes.data_as(ctypes.c_void_p); I=np.zeros((H,W),np.int16); LIB.render(f(P),len(P),f(M),len(M),f(pp),f(out),f(I),None); im=Image.fromarray(out,'RGBA'); return (im,I) if ids else im
