"""Tiny shaded pixel-art rasteriser. Every sprite in the game is drawn with these primitives so that
light direction, ramps, outlines and dithering are identical everywhere. y is UP, origin = canvas origin."""
import numpy as np
from PIL import Image, ImageDraw

BAYER = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.0 - 0.47

def hexc(h):
    h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def ramp(*hs): return np.array([hexc(h) for h in hs],float)
def mix(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def autoramp(h,n=5,lo=.34,hi=1.5,cool=(40,20,60),warm=(255,214,150)):
    """Hue-shifted ramp around a base colour: shadows go cool/purple, lights go warm."""
    b=hexc(h); out=[]
    for i in range(n):
        t=i/(n-1)
        if t<.5:
            k=t/.5; f=lo+(1-lo)*k; c=mix(tuple(v*f for v in b),cool,(1-k)*.16)
        else:
            k=(t-.5)/.5; f=1+(hi-1)*k; c=mix(tuple(min(255,v*f) for v in b),warm,k*.16)
        out.append(c)
    return np.array(out,float)

class Canvas:
    def __init__(s,w,h,ox=0,oy=0,light=(.38,.62,.68)):
        s.w,s.h,s.ox,s.oy=w,h,ox,oy
        s.rgb=np.zeros((h,w,3)); s.a=np.zeros((h,w),bool); s.pid=np.zeros((h,w),int); s.n=0
        l=np.array(light,float); s.light=l/np.linalg.norm(l)
        yy,xx=np.mgrid[0:h,0:w]; s.X=xx+.5-ox; s.Y=(h-1-yy)+.5-oy
        s.dith=np.tile(BAYER,(h//4+1,w//4+1))[:h,:w]
        s.dither=.38
    def _put(s,mask,shade,rmp,edge=True):
        if not mask.any(): return
        s.n+=1
        n=len(rmp); v=np.clip(shade,0,.9999)*n
        idx=np.clip(np.floor(v+s.dith*s.dither),0,n-1).astype(int)
        s.rgb[mask]=rmp[idx[mask]]; s.a|=mask
        s.pid[mask]=s.n if edge else s.pid[mask]
    def _lit(s,nx,ny,bias=0,amb=.25,k=.60):
        nz=np.sqrt(np.clip(1-nx*nx-ny*ny,0,1)); d=nx*s.light[0]+ny*s.light[1]+nz*s.light[2]
        return amb+k*np.clip(d,-.4,1)+bias
    def capsule(s,p0,p1,r0,r1,rmp,bias=0,edge=True):
        p0=np.array(p0,float);p1=np.array(p1,float); d=p1-p0; L2=max(d@d,1e-6)
        t=np.clip(((s.X-p0[0])*d[0]+(s.Y-p0[1])*d[1])/L2,0,1)
        dx=s.X-(p0[0]+d[0]*t); dy=s.Y-(p0[1]+d[1]*t); r=r0+(r1-r0)*t
        q=np.hypot(dx,dy); m=q<=r; rr=np.maximum(r,.01)
        s._put(m,s._lit(dx/rr*.92,dy/rr*.92,bias),rmp,edge)
    def ellipse(s,c,rx,ry,rmp,rot=0,bias=0,edge=True):
        x=s.X-c[0];y=s.Y-c[1];ca,sa=np.cos(rot),np.sin(rot)
        u=(x*ca+y*sa)/rx;v=(-x*sa+y*ca)/ry; m=u*u+v*v<=1
        s._put(m,s._lit((u*ca-v*sa)*.92,(u*sa+v*ca)*.92,bias),rmp,edge)
    def _pmask(s,pts):
        im=Image.new('1',(s.w*3,s.h*3)); q=[((x+s.ox)*3,(s.h-(y+s.oy))*3) for x,y in pts]
        ImageDraw.Draw(im).polygon(q,fill=1)
        return np.asarray(im).reshape(s.h,3,s.w,3).sum((1,3))>=5
    def poly(s,pts,rmp,bias=0,cyl=.85,ny=.15,edge=True,folds=None):
        """Filled polygon lit as if wrapped around a vertical cylinder; folds=(freq,amp,phase) adds cloth creases."""
        m=s._pmask(pts)
        if not m.any(): return m
        any_=m.any(1); L=np.where(any_,m.argmax(1),0); R=np.where(any_,s.w-1-m[:,::-1].argmax(1),1)
        c=((L+R)/2)[:,None]; hw=np.maximum((R-L)/2+.7,1)[:,None]
        nx=(np.arange(s.w)[None]-c)/hw*cyl
        sh=s._lit(np.clip(nx,-.97,.97),np.full_like(nx,ny)*np.sqrt(np.clip(1-nx*nx,0,1)),bias)
        if folds: f,am,ph=folds; sh=sh+am*np.sin((s.X+s.Y*.22)*f+ph)
        s._put(m,sh,rmp,edge); return m
    def flat(s,pts,col,edge=False):
        m=s._pmask(pts); 
        if m.any():
            s.rgb[m]=col; s.a|=m
            if edge: s.n+=1; s.pid[m]=s.n
    def px(s,x,y,col):
        i=int(s.h-1-np.floor(y+s.oy)); j=int(np.floor(x+s.ox))
        if 0<=i<s.h and 0<=j<s.w: s.rgb[i,j]=col; s.a[i,j]=True
    def line(s,p0,p1,col):
        n=int(max(abs(p1[0]-p0[0]),abs(p1[1]-p0[1]))*1.5)+1
        for i in range(n+1): t=i/n; s.px(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t,col)
    def finish(s,outline=(16,10,18),inner=.62,rim=None,rim_k=.5,back=-1):
        """Inner part edges, warm rim light on the back/top contour, then a 1px dark outline."""
        a=s.a; p=s.pid; rgb=s.rgb
        if inner<1:
            e=np.zeros_like(a)
            for dy,dx in((0,1),(1,0)):
                q=np.roll(p,(dy,dx),(0,1)); aq=np.roll(a,(dy,dx),(0,1)); e|=(q>p)&a&aq
            rgb[e]*=inner
        if rim is not None:
            up=np.roll(a,1,0); up[0]=False; bk=np.roll(a,-back,1)
            r=a&(~up|~bk)&(s.Y>2)
            rgb[r]=rgb[r]*(1-rim_k)+np.array(rim)*rim_k
        out=np.zeros((s.h,s.w,4),np.uint8); out[...,:3]=np.clip(rgb,0,255); out[...,3]=a*255
        if outline is not None:
            o=np.zeros_like(a)
            o[1:]|=a[:-1];o[:-1]|=a[1:];o[:,1:]|=a[:,:-1];o[:,:-1]|=a[:,1:]; o&=~a
            out[o]=(*outline,255)
        return Image.fromarray(out,'RGBA')

def sheet(imgs,cols,pad=4,bg=(74,66,84),scale=3,labels=None):
    w=max(i.width for i in imgs)+pad; h=max(i.height for i in imgs)+pad; rows=-(-len(imgs)//cols)
    o=Image.new('RGBA',(w*cols,h*rows),(*bg,255))
    for k,i in enumerate(imgs): o.alpha_composite(i,((k%cols)*w+pad//2,(k//cols)*h+(h-i.height)-pad//2))
    return o.resize((o.width*scale,o.height*scale),0).convert('RGB')
