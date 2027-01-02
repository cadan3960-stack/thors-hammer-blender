"""The interface kit: carved timber, forged iron, stitched leather and old paper, built as height fields and lit, then reduced to palette ramps.
Every piece is a nine-slice (or a strip) whose middle repeats without a seam. Table at the bottom: name -> image, corner in units."""
import math,os,sys
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from scipy.ndimage import gaussian_filter,distance_transform_edt
from sculpt import ramp,rgb
BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16-.5
def bayer(h,w): return np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
def noise(h,w,seed,sy,sx): v=gaussian_filter(np.random.RandomState(seed).randn(h,w),(sy,sx),mode='wrap'); return v/(v.std()+1e-9)
WOOD,WOODD,IRON_,BRASS_,LEATH_,PAPER,INKC,RED_,FELT,GLASS,AMBER,BONE_,STEEL_=range(13)
RAMPS=[ramp(c,10,.13,1.9) for c in('#7a4a2a','#4a2c1e','#4c4754','#c88a30','#4a2a20','#d8bc84','#2a1a18','#b02018','#1f5a44','#281a22','#d8641c','#dcc8a0','#8c94a4')]
class Pic:
    def __init__(s,w,h,mid=None,k=0):
        s.w,s.h=w,h; s.y,s.x=np.mgrid[0:h,0:w].astype(float); s.z=np.zeros((h,w)); s.m=np.zeros((h,w),int); s.v=np.zeros((h,w)); s.g=np.ones((h,w)); s.a=np.ones((h,w),bool); s.mid=mid; s.k=k
        s.e=np.minimum(np.minimum(s.x,w-1-s.x),np.minimum(s.y,h-1-s.y))
    def tile(s,seed,sy,sx):       # noise that repeats with the middle of the nine-slice
        m=s.mid or max(s.w,s.h); n=noise(m,m,seed,sy,sx); return n[((s.y-s.k).astype(int))%m,((s.x-s.k).astype(int))%m]
    def grain(s,q,seed,vert=False,k=1.0,board=None):
        t=(lambda a,b,c:s.tile(a,c,b)) if vert else s.tile; u=s.x if vert else s.y; w=t(seed,3,26)*2.2; rings=np.sin((u+w)*.9+t(seed+1,8,30)*2.0); g=rings*.16+t(seed+2,.6,14)*.20+t(seed+3,1.2,40)*.12
        s.z[q]+=(g*.9*k)[q]; s.v[q]+=(g*.045*k)[q]
        if board:
            r=(u-s.k)%board; n=((u-s.k)//board)%max(1,(s.mid or board)//board); tone=np.random.RandomState(seed+9).uniform(-.07,.07,64)[n.astype(int)%64]; s.v[q]+=tone[q]; gr=np.minimum(r,board-1-r); s.z[q]-=(np.clip(2.2-gr,0,9)*1.1)[q]; s.v[q]-=((gr<1)*.16)[q]
    def bevel(s,q,d,r,z): t=np.clip(d/r,0,1); s.z[q]=(z*np.sqrt(np.clip(1-(1-t)**2,0,1)))[q]
    def rivet(s,cx,cy,r,mat=BRASS_,z=3.0):
        d=np.hypot(s.x-cx,s.y-cy); q=d<r+1.6; s.v[q&(d>r)]-=.20; q=d<=r; s.m[q]=mat; s.z[q]=s.z[q].mean()+z*np.sqrt(np.clip(1-(d[q]/r)**2,0,1)); s.v[q]*=.3; s.g[q]=1.6
    def out(s,amb=.16,key=.62,spec=.30,light=(-.42,.66,.62),ss=.55,dith=.9,lo=0,hi=.999):
        l=np.array(light)/np.linalg.norm(light); gy,gx=np.gradient(s.z); nx,ny,nz=-gx*ss,gy*ss,np.ones_like(gx); n=np.sqrt(nx*nx+ny*ny+1); dif=np.clip((nx*l[0]+ny*l[1]+nz*l[2])/n,0,1); hv=np.array((l[0],l[1],l[2]+1)); hv=hv/np.linalg.norm(hv); sp=np.clip((nx*hv[0]+ny*hv[1]+nz*hv[2])/n,0,1)**18
        metal=np.isin(s.m,(IRON_,BRASS_,STEEL_,GLASS)); ao=np.clip(gaussian_filter(s.z,4)-s.z,0,6)*.045; v=amb+key*dif**1.25+np.where(metal,spec*1.5,spec*.35)*sp*s.g+s.v-ao; R=np.stack(RAMPS); N=R.shape[1]; i=np.clip(np.floor(np.clip(v,lo,hi)*N+bayer(s.h,s.w)*dith),0,N-1).astype(int); o=np.zeros((s.h,s.w,4),np.uint8); o[...,:3]=np.clip(R[s.m,i],0,255); o[s.a,3]=255; return o
def octa(x,y,r,k=.62): return np.maximum(np.maximum(np.abs(x),np.abs(y))-r,(np.abs(x)+np.abs(y))*.7071-r*(.7071+k*.4142))
def board():
    """The big frame behind every full page: a carved, iron-shod timber frame around dark planks."""
    k,m=96,192; n=2*k+m; P=Pic(n,n,m,k); e=P.e; inn=e>=25; P.m[:]=WOODD; P.grain(inn,11,k=.85,board=32); P.v[inn]-=.17; P.v[inn]-=.13*np.exp(-(e[inn]-25)/16)
    fr=e<25; P.m[fr]=WOOD; hz=(np.minimum(P.y,n-1-P.y)<=np.minimum(P.x,n-1-P.x)); P.bevel(fr,np.minimum(e+1,25-e),9,7); P.grain(fr&hz,21,k=1.1); P.grain(fr&~hz,31,True,1.1); P.v[fr]-=.02
    gr=(e>=11)&(e<14); P.z[gr]-=2.2; P.v[gr]-=.10; f2=(e>=20)&(e<24); P.m[f2]=BRASS_; P.bevel(f2,np.minimum(e-19,24-e),2.2,2.6); P.v[f2]-=.06; P.v[(e<1)]-=.3; P.v[(e>=24)&(e<27)]-=.22
    mit=np.abs(np.minimum(P.x,n-1-P.x)-np.minimum(P.y,n-1-P.y))<1; P.v[mit&fr]-=.22
    for sx in(0,1):
        for sy in(0,1):
            X=P.x if not sx else n-1-P.x; Y=P.y if not sy else n-1-P.y; lo=np.minimum(X,Y); hi=np.maximum(X,Y)
            w=29-np.clip(hi-34,0,99)*.34+2.4*np.sin(hi*.19); q=(lo<w)&(hi<74-3*np.cos(lo*.5))&(lo>=0); c=np.hypot(X-29,Y-29)<15; q|=c; d=distance_transform_edt(np.pad(q,1))[1:-1,1:-1]; d=np.where(lo<d,np.minimum(d,lo+1.5),d); P.m[q]=IRON_; P.bevel(q,d,4,4.5); P.z[q]+=(P.tile(41,1.1,1.1)*.32)[q]; P.v[q]=.03+(P.tile(42,3,3)*.02)[q]; ring=np.hypot(X-29,Y-29); b=(ring>8)&(ring<11.5); P.m[b]=BRASS_; P.z[b]+=2.4*np.sqrt(np.clip(1-((ring[b]-9.75)/1.9)**2,0,1))
            sh=distance_transform_edt(~q); P.v[(sh>0)&(sh<4)]-=.16; ln=q&(np.abs(d-5.5)<.8)&(ring>13); P.z[ln]-=1.6; P.v[ln]-=.06
            for a,bb in((29,29),(62,9),(9,62),(50,15),(15,50)): P.rivet(a if not sx else n-1-a,bb if not sy else n-1-bb,4.6 if a==bb else 2.9,BRASS_ if a==bb else STEEL_)
    return P.out()
def frame_small(k=40,m=96,leather=True):
    """Inset panel: stitched leather held by a thin brass-lined wooden lip."""
    n=2*k+m; P=Pic(n,n,m,k); e=P.e; P.m[:]=LEATH_ if leather else WOODD; q=e>=8; P.z[q]+=(P.tile(3,1.3,1.3)*.30+P.tile(4,4,4)*.5)[q]; P.v[q]+=(P.tile(5,14,14)*.02)[q]-.20; P.v[q]-=.10*np.exp(-(e[q]-8)/9)
    fr=e<8; P.m[fr]=WOODD; P.bevel(fr,np.minimum(e+1,8-e),3.4,3.4); P.grain(fr,13,k=.6); P.v[fr]+=.04; b=(e>=6)&(e<8); P.m[b]=BRASS_; P.v[b]-=.16; P.v[e<1]-=.25; P.v[(e>=8)&(e<10)]-=.12
    u=np.where(np.minimum(P.x,n-1-P.x)<np.minimum(P.y,n-1-P.y),P.y,P.x); st=(np.abs(e-14)<1.1)&(((u-k)%8)<5); P.m[st]=BONE_; P.v[st]=-.20; P.z[st]+=1.2; hol=(np.abs(e-14)<1.1)&~st; P.v[hol]-=.07
    for sx in(0,1):
        for sy in(0,1):
            X=P.x if not sx else n-1-P.x; Y=P.y if not sy else n-1-P.y; q=(X+Y<27)&(np.minimum(X,Y)>=0); d=np.minimum(np.minimum(X,Y)+1.5,(27-X-Y)*.7); P.m[q]=BRASS_; P.bevel(q,d,3,3); P.v[q]=-.08; P.rivet(8.5 if not sx else n-9.5,8.5 if not sy else n-9.5,2.6,IRON_)
    return P.out(key=.66)
def slot(on=False,k=16,m=64):
    n=2*k+m; P=Pic(n,n,m,k); e=P.e; P.m[:]=WOODD; q=e>=5; P.grain(q,7,k=.55); P.v[q]-=.20; P.v[q]-=.16*np.exp(-(e[q]-5)/4); top=(P.y>=5)&(P.y<9)&q; P.v[top]-=.08
    fr=e<5; P.m[fr]=BRASS_ if on else WOOD; P.bevel(fr,np.minimum(e+1,5-e),2.6,2.4); P.v[fr]-=.0 if on else .08; P.v[e<1]-=.3
    c=(np.minimum(P.x,n-1-P.x)+np.minimum(P.y,n-1-P.y))<3; P.a&=~c
    if on: P.m[q]=RED_; P.v[q]+=.02
    return P.out()
def button(kind,k=16,m=64):
    """kind 0 plain plank, 1 chosen (burning amber with brass), 2 disabled."""
    n=2*k+m; P=Pic(n,n,m,k); e=P.e; P.m[:]=WOOD if kind==0 else AMBER if kind==1 else WOODD; P.bevel(P.a,e+1,6,5); P.grain(P.a,17+kind,k=1.0); P.v[:]-=(.06,.10,.16)[kind]
    if kind==1: P.v+=.16*np.exp(-((P.y-n/2)/(n*.34))**2)
    L=np.minimum(P.x,n-1-P.x); cap=(L>=3)&(L<11); P.m[cap]=BRASS_ if kind==1 else IRON_; P.z[cap]+=1.6*np.clip(np.minimum(L[cap]-2,11-L[cap]),0,2)/2; P.v[cap]=(-.02 if kind!=2 else -.12); P.v[(L>=11)&(L<13)]-=.18
    for sx in(6.5,n-7.5):
        for sy in(8,n-9): P.rivet(sx,sy,2.2,STEEL_ if kind!=1 else BRASS_,2.2)
    ed=e<1; P.m[ed]=WOODD if kind!=1 else BRASS_; P.v[ed]=-.24 if kind!=1 else -.02; P.a&=~((np.minimum(P.x,n-1-P.x)+np.minimum(P.y,n-1-P.y))<4); return P.out()
def tab(on,k=16,m=64):
    n=2*k+m; P=Pic(n,n,m,k); e=np.minimum(np.minimum(P.x,n-1-P.x),P.y); P.m[:]=WOOD if on else WOODD; P.bevel(P.a,e+1,5,4.5); P.grain(P.a,27,k=.8); P.v-= .02 if on else .14; b=(e>=3)&(e<5); P.m[b]=BRASS_ if on else IRON_; P.v[b]-=.06; c=np.minimum(P.x,n-1-P.x)+P.y<12; P.a&=~c; cc=(np.minimum(P.x,n-1-P.x)+P.y<15)&~c; P.v[cc]-=.10; P.v[e<1]-=.2; return P.out()
def paper(k=40,m=80,seed=3,burn=1.0):
    n=2*k+m; P=Pic(n,n,m,k); R=P.tile(seed,2.2,2.2)*1.5+P.tile(seed+1,7,7)*1.7; d=P.e-4.5-R; P.a=d>0; P.m[:]=PAPER; P.z+=P.tile(seed+2,1.6,1.6)*.16+P.tile(seed+3,9,9)*1.0; P.v+=P.tile(seed+4,10,10)*.022+P.tile(seed+5,.8,2)*.012+.17-.34*burn*np.exp(-np.maximum(d,0)/5.5)-.10*np.exp(-np.maximum(d,0)/22); P.v[(d>0)&(d<1.6)]-=.35; return P.out(key=.62,spec=0,ss=.5)
def strip_sign(w=176,h=64):
    """Hanging name board: three-slice with forked iron ends."""
    P=Pic(w,h,64,56); d=np.minimum(np.minimum(P.y-6,h-7-P.y),np.minimum(P.x,w-1-P.x)-6+6*np.sin(P.y*.22)*0); wb=np.minimum(P.x,w-1-P.x); ed=8+3*np.round(np.sin(P.y*.5)*1.2)+np.abs(P.y-h/2)*.0; P.a=(d>0)&(wb>ed); q=P.a; dd=np.minimum(d,wb-ed); P.m[:]=WOOD; P.bevel(q,dd,6,5); P.grain(q,37,k=1.2); P.v[q]-=.05; P.v[q&(dd<1.5)]-=.25
    gl=q&(np.abs(d-6)<1); P.m[gl]=BRASS_; P.v[gl]-=.05
    b=(wb>20)&(wb<30)&(P.y>=2)&(P.y<h-3); P.a|=b; P.m[b]=IRON_; P.z[b]=5+2*np.clip(np.minimum(wb[b]-19,30-wb[b]),0,2); P.v[b]=.02; P.v[(wb>=30)&(wb<33)&q]-=.16
    for x in(25,w-26): [P.rivet(x,y,2.8,BRASS_) for y in(10,h/2,h-11)]
    return P.out()
def ribbon(w=176,h=56):
    """Parchment ribbon with folded tails."""
    P=Pic(w,h,64,56); wb=np.minimum(P.x,w-1-P.x); R=P.tile(5,1,3); body=(wb>=30)&(P.y>=4+R*.5)&(P.y<h-12+R*.5); tail=(wb<46)&(P.y>=14+R*.5)&(P.y<h-2+R*.5)&(wb>np.abs(P.y-(h+12)/2)*-.55+10+R*.4); P.a=body|tail; P.m[:]=PAPER; t=tail&~body; P.v[:]=.14+P.tile(6,6,6)*.02+P.tile(7,.8,3)*.012; P.v[t]-=.22; P.v[t&(wb>27)]-=.20; d=np.minimum(P.y-4,h-12-P.y); P.v[body]-=.16*np.exp(-np.clip(d[body],0,99)/4.5); P.v[body&((d<1.5)|(wb<31.5))]-=.34; da=distance_transform_edt(np.pad(P.a,1))[1:-1,1:-1]; P.v[t&(da<1.6)]-=.3; P.z+=P.tile(8,2,2)*.14; ln=body&(np.abs(d-4.5)<.7); P.m[ln]=RED_; P.v[ln]-=.1; return P.out(key=.6,spec=0)
def plank(seed,on=False,w=232,h=48):
    """One board of the title signpost: three-slice, splintered ends, two nails."""
    P=Pic(w,h,96,68); R=np.random.RandomState(seed); wb=P.x; l=6+np.repeat(R.uniform(0,9,h//4+1),4)[:h]; r=6+np.repeat(R.uniform(0,10,h//4+1),4)[:h]; P.a=(P.x>l[:,None])&(w-1-P.x>r[:,None])&(P.y>=2+np.round(P.tile(seed,1,9)*.5))&(P.y<h-3+np.round(P.tile(seed+1,1,9)*.5)); d=distance_transform_edt(np.pad(P.a,1))[1:-1,1:-1]; P.m[:]=AMBER if on else WOOD; P.bevel(P.a,d,6,5); P.grain(P.a,seed*7+3,k=1.3); P.v[:]-=.02 if not on else .06; P.v[d<1.6]-=.3
    cr=(np.abs(P.y-h*.62-P.tile(seed+5,1,20)*1.0)<.8)&(P.x>w*.56); P.v[cr]-=.16; P.z[cr]-=1.5
    for x in(31,w-32): P.rivet(x,h/2+R.randint(-3,4),3.6,IRON_ if not on else BRASS_,3)
    return P.out()
def postv(w=40,h=160):
    P=Pic(w,h,160,0); e=np.minimum(P.x,w-1-P.x)-3; P.a=e>=0; P.m[:]=WOODD; P.bevel(P.a,e+1,13,11); P.grain(P.a,57,True,1.4); P.v[e<1]-=.25; return P.out()
def bar_frame(w=112,h=36):
    """Health bar housing: iron trough, brass lip, spear-point end. Three-slice: 20 / middle / 28 units."""
    P=Pic(w,h,16,40); y=np.abs(P.y-(h-1)/2); tip=w-4-np.clip(y-3,0,99)*1.15; L=3+np.clip(y-9,0,99)*1.0; q=(P.x>=L)&(P.x<=tip)&(y<=13); P.a=q; d=distance_transform_edt(np.pad(q,1))[1:-1,1:-1]; P.m[:]=IRON_; P.bevel(q,d,4,4); P.z+=P.tile(3,1,1)*.16; P.v+=.02; inn=q&(d>6)&(P.x<w-22)&(P.x>6); P.m[inn]=GLASS; P.z[inn]=-3; P.v[inn]-=.20; br=q&(d>4)&(d<=6)&(P.x<w-20); P.m[br]=BRASS_; P.z[br]+=1.0; P.v[br]-=.04; P.v[q&(d<1.5)]-=.26; P.rivet(w-16,(h-1)/2,4,BRASS_,3); return P.out()
def bar_fill(c,w=32,h=16):
    R=ramp(c,10,.2,1.9); y,x=np.mgrid[0:h,0:w].astype(float); t=y/(h-1); v=.62-.44*t+.34*np.exp(-((t-.18)/.10)**2)-.18*np.exp(-((t-1)/.12)**2); i=np.clip(np.floor(v*10+bayer(h,w)*.8),0,9).astype(int); o=np.zeros((h,w,4),np.uint8); o[...,:3]=np.clip(R[i],0,255); o[...,3]=255; return o
def portrait(w=132):
    """Eight-sided portrait ring, gold on forged iron, with a level boss below and horns of brass."""
    P=Pic(w,w,w,0); c=(w-1)/2; x,y=P.x-c,P.y-c+2; r=octa(x,y,50); ring=(r<7)&(r>=-5); P.a=ring.copy(); P.m[:]=IRON_; d=np.minimum(r+6,7-r); P.bevel(ring,d,4.5,5.5); P.z+=P.tile(4,1,1)*.18; g=(r>=-5)&(r<-1); P.m[g]=BRASS_; P.v[ring]+=.02; g2=(r>=3.2)&(r<5); P.m[g2]=BRASS_; P.v[g2]-=.06; P.v[ring&(r>5.9)]-=.25
    for a in range(8):
        t=(a+.5)*math.pi/4; P.rivet(c+54.2*math.cos(t),c-2+54.2*math.sin(t),4.2,BRASS_,4)
    for a in(0,2,3,4,6,1,5,7):
        if a in(1,3,5,7): continue
        t=a*math.pi/4; u=x*math.cos(t)+y*math.sin(t); v=-x*math.sin(t)+y*math.cos(t); sp=(u>54)&(u<64)&(np.abs(v)<(64-u)*.9); P.a|=sp; P.m[sp]=BRASS_; P.z[sp]=4-np.abs(v[sp])*.6; P.v[sp]=-.02
    by=y-51; bd=np.hypot(x*.82,by*1.0); b=bd<13.5; P.a|=b; P.m[b]=IRON_; P.z[b]=6*np.sqrt(np.clip(1-(np.maximum(bd[b]-9,0)/5)**2,0,1)); P.v[b]=0; q=(bd>8.6)&(bd<11); P.m[q]=BRASS_; q=bd<=8.6; P.m[q]=GLASS; P.z[q]=2; P.v[q]-=.16; a=P.out(); return a
def cylinder(n=6,w=88):
    """Revolver cylinder seen from behind, n chambers; the cartridges are separate so they can be spent one at a time."""
    P=Pic(w,w,w,0); c=(w-1)/2; x,y=P.x-c,P.y-c; r=np.hypot(x,y); th=np.arctan2(y,x); fl=np.cos(th*n+ (math.pi if n%2==0 else 0)+math.pi/2*0); R=41-2.6*np.clip(np.cos(n*(th+math.pi/2)+math.pi),.55,1)*2; P.a=r<R; P.m[:]=STEEL_; P.bevel(P.a,R-r,7,7); P.v+=.02-.06*(r/41)+.05*np.cos(th*2-1.6); P.z+=P.tile(3,.7,3)*.08; P.v[(R-r<1.5)&P.a]-=.3
    for k in range(n):
        t=-math.pi/2+k*2*math.pi/n; q=np.hypot(x-25*math.cos(t),y-25*math.sin(t)); rr=9.2 if n<7 else 7.8; h=q<rr; P.m[h]=GLASS; P.z[h]=-5; P.v[h]-=.22; l=(q>=rr)&(q<rr+2); P.v[l]-=.12
    h=r<7.5; P.m[h]=BRASS_; P.z[h]=7+3*np.sqrt(np.clip(1-(r[h]/7.5)**2,0,1)); h=r<2.4; P.v[h]-=.35; l=(r>=7.5)&(r<9.5); P.v[l]-=.2; return P.out()
def cartridge(w=20,c=BRASS_,cap=STEEL_):
    P=Pic(w,w,w,0); k=(w-1)/2; r=np.hypot(P.x-k,P.y-k); P.a=r<k+.3; P.m[:]=c; P.bevel(P.a,k+.5-r,2.6,3); q=np.abs(r-k*.62)<.8; P.v[q]-=.14; q=r<k*.42; P.m[q]=cap; P.z[q]+=1.2; P.v[r>k-.6]-=.25; P.v+=.06; return P.out()
def shell(kind,w=14,h=34):
    """Standing round for tube and break guns: 0 shotgun shell, 1 rifle cartridge."""
    P=Pic(w,h,w,0); c=(w-1)/2; x=np.abs(P.x-c); y=h-1-P.y; hw=np.full_like(y,5.6)
    if kind: hw=np.where(y<20,5.2,np.where(y<24,5.2-(y-20)*.45,3.5*np.sqrt(np.clip(1-((y-24)/9)**2,0,1))))
    else: hw=np.where(y<27,5.4,4.6)
    hw=np.where(y<3,6.2,hw); hw=np.where((y>=3)&(y<4.2),4.4,hw); P.a=(x<=hw)&(y<(33 if kind else 29)); P.m[:]=BRASS_; P.z=5*np.sqrt(np.clip(1-(x/np.maximum(hw,.5)*.95)**2,0,1)); 
    if kind: P.m[y>=23]=LEATH_; P.v[y>=23]+=.16
    else: P.m[y>=9]=RED_; P.v[y>=26]-=.14
    P.v[(x>hw-1)]-=.18; P.v+=.05; return P.out()
def keycap(w=48,h=32):
    P=Pic(w,h,16,16); e=P.e; P.m[:]=IRON_; P.a=~((np.minimum(P.x,w-1-P.x)+np.minimum(P.y,h-1-P.y))<5); P.bevel(P.a,e+1,5,5); P.v-=.08; q=(e>=5)&(P.y<h-9); P.m[q]=WOODD; P.z[q]=4.6; P.v[q]-=.06; b=(e>=3)&(e<5); P.m[b]=BRASS_; P.v[b]-=.16; P.v[e<1]-=.25; return P.out()
def felt(k=56,m=128):
    """Card table: green baize inside a padded rail with brass tacks."""
    n=2*k+m; P=Pic(n,n,m,k); e=P.e; cr=np.minimum(P.x,n-1-P.x),np.minimum(P.y,n-1-P.y); rad=46; cx,cy=np.maximum(rad-cr[0],0),np.maximum(rad-cr[1],0); e=np.where((cr[0]<rad)&(cr[1]<rad),rad-np.hypot(cx,cy),e); P.a=e>=0; P.m[:]=FELT; P.z+=P.tile(3,.7,.7)*.12; P.v+=P.tile(4,16,16)*.018-.14-.14*np.exp(-np.maximum(e-24,0)/9)
    r=(e<24)&(e>=0); P.m[r]=LEATH_; P.bevel(r,np.minimum(e+1,17-e),8,8); P.z[r]+=(P.tile(5,1.4,1.4)*.25)[r]; P.v[r]+=.05; w=(e>=17)&(e<24); P.m[w]=WOOD; P.z[w]=3; P.bevel(w,np.minimum(e-16,24-e),3,3); P.v[w]=-.06; P.v[(e>=0)&(e<1.5)]-=.28; P.v[(e>=24)&(e<26)]-=.14
    for s in range(4):
        for t in np.arange(rad,n-rad+1,32): X,Y=((t,14.5),(t,n-15.5),(14.5,t),(n-15.5,t))[s]; P.rivet(X,Y,2.2,BRASS_,2)
    gl=np.abs(e-32)<.8; P.m[gl]=BRASS_; P.v[gl]-=.24; return P.out()
def card(back=False,w=80,h=112):
    P=Pic(w,h,w,0); cr=np.minimum(P.x,w-1-P.x),np.minimum(P.y,h-1-P.y); P.a=~((cr[0]<5)&(cr[1]<5)&(np.hypot(5-cr[0],5-cr[1])>5)); e=P.e; P.m[:]=PAPER; P.v+=.20+P.tile(3,5,5)*.014+P.tile(4,.7,.7)*.008-.10*np.exp(-e/3); P.v[e<1]-=.36
    if back:
        q=e>=6; P.m[q]=RED_; P.v[q]=-.06+.02*P.tile(5,4,4)[q]; u,v=(P.x-w/2)/9.0,(P.y-h/2)/9.0; d=np.abs(((u+v)%2)-1)+np.abs(((u-v)%2)-1); L=q&(e>=9)&((np.abs(d-1)<.16)|(d<.28)); P.m[L]=BONE_; P.v[L]=.02; b=(e>=6)&(e<7.2)|(e>=8)&(e<9.2); P.m[b]=BONE_; P.v[b]=.04; r=np.hypot(P.x-(w-1)/2,P.y-(h-1)/2); c=r<15; P.m[c]=RED_; P.v[c]=-.14; s=(np.abs(r-13)<1.1); P.m[s]=BONE_; P.v[s]=.05
        x,y=P.x-(w-1)/2,P.y-(h-1)/2+1; sk=(np.hypot(x/7.2,(y+1)/6.4)<1)|((np.abs(x)<4)&(y>3)&(y<9)); sk&=~((np.hypot(np.abs(x)-3,(y+.5))<2)|((np.abs(x)<1)&(y>2)&(y<4.2))|((y>5.5)&(np.abs(np.abs(x)-1.4)<.55))); P.m[sk]=BONE_; P.v[sk]=.10
    return P.out(spec=0,key=.56)
def ornament(w=320,h=28):
    """Scrolled brass divider, thin towards the ends, with a cartridge-star in the middle."""
    s=3; i=Image.new('L',(w*s,h*s)); d=ImageDraw.Draw(i); cx,cy=w*s/2,h*s/2
    for e in(-1,1):
        pts=[(cx+e*(20+t*(w/2-24))*s,cy+math.sin(t*9)*3.2*s*(1-t)) for t in np.linspace(0,1,80)]
        for a,b,t in zip(pts,pts[1:],np.linspace(0,1,79)): d.line((*a,*b),255,int(max(1,(2.6-2.1*t)*s)))
        for c,r,st in((44,8.5,0),(74,6.5,1),(100,4.8,0)):
            q=[(cx+e*(c+r*(1-k*.13)*math.cos(k)*.9)*s,cy+((-1)**st)*(r*(1-k*.13)*math.sin(k)-r*.3)*s) for k in np.linspace(0,5.6,40)]; [d.line((*a,*b),255,int(1.7*s)) for a,b in zip(q,q[1:])]
    d.polygon([(cx+r*s*math.sin(k*math.pi/5),cy-r*s*math.cos(k*math.pi/5)) for k in range(10) for r in((13.5 if k%2==0 else 5.6),)],fill=255); m=np.array(i.resize((w,h),Image.LANCZOS))>110; P=Pic(w,h,h,0); P.a=m; D=distance_transform_edt(np.pad(m,1))[1:-1,1:-1]; P.m[:]=BRASS_; P.bevel(m,D,3,3.4); P.v+=.04; r=np.hypot(P.x-(w-1)/2,P.y-(h-1)/2); P.v[(r<3.2)]-=.25; o=P.out(); sh=np.zeros_like(o); sh[1:,1:,3]=(m[:-1,:-1]*200).astype(np.uint8); sh[...,:3]=(16,8,12); sh[m]=o[m]; return sh
def brush(c,w=208,h=44,seed=4):
    """One sweep of paint, used behind a chosen line. Three-slice."""
    R=np.random.RandomState(seed); y,x=np.mgrid[0:h,0:w].astype(float); st=np.repeat(R.uniform(0,26,h//2+1),2)[:h]; en=np.repeat(R.uniform(0,34,h//2+1),2)[:h]; n=noise(64,64,seed,.7,9)[:, (x[0].astype(int)-72)%64][y[:,0].astype(int)%64]; top=3+noise(1,64,seed+1,0.01,5)[0][(x[0].astype(int)-72)%64]*1.0; bot=h-4+noise(1,64,seed+2,0.01,5)[0][(x[0].astype(int)-72)%64]*1.0
    q=(x>st[:,None])&(w-1-x>en[:,None])&(y>=top)&(y<=bot); t=(y/h); a=np.where(q,1,0)*np.clip(.90+n*.10,0,1); thin=(n<-1.75)&q; a[thin]*=.5; L=ramp(c,10,.2,1.6); i=np.clip(np.floor((.50-.18*t+n*.05)*10+bayer(h,w)*.8),0,9).astype(int); o=np.zeros((h,w,4),np.uint8); o[...,:3]=np.clip(L[i],0,255); o[...,3]=(np.round(a*6)/6*235).astype(np.uint8); return o
def shade(w=64,h=32):
    """Soft dark plate for words laid over the world. Three-slice, fading at the ends."""
    y,x=np.mgrid[0:h,0:w].astype(float); e=np.minimum(x,w-1-x); a=np.clip(e/24,0,1)**.8*.74; a=np.floor(a*10+bayer(h,w)*.9)/10; o=np.zeros((h,w,4),np.uint8); o[...,:3]=(16,9,14); o[...,3]=np.clip(a*255,0,200).astype(np.uint8); return o
def glowbox(k=24,m=32):
    n=2*k+m; P=Pic(n,n,m,k); a=np.clip(1-np.abs(P.e-12)/12,0,1)**1.6; o=np.zeros((n,n,4),np.uint8); o[...,:3]=(255,178,70); o[...,3]=(a*190).astype(np.uint8); return o
def vignette(w=160,h=90):
    y,x=np.mgrid[0:h,0:w].astype(float); d=np.hypot((x-(w-1)/2)/(w/2),(y-(h-1)/2)/(h/2)); a=np.clip((d-.55)/.85,0,1)**1.5; o=np.zeros((h,w,4),np.uint8); o[...,:3]=(8,3,10); o[...,3]=np.clip(a*255+bayer(h,w)*5,0,245).astype(np.uint8); return o
def stamp(t,col=(176,24,18),deg=-14):
    f=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../fonts/rye.ttf'),52); b=f.getbbox(t); w,h=b[2]-b[0]+44,b[3]-b[1]+36; i=Image.new('L',(w,h)); d=ImageDraw.Draw(i); d.rounded_rectangle((3,3,w-4,h-4),10,outline=255,width=5); d.rounded_rectangle((11,11,w-12,h-12),6,outline=255,width=2); d.text((22-b[0],18-b[1]),t,255,f); a=np.array(i).astype(float); n=noise(h,w,len(t),1.2,1.2); a[n<-1.05]*=.25; i=Image.fromarray(a.astype(np.uint8)).rotate(-deg,Image.BICUBIC,expand=True); i=i.resize((i.width*2//3,i.height*2//3),Image.LANCZOS); a=np.array(i); o=np.zeros((*a.shape,4),np.uint8); o[...,:3]=col; o[...,3]=np.where(a>90,225,np.where(a>40,120,0)); return o
def reticle(w=120):
    P=Pic(w,w,w,0); c=(w-1)/2; x,y=P.x-c,P.y-c; r=np.hypot(x,y); th=(np.degrees(np.arctan2(y,x))+360)%360; k=(np.abs(r-50)<2.2)|((np.abs(r-42)<.9)&((th%15)<9)); t=(np.minimum(np.abs(x),np.abs(y))<1.3)&(r>34)&(r<58); o=np.zeros((w,w,4),np.uint8); m=k|t; g=gaussian_filter(m.astype(float),1.2)>.1; o[g]=(20,8,12,170); o[k]=(246,222,170,255); o[t]=(232,58,42,255); return o
def eye(w=56,h=36):
    """The Dead Man's Eye: an open eye with a flame-coloured iris."""
    P=Pic(w,h,w,0); x,y=(P.x-(w-1)/2)/(w/2-2),(P.y-(h-1)/2)/(h/2-2); q=np.abs(y)<(1-x*x)*.96; P.a=q; P.m[:]=BONE_; P.v+=.06-.2*np.abs(x); r=np.hypot(P.x-(w-1)/2,P.y-(h-1)/2); i=r<12; P.m[i]=AMBER; P.v[i]=.10-.16*(r[i]/12)+.10*np.cos(np.arctan2(P.y-h/2,P.x-w/2)[i]*9); P.m[r<5]=INKC; P.v[r<5]=-.3; P.v[(r>=11)&(r<13)]-=.3; ed=q&(np.abs(y)>(1-x*x)*.96-.16); P.m[ed]=INKC; P.v[ed]=-.25; s=np.hypot(P.x-w/2+4,P.y-h/2+4)<2; P.m[s]=PAPER; P.v[s]=.5; return P.out()
def im(a): return Image.fromarray(a,'RGBA')
def all_():
    O={}; 
    def add(n,a,piv=None,ppu=2): i=im(a) if isinstance(a,np.ndarray) else a; O[n]=(i,piv or (i.width/2,i.height/2),ppu)
    add('k_board',board()); add('k_leather',frame_small()); add('k_plank',frame_small(leather=False)); add('k_slot',slot()); add('k_slotsel',slot(True)); [add(n,button(i)) for i,n in enumerate(('k_btn','k_btnsel','k_btnoff'))]; add('k_tab',tab(False)); add('k_tabsel',tab(True)); add('k_paper',paper()); add('k_note',paper(28,48,13,.7)); add('k_sign',strip_sign()); add('k_ribbon',ribbon())
    for s in range(6): add(f'k_plank{s}',plank(s+1)); add(f'k_plankon{s}',plank(s+1,True))
    add('k_post',postv()); add('k_bar',bar_frame()); [add('k_fill_'+n,bar_fill(c)) for n,c in(('red','#c8201a'),('gold','#d8902a'),('green','#4f9a46'),('eye','#e0662a'),('blue','#4a78b0'),('ghost','#e8c890'))]; add('k_portrait',portrait()); [add(f'k_cyl{n}',cylinder(n)) for n in(5,6,7,8)]; add('k_round',cartridge()); add('k_shell0',shell(0)); add('k_shell1',shell(1)); add('k_key',keycap()); add('k_felt',felt()); add('k_card',card()); add('k_cardb',card(True)); add('k_orn',ornament()); add('k_brush',brush('#a82418')); add('k_brushg',brush('#c07a24',seed=9)); add('k_brushd',brush('#33222a',seed=7)); add('k_shade',shade()); add('k_glow',glowbox()); add('k_vig',vignette(),ppu=.25); add('k_ret',reticle()); add('k_eye',eye())
    for n,t in(('paid','PAID'),('dead','DEAD'),('taken','TAKEN'),('done','DONE'),('gone','FLED')): add('st_'+n,stamp(t))
    return O
if __name__=='__main__':
    import time; t=time.time(); O=all_(); print(len(O),round(time.time()-t,1)); o=Image.new('RGBA',(1900,1500),(92,70,84,255)); x=y=m=0
    for n,(i,_,_) in O.items():
        if x+i.width>1890: x=0;y+=m+8;m=0
        o.alpha_composite(i,(x,y)); x+=i.width+8; m=max(m,i.height)
    o.crop((0,0,1900,y+m+8)).convert('RGB').save(sys.argv[1])
