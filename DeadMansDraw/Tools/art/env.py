"""Skies, parallax layers, terrain textures and clouds."""
from raster import *
import math
from scipy.ndimage import gaussian_filter, gaussian_filter1d
def noise1(n,seed,octs=((64,1),(23,.5),(9,.25),(4,.12)),wrap=True):
    R=np.random.RandomState(seed); o=np.zeros(n)
    for s,a in octs: v=gaussian_filter1d(R.randn(n),s/2.2,mode='wrap' if wrap else 'nearest'); o+=a*v/v.std()
    return o
def noise2(h,w,seed,sy,sx):
    v=gaussian_filter(np.random.RandomState(seed).randn(h,w),(sy,sx),mode='wrap'); return v/v.std()
def quant(v,rmp,d=.5,mask=None):
    h,w=v.shape; n=len(rmp); dz=np.tile(BAYER,(h//4+1,w//4+1))[:h,:w]
    i=np.clip(np.floor(np.clip(v,0,.9999)*n+dz*d),0,n-1).astype(int); o=np.zeros((h,w,4),np.uint8); o[...,:3]=rmp[i]; o[...,3]=255 if mask is None else mask*255
    return o
def img(a): return Image.fromarray(a,'RGBA')
SKY={ # top -> horizon
 'day':['#3a5aa0','#4a74b8','#6492cc','#86b0da','#aecce0','#d8dccc','#f2dcb0'],
 'dusk':['#2c1c4c','#4c2860','#7c3468','#b2465e','#dc6a48','#f29a4a','#fccc6c'],
 'night':['#080a1e','#0c1230','#121c44','#1a2a58','#26406e','#345680','#4a6c8c'],
 'dusk_cold':['#1c2450','#32386e','#565088','#86689a','#bc8698','#e4ac94','#f8d8a8'],
 'day_cold':['#345a92','#4a78aa','#6a98bc','#8cb4cc','#b0cdd8','#cfdfe0','#e6ebe2'],
 'ghost':['#12141e','#1c222c','#2a343c','#3c4a4e','#525f5e','#6c7670','#8a8e80']}
def sky(name):
    H,W=360,640; pal=ramp(*SKY[name]); y=np.linspace(0,1,H)[:,None]**1.15; n=noise2(H,W,5,3,60)*.012
    v=np.broadcast_to(y,(H,W))*1.12+n; o=quant(np.clip(v,0,.999),np.array([pal[min(6,int(i/3))]+(pal[min(6,int(i/3)+1)]-pal[min(6,int(i/3))])*((i%3)/3) for i in range(19)]),.9)
    if name in('night','ghost'):
        R=np.random.RandomState(4)
        for _ in range(170 if name=='night' else 40):
            x,yy=R.randint(0,W),int(R.rand()**1.6*230); b=R.choice([110,160,220,255]); o[yy,x,:3]=(b,b,min(255,b+20))
            if b==255 and R.rand()<.4:
                for a,c in((0,1),(1,0),(0,-1),(-1,0)): o[max(0,yy+a),(x+c)%W,:3]=(90,110,150)
    return img(o)
def cloud(seed,w=180,h=52):
    R=np.random.RandomState(seed); yy,xx=np.mgrid[0:h,0:w]; d=np.full((h,w),-9.); sh=np.zeros((h,w))
    for _ in range(26):
        t=R.rand(); cx=w*(.12+.76*t); top=math.sin(t*math.pi)**.8; cy=h*.80-R.rand()*h*.52*top; r=5+R.rand()*13*top+2
        q=1-((xx-cx)/(r*1.7))**2-((yy-cy)/r)**2; m=q>0; s=.5-(yy-cy)/r*.34-(xx-cx)/(r*1.7)*.12; sh=np.where(m,np.maximum(sh*.55,s),sh); d=np.maximum(d,q)
    m=(d>0)&(yy<h*.82+np.random.RandomState(seed).randint(0,2)); return img(quant(sh,ramp('#8a86a8','#aaa4bc','#ccc4cc','#e8dccf','#fff4de'),.5,m))
def mesas(W,H,seed,rmp,count,hmin,hmax,base=18,detail=1.0,flat=.72):
    R=np.random.RandomState(seed); top=np.zeros(W); sid=np.zeros(W); xs=np.arange(W)
    for k in range(count):
        cx=R.randint(0,W); w=R.randint(40,150); h=R.uniform(hmin,hmax); d=np.minimum(np.abs(xs-cx),W-np.abs(xs-cx)).astype(float); dd=((xs-cx+W/2)%W-W/2)
        e=d-w*.5*flat; prof=np.where(e<0,h,h*np.clip(1-(e/(w*.10)),0,1)*.45+h*.55*np.clip(1-e/(w*.14),0,1)); tal=h*.42*np.clip(1-e/(w*.75),0,1); prof=np.maximum(prof,tal)
        prof=prof+(noise1(W,seed+k,((9,1),(3,.6)))*2.2*(prof>4)); stp=np.where((e<0)&(np.abs(dd+w*.1)<w*.14),R.choice([0,0,10,-12]),0); prof=prof+stp
        up=prof>top; top=np.where(up,prof,top); sid=np.where(up,np.clip(dd/(w*.5),-1.4,1.4),sid)
    top=np.maximum(top,base+noise1(W,seed+77)*3); yy=(H-1-np.arange(H))[:,None]; m=yy<top[None]
    fl=noise2(H,W,seed+5,26,1.7)*.10+noise2(H,W,seed+6,9,3)*.06; st=np.sin(yy*.33+noise1(W,seed+9,((60,1),))[None]*1.2)*.028+np.sin(yy*.9+noise2(H,W,seed+12,6,14)*2)*.03
    dep=(top[None]-yy); v=.52-sid[None]*.20+(fl+st)*detail+.20*np.exp(-dep/2.2)-.12*np.clip(1-yy/(top[None]+1),0,1)*0-.16*np.clip((26-yy)/26,0,1)*-1
    return img(quant(v,rmp,.55,m))
def mountains(W,H,seed,rmp,snow,hh,base,sl=.50):
    n=noise1(W,seed,((110,1),(44,.55),(17,.24),(6,.10))); n=(n-n.min())/(n.max()-n.min()); top=base+hh*n**1.25; yy=(H-1-np.arange(H))[:,None]; m=yy<top[None]; dep=top[None]-yy
    g=np.zeros((H,W)); warp=noise2(H,W,seed+2,5,5)*4
    X=np.arange(W)[None]+dep*.55+warp; X2=np.arange(W)[None]-dep*.62+warp; d=np.gradient(gaussian_filter1d(top,3,mode='wrap')); g=np.where(True,np.interp(X%W,np.arange(W),d)*.5+np.interp(X2%W,np.arange(W),d)*.5,0)
    v=.50+np.clip(g,-.9,.9)*.34+noise2(H,W,seed+3,2,3)*.05-.1*np.clip(dep/hh,0,1)
    o=quant(v,rmp,.5,m)
    if snow is not None:
        sn=m&(dep<(top[None]-base-hh*sl)*.75+noise2(H,W,seed+8,4,2)*5)&(v>.36); o[sn]=quant(v+.12,snow,.5,m)[sn]
    return img(o)
def pine(c,x,y,h,w,rmp,trunk,seed):
    R=np.random.RandomState(seed); c.capsule((x,y),(x,y+h*.4),max(1,w*.06),max(1,w*.05),trunk); n=max(4,int(h/8))
    for i in range(n):
        t=i/n; yy=y+h*.14+t*h*.86; ww=w*.5*(1-t)**.85+1.5; th=h*.86/n*1.9; a=R.uniform(-1,1); pts=[(x-ww,yy-1+a)]
        k=5
        for j in range(k): u=j/k; pts+= [(x-ww+2*ww*(u+.1),yy-3-R.rand()*2),(x-ww+2*ww*(u+.2),yy+1)]
        pts+=[(x+ww,yy-1-a),(x+1,yy+th),(x-1,yy+th)]; c.poly(pts,rmp,bias=-.06+.10*t,ny=.3,cyl=.9,folds=(1.3,.08,R.rand()*6),edge=False)
def pines(W,H,seed,rmp,n,h0,h1,base):
    R=np.random.RandomState(seed); c=Canvas(W+120,H,60,0); tr=ramp('#1a1210','#2e1e18','#4a3020')
    b=base+noise1(W,seed+1,((70,1),))*4; L=sorted([(R.randint(0,W),R.uniform(h0,h1)) for _ in range(n)],key=lambda q:-q[1])
    for x,h in L: 
        for o in(0,-W,W): 
            if -60<x+o<W+60: pine(c,x+o,b[x]-6,h,h*.42,rmp,tr,x)
    c.poly([(-60,0)]+[(x,b[x%W]) for x in range(-60,W+60,6)]+[(W+60,0)],rmp,bias=-.12,ny=.5); return c.finish(outline=None,inner=.85).crop((60,0,60+W,H))
def town_sil(W,H,seed,rmp,ruin):
    R=np.random.RandomState(seed); c=Canvas(W,H,0,0); x=10
    while x<W-70:
        w=R.randint(34,70); h=R.randint(26,62); f=h+R.randint(6,16); pts=[(x,0),(x,h)]
        pts+=[(x+4,h),(x+4,f),(x+w*.3,f+5),(x+w-4,f)] if R.rand()<.6 else [(x+w/2,h+w*.4)]
        if ruin and R.rand()<.6: pts=[(x,0),(x,h),(x+w*.3,h*.8),(x+w*.42,h*1.15),(x+w*.6,h*.55),(x+w*.8,h*.7)]
        pts+=[(x+w,h*.9),(x+w,0)]; c.poly(pts,rmp,folds=(1.5,.06,0),cyl=.5)
        for k in range(int(w/16)): c.flat([(x+7+k*16,h*.45),(x+13+k*16,h*.45),(x+13+k*16,h*.7),(x+7+k*16,h*.7)],rmp[0]*.6)
        x+=w+R.randint(8,60)
        if R.rand()<.3: c.line((x-4,0),(x-4,70),rmp[0]); c.line((x-9,62),(x+1,62),rmp[0])
    return c.finish(outline=None,inner=.7)
def ground(seed,rmp,W=256,H=128,kind='sand'):
    v=.58+noise2(H,W,seed,5,16)*.06+noise2(H,W,seed+1,1.2,2.5)*.05; yy=np.arange(H)[:,None]; v=v-.0026*yy
    if kind=='rock': c=np.abs(noise2(H,W,seed+2,7,10)); v=v-.20*(c<.10)+.07*(np.roll(c,1,0)<.10)
    o=quant(v,rmp,.7); R=np.random.RandomState(seed)
    for _ in range(70 if kind!='plank' else 0): # embedded stones
        x,y,r=R.randint(0,W),R.randint(6,H-6),R.choice([1,1,2,3,4]); 
        for dy in range(-r,r+1):
            for dx in range(-r*2,r*2+1):
                if (dx/2)**2+dy*dy<=r*r*.9 and 0<=y+dy<H: o[y+dy,(x+dx)%W,:3]=rmp[min(len(rmp)-1,max(0,(3 if dy<0 else 1)+(dx<0)-(dy==r)))]
    return img(o)
def edge(seed,rmp,tuft,W=256,H=20):
    """Strip laid along the walkable surface: lit lip, pebbles, tufts. Surface is 8px from the top."""
    R=np.random.RandomState(seed); o=np.zeros((H,W,4),np.uint8); d=4+np.round(noise1(W,seed,((6,1),(2,.6)))*1.3).astype(int)
    for x in range(W):
        for y in range(8,8+max(3,d[x]+3)):
            k=4 if y<9 else (3 if y<8+d[x] else 2); o[y,x]=(*rmp[min(k,len(rmp)-1)],255)
    for _ in range(26): x=R.randint(0,W); o[7,x]=(*rmp[3],255); o[7,(x+1)%W]=(*rmp[2],255)
    if tuft is not None:
        for _ in range(44):
            x=R.randint(0,W); n=R.randint(2,5)
            for k in range(n):
                h=R.randint(2,7); b=R.choice([-1,0,1])
                for j in range(h): o[8-j,(x+k+(b if j>h*.5 else 0))%W]=(*tuft[min(len(tuft)-1,int(j/h*len(tuft)))],255)
    return img(o)
SAND=ramp('#4a2420','#6e3a2a','#945438','#b8744a','#d89a62','#f0c088'); REDR=ramp('#3a141a','#5e2220','#8a3626','#b25030','#d47844','#f0a868')
DIRT=ramp('#2a1a1e','#46302c','#66483a','#88644a','#a88462','#c8a882'); GREY=ramp('#16161e','#26282e','#3a3e42','#525652','#6e7066','#8e8c7a'); SOIL=ramp('#14161c','#242a26','#38402e','#525a3a','#6e744a','#909464')
STONE=ramp('#100e18','#1e1a28','#302a3a','#463e4c','#5e5460','#7c7078')
DRY=ramp('#5a3a20','#8a6434','#b8934c','#dcc078'); GRN=ramp('#16301e','#2c5230','#4e7a3e','#7ea650'); PALE=ramp('#3a3e38','#5c604e','#868668','#b0ac86')
def layers():
    """name -> image. Layers tile horizontally at 1024px and are anchored to the horizon."""
    W=1024; o={}
    o['bg_desert_far']=mesas(W,190,11,ramp('#4a3c6e','#5e4a7c','#765a88','#92708e','#b48a92'),9,50,150,14,.6)
    o['bg_desert_mid']=mesas(W,150,23,ramp('#3c2450','#54305a','#743f5c','#9a555a','#c4765a'),8,24,104,12,.9)
    o['bg_desert_near']=mesas(W,80,35,ramp('#341c34','#4a2636','#683638','#8a4c3c','#b06c48'),12,8,40,14,1.2)
    o['bg_canyon_far']=mesas(W,230,41,ramp('#5a3460','#7a4468','#a05a68','#c67864','#e89c6c'),12,110,214,40,.9,.84)
    o['bg_canyon_mid']=mesas(W,210,53,ramp('#3e1a34','#5c2438','#84343a','#b04e3c','#d87848'),9,60,190,22,1.3,.86)
    o['bg_canyon_near']=mesas(W,110,65,ramp('#2a1024','#441a2a','#64282c','#883c30','#b05a3c'),10,14,78,16,1.4,.8)
    o['bg_red_far']=mesas(W,170,71,ramp('#7a3a5c','#9a4a60','#bc6060','#dc7e5c','#f6a868'),7,40,140,10,.7,.66)
    o['bg_red_mid']=mesas(W,130,83,ramp('#54203a','#742c3c','#9a4040','#c05c40','#e4864e'),6,20,100,12,1.0,.6)
    o['bg_red_near']=mesas(W,64,95,ramp('#3e1626','#5a222a','#7e3430','#a44e38','#cc7448'),12,6,30,14,1.2)
    sn=ramp('#6e84a8','#94aac4','#bccede','#dee9ee','#ffffff')
    o['bg_ridge_far']=mountains(W,230,7,ramp('#2e3c60','#3e5076','#54698c','#7086a2','#90a4b6'),sn,178,36)
    o['bg_ridge_mid']=pines(W,130,17,ramp('#1a3044','#244254','#345a62','#4a7470','#68907c'),110,34,70,34)
    o['bg_ridge_near']=pines(W,150,19,ramp('#0e1e2a','#162e34','#22443e','#346048','#528054'),58,70,124,18)
    o['bg_ghost_far']=mountains(W,170,29,ramp('#2e3444','#3c4450','#4e565e','#646a6c','#7e807a'),None,96,22)
    o['bg_ghost_mid']=town_sil(W,110,31,ramp('#20242e','#2c323a','#3c4246','#505452'),True)
    o['bg_ghost_near']=mesas(W,60,37,ramp('#16181e','#22262a','#323634','#464840','#5e5c4e'),9,4,18,12,1.1,.3)
    o['bg_town_mid']=town_sil(W,110,47,ramp('#3a2448','#50304e','#6c4052','#8c5854'),False)
    cw=quant(.42+noise2(360,512,3,12,9)*.12+noise2(360,512,4,2,3)*.07-.2*(np.abs(noise2(360,512,8,14,11))<.08),ramp('#0a0812','#14101c','#211b2a','#322a38','#473c48'),.6); o['bg_cave']=img(cw)
    for n,r,k in(('sand',SAND,'sand'),('red',REDR,'rock'),('dirt',DIRT,'sand'),('grey',GREY,'sand'),('soil',SOIL,'sand'),('stone',STONE,'rock'),('canyon',REDR*.94+6,'rock')): o['gr_'+n]=ground(len(n)*7,r,kind=k)
    for n,r,t in(('sand',SAND,DRY),('red',REDR,DRY),('dirt',DIRT,DRY),('grey',GREY,PALE),('soil',SOIL,GRN),('stone',STONE,None),('canyon',REDR,None)): o['ge_'+n]=edge(len(n)*5,r,t)
    for k in SKY: o['sky_'+k]=sky(k)
    return o
