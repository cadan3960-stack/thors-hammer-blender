"""Parallax scenery, skies and ground. Landscapes are ray-marched from real height fields (terrain.cpp), then quantised with depth haze."""
import os,ctypes,subprocess,hashlib,math,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,gaussian_filter1d
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import ramp,rgb,HERE
import sculpt as SC
BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47)
def dz(h,w): return np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
_L=None
def lib():
    global _L
    if _L: return _L
    src=f'{HERE}/terrain.cpp'; so=f"{HERE}/__pycache__/terrain_{hashlib.md5(open(src,'rb').read()).hexdigest()[:10]}.so"
    if not os.path.exists(so): os.makedirs(os.path.dirname(so),exist_ok=True); tmp=f'{so}.{os.getpid()}'; subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-o',tmp,src]); os.replace(tmp,so)
    _L=ctypes.CDLL(so); return _L
def pal(*c): return np.array([rgb(x) for x in c])
def smooth(p,n): p=np.array(p,float); x=np.linspace(0,len(p)-1,n); i=np.minimum(x.astype(int),len(p)-2); f=(x-i)[:,None]; return p[i]*(1-f)+p[i+1]*f
def land(kind,W,H,seed,rock,haze,zhaze,height,cover=.5,step=1,rough=1,zfar=900,cam=30,hz=40,focal=420,light=(.62,.52,.58),near=10,strata=.35,upp=1.,snow=None,veg=None,vegh=None,levels=11,hmax=.75):
    """rock: palette dark->light; haze: palette it dissolves into at distance zhaze."""
    q=np.array([height,cover,step,rough,zfar,cam,hz,focal,*light,near,strata,upp],np.float32); A=[np.zeros((H,W),np.float32) for _ in range(4)]; f=lambda a:a.ctypes.data_as(ctypes.c_void_p); lib().land(kind,W,H,seed,f(q),*[f(a) for a in A]); v,d,h,s=A; m=d>0; R=smooth(rock,levels); Z=smooth(haze,levels)
    i=np.clip(np.floor(np.clip((v-.06)*1.12,0,.999)*levels+dz(H,W)*.75),0,levels-1).astype(int); c=R[i]
    if veg is not None: g=smooth(veg,levels)[i]; n=gaussian_filter(np.random.RandomState(seed).randn(H,W),(.6,1.1),mode='wrap'); k=m&((s<.35)&(n>.12+.5*(h>.5)) if vegh is None else (h+n*.10-.25*np.clip(s-.55,0,1)<vegh)); c[k]=g[k]
    if snow is not None: n=gaussian_filter(np.random.RandomState(seed+2).randn(H,W),(5,1.6),mode='wrap'); n/=n.std(); k=m&(h*(1+1.5*(v-.40))+n*.03-.95*np.clip(s-.52,0,1)>snow[0]); c[k]=smooth(snow[1],levels)[i][k]
    t=np.clip(np.floor((np.clip(d/zhaze,0,1)**.8*hmax)*9+dz(H,W)*.5)/9,0,1)[...,None]; low=np.clip((.10-h)/.10,0,1)[...,None]*.25*np.clip(d/zhaze,0,1)[...,None]; t=np.clip(t+low,0,1); c=c*(1-t)+Z[i]*t
    # crisp crest line catches the light
    top=m&~np.roll(m,1,0); dd=np.roll(d,1,0); edge=m&((dd-d>26)|top); c[edge]=c[edge]*.55+R[-1]*.45*(1-t[edge]*.6)+Z[-1]*.45*t[edge]*.6
    o=np.zeros((H,W,4),np.uint8); o[...,:3]=np.clip(c,0,255); o[m,3]=255; return Image.fromarray(o)
def noise(h,w,seed,sy,sx): v=gaussian_filter(np.random.RandomState(seed).randn(h,w),(sy,sx),mode='wrap'); return v/v.std()
# ------------------------------------------------------------------ skies with volumetric-looking cloud decks
SKY={'day':['#27458f','#3560aa','#4b7fc2','#6ea0d4','#9cc4e0','#d2dcd0','#f6dfae'],'dusk':['#1e1440','#3a1f5c','#6a2c68','#a83e62','#da6448','#f6964a','#ffd274'],'night':['#060818','#0a102a','#101a3e','#182852','#243c68','#33527c','#4a6a8a'],
 'dusk_cold':['#161e48','#2a3268','#4c4a84','#7e6298','#b67e96','#e4a890','#fcdcaa'],'day_cold':['#2a5088','#3f70a4','#5f92ba','#86b0cc','#aecbd8','#d0e0e2','#eef0e6'],'ghost':['#0c0e18','#151a25','#222b34','#33424a','#4a5a5c','#667470','#8c9486']}
CLOUD={'day':('#8f8fb4','#fff3dc',.30),'dusk':('#5a2458','#ffb868',.34),'night':('#141c3c','#50688e',.24),'dusk_cold':('#4c4478','#ffd0a8',.34),'day_cold':('#8fa4bc','#ffffff',.32),'ghost':('#12161f','#5c6a6a',.44)}
def sky(name):
    H,W=720,1280; p=smooth(pal(*SKY[name]),30); y=np.linspace(0,1,H)[:,None]; n=noise(H,W,5,6,120)*.010; v=np.clip(y**1.1*1.03+n,0,.999); i=np.clip(np.floor(v*30+dz(H,W)*.95),0,29).astype(int); c=p[i].copy(); R=np.random.RandomState(4)
    if name in('night','ghost'):
        for _ in range(620 if name=='night' else 120):
            x,yy=R.randint(0,W),int(R.rand()**1.5*480); b=R.choice([90,130,180,230,255],p=[.4,.3,.17,.09,.04]); c[yy,x]=(b,b,min(255,b+22))
            if b==255: 
                for a,e in((0,1),(1,0),(0,-1),(-1,0)): c[max(0,yy+a),(x+e)%W]=(100,120,165)
        if name=='night': # milky way
            X,Y=np.meshgrid(np.arange(W),np.arange(H)); b=np.exp(-((Y-120-(X-500)*.36)/70.)**2)*(.5+.5*np.clip(noise(H,W,9,10,22),-1,1)); k=b+dz(H,W)*.35>.45; c[k]=c[k]*.72+np.array((92,96,150))*.28; s=(R.rand(H,W)<.014*b); c[s]=(190,196,230)
    lo,hi,am=CLOUD[name]; X=np.arange(W)
    d=sum(noise(H,W,30+j+10*list(SKY).index(name),a,b)*g for j,(a,b,g) in enumerate(((16,170,1),(7,70,.6),(3,26,.35),(1.4,9,.16)))); d=d/d.std(); band=np.exp(-((y-.50)/.20)**2)*.9+np.exp(-((y-.16)/.13)**2)*.45; dens=np.clip((d*.5+.5)*band*1.5-(1-am)*.95,0,1); lit=np.clip(.55+(dens-np.roll(np.roll(dens,-9,0),14,1))*3.2-.35*dens,0,1); cp=smooth(pal(lo,hi),8); a=np.clip(np.floor(np.clip(dens*3.2,0,1)*6+dz(H,W)*.9)/6,0,1)[...,None]*.92; j=np.clip(np.floor(lit*8+dz(H,W)*.8),0,7).astype(int); fade=np.clip(1-(y-.55)/.35,0,1)[...,None]; c=c*(1-a*fade)+cp[j]*a*fade
    o=np.full((H,W,4),255,np.uint8); o[...,:3]=np.clip(c,0,255); o=Image.fromarray(o); R=np.random.RandomState(12+list(SKY).index(name))
    for row,(yy,sw,sh,n) in enumerate(((.63,(120,250),(20,38),7),(.56,(170,330),(40,74),4),(.40,(120,230),(28,50),2))):
        if name=='night' and row==1: continue
        for j in range(n):
            w,h_=int(R.uniform(*sw)),int(R.uniform(*sh)); x=int((j+R.uniform(.1,.9))*W/n-w); base=int(H*(yy+R.uniform(-.025,.025))); pc=CUM[name]; t=(.45,.20,.0)[row]; hz=p[int(min(29,(base/H)**1.1*30))]; cols=pal(*pc); cols=cols*(1-t)+hz*t
            i=cumulus(int(R.randint(1e6)),w,h_,cols)
            for e in(-W,0,W):
                if x+e+i.width>0 and x+e<W: q=Image.new('RGBA',(W,H)); q.paste(i,(x+e,base-i.height)); o.alpha_composite(q)
    return o
CUM=dict(day=('#7c7fae','#a49fbe','#cfc2cc','#f0dfcf','#fff4de','#ffffff'),dusk=('#4a1f54','#7c2f60','#b84c60','#ee8456','#ffb868','#ffe2a0'),night=('#101632','#1a2448','#283660','#3c5080','#5c76a2','#8aa4c4'),dusk_cold=('#3c366c','#665684','#987a98','#d4a098','#f8caa4','#ffeccc'),day_cold=('#7088ac','#94aac6','#bccddc','#dde7ec','#f6faf8','#ffffff'),ghost=('#0e121a','#1a222b','#29343c','#3c4a50','#566466','#7c8a86'))
def cumulus(seed,w,h,cols):
    """Billowing cloud: spheres fused into one soft volume, roughened with fine curls, lit from the upper left, flat-bottomed."""
    W,H=w*2,h*2; R=np.random.RandomState(seed); Y,X=np.mgrid[0:H,0:W].astype(float); z=np.zeros((H,W)); tops=[(R.uniform(.2,.8),R.uniform(.5,1)) for _ in range(4)]
    for _ in range(150):
        t=R.uniform(.04,.96); e=max(a*math.exp(-((t-c)/.14)**2) for c,a in tops)*.92+.08; r=(R.uniform(.08,.25)*H)*(.38+.76*e); cx=np.clip(W*t,r*1.5,W-r*1.5); cy=max(H*.84-R.rand()**.8*H*.66*e,r+3); q=r*r-((X-cx)/1.35)**2-(Y-cy)**2; z=np.maximum(z,np.sqrt(np.clip(q,0,None))+(q>0)*R.uniform(0,5))
    curl=(np.abs(noise(H,W,seed+2,5,7))*2.2+np.abs(noise(H,W,seed+3,2.4,3.4))*1.1)*np.clip(z/9,0,1); z1=gaussian_filter(z,2.6)+gaussian_filter(z,7)*.6+curl; gx=np.roll(z1,-1,1)-np.roll(z1,1,1); gy=np.roll(z1,-1,0)-np.roll(z1,1,0); n=np.sqrt(gx*gx+gy*gy+2.4); edge=np.where(z>0,z+noise(H,W,seed+6,1.6,2.4)*1.5+np.abs(noise(H,W,seed+5,4,6))*2,0); base=H*.84+noise(1,W,seed,.1,9)[0]*1.8+noise(1,W,seed+1,.1,30)[0]*2; m=(edge>3.2)&(Y<base)
    v=np.clip(.50+.30*gy/n-.15*gx/n-.34*np.clip((Y-H*.40)/(H*.46),0,1)+.14*np.clip((H*.5-Y)/(H*.5),0,1),0,.999); p=smooth(cols,14); o=np.zeros((H,W,4),np.uint8); o[...,:3]=np.clip(p[np.clip(np.floor(v*14+dz(H,W)*.9),0,13).astype(int)],0,255); o[m,3]=255; return Image.fromarray(o)
def layer(n):
    W=2048; Z=dict(desert=('#7a5a86','#a87a92','#d8a098'),canyon=('#a05a70','#cc7c70','#f2ac7c'),red=('#a85a6a','#d68266','#f8b878'),ridge=('#6a86a8','#9ab4ca','#d0dfe8'),ghost=('#4c5864','#66727a','#8a9290'))
    mes=lambda *c:pal(*c)
    if n=='desert_far': return land(0,W,380,11,mes('#2e1c44','#573058','#8a4a60','#c07468','#eeaa7c'),pal(*Z['desert']),1100,190,.44,2.0,.9,1500,16,38,620,upp=1.5,near=420,strata=.22,hmax=.86)
    if n=='desert_mid': return land(0,W,300,23,mes('#26122e','#4e2440','#843c44','#bc6248','#ec9a5c'),pal(*Z['desert']),1500,92,.40,1.25,1,1000,22,34,520,upp=1.5,near=130,strata=.34,veg=pal('#1e1a2c','#3c3a38','#6a6640'),hmax=.72)
    if n=='desert_near': return land(2,W,160,35,mes('#200e22','#46202e','#7a3836','#b0603e','#e0904e'),pal('#5a3450','#8a4c50','#c47a5a'),700,46,.5,1,1,420,40,40,360,upp=1.5,near=20,strata=.5,veg=pal('#1a1a22','#3e3e2c','#7c7440'),hmax=.5)
    if n=='canyon_far': return land(0,W,460,41,mes('#3c1838','#74304a','#b04e4c','#e07c50','#ffb870'),pal(*Z['canyon']),1000,270,.60,1.9,1,1300,14,40,640,upp=1.5,near=300,strata=.16,hmax=.82)
    if n=='canyon_mid': return land(0,W,420,53,mes('#280c28','#581e36','#96363a','#d06040','#f89c58'),pal(*Z['canyon']),1300,215,.52,1.35,1.2,800,20,34,520,upp=1.5,near=90,strata=.20,hmax=.66)
    if n=='canyon_near': return land(0,W,220,65,mes('#1c0820','#44162a','#7c2c30','#b45038','#e0844a'),pal('#5a2038','#963c3c','#d87048'),700,76,.46,.8,1.3,420,36,36,380,upp=1.5,near=16,strata=.42,veg=pal('#1c141e','#40342a','#7c6a3c'),hmax=.5)
    if n=='red_far': return land(0,W,340,71,mes('#4a1c3a','#883a48','#c45c48','#f08e52','#ffc878'),pal(*Z['red']),1100,170,.36,1.7,.8,1500,16,38,640,upp=1.5,near=380,strata=.24,hmax=.86)
    if n=='red_mid': return land(0,W,260,83,mes('#36102a','#6c2434','#ac4238','#e06e40','#ffaa5e'),pal(*Z['red']),1400,92,.34,1.1,1,1000,24,34,520,upp=1.5,near=130,strata=.32,hmax=.7)
    if n=='red_near': return land(2,W,128,95,mes('#280c20','#561c2a','#94342e','#d05c3a','#f8944e'),pal('#7c3040','#c05a48','#f09458'),700,40,.5,1,1,420,40,36,360,upp=1.5,near=20,strata=.5,hmax=.5)
    if n=='ridge_far': return land(1,W,460,7,mes('#1a2440','#2e4060','#4c6484','#7890aa','#a8bccc'),pal(*Z['ridge']),1500,330,zfar=1500,cam=46,hz=52,focal=760,upp=1.4,near=300,strata=.1,veg=pal('#122430','#20403c','#3c6450'),vegh=.27,snow=(.50,pal('#5a76a4','#8aa6c8','#bcd2e4','#e8f2f8','#ffffff')),hmax=.62)
    if n=='ghost_far': return land(1,W,340,29,mes('#141a26','#262f3c','#3c4852','#5a666c','#80898a'),pal(*Z['ghost']),1300,190,zfar=1300,cam=34,hz=44,focal=760,upp=1.4,near=300,strata=.1,hmax=.8)
    if n=='ghost_near': return land(2,W,120,37,mes('#0c0e14','#1c2126','#30363a','#4c524c','#747664'),pal('#343e48','#525e62','#7c8680'),700,34,.5,1,1,420,40,34,360,upp=1.5,near=20,strata=.5,veg=pal('#10141a','#2c3430','#5c624a'),hmax=.5)
    if n=='ridge_mid': return forest(W,220,17,34,(52,96),(.50,.68),pal('#40607c','#6a8a9e','#a4bcc4'),44)
    if n=='ridge_near': return forest(W,270,19,13,(110,190),(.06,.26),pal('#1c3440','#2e5050','#54786a'),26)
    if n in('ghost_mid','town_mid'): return town(W,220,n[0]=='g')
    raise KeyError(n)
def forest(W,H,seed,n,hr,hz,haze,base):
    """Stamps sculpted pines over a hillside, back row first."""
    import things; R=np.random.RandomState(seed); o=Image.new('RGBA',(W*3,H)); S=[]
    for v in range(4): m,w,h,ox,oy=things.pine(f'pine{v%3}',ht=(104,128,150,86)[v])[:5]; S.append(SC.bake(m,w,h,ox,oy,ppu=1.5,ss=2,outline=0,amb=.14,key=.56,fill=.09,rim=(220,214,200)))
    g=base+np.round(gaussian_filter1d(R.randn(W),90,mode='wrap')*60).astype(int)
    for row in range(3):
        k=n if row<2 else int(n*.8)
        for j in range(k):
            x=int((j+R.rand())*W/k); s=S[R.randint(4)]; ht=int(R.uniform(*hr)*(.72+.16*row)); s=s.resize((max(1,int(s.width*ht/s.height)),ht),Image.LANCZOS); a=np.array(s).astype(float); a[...,3]=(a[...,3]>120)*255; t=hz[1]+(hz[0]-hz[1])*row/2; L=(a[...,:3].mean(-1)/150).clip(0,1); hc=smooth(haze,12)[(L*11).astype(int)]; a[...,:3]=a[...,:3]*(1-t)*.92+hc*t; s=Image.fromarray(a.astype(np.uint8)); y=H-g[x]+(row-1)*9-ht+6
            for e in(0,W,2*W): o.alpha_composite(s,(max(0,x+e-s.width//2),max(0,y))) if x+e-s.width//2>=0 else None
    a=np.array(o.crop((W,0,2*W,H))); X=np.arange(W); yy=np.arange(H)[:,None]; gr=yy>=H-g[None]+6; v=.34+noise(H,W,seed+3,2,5)*.07-(yy-(H-g[None]))*.002; b=smooth(haze*(1-hz[0]*.2),10)[np.clip(np.floor(v*10+dz(H,W)*.7),0,9).astype(int)]; k=gr&(a[...,3]==0); a[k,:3]=b[k]; a[k,3]=255; return Image.fromarray(a)
def town(W,H,ruin):
    """A distant main street made from the real building models, shrunk and hazed."""
    import houses; R=np.random.RandomState(31 if ruin else 47); N=('g_saloon','g_house1','g_store','g_house2','g_church','g_hotel','g_bank') if ruin else ('store','house1','hotel','house2','church','bank','saloon','house3','barber'); im=[]
    for n in N: m,w,h,ox,oy,_=houses.build_(n); i=SC.bake(m,w,h,ox,oy,pitch=.1,ppu=.62,ss=3,outline=0,amb=.16,key=.58,fill=.1); im.append(i.crop(i.getbbox()))
    import things; ex=[SC.bake(*[things.P[k](k)[j] for j in range(5)],ppu=.62,ss=3,outline=0) for k in('watertower','windmill')] if not ruin else []
    hz=pal('#10141c','#283038','#4a5458','#6e7876') if ruin else pal('#2c1638','#5e3450','#96586a','#c88a7c'); o=Image.new('RGBA',(W,H)); x=14; k=0
    while x<W-150:
        i=im[k%len(im)] if not(ex and k%5==3) else ex[(k//5)%2]; i=i.crop(i.getbbox()); a=np.array(i).astype(float); L=(a[...,:3].mean(-1)/170).clip(0,1); c=smooth(hz,14)[(L*13).astype(int)]; t=.74; a[...,:3]=a[...,:3]*(1-t)+c*t; i=Image.fromarray(a.astype(np.uint8)); o.alpha_composite(i,(x,H-i.height-4)) if x+i.width<W else None; x+=i.width+R.randint(4,46); k+=1
    a=np.array(o); yy=np.arange(H)[:,None]; g=np.broadcast_to(yy>=H-9,(H,W)); k=g&(a[...,3]==0); a[k,:3]=hz[1]; a[k,3]=255; return Image.fromarray(a)
def cave():
    """Mine wall, 1024 x 720, tiling both ways: fractured blocks at two scales, ore seams and a few crystal pockets."""
    W,H=1024,720; R=np.random.RandomState(77); Y,X=np.mgrid[0:H,0:W].astype(float)
    def warp(sd,a): return (gaussian_filter(R.randn(H,W),a,mode='wrap')*a*3.5)
    def cells(n,wx,wy,sq):
        q=R.uniform(0,1,(n,2))*(W,H); f1=np.full((H,W),1e9); f2=f1.copy(); i=np.zeros((H,W),int)
        for j,(cx,cy) in enumerate(q):
            d=np.hypot((wx-cx+W/2)%W-W/2,((wy-cy+H/2)%H-H/2)*sq); k=d<f1; f2=np.where(k,f1,np.minimum(f2,d)); i[k]=j; f1=np.where(k,d,f1)
        return f1,f2-f1,i
    wx,wy=X+warp(1,9)*5,Y+warp(2,9)*5; _,e1,i1=cells(70,wx,wy,1.35); _,e2,i2=cells(420,wx+warp(3,4)*2,wy,1.2); tx=R.uniform(-.30,.30,(70,2)); t2=R.uniform(-.16,.16,(420,2))
    fine=warp(4,1.6)*.5+warp(5,4)*.9; h=np.clip(e1/16,0,1)**.5*9+np.clip(e2/6,0,1)**.5*2.6+fine; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5+tx[i1][...,0]+t2[i2][...,0]; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5+tx[i1][...,1]+t2[i2][...,1]
    n=np.sqrt(gx*gx+gy*gy+1); v=.40+.30*(-gx*.45+gy*-.75)/n*-1+.10*(1/n-.7)+R.uniform(-.06,.06,70)[i1]+R.uniform(-.03,.03,420)[i2]-.26*np.exp(-(e1/3.2)**2)-.12*np.exp(-(e2/1.8)**2)
    p=smooth(pal('#07050c','#120d1a','#1f1726','#302332','#45333e','#624a4a'),14); o=np.full((H,W,4),255,np.uint8); c=p[np.clip(np.floor(np.clip(v,0,.999)*14+dz(H,W)*.9),0,13).astype(int)]
    seam=np.abs(np.sin((X/W*2+Y/H)*2*math.pi+warp(6,26)*.10)); g=gaussian_filter(R.randn(H,W),42,mode='wrap'); g/=g.std(); m=(seam<.05*np.clip(g-.55,0,1)*(1+.5*np.sin(X/5+Y/9)))&(warp(7,3)>-.6); ore=smooth(pal('#3a2414','#7a4c1e','#b8802e','#e8be62'),8); c[m]=ore[np.clip((v[m]*9+1).astype(int),0,7)]
    for _ in range(9):
        cx,cy=R.randint(0,W),R.randint(0,H)
        for _ in range(R.randint(4,8)):
            a=R.uniform(-2.5,-.6); L=R.uniform(9,24); w=R.uniform(2.2,4.2); dx,dy=math.cos(a),math.sin(a); rx=(X-cx+W/2)%W-W/2; ry=(Y-cy+H/2)%H-H/2; t=rx*dx+ry*dy; u=-rx*dy+ry*dx; ww=w*np.clip((L-t)/(L*.35),0,1); k=(t>0)&(t<L)&(abs(u)<ww); q=smooth(pal('#1c2440','#34507c','#5c8cb0','#a8dce4'),8); c[k]=q[np.clip(((.5-.5*u[k]/np.maximum(ww[k],.1))*5+t[k]/L*3).astype(int),0,7)]
    o[...,:3]=np.clip(c,0,255); return Image.fromarray(o)

GR=dict(sand=('#3a1a1e','#64302a','#93502f','#bc7640','#dca05c','#f6cc8c'),red=('#2c0e18','#561c20','#882f26','#b65030','#dc7c44','#f8b070'),dirt=('#1e1216','#3c2624','#604230','#886040','#ae8858','#d4b484'),grey=('#101118','#202228','#363a3c','#53564e','#747668','#9a9a84'),soil=('#0e1018','#1e221e','#363c26','#565c32','#7c7f44','#a6a868'),stone=('#0a0912','#181420','#2c2634','#463e4a','#665c66','#8c818a'),canyon=('#260c18','#4c1a20','#7c2c28','#aa4a32','#d27646','#f2aa70'))
def ground(n):
    """512 x 256, tiling both ways (depth shading comes from the terrain mesh): packed earth with embedded stones, cracks and roots, lit from above."""
    W,H=512,256; s=len(n)*7; rock=n in('red','stone','canyon'); p=smooth(pal(*GR[n]),12); y=np.arange(H)[:,None]; h=noise(H,W,s,9,26)*.9+noise(H,W,s+1,3.4,8)*.5+noise(H,W,s+2,1.1,1.8)*.22; R=np.random.RandomState(s); X,Y=np.meshgrid(np.arange(W),np.arange(H)); al=np.zeros((H,W))
    for _ in range(0 if rock else 120): # stones pressed into the earth
        cx,cy,r=R.randint(W),R.uniform(4,H),R.choice([2,2.5,3.5,5,8,12,17],p=[.26,.24,.2,.14,.09,.05,.02])*(1.3 if rock else 1); dx=((X-cx+W/2)%W-W/2)/(r*R.uniform(1.1,1.9)); dy=((Y-cy+H/2)%H-H/2)/(r*R.uniform(.75,1)); a=R.uniform(-.5,.5); dx,dy=dx*math.cos(a)+dy*math.sin(a),-dx*math.sin(a)+dy*math.cos(a); q=np.maximum(np.abs(dx)**2.6+np.abs(dy)**2.6,1e-6); k=q<1; h[k]=(1.4+r*.34)*(1-q[k])**.45+h[k]*.25; al[k]=R.uniform(-.08,.10)
    if rock:
        q=R.uniform(0,1,(40,2))*(W,H); hv=R.uniform(-1,1,46); tl=R.uniform(-.05,.05,(46,2)); wx=X+noise(H,W,s+8,5,7)*3; wy=(Y+noise(H,W,s+9,5,7)*3)*1.55; f1=np.full((H,W),1e9); f2=f1.copy(); id_=np.zeros((H,W),int)
        for j,(cx,cy) in enumerate(q): d=np.hypot((wx-cx+W/2)%W-W/2,(wy-cy*1.55+H*.775)%(H*1.55)-H*.775); k=d<f1; f2=np.where(k,f1,np.minimum(f2,d)); id_[k]=j; f1=np.where(k,d,f1)
        e=f2-f1; h=h*.9+np.clip(e/7,0,1)**.5*3.4; al=hv[id_]*.085-.30*np.exp(-(e/1.7)**2)
    c=np.abs(noise(H,W,s+5,13,17)); cr=np.exp(-(c/.05)**2)*(1.5 if rock else .7); h-=cr
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5; v=.50+gy*.20-gx*.13+al+h*.02-.10*cr+.03; i=np.clip(np.floor(np.clip(v,0,.999)*12+dz(H,W)*.65),0,11).astype(int); o=np.full((H,W,4),255,np.uint8); o[...,:3]=p[i]; return Image.fromarray(o)
TUFT=dict(sand=('#5e3c20','#94702f','#c8a048','#eccc7c'),red=('#4e2e1c','#846030','#b88c44','#dcb870'),dirt=('#463020','#7c6030','#aa8c48','#d0b874'),grey=('#22282a','#474e42','#747a5c','#a4a680'),soil=('#122420','#27502e','#4c803c','#86b058'))
def edge(n):
    """Walkable lip, 512 x 40: the surface runs 16 px below the top."""
    W,H=512,40; R=np.random.RandomState(len(n)*5); p=smooth(pal(*GR[n]),12); o=np.zeros((H,W,4),np.uint8); d=gaussian_filter1d(R.randn(W),3,mode='wrap'); d=7+d/d.std()*2.2; b=gaussian_filter1d(R.randn(W),9,mode='wrap'); top=16-np.round(np.clip(b/b.std(),-.9,1.2)*.9).astype(int); t=noise(H,W,3,1,3)
    for x in range(W):
        for y in range(top[x],16+int(d[x]+4)):
            k=10.6 if y==top[x] else 9.4 if y==top[x]+1 else 8.3-(y-top[x])*.34+t[y,x]*.9
            o[y,x]=(*p[int(np.clip(k+BAY[y%4,x%4]*.8,2,11))],255)
    for _ in range(64): # pebbles on the lip
        x,r=R.randint(W),R.choice([1,1,2,2,3]); 
        for a in range(-r-1,r+2):
            for e in range(0,r+1):
                if (a/(r+1.2))**2+(e/(r+.3))**2<=1: o[16-e+1,(x+a)%W]=(*p[min(11,6+e*2-(a>0))],255)
    if n in TUFT:
        g=pal(*TUFT[n])
        for _ in range(86 if n!='soil' else 150):
            x=R.randint(W)
            for k in range(R.randint(3,8)):
                hh=R.randint(4,15); bd=R.uniform(-.55,.55); bx=x+R.randint(-3,4)
                for j in range(hh): q=j/hh; o[17-j,int(bx+bd*hh*q*q)%W]=(*g[min(3,int(q*4))]*(1 if k%2 else .82),255)
    return Image.fromarray(o)
LAYERS=['desert_far','desert_mid','desert_near','canyon_far','canyon_mid','canyon_near','red_far','red_mid','red_near','ridge_far','ridge_mid','ridge_near','ghost_far','ghost_mid','ghost_near','town_mid']
