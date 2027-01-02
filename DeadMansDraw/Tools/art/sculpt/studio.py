"""Close-ups, title art, interiors, effects, icons and interface pieces, all built from the same sculpted models.
Every function returns {name:(image, pivot in pixels from the bottom left, pixels per unit)}."""
from things import *
import things, guns, cast, steed
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from fonts import text_img
from scipy.ndimage import gaussian_filter
from terrain import noise,smooth,pal,dz
LOOKS=cast.LOOKS
def roty(a): c,s=math.cos(a),math.sin(a); return ((c,0,-s),(0,1,0),(s,0,c))      # turns +x towards +z
def tint(i,k): a=np.array(i).astype(float); a[...,:3]=np.clip(a[...,:3]*np.array(k)/255,0,255); return Image.fromarray(a.astype(np.uint8))
def paste(o,i,x,y): x,y=int(round(x)),int(round(y)); q=Image.new('RGBA',o.size); q.paste(i,(x,y)); o.alpha_composite(q)
# ------------------------------------------------------------------ aiming arms
ARM=[-90+7.5*k for k in range(25)]
def arms(name):
    """arm: straight pistol arm, hand centre 19.5 units out. arm2: bent trigger arm for long guns, 13 out. armf: supporting arm."""
    L=dict(DEF);L.update(LOOKS[name]); h=L['h']; B=L['bulk']; coat=L['coat']; sl=M(L['coatc'],'leather' if 'hide' in L['extra'] else 'cloth',.22,.16 if 'hide' in L['extra'] else .03,light=1.45,ck=.34,wk=.16) if coat in('duster','tail','jacket','dress') else M(L['shirt'],L['shirtx'],.24,light=1.5); O={}; gl=leather(L['glove']) if L['glove'] else None
    for kind,reach in(('arm',19.5),('arm2',13.),('armf',19.5)):
        for k,a in enumerate(ARM):
            a=D(a); d=A_((math.cos(a),math.sin(a),0)); n=A_((-d[1],d[0],0)); R=reach/h-2.0; w=d*R+A_((0,0,1.2 if kind!='armf' else -.6)); bend=.9 if kind!='arm2' else 0; l1,l2=9.6,8.6
            if kind=='arm2': (ex,ey),_=ik((0,0),(w[0],w[1]),l1,l2,-1); e=A_((ex,ey,2.4))
            else: e=d*(R*.52)-n*bend+A_((0,0,1.0 if kind=='arm' else -1))
            m=Model(); F=(nrm(d*.5+A_((.3,0,.8))),n,nrm(np.cross(nrm(d*.5+A_((.3,0,.8))),n))); arm(m,L,A_((0,0,0.)),e,w,sl,F,None,True,'grip' if kind!='armf' else 'relax',bend=-n*.75+A_((0,0,.65)) if kind!='armf' else n,B=B)
            if coat=='poncho' and kind!='armf': pc=M(L['coatc'],'cloth',.42,light=1.5,ck=.34); m.part(); m.ball(A_((0,-1,1)),(5,5.4,3.4),pc,blend=1)
            pp=SC.PPU*h; O[f'{name}/{kind}/{k}']=(bake(m,52/h,52/h,26/h,26/h,ppu=pp,rim=L['rim']),(26*SC.PPU,26*SC.PPU),2)
    return O
# ------------------------------------------------------------------ portraits and duel close-ups
def faces(name):
    l=LOOKS[name]; return {f'face_{name}':(bust(l),(0,0),2),f'face_{name}_t':(bust(l,dict(talk=.9)),(0,0),2)}
def eyes(name):
    """Duel close-up, 320 x 52 units: brim, brows, eyes and the bridge of the nose, sculpted at this size so every lash and crease is real."""
    L=dict(DEF);L.update(LOOKS[name]); X=L['extra']; m=Model(); R=R_(len(name)*7+ord(name[0])); fem=L['fem']; sb=L['skin']; sk=M(sb,'skin',.9,.16,dark=.16,light=1.5,cool=(70,18,40),warm=(255,214,160),n=10); q=lambda x,y,z=0:A_((x,y,z),float); helm='helm' in X; glow='glow' in X; op=(.62 if not fem else .78)
    def chain(pts,rs,mat,**k): [m.limb(a_,b_,r,r2,mat,**k) for a_,b_,r,r2 in zip(pts,pts[1:],rs,rs[1:])]
    def crease(a_,b_,r=.55,bow=0): mid=(q(*a_)+q(*b_))/2+q(0,bow,0); chain([q(*a_),mid,q(*b_)],(r*.5,r,r*.4),sk,op=1,blend=1.1)
    m.ball(q(0,-6,-70),(168,118,92),sk); m.ball(q(0,46,-40),(120,44,58),sk,blend=10)
    for s in(-1,1):
        chain([q(s*12,10,19),q(s*40,15,25),q(s*72,13,18),q(s*96,2,4)],(8,9.5,9,7),sk,blend=7)        # brow ridge
        m.ball(q(s*52,-1,40),(33,13.5,22),sk,op=1,blend=7); m.ball(q(s*66,-32,6),(34,17,20),sk,blend=9)   # socket, cheekbone
    chain([q(0,13,20),q(0,-2,27),q(0,-20,38),q(0,-36,46)],(8.5,8,10,13),sk,blend=8)
    if helm:
        m.p=[]; st=M('#4c5666','metal',.5,.55,light=1.8); m.box(q(0,0,0),(170,40,20),st,ro=3); m.box(q(0,-1,18),(104,6.5,12),st,op=1,ro=2); m.part(); m.box(q(0,-1,6),(104,7,1),BLACK); m.part(); m.box(q(0,0,20),(7,40,5),STEEL,ro=2); [(m.part(),m.ball(q(x,y,20),3,BRASS)) for x in(-140,-100,-60,-20,20,60,100,140) for y in(17,-20)]; m.part(); [m.box(q(0,y,20.6),(160,1.3,1.6),st,ro=.6) for y in(10,-12)]; [m.limb(q(x,14-R.rand()*6,20.5),q(x+R.uniform(5,16),-R.rand()*16+12,20.5),.6,.3,st,op=1) for x in R.uniform(-150,140,12)]
    for s in(-1,1):
        cx=s*52; patch='patch' in X and s>0
        if patch: pl=leather('#1e161c'); m.part(); m.ball(q(cx,-1,20),(33,19,14),pl); [chain([q(cx-s*26,10,31),q(cx-s*80,24,26),q(cx-s*200,44,0)],(2.6,2.6,2.6),pl)]; chain([q(cx+s*28,8,28),q(cx+s*110,22,0)],(2.6,2.6),pl); [m.ball(q(cx+27*math.cos(a),-1+14*math.sin(a),29),.9,M('#5a4038','none',0)) for a in np.arange(0,6.2,.4)]; continue
        eb=GLOW if glow else M('#e4d6c2','none',0,.5,0,dark=.42,light=1.12,contrast=.9,cool=(90,40,50)); z0=15; m.part()
        if helm: m.ball(q(cx,-1,8),(9,4.4,3),EMBER); m.ball(q(cx,-1,10.4),(4.6,2.4,1.6),FLAME[3]); continue
        m.ball(q(cx,-1.4,z0-15),(25,20,24),eb); dx=s*-1.5+(3.0 if s<0 else 3.0)
        if not glow:
            ic=M(L['eye'],'hair',.3,.4,0,dark=.34,light=2.0,contrast=1.3); ring=M(L['eye'],'none',0,0,0,dark=.2,light=1.0); c_=q(cx+dx,-1.0,z0+8.6); m.ball(c_,(9.2,9.2,5),ring,op=2,on=eb); m.ball(c_,(8.0,8.0,5),ic,op=2,on=eb); m.ball(c_,(3.7,3.7,5),INK,op=2,on=eb); hl=Mat(np.tile(A_((255,250,236.)),(3,1)),emit=1); m.ball(c_+q(3.2,3.0,1.6),(1.8,1.5,1.2),hl); m.ball(c_+q(-3.0,-2.8,1.2),(.9,.7,.8),M('#c8d8e0','none',0)); [m.limb(q(cx+s*(24-k*1.1),-1+k*.9,z0+2.5),q(cx+s*(16-k),-2+k*1.3,z0+6),.16,.1,M('#c0584a','none',0),op=2,on=eb) for k in range(-2,3)]
            m.ball(q(cx-s*22.5,-2.6,z0+2.6),(3.0,2.2,2),M('#c0685a','skin',.05,.5))
        # lids: two heavy folds following the eye line
        u=np.linspace(-1,1,9); up=[q(cx+s*t*27,-1.2+(6.6*op+3.6)*(1-t*t)**.8+t*1.6+(-2.6*(1-abs(t+.55)) if t<0 else 0)*(0 if fem else .8),z0+10.5-9*t*t) for t in u]; lo=[q(cx+s*t*27,-2.4-7.4*op*(1-t*t)**.8+t*1.4,z0+9.6-9*t*t) for t in u]
        m.part(); chain([p_+q(0,3.2,-.6) for p_ in up],[3.6]*9,sk,blend=1.2); chain([p_+q(0,9.4,-1.5) for p_ in up],[5.4]*9,sk,blend=3.4); chain([p_+q(0,-2.0,-.9) for p_ in lo],[1.4,1.8,2.1,2.3,2.3,2.3,2.1,1.8,1.4],sk,blend=1.6); chain([p_+q(0,-8.6,-8.4) for p_ in lo],[5,6,7,7.5,7.5,7.5,7,6,5],sk,blend=6.5)
        lash=INK if not glow else M('#2c3a3a','none',0); m.part(); chain([p_+q(0,.2,2.2) for p_ in up],[.5,.9,1.1,1.2,1.25,1.3,1.3,1.2,.7] if fem else [.4,.7,.85,.9,.95,.95,.9,.8,.5],lash)
        for k in range(13): t=-.85+k*.145; i=min(7,max(0,int((t+1)*4))); p_=up[i]+(up[i+1]-up[i])*((t+1)*4-i); ln=(4.6 if fem else 2.2)*(1+t*.5); m.limb(p_+q(0,.2,2.4),p_+q(s*t*ln*.8,ln*.45,3.6),.34,.10,lash)
        for k in range(4): crease((cx+s*(31+k),-2-k*4.2+6,z0+4-k),(cx+s*(45+k*3),-4-k*6.6+12,z0-7-k),.8 if L['age'] or k<2 else .45)
        [crease((cx-s*(18-k*4),-13.5-k*4.6,z0+5.5-k*.6),(cx+s*(19+k*2),-14.5-k*4.4,z0+3-k),.75-k*.12,-2.4) for k in range(1 if fem else 3 if L['age'] else 2)]
        # brows, hair by hair
        bc=L['beardc'] if L['hair'] is None else L['hair']; br=[M(c,'none',0,.15,var=.3) for c in(bc,rgbhex(rgb(bc)*.72),rgbhex(np.minimum(255,rgb(bc)*1.25)))]; m.part()
        for k in range(105 if not fem else 60):
            t=R.uniform(-1,1); x=cx+s*(t*31+1); y=13.6+(t*3.4 if t<.35 else 1.2-(t-.35)*9)+R.uniform(-1,1)*(2.9 if not fem else 1.5)*(1-max(0,t)*.55); z=z0+17-7.5*max(0,t)**2-max(0,-t)*1.5; ln=R.uniform(4,7.5); a_=.95-(t+1)*.52+R.uniform(-.16,.16); m.limb(q(x,y,z),q(x+s*ln*math.cos(a_),y+ln*math.sin(a_),z+.9),.62,.14,br[k%3])
    if not helm:
        for s in(-1,1): crease((s*3.6,9,29),(s*5.6,20,27),1.1,0)
        for k in range(2): crease((-44,25+k*8,24),(44,24+k*8,24),.7,2.4)
        for k in range(70): x,y=R.uniform(-100,100),R.uniform(-26,24); m.ball(q(x,y,0)+q(0,0,24-abs(x)*.18),(R.uniform(.25,.6),)*3,sk,op=1,blend=.5) if abs(abs(x)-52)>30 else None
        hc=M(L['beardc'] if L['hair'] is None else L['hair'],'hair',.5,.2)
        hx0=112 if fem or 'long' in X else 127
        for s in(-1,1):
            m.part(); [chain([q(s*(hx0+k*4.4),40,14-k*2),q(s*(hx0-2+k*4.6+R.uniform(-2,2)),4,12-k*2),q(s*(hx0+2+k*4.8+R.uniform(-4,4)),-34,6-k*2)],(3.2,3.4,2.6),hc,blend=.8) for k in range(13)]
    if 'scar' in X: sc=M('#d8806a','skin',.3,.3,light=1.3); m.part(); chain([q(36,26,30),q(41,13,32),q(45,8,30)],(1.1,1.7,1.0),sc); chain([q(53,-13,26),q(58,-22,26),q(62,-32,24)],(1.0,1.7,1.2),sc)
    if 'glasses' in X:
        for s in(-1,1): m.part(); m.arc(q(s*52,-2,34),25,1.3,3.15,GOLD,sq=.78)
        m.limb(q(-27,2,35),q(27,2,35),1.3,1.3,GOLD)
    if L['mask'] is not None: m.part(); m.cloth(q(0,-17,-10),q(0,-44,-4),M(L['mask'],'cloth',1.4),(0,0,1),(56,150),(62,156),th=1,amp=3,n=15,solid=1)
    if L['hat']=='veil':
        vm=M('#3b3148','none',0,.1,.3); m.part(); [m.limb(q(k*19-170+d*-17,30,46),q(k*19-170+d*17,-30,46),.5,.5,vm) for k in range(19) for d in(-1,1)]; [m.ball(q(k*19-170,y,46.4),1.1,vm) for k in range(19) for y in(0,)]
    if L['hat']!='none':
        h=M(L['hatc'],'cloth',.9,.08,light=1.7); m.part(); xs=np.linspace(-172,172,15); y=lambda x:28.5-(x/172)**2*(-7 if L['hat'] in('cowboy','gambler','veil') else 2); chain([q(x,y(x),50-abs(x)*.16) for x in xs],[7.5]*15,h,blend=1); chain([q(x,y(x)+2,34-abs(x)*.16) for x in xs],[7]*15,h,blend=2)
    for a in m.p: a[5]*=.22
    i=bake(m,320,52,160,26,ss=2,pitch=0,l=(.50,.62,.60),amb=.13,key=.66,fill=.07,shadow=.72,ao=.5,edge=.45,outline=0,rimk=.5,rim=L['rim'],dither=.9); b=Image.new('RGBA',i.size,(16,9,14,255)); b.alpha_composite(i); return {f'eyes_{name}':(b,(0,0),2)}
def attach(m,gid,at,bx,by,s,light=1.0,grip=(-15.5,-6,0)):
    """Put a real gun into a figure: `at` is where the middle of the grip goes, bx the barrel, by the top strap."""
    g=guns.build(gid); col={id(guns.GM):M('#8d97ab','metal',.03,.9,light=2.1,contrast=1.4),id(guns.GD):STEEL,id(guns.GW):M('#8a4a26','wood',.12,.35,light=1.8),id(guns.GB):BLACK}; inv={v:i for i,v in g.mi.items()}; bx=nrm(bx); by=nrm(by-bx*np.dot(by,bx)); R=np.array((bx,by,np.cross(bx,by))).T; m.grp+=1; gb=m.grp
    for a in g.p: scale_prim(a,s)
    transform(g,R,(0,0,0),at-R@(A_(grip,float)*guns.K*s),scale=s); top=0
    for a in g.p: a[1]=m.mat(col.get(inv[int(a[1])],STEEL)); a[4]+=gb; top=max(top,a[4]); a[7]=m.mat(col.get(inv[int(a[7])-1],STEEL))+1 if a[7] else 0; m.p.append(a)
    m.grp=int(top)+1
def holster():
    """The hand over the gun: hanging loose, spreading, and closing on the grip."""
    O={}
    for f in range(3):
        L=dict(LOOKS['rook']); L.update(coat='vestonly',shirt='#2e2638',vest='#3a3038',pants='#4a342c',glove='#7a4c32'); p=dict(holstered=False,fa=((-74,34),(-78,38),(-95,20))[f],hands=(('relax','open','grip')[f],'relax'),swing=(0,0),out=(A_((-.30,0,1.1)),A_((.42,0,-.9)))); m=figure(L,p,'idle'); fw,u,sd=frame(56); hp=A_((0,30.3,0))+fw*.3-u*1.3+sd*7.3
        attach(m,'ranger',hp+u*2.9+fw*.1-sd*2.2,-u*1.0-fw*.10+sd*.10,fw*.9+sd*.35,.60); c=hp+A_((3.6,1.4,0))
        bx=nrm(-u*1.0-fw*.10+sd*.10); by=nrm(fw*.9+sd*.35-bx*np.dot(fw*.9+sd*.35,bx)); ax=hp+u*2.9+fw*.1-sd*2.2+by*.9+bx*2.3; HB=basis(-bx,by); g=leather('#6b3d22'); m.part(); m.tube(ax+bx*8.2,(1.5,1.15),(2.5,1.7),5.6,g,HB,ro=.6,sq=.5); m.part(); m.tube(ax+bx*4.0,(2.62,1.84),(2.66,1.88),.7,leather(LDARK),HB,ro=.3,sq=.5); m.tube(ax+bx*9.6,(2.1,1.52),(2.14,1.56),.6,leather(LDARK),HB,ro=.25,sq=.5); m.part(); m.ball(ax+bx*9.6+HB[2]*1.7,.6,SILVER); m.ball(ax+bx*4.0+HB[2]*2.0,.45,SILVER)
        for a in m.p: a[5]*=.8
        i=bake(m,20,20,-(c[0]-10),-(c[1]-10),ppu=11,ss=2,pitch=.02,l=(.30,.50,.81),amb=.24,key=.78,fill=.12,outline=2,rim=m.L['rim'],shadow=.45); bg=Image.new('RGBA',i.size,(22,13,20,255)); bg.alpha_composite(i); O[f'holster_{f}']=(bg,(0,0),2)
    return O
def hero():
    """The stranger from behind, coat in the wind, watching the sun go down."""
    L=dict(LOOKS['rook']); L.update(coatc='#2c2436',hatc='#2a2130',rim=(255,158,70)); p=dict(ff=(5.4,0),bf=(-5.0,0),fa=(-92,8),ba=(-94,6),out=(A_((-.75,0,.85)),A_((.45,0,-.95))),hands=('grip','relax'),swing=(0,-1.2),wind=(6.5,2.2,-8.2),head=2,holstered=False); m=figure(L,p,'idle'); w=m.near[2]
    d=nrm(m.near[2]-m.near[1]); fw,u,sd=frame(56); attach(m,'ranger',w+d*1.9,d+fw*.10+sd*.06,sd*.92-fw*.30,.74)
    transform(m,roty(D(-143)),(0,0,0))
    for a in m.p: a[5]*=1.35
    i=bake(m,55.5,73.3,26.5,1.5,ppu=9,ss=2,pitch=.02,l=(-.66,.34,.50),amb=.13,key=.66,fill=.06,outline=3,rim=(255,158,70),rimk=1.5,edge=.5); return {'hero':(i,(0,0),2)}
# ------------------------------------------------------------------ logo
BONE=M('#d8c49a','stone',.10,.18,light=1.35,contrast=1.3)
def skull_model(hat_=True):
    m=Model(); b=BONE; q=lambda x,y,z=0:A_((x,y,z),float)
    m.ball(q(0,10,0),(15,14,15),b); m.ball(q(0,3,6),(12.4,9,9),b,blend=3); m.ball(q(0,-7,7),(8.6,8,7),b,blend=3)
    for s in(-1,1): m.limb(q(s*3,6.8,15),q(s*12,6.4,10),2.0,2.0,b,blend=2); m.ball(q(s*10,-2.4,10),(3.9,3,3.4),b,blend=2); m.limb(q(s*12,-3,8),q(s*12.6,0,-2),1.6,1.4,b,blend=1.2)
    for s in(-1,1): m.ball(q(s*6.1,2.2,15),(4.5,4.3,7),b,op=1,blend=.9); m.ball(q(s*6.1,2.2,8.6),(4.7,4.5,1),BLACK); m.ball(q(s*6.1,2.0,10.6),(.8,.8,.8),EMBER); m.ball(q(s*12.8,2,3),(4,6.5,5),b,op=1,blend=2.5)
    m.poly(q(0,-4.6,14),[(-2.6,-2.3),(-.7,-1.9),(.7,-1.9),(2.6,-2.3),(0,3.4)],4,b,op=1,blend=.4); m.poly(q(0,-4.6,10.4),[(-2.8,-2.5),(2.8,-2.5),(0,3.6)],.8,BLACK); m.box(q(0,-3.6,12),(.35,2.6,2),b)
    jaw=q(0,-18.4,5); m.part(); m.ball(jaw+q(0,0,2),(8.3,4.2,6.8),b); m.ball(jaw+q(0,-2,6),(4.6,3,3),b,blend=1.8); [m.limb(jaw+q(s*7.4,0,0),q(s*12.4,-5,-1),2.0,1.7,b,blend=1.5) for s in(-1,1)]; m.part(); m.box(q(0,-14.5,9),(7.5,2.4,4),BLACK,ro=1)
    for k in range(8):
        a=(k-3.5)*.235; x=math.sin(a)*9.6; z=5.2+math.cos(a)*9.2; m.part(); m.ball(q(x,-12.6,z),(1.12,2.1,1.0),b); 
        if k not in(6,): m.ball(q(x*.93,-16.5,z-.6),(1.02,1.9,1.0),b)
    for a_,b_ in((q(4,19,12.2),q(6.4,14,13.2)),(q(6.4,14,13.2),q(4.6,10.5,15.2)),(q(6.4,14,13.2),q(9.4,10.4,12.4))): m.limb(a_,b_,.35,.28,BLACK,op=2,on=b)
    if hat_:
        h=M('#4b3026','leather',.22,.22,light=1.9); m.part(); m.tube(q(0,25.5,-1),(16.2,15.5),(12.6,11),8.5,h,ro=4); m.ball(q(0,35.5,-1),(5,4.6,12),h,op=1,blend=3); [m.ball(q(s*12,31,8),(6,8,5),h,op=1,blend=3) for s in(-1,1)]; m.part(); m.tube(q(0,19.2,-.5),(16.8,16.1),(16.3,15.6),2.5,leather('#8c1c1a'),ro=.6); m.box(q(12,19.4,11.6),(2.2,2.2,.8),SILVER,basis((0,1,0),(.7,0,-.7))); m.part(); m.brim(q(0,15.6,0),23,30,1.3,8.5,3.2,h,(A_((0,0,1.)),A_((0,1.,0)),A_((-1.,0,0))),wob=1.6)
        m.ball(q(-7,28,12.2),(1.2,1.2,2.5),BLACK,op=2)
    return m
def lettering(t,size,cols,seed,ol=5,depth=7):
    """Chiselled wood-type letters: bevel, grain, chips, extrusion and a heavy ink line."""
    T=np.array(text_img(t,'rye',size,(255,255,255)))[...,3]>0; pad=ol+depth+4; T=np.pad(T,pad); h,w=T.shape; N=noise(h,w,seed,1.6,5); N2=noise(h,w,seed+1,5,9); T&=~((N<-2.0)|((N2<-1.9)&(N<0))); f=gaussian_filter(T.astype(float),1.1); g=gaussian_filter(T.astype(float),3.4); gx=np.roll(g,-1,1)-np.roll(g,1,1); gy=np.roll(g,-1,0)-np.roll(g,1,0); y=np.linspace(0,1,h)[:,None]; gr=noise(h,w,seed+2,.9,16)*.045
    v=np.clip(.66-.42*y+gy*2.1+gx*1.1+gr+noise(h,w,seed+3,3,3)*.03,0,.999); R=smooth(pal(*cols),10); i=np.clip(np.floor(v*10+dz(h,w)*.7),0,9).astype(int); o=np.zeros((h,w,4),np.uint8); E=np.zeros((h,w),bool)
    for k in range(1,depth+1): E|=np.roll(np.roll(T,k,0),k//2,1)
    Y,X=np.mgrid[-ol:ol+1,-ol:ol+1]; from_=(X*X+Y*Y<=ol*ol+1); from scipy.ndimage import binary_dilation as bd
    o[bd(T|E,from_)]=(12,5,9,255); e=E&~T; d=smooth(pal(*cols),10)[1]*.55; o[e,:3]=d; o[e,3]=255; o[T,:3]=np.clip(R[i],0,255)[T]; o[T,3]=255; return Image.fromarray(o)
def splat(n,seed,s=1.0):
    """Blood: one thick pool, thrown droplets and streaks, with a wet highlight."""
    R=np.random.RandomState(seed); Y,X=np.mgrid[0:n,0:n].astype(float); f=np.zeros((n,n)); c=n/2; k=n/180*s
    def b(x,y,r,q=1): f[:]+=q*np.exp(-(((X-x)**2+(Y-y)**2)/(r*r)))
    for _ in range(16): a,r=R.uniform(0,6.28),R.exponential(11)*k; b(c+r*math.cos(a),c+r*math.sin(a),R.uniform(8,17)*k,.75)
    for _ in range(15):
        a=R.uniform(0,6.28); L=R.uniform(34,82)*k
        for j in range(18): t=j/17; rr=(1-t)**.7*4.4*k+1.1; b(c+(14*k+L*t)*math.cos(a),c+(14*k+L*t)*math.sin(a)+t*t*6*k,rr,1.0)
        b(c+(18*k+L)*math.cos(a),c+(18*k+L)*math.sin(a)+6*k,R.uniform(2.2,4.6)*k,1.3)
    for _ in range(50): a,r=R.uniform(0,6.28),R.uniform(20,88)*k; b(c+r*math.cos(a),c+r*math.sin(a),R.uniform(1,2.6)*k,1.3)
    m=f>.55; g=np.minimum(f,2.2); gx=np.roll(g,-1,1)-np.roll(g,1,1); gy=np.roll(g,-1,0)-np.roll(g,1,0); v=np.clip(.40+(gy*.9+gx*.6)*1.3-.05*g+noise(n,n,seed,5,5)*.04,0,.999); p=smooth(pal('#3a0308','#6e0810','#a31016','#cc2420','#f05a44'),8); o=np.zeros((n,n,4),np.uint8); o[...,:3]=p[np.clip(np.floor(v*8+dz(n,n)*.6),0,7).astype(int)]; o[m,3]=255; return Image.fromarray(o)
def big_gun(n,ppg,cols=((178,96,58),(226,230,240),(255,214,120)),b=1,en=2):
    L=guns.layers(n,ppg,ss=2,outline=2); i=L[f'm{b}'].copy(); i.alpha_composite(tint(L['g'],cols[0])); i2=Image.new('RGBA',i.size); i2.alpha_composite(tint(L[f'm{b}'],cols[1])); i2.alpha_composite(tint(L['g'],cols[0])); i2.alpha_composite(tint(L[f'e{en}'],cols[2])) if en else None; return i2
def logo():
    W,H=860,472; o=Image.new('RGBA',(W,H))
    for k,(x,y,s) in enumerate(((60,170,330),(560,150,340),(250,250,260),(430,270,260),(140,0,200),(560,-10,210))): paste(o,splat(s,k+3,1.0),x,y)
    g=big_gun('ranger',2.9); g=g.crop(g.getbbox()).rotate(52,2,expand=True); g=g.crop(g.getbbox()); paste(o,g,W-g.width-4,46); paste(o,g.transpose(0),4,46)
    a=lettering("DEAD MAN’S",116,('#3c040a','#7c0c14','#b81a1c','#e03a28','#ff7a50'),5); b=lettering("DRAW",152,('#6a3f22','#a87442','#d8b074','#f2dcaa','#fffaea'),9); o.alpha_composite(a,((W-a.width)//2,0)); paste(o,b,(W-b.width)//2,104)
    s=bake(skull_model(),68,66,34,24.5,ppu=4.25,ss=2,pitch=-.05,l=(-.34,.26,.90),outline=3,amb=.26,key=.66,fill=.10,shadow=.45,rim=(255,140,80),dither=.5); paste(o,s,(W-s.width)//2,H-s.height+4); return {'logo':(o,(0,0),2)}
# ------------------------------------------------------------------ interiors
ROOMS=dict(saloon=(960,'#7a3e30','#86583a','#522a22'),sheriff=(660,'#7a6a56','#74523a','#4c3a32'),store=(700,'#767c5c','#855c3a','#4e4632'),gunsmith=(640,'#5a3a2e','#6a4832','#38221e'),hotel=(700,'#8a5258','#7a5034','#523030'),doctor=(600,'#98988a','#7a5e48','#5e5a4e'),stable=(760,'#7a5036','#86683e','#523426'),cabin=(600,'#684a34','#6a4e36','#46301f'),ghost=(760,'#565058','#504844','#34303a'),bank=(700,'#565e6c','#664a3c','#363844'))
def frame_(m,x,y,w,h,z,col): m.part(); [m.box((x+e*w,y,z),(1.4,h+1.4,1.3),col,ro=.5) for e in(-1,1)]; [m.box((x,y+e*h,z),(w+1.4,1.4,1.3),col,ro=.5) for e in(-1,1)]
def picture(m,x,y,z,k):
    g=W('#8a5c2a') if k%2 else BRASS; w,h=((11,14),(17,11),(12,12))[k%3]; m.part(); m.box((x,y,z),(w,h,.6),M(('#3c4a4a','#6a5a3e','#4a3038')[k%3],'plaster',.2)); 
    if k%3==0: m.ball((x,y+3,z+.5),(3.4,4.4,.7),M('#b88a68','skin')); m.ball((x,y-9,z+.4),(8,7,.7),M('#241c24','cloth')); m.ball((x,y+7,z+.8),(4,2.2,.6),M('#2a1c18','hair'))
    elif k%3==1: m.ball((x-5,y-7,z+.2),(13,7,.6),M('#a8683e','stone',.2)); m.ball((x+7,y-5,z+.1),(9,8,.6),M('#7a4a5a','stone',.2)); m.ball((x+6,y+5,z+.3),(2.4,2.4,.4),M('#f0c060','none',0))
    else: m.ball((x,y-3,z+.4),(5,5,.6),M('#8a5a3a','hide')); m.limb((x+2,y,z+.6),(x+6,y+6,z+.6),2,1.6,M('#8a5a3a','hide'))
    frame_(m,x,y,w,h,z+.8,g)
def antlers(m,x,y,z): w=W('#5a3a24'); m.part(); m.poly((x,y,z),[(-7,8),(7,8),(8,0),(0,-10),(-8,0)],1,w); f=M('#9a683c','hide',.2); m.part(); m.ball((x,y+2,z+5),(4,4.6,6),f); m.limb((x,y+1,z+9),(x,y-2,z+14),3,2,f,blend=1); m.ball((x,y-2.6,z+16),(1.4,1.1,.8),INK); [m.ball((x+s*2.3,y+2.4,z+11),(.7,.7,.5),INK) for s in(-1,1)]; [(m.part(),m.ball((x+s*5,y+5,z+5),(2.8,1.1,1),f),m.limb((x+s*1.8,y+6,z+5),(x+s*9,y+13,z+5),1,.8,BN_),m.limb((x+s*9,y+13,z+5),(x+s*10,y+23,z+6),.8,.3,BN_),m.limb((x+s*5,y+9,z+5),(x+s*5,y+17,z+6),.7,.3,BN_),m.limb((x+s*9,y+13,z+5),(x+s*15,y+17,z+6),.7,.3,BN_)) for s in(-1,1)]
def room(n):
    """Interior shell with real joinery. The floor line is 40 units up; furniture is placed by the level."""
    import houses as HH
    w,cw,cf,cs=ROOMS[n]; h=330; gh=n=='ghost'; R=R_(len(n)*3); m=Model(); wm=W(cw,var=.16,light=1.5); ws=W(cs,light=1.7); be=W(cs,var=.1,light=1.5); fl=W(cf,var=.26); ms=.07 if gh else 0
    m.part(); m.box((w/2,h/2,-5),(w/2,h/2,1),W('#1a1216')); wall(m,0,w,84,h,0,wm,13,len(n),vert=True,miss=ms,t=1.4)
    if n in('saloon','hotel','bank','doctor','sheriff'):   # panelled wainscot
        m.part(); m.box((w/2,62,1),(w/2,22,1.6),ws)
        for x in np.arange(20,w,40): m.part(); m.box((x,62,2.6),(16,15,1.2),ws,ro=.5); m.part(); m.box((x,62,3.6),(13,12,1),ws,ro=.8)
    else: wall(m,0,w,40,84,1.4,ws,10,len(n)+1,vert=True,miss=ms*.5)
    m.part(); m.box((w/2,85.5,4),(w/2,2,3),ws,ro=.8); m.part(); m.box((w/2,43,4),(w/2,3.4,2.6),ws,ro=.6)
    bays=np.arange(0,w+1,160 if w!=660 else 165)
    for x in bays: m.part(); m.box((x,(40+h)/2,5),((h-40)/2,5.5,4.5),be,VX,ro=.9)
    for x in bays:
        for s in(-1,1): m.part(); m.limb((x+s*4,h-62,7),(x+s*36,h-26,7),4,4,be)
    m.part(); m.box((w/2,h-20,9),(w/2,7,8),be,ro=.9); m.part(); m.box((w/2,h-5,12),(w/2,6,10),be,ro=.5); [(m.part(),m.box((x,h-12,20),(5,5,12),be,ro=.8)) for x in np.arange(40,w,80)]
    tm=W(cs,light=2.0); cu=dict(saloon='#8a2a24',hotel='#c8b48c',doctor='#dcd4c2',store='#a8683a').get(n); cu=M(cu,'cloth',.3) if cu else None
    for i,x in enumerate(bays[:-1]+80):
        if n=='stable' or (i%2==0 and n not in('gunsmith',)): HH.sash(m,x-20,140,40,58,1.4,tm,None,gh and i%4==0,cu,None,i+3)
        elif n=='gunsmith' or n=='sheriff' and i==1:
            from guns import build
            for r,nm in enumerate((('ranger','outlaw','iron'),('double','hunting','lever'))[i%2]):
                g=build(nm); s=1.9 if i%2==0 else 1.5; [scale_prim(a,s) for a in g.p]; transform(g,I3,(0,0,0),(x-(14 if i%2==0 else 6),138+r*26,5),scale=s); inv={v:k for k,v in g.mi.items()}; col={id(guns.GM):M('#6a7284','metal',.03,.8,light=2.1),id(guns.GD):SOOT,id(guns.GW):M('#8a4a26','wood',.12,.3),id(guns.GB):BLACK}; gb=m.part()
                for a in g.p: a[1]=m.mat(col.get(inv[int(a[1])],SOOT)); a[7]=m.mat(col.get(inv[int(a[7])-1],SOOT))+1 if a[7] else 0; a[4]+=gb; m.p.append(a)
                m.grp=gb+300; [m.limb((x+e,131+r*26,1),(x+e,133+r*26,8),.9,.8,BRASS) for e in(-9,14)]
        elif n in('cabin','ghost') and i%4==1: antlers(m,x,165,2)
        else: picture(m,x-26,168,2,i); picture(m,x+22,160,2,i+1)
    for x in bays[1:-1]:
        if not gh: m.part(); m.limb((x,178,9),(x,181,20),1,.8,SOOT); lantern_(m,(x,160,20),1.15)
    # floor: boards shrink towards the wall
    y=40.; 
    for i,d in enumerate((2.6,3.4,4.6,6.2,8.4,11,14)):
        x=-R.uniform(0,60); y1=y-d
        while x<w: L_=R.uniform(70,170); m.part(); m.box((x+L_/2,(y+y1)/2,6+i*3),(L_/2-.25,d/2+.4,1.5),fl,((1,0,0),(0,.86,.5),(0,-.5,.86)) if 0 else ((1,0,0),(0,.80,-.60),(0,.60,.80)),ro=.3); [m.ball((x+e,(y+y1)/2+.6,8+i*3),(.5,.4,.5),IRON) for e in(3,L_-3)]; x+=L_
        y=y1
    i=bake(m,w,h,0,0,pitch=0,ss=2,outline=0,l=(-.30,.66,.69),amb=.16,key=.50,fill=.10,rimk=.25,ao=.9); a=np.array(i).astype(float); HH_,WW=a.shape[:2]; Y,X=np.mgrid[0:HH_,0:WW]; Y=(HH_-Y)/2; X=X/2; sh=1-.52*np.clip((Y-190)/140,0,1)-.20*np.clip((18-Y)/18,0,1); k=np.zeros((HH_,WW))
    if not gh:
        for x in bays[1:-1]: k=np.maximum(k,np.exp(-(((X-x)/74)**2+((Y-166)/62)**2)))
    q=np.floor((sh+k*.42)*14+dz(HH_,WW)*.9)/14; a[...,:3]*=q[...,None]; a[...,0]+=k*26*(a[...,:3].mean(-1)>12); a[...,1]+=k*10*(a[...,:3].mean(-1)>12); a[...,3]=255; return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
# ------------------------------------------------------------------ effects
FIRE=('#7a1408','#c8340e','#f07a1c','#ffb838','#ffe48a','#fffbe6'); SMOKE=('#2c2630','#463e46','#685e60','#8e827c','#b4a898','#d8ccb8')
def field(W,H,B,cols,seed=0,rough=.25,th=.5,hot=1.0,sh=.0,n=10):
    """Metaballs [(x,y,r,weight)] turned into a dithered, billowing flame or smoke shape."""
    Y,X=np.mgrid[0:H,0:W].astype(float); f=np.zeros((H,W)); z=np.zeros((H,W))
    for x,y,r,q in B: d=((X-x)**2+(Y-y)**2)/(r*r); f+=q*np.exp(-d*1.4); s=np.where(d<1,np.sqrt(np.clip(1-d,0,1))*r,0); z=np.maximum(z,s)
    f+=noise(H,W,seed,W/40+1,W/40+1)*rough*.5*np.clip(f*2,0,1)+noise(H,W,seed+1,W/16+1,W/16+1)*rough*.5*np.clip(f*2,0,1); z=gaussian_filter(z,3.2 if sh else 1.2)*(1.3 if sh else 1)+np.abs(noise(H,W,seed+2,3.4,3.4))*rough*(2.6 if sh else 1.5); gx=np.roll(z,-1,1)-np.roll(z,1,1); gy=np.roll(z,-1,0)-np.roll(z,1,0); m=f>th; v=np.clip((f-th)*hot+sh*(.42+gy*.16-gx*.10),0,.999); p=smooth(pal(*cols),n); o=np.zeros((H,W,4),np.uint8); o[...,:3]=p[np.clip(np.floor(v*n+dz(H,W)*.8),0,n-1).astype(int)]; o[m,3]=255; return Image.fromarray(o)
def effects():
    O={}
    for f,(l,w) in enumerate(((38,11),(50,15),(27,9))):
        R=R_(f+2); B=[(14,34,15,1.3),(20,34,13,1.1)]
        for k in range(9): a=(k-4)*.34*(1+.1*R.rand()); L=l*(1-.11*abs(k-4)**1.2)*R.uniform(.8,1.05); B+=[(12+L*t*math.cos(a),34-L*t*math.sin(a)*.8,(1-t)*9+1.6,1.0) for t in np.linspace(.15,1,12)]
        B+=[(12+18*math.cos(a),34+18*math.sin(a),3.5,.8) for a in(2.2,-2.2,1.5,-1.5)]; O[f'muzzle_{f}']=(field(96,68,B,FIRE,f,.18,.42,.62),(10,34),2)
    for f in range(5):
        R=R_(3); r=(9,17,23,27,29)[f]; B=[(36+R.uniform(-1,1)*r*.72,36+R.uniform(-1,1)*r*.62,r*R.uniform(.34,.62)*(1-f*.10),1.15) for _ in range(11-f)]; O[f'puff_{f}']=(field(72,72,B,SMOKE,f,.3,.55,.05,1.0),(36,36),2)
    for f in range(7):
        R=R_(f+20); r=(28,66,92,104,104,98,88)[f]; n=30-f*2; q=[(R.rand()**.6,R.uniform(0,6.28)) for _ in range(n)]; B=[(120+a*r*.82*math.cos(b),120+a*r*.78*math.sin(b)-f*5,r*R.uniform(.24,.40)*(1-.09*max(0,f-2)),1.0) for a,b in q]
        if f<4:
            S=field(240,240,[(x,y,rr*1.18,w) for x,y,rr,w in B],SMOKE[:4],f+5,.3,.5,.03,.8) if f>1 else None; i=field(240,240,B,FIRE if f<3 else FIRE[:5],f,.34,.5+(.35 if f==3 else 0),(.42,.34,.27,.26)[f],.16); 
            if S: S.alpha_composite(i); i=S
            for _ in range(18): a=R.uniform(0,6.28); d=r*R.uniform(.9,1.2); L=R.uniform(4,14); [i.putpixel((int(np.clip(120+(d+j)*math.cos(a),0,239)),int(np.clip(120+(d+j)*math.sin(a),0,239))),(255,214,110,255)) for j in range(int(L))]
        else: i=field(240,240,B,SMOKE[:5],f,.4,.55+.05*(f-4),.04,.95)
        O[f'boom_{f}']=(i,(120,120),2)
    def glow(n,p): y,x=np.mgrid[0:n,0:n]; d=np.hypot(x-n/2+.5,y-n/2+.5)/(n/2); v=np.clip(1-d,0,1)**p; st=np.floor(v*26+dz(n,n)*.9+.45)/26; a=np.full((n,n,4),255,np.uint8); a[...,3]=np.clip(st,0,1)*255; return Image.fromarray(a)
    O['glow']=(glow(256,1.5),(128,128),2); O['glow_s']=(glow(64,1.3),(32,32),2); y,x=np.mgrid[0:192,0:256]; v=np.clip(1-np.abs(y-96)/(8+x*.34),0,1)*np.clip(1-x/256,0,1); a=np.full((192,256,4),255,np.uint8); a[...,3]=np.clip(np.floor(v*20+dz(192,256)*.8+.4)/20,0,1)*255; O['cone']=(Image.fromarray(a),(0,96),2)
    y,x=np.mgrid[0:30,0:30]-14.5; v=np.exp(-np.abs(x)*.8-np.abs(y)*.16)+np.exp(-np.abs(y)*.8-np.abs(x)*.16)+np.exp(-(x*x+y*y)/9); a=np.zeros((30,30,4),np.uint8); a[...,:3]=(255,248,220); a[...,3]=(v>.42)*255; O['glint']=(Image.fromarray(a),(15,15),2)
    n=220; y,x=np.mgrid[0:n,0:n]-n/2+.5; d=np.hypot(x,y); q=np.clip(.99-.62*np.clip((y+96)/196,0,2)**1.2-.05*(d/96)**4+noise(n,n,3,2.4,18)*.018,0,.999); p=smooth(pal('#f0703a','#f79248','#fdb45c','#ffd47c','#ffecae','#fffbe0'),16); o=np.zeros((n,n,4),np.uint8); o[...,:3]=p[np.clip(np.floor(q*16+dz(n,n)*.9),0,15).astype(int)]; o[d<98,3]=255; O['sun']=(Image.fromarray(o),(n/2,n/2),2)
    n=112; y,x=np.mgrid[0:n,0:n]-n/2+.5; d=np.hypot(x,y); z=np.sqrt(np.clip(50**2-d*d,0,None)); h=noise(n,n,4,7,7)*1.2+noise(n,n,5,2.4,2.4)*.5; R=R_(7)
    for _ in range(34): cx,cy,r=R.uniform(-44,44),R.uniform(-44,44),R.choice([3,4,5,7,10],p=[.34,.28,.2,.12,.06]); e=np.hypot(x-cx,y-cy)/r; h+=np.where(e<1,-(1-e*e)*r*.34,0)+np.exp(-((e-1.08)/.16)**2)*r*.14
    gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0); mr=np.clip((noise(n,n,9,12,12)-.3)*.16,0,.2); v=np.clip(.70+.16*(-x*.5-y*.6)/50+gx*.10+gy*.12-mr,0,.999); p=smooth(pal('#4e6088','#7c92b4','#aabdd0','#d4dfe6','#f4f8f6','#ffffff'),12); o=np.zeros((n,n,4),np.uint8); o[...,:3]=p[np.clip(np.floor(v*12+dz(n,n)*.8),0,11).astype(int)]; o[d<50,3]=255; O['moon']=(Image.fromarray(o),(n/2,n/2),2)
    for s in range(6): i=cloud(s+3,*((190,60),(138,46),(230,68),(100,34),(170,52),(206,58))[s]); O[f'cloud{s}']=(i,(i.width/2,0),2)
    return O
def cloud(seed,w,h):
    from terrain import cumulus,CUM
    return cumulus(seed,w,h,pal(*CUM['day']))
# ------------------------------------------------------------------ icons and interface
def icons():
    O={}; G=lambda c:M(c,'metal',0,1.1,light=2); lab=M('#e8d8b0','plaster',.1,light=1.1); red=M('#b8281c','cloth',.12,.12); ink=M('#3a2418','none',0)
    def n(name,f,**k): m=Model(); f(m); O['ic_'+name]=(bake(m,24,24,12,2,pitch=.10,l=(-.34,.62,.70),outline=1,amb=.22,**k),(24,24),2)
    def bottle(c,cork='#b89a66',r=4.6):
        def f(m): g=G(c); m.rod((0,.4,0),(0,10,0),r,r,g,ro=.9); m.rod((0,10,0),(0,14,0),r*.9,1.7,g,blend=1); m.rod((0,13,0),(0,17,0),1.6,1.6,g,blend=.4); m.part(); m.tube((0,16,0),2.1,2.1,.6,g); m.rod((0,16.4,0),(0,19,0),1.4,1.6,W(cork)); m.part(); m.tube((0,5.6,0),r+.15,r+.15,2.7,lab); [m.limb((-2.4,6.9-k*1.3,r+.1),(2.4-k%2,6.9-k*1.3,r+.1),.28,.28,ink) for k in range(3)]; m.limb((-r*.62,2,r*.8),(-r*.62,10.5,r*.75),.35,.35,WHITE)
        return f
    n('tonic',bottle('#2f8a70')); n('whiskey',bottle('#a85a20',r=5.2)); n('medicine',bottle('#7a4aa0',r=3.8)); n('bigtonic',bottle('#b8342a','#f0c04a',5.6))
    def bandage(m): c=M('#e4dcc8','cloth',.4,light=1.15); m.tube((0,8,0),7,7,4.4,c,((1,0,0),(0,.25,.97),(0,-.97,.25))); m.part(); m.ball((0,9,4.6),(2.3,2.3,1),M('#8a8070','cloth')); [m.arc((0,9,4.3),r,.25,3.1,M('#b8ae98','cloth')) for r in(3.6,5.4)]; m.part(); m.box((6,2.4,2),(4.4,2,.5),c,rotz(.1)); m.part(); m.box((-1,13,3.5),(2.6,.8,.5),red); m.box((-1,13,3.5),(.8,2.4,.5),red)
    n('bandage',bandage)
    n('jerky',lambda m:[(m.part(),m.cloth((-6+k*4.4,17-k,k),(-4+k*4.4,1+k,k),M('#8a4026','leather',.6,.2),(0,0,1),(.9,2),(1.1,2.3),th=.4,amp=.9,n=5,ph=k*2,solid=1)) for k in range(3)]+[m.limb((-8,12,3),(8,13,4),.5,.5,ROPE)])
    for nm,col,l,tip in(('ammo_rev','#c98a22',8,'#a8603a'),('ammo_shell','#b03028',11,None),('ammo_rifle','#d09a38',11,'#a8603a')):
        def am(m,col=col,l=l,tip=tip):
            for k in range(3): x=-6.4+k*6.2; z=(k%2)*2; b=metal(col) if tip else M(col,'cloth',.1,.2); m.part(); m.rod((x,1.6,z),(x,1.6+l,z),2.2,2.2 if nm!='ammo_rifle' else 2.0,b); m.tube((x,1.2,z),2.6,2.6,.8,BRASS); m.tube((x,3.4,z),2.35,2.35,1.3,BRASS) if not tip else m.rod((x,1.6+l,z),(x,l+(7 if nm=='ammo_rifle' else 5.2),z),1.8,.6,metal(tip),ro=.5)
        n(nm,am)
    def dyn(m): [(m.part(),m.rod((-5+k*5,1,-(k%2)),(-5+k*5,14,-(k%2)),2.5,2.5,red,ro=.4),m.tube((-5+k*5,14,-(k%2)),2.2,2.2,.3,lab)) for k in range(3)]; m.part(); m.box((0,7.4,.6),(8,1.6,2.8),leather(LEATH),ro=.6); m.part(); m.limb((0,14,-1),(2,18,0),.5,.4,ROPE); m.limb((2,18,0),(6,19,0),.45,.4,ROPE); m.ball((6.6,19,0),1.7,FLAME[2]); m.ball((6.6,19,1),.9,FLAME[3])
    n('dynamite',dyn)
    def kn(m): i=m; i.poly((2.4,11.6,0),[(-5.5,-1.9),(5,-1.9),(10,1.4),(4.6,2.2),(-5.5,1.8)],.5,STEEL,rotz(.9)); i.part(); i.box((-1.4,7,0),(.9,3.2,1.4),BRASS,rotz(.9)); i.limb((-2.2,6,0),(-7,1.4,0),1.8,2.1,W('#7a4424')); [i.ball((-3.4-k*1.6,4.9-k*1.5,1.9),.5,BRASS) for k in range(3)]
    n('knife',kn)
    n('pelt',lambda m:(m.poly((0,9,0),[(-9,-7),(0,-9),(9,-7),(7.4,0),(9,8),(0,9.6),(-9,8),(-7.4,0)],1,M('#9a6a42','hide',.9),ro=.8),m.limb((0,-1,1),(0,18,1),.8,.5,M('#5a3822','hair',.3),blend=.5),[m.ball((a*9,9+b*8,1),(1.9,1.4,1),M('#5a3822','hide')) for a in(-1,1) for b in(-1,1)]))
    n('meat',lambda m:(m.ball((-1,8,0),(8.4,6,3.4),M('#b04034','skin',.3,.3)),m.part(),m.ball((-2,8.6,2.6),(5.6,3.6,1.4),M('#d8705c','skin',.3,.4)),m.arc((-1,8,1),7.4,.9,3.1,M('#ecd0b0','none',0),sq=.74),m.part(),m.ball((-2.4,8.8,3.8),(1.9,1.7,.9),BN_),m.limb((6,11,0),(9.6,15.6,0),1.2,1.1,BN_),m.ball((9.4,16.6,0),1.4,BN_),m.ball((10.8,15.4,0),1.4,BN_)))
    pa=M('#e0c894','plaster',.3,light=1.2)
    n('doc',lambda m:(m.box((0,9,0),(7.4,9,.5),pa,rotz(-.06),ro=.2),[m.limb((-4.6,14.5-k*2.5,.7),(4.4-(k%3)*1.6,14.8-k*2.5,.7),.33,.33,ink) for k in range(5)],m.part(),m.tube((3.4,2.9,1),2.6,2.6,.5,red,((1,0,0),(0,0,1),(0,-1,0))),m.ball((3.4,2.9,1.5),(1.2,1.2,.4),red)))
    def mp(m): [(m.part(),m.box((-6+k*6,9+(k%2)*.8,0),(3.1,8.4,.4),pa,(nrm((1,0,.5*(-1)**k)),(0,1,0),nrm((-.5*(-1)**k,0,1))),ro=.1)) for k in range(3)]; m.part(); [m.ball((-6+k*1.7,4+k*1.1+math.sin(k)*1,2),.5,red) for k in range(6)]; [m.limb((3.6,11+s*-2,2),(7.6,11+s*2,2),.6,.6,red) for s in(-1,1)]; m.ball((-5,13.5,2),(2.4,1.5,.4),M('#6a8a5a','none',0))
    n('map',mp)
    n('key',lambda m:(m.arc((-4,13,0),3.6,1.1,3.15,GOLD),m.limb((-1.4,10.4,0),(7.4,1.8,0),1.1,1.1,GOLD),m.limb((6,3.2,0),(8.6,5.6,0),.9,.8,GOLD),m.limb((3.8,5.4,0),(6,7.4,0),.9,.8,GOLD)))
    n('photo',lambda m:(m.box((0,9.4,0),(7.6,9,.6),M('#e2d4ae','none',0,light=1.1),rotz(.05)),m.part(),m.box((0,10.4,.7),(5.8,6.6,.4),M('#6a5240','plaster',.1),rotz(.05)),m.part(),m.ball((0,12.4,1.2),(2.3,2.8,.9),M('#c8a07c','skin')),m.ball((0,15,1.4),(3.9,1,.8),M('#2c2024','none',0)),m.ball((0,6.6,1),(4.6,3,.8),M('#3a2c30','cloth'))))
    n('watch',lambda m:(m.tube((0,8,0),7.6,7.6,1.5,GOLD,((1,0,0),(0,0,1),(0,-1,0)),ro=.6),m.part(),m.tube((0,8,1.5),6,6,.4,M('#f0e6cc','none',0,light=1.1),((1,0,0),(0,0,1),(0,-1,0))),[m.ball((4.8*math.cos(a),8+4.8*math.sin(a),2),.4,ink) for a in np.arange(0,6.2,.5236)],m.limb((0,8,2.2),(0,11.8,2.2),.4,.3,INK),m.limb((0,8,2.2),(2.8,7,2.2),.45,.35,INK),m.part(),m.rod((0,15,0),(0,17.4,0),1.4,1.4,GOLD),m.arc((0,18,0),1.8,.5,3.1,GOLD)))
    def star(m): [m.limb((0,9,0),(8*math.cos(a),9+8*math.sin(a),0),2.9,.7,GOLD,blend=.3) for a in(D(90+72*k) for k in range(5))]; [m.ball((8.6*math.cos(D(90+72*k)),9+8.6*math.sin(D(90+72*k)),0),1.1,GOLD) for k in range(5)]; m.part(); m.arc((0,9,2.6),3.4,.4,3.15,BRASS)
    n('star',star); n('horseshoe',lambda m:(m.arc((0,10,0),6.8,2.0,2.5,STEEL,((1,0,0),(0,-1,0),(0,0,-1))),[m.ball((6.8*math.sin(a),10-6.8*math.cos(a),1.9),.6,INK) for a in(-2,-1.3,-.6,.6,1.3,2)]))
    n('apple',lambda m:(m.ball((-2,7.4,0),(5,6.2,5),M('#c02a22','skin',.05,.6)),m.ball((2,7.4,0),(5,6.2,5),M('#c02a22','skin',.05,.6),blend=2),m.ball((0,14.6,0),(2,2,2),M('#c02a22','skin',.05,.6),op=1,blend=2),m.part(),m.limb((0,12,0),(1.4,17.4,0),.6,.7,W(WD2)),m.ball((4.2,16,0),(3.2,1.5,.6),M('#5a9a3a','leaf',.1),rotz(.3))))
    n('brush',lambda m:(m.ball((0,12,0),(8.6,3.6,4),W('#8a5430')),m.part(),m.cloth((0,11,3.4),(0,13.4,3.4),leather(LEATH),(0,0,1),(.6,5),(.6,5),solid=1),[m.limb((-7+(k%15),8.6,(k//15)*2-1),(-7+(k%15)+R_(k).uniform(-.5,.5),2,(k//15)*2-1),.5,.3,M('#d8b880','none',0,var=.4)) for k in range(45)]))
    def sk(m): s=skull_model(False); [scale_prim(a,.42) for a in s.p]; transform(s,I3,(0,0,0),(0,10.6,0),scale=.42); m.p=s.p; m.m=s.m; m.mi=s.mi; m.grp=s.grp
    n('skull',sk); n('heart',lambda m:(m.ball((-3.5,11.6,0),(4.6,4.4,3),M('#c8201e','skin',.05,.8)),m.ball((3.5,11.6,0),(4.6,4.4,3),M('#c8201e','skin',.05,.8),blend=1.2),[m.limb((s*4.6,9.6,0),(0,2.2,0),3.2,1,M('#c8201e','skin',.05,.8),blend=2) for s in(-1,1)]))
    n('quest',lambda m:(m.tube((0,9,0),9,9,1.4,GOLD,((1,0,0),(0,0,1),(0,-1,0)),ro=.6),m.part(),m.limb((0,15,2),(0,8.6,2),1.5,1.0,INK),m.ball((0,4.6,2),1.4,INK)))
    cw=M('#ece4cc','none',0,.2,light=1.1); n('chip',lambda m:(m.tube((0,8.6,0),8.4,8.4,1.6,M('#2e5a94','none',0,.3),((1,0,0),(0,0,1),(0,-1,0)),ro=.4),m.part(),[m.box((7*math.cos(k*1.047),8.6+7*math.sin(k*1.047),1.5),(1.5,1.2,.4),cw,rotz(k*1.047)) for k in range(6)],m.arc((0,8.6,1.6),4.4,.4,3.15,cw),m.part(),m.ball((0,8.6,1.6),(2.4,2.8,.5),red)))
    def coat(m): c=M('#5a4468','cloth',.5); m.cloth((0,18.5,0),(0,1,0),c,(0,0,1),(2.6,4.4),(3.6,8),th=.5,amp=.8,n=9,open0=.14,open1=.34); [(m.part(),m.limb((s*4.6,16.6,0),(s*9.4,7.6,1),2,1.7,c)) for s in(-1,1)]; m.part(); [m.poly((s*2,15.4,3.2),[(-1.6,3.4),(1.4,3.4),(1.8,0),(0,-4),(-1,0)],.5,c,(A_((s*1.,0,0)),A_((0,1.,0)),A_((0,0,s*1.)))) for s in(-1,1)]; [m.ball((1.4,10-k*2.6,4.2),.55,BRASS) for k in range(3)]
    n('coat',coat)
    def boots(m):
        for x,z in((-5,-2),(2,2)): b=leather('#7a4526'); m.part(); m.limb((x,17,z),(x,4,z),2.7,2.2,b); m.ball((x+.6,2.8,z),(3,2.5,2.2),b,blend=1); m.limb((x+1,2.2,z),(x+5.6,1.8,z),2.1,1.5,b,blend=.8); m.part(); m.box((x+2,.3,z),(5.2,.5,2.1),leather(LDARK)); m.box((x-2.3,1,z),(1.1,1.2,1.9),leather(LDARK)); m.tube((x,18,z),2.9,3.0,.6,leather(LDARK)); m.arc((x-2.8,3.4,z),1.5,.4,3.1,GOLD)
    n('boots',boots)
    n('ledger',lambda m:(m.box((0,9,0),(7.8,9,2.4),leather('#6a2226'),((.97,0,.24),(0,1,0),(-.24,0,.97)),ro=.5),m.part(),m.box((.8,9,0),(7.6,8.2,1.7),M('#e6d6ac','hair',.1),((.97,0,.24),(0,1,0),(-.24,0,.97))),m.part(),[m.box((-7,y,1.9),(1.2,.8,2.3),GOLD,ro=.2) for y in(3,15)],m.ball((1,9.4,2.9),(2.6,2.6,.5),GOLD),m.limb((1,7.6,3.5),(1,11.2,3.5),.4,.4,INK),m.limb((-.4,10.2,3.5),(2.4,10.2,3.5),.4,.4,INK)))
    n('bullet',lambda m:(m.rod((0,1.6,0),(0,11,0),2.8,2.7,GOLD),m.tube((0,1.4,0),3.3,3.3,.8,GOLD),m.part(),m.rod((0,11,0),(0,14.4,0),2.5,2,metal('#b06a42')),m.ball((0,14.6,0),(2.0,2.9,2.0),metal('#b06a42'),blend=.4)))
    n('lasso',lambda m:([m.arc((0,11+k*.7,-k),(6.6-k*.5),.95,3.15,ROPE,sq=.82) for k in range(4)],m.part(),m.limb((-4.6,6.4,1),(-8,.6,1),1,.9,ROPE)))
    O.update(pieces()); return O
def poly_img(W,H,pts,col,ol=None):
    from PIL import ImageDraw
    i=Image.new('RGBA',(W*4,H*4)); d=ImageDraw.Draw(i); d.polygon([(x*4,(H-y)*4) for x,y in pts],fill=(*[int(c) for c in col],255)); a=np.array(i.resize((W,H),Image.BOX)); a[...,3]=(a[...,3]>120)*255; a[...,:3]=col; return Image.fromarray(a.astype(np.uint8))
def pieces():
    O={}
    for s in('spade','heart','diamond','club'):
        c='#b81e24' if s in('heart','diamond') else '#1c1724'; m=Model(); k=M(c,'none',0,.15,light=1.5); q=lambda x,y:A_((x,y,0),float)
        if s=='spade': [m.ball(q(e*2.1,4.3),(2.3,2.2,1),k) for e in(-1,1)]; m.poly(q(0,5),[(-4.2,-.2),(0,5),(4.2,-.2)],1,k,blend=.4); m.poly(q(0,0),[(-1.8,0),(1.8,0),(.5,4),(-.5,4)],1,k)
        if s=='heart': [m.ball(q(e*2.1,6.9),(2.4,2.3,1),k) for e in(-1,1)]; m.poly(q(0,0),[(-4.3,6.2),(0,.6),(4.3,6.2)],1,k,blend=.5)
        if s=='diamond': m.poly(q(0,5),[(-3.8,0),(0,4.8),(3.8,0),(0,-4.8)],1,k)
        if s=='club': [m.ball(q(*p),(2.2,2.2,1),k) for p in((-2.4,4),(2.4,4),(0,7.4))]; m.poly(q(0,0),[(-1.8,0),(1.8,0),(.5,4.6),(-.5,4.6)],1,k)
        O['suit_'+s]=(bake(m,11,11,5.5,.5,outline=0,pitch=0,rimk=.3),(11,11),2)
    y,x=np.mgrid[0:50,0:50]-24.5; a=np.zeros((50,50,4),np.uint8); d=np.hypot(x,y); ar=(np.minimum(np.abs(x),np.abs(y))<1.1)&(np.maximum(np.abs(x),np.abs(y))>8)&(np.maximum(np.abs(x),np.abs(y))<20); tk=(np.minimum(np.abs(x),np.abs(y))<2.1)&(np.maximum(np.abs(x),np.abs(y))>16)&(np.maximum(np.abs(x),np.abs(y))<20); k=ar|tk|(d<1.6); g=gaussian_filter(k.astype(float),1)>.12; a[g]=(20,10,14,200); a[k]=(250,238,206,255); a[d<1.6]=(240,60,40,255); O['cross']=(Image.fromarray(a),(25,25),2)
    y,x=np.mgrid[0:82,0:82]-40.5; a=np.zeros((82,82,4),np.uint8); d=np.hypot(x,y); an=np.degrees(np.arctan2(y,x))%90; rg=(np.abs(d-34)<1.3)|((np.abs(d-27)<.7)&((an%15)<8)); tk=(np.minimum(np.abs(x),np.abs(y))<1.1)&(d>22)&(d<39); k=rg|tk|(d<1.5); g=gaussian_filter(k.astype(float),1)>.12; a[g]=(20,10,14,190); a[rg]=(250,238,206,255); a[tk|(d<1.5)]=(232,58,42,255); O['duelret']=(Image.fromarray(a),(41,41),2)
    m=Model(); hd=leather('#8a5030'); m.limb((1,-1.5,0),(2.6,-5,0),2.0,2.2,hd); m.part(); m.limb((.4,0,0),(-.0,0,0),.1,.1,hd); 
    m=Model(); m.poly((0,0,0),[(.4,-.4),(.4,-12),(3.2,-9.4),(5.2,-13.6),(7.2,-12.8),(5.4,-8.6),(9.2,-8.4)],.8,GOLD,ro=.3); O['pointer']=(bake(m,13,15,1,14,pitch=0,outline=1),(2,28),2)
    R=R_(4); pts=[(64+(54 if k%2==0 else 33)*R.uniform(.9,1.1)*math.cos(k*6.283/24),60+(54 if k%2==0 else 33)*R.uniform(.9,1.1)*math.sin(k*6.283/24)) for k in range(24)]; b=poly_img(128,120,pts,(14,7,10)); b2=poly_img(128,120,[(64+(x-64)*.86,60+(y-60)*.86) for x,y in pts],(52,16,20)); b3=poly_img(128,120,[(64+(x-64)*.78,60+(y-60)*.78) for x,y in pts],(24,10,14)); b.alpha_composite(b2); b.alpha_composite(b3); O['burst']=(b,(64,60),2)
    for k in range(3): i=splat(180,k+11,.92); O[f'splat{k}']=(i,(90,90),2)
    for n in('town','ghost','camp','mtn','mesa'):
        m=Model(); m.ball((0,1,0),(11,2.2,6),M('#6a4630','plaster',.4)); m.part()
        if n in('town','ghost'):
            c='#8a5836' if n=='town' else '#64626a'
            for x,h,z in((-6.4,8,0),(6.2,9,0),(0,13,2)): m.part(); m.box((x,1+h/2,z),(3.6,h/2,3),W(c,var=.3),VX if 0 else I3,ro=.2); m.box((x,1+h,z),(4.2,.7,3.5),W(WD2)); m.box((x,4,z+3.1),(1,2.4,.2),EMBER if n=='town' else BLACK); m.box((x-1.6,h-2,z+3.1),(.7,.9,.2),LAMP if n=='town' else BLACK); m.box((x+1.6,h-2,z+3.1),(.7,.9,.2),LAMP if n=='town' else BLACK)
        if n=='camp': m.poly((0,1,0),[(-9,0),(9,0),(0,14)],4,CANVAS,ro=.4); m.poly((0,1,3.9),[(-3,0),(3,0),(0,8.6)],.5,BLACK); m.limb((0,13,3),(0,18,3),.5,.5,W(WD2))
        if n in('mtn','mesa'): s=stone('#66708a' if n=='mtn' else '#b4502e',bump=.7); m.p=[]; m.grp+=1; [m.rod((x,0,z),(x*1.02,h,z),r,(.6 if n=='mtn' else r*.72),s,ro=.3,blend=.6) for x,h,r,z in(((0,17,9,0),(-6,10,5.6,3),(6.4,11,5.4,2)) if n=='mtn' else ((-1,14,7.6,0),(6.8,9,4,2),(-7.6,6,3.4,3)))]; (m.part(),m.ball((0,16,0),(3.6,5,4),M('#e4ecf2','none',0,light=1.1),op=2,on=s),m.ball((6.4,11,2),(2,3,3),M('#e4ecf2','none',0,light=1.1),op=2,on=s)) if n=='mtn' else None
        O['node_'+n]=(bake(m,26,24,13,2,pitch=.12,l=(-.4,.6,.7)),(26,24),2)
    m=Model(); r=M('#c8201e','skin',.03,.8); m.ball((0,11.4,0),5.4,r); m.rod((0,9,0),(0,0,0),3.6,.3,r,blend=1.2); m.part(); m.ball((0,11.4,4.6),(2.2,2.2,1.4),WHITE); O['pin']=(bake(m,16,20,8,2,pitch=0),(16,20),2)
    O.update(panels()); return O
def panels():
    """Nine-slice pieces: 72 units with 24-unit corners. Middles must repeat, so mouldings are uniform along their length."""
    O={}; n=144
    def moulding(col,wid,met=None,corner=True,plate=7.5):
        m=Model(); w=M(col,'none',0,.35,light=2.0,contrast=1.3)
        for e in(-1,1): 
            m.part(); m.limb((36+e*(36-wid/2-.4),-9,0),(36+e*(36-wid/2-.4),81,0),wid/2,wid/2,w); m.part(); m.limb((-9,36+e*(36-wid/2-.4),0),(81,36+e*(36-wid/2-.4),0),wid/2,wid/2,w)
        if corner:
            b=met or BRASS
            for sx in(-1,1):
                for sy in(-1,1):
                    cx,cy=36+sx*35.3,36+sy*35.3; B=(A_((-sx*1.,0,0)),A_((0,-sy*1.,0)),A_((0,0,1.*(sx*sy)))); m.part(); m.poly((cx,cy,1.6),[(0,0),(plate,0),(plate*.84,plate*.30),(plate*.42,plate*.42),(plate*.30,plate*.84),(0,plate)],1.3,b,B,ro=.4); m.ball((cx-sx*plate*.24,cy-sy*plate*.24,3),(.95,.95,.7),b); m.ball((cx-sx*plate*.72,cy-sy*plate*.14,2.9),.5,IRON); m.ball((cx-sx*plate*.14,cy-sy*plate*.72,2.9),.5,IRON)
        return np.array(bake(m,72,72,0,0,pitch=0,outline=0,ss=3,l=(-.3,.7,.65),rimk=.3,edge=.8))
    def fill(c0,c1,grain=.0,boards=0,seed=1):
        y=np.linspace(0,1,n)[:,None]; a=np.zeros((n,n,4),np.uint8); g=noise(n,n,seed,.8,20)*grain; v=np.broadcast_to(y,(n,n)).copy()*.0+.5+g
        if boards:
            b=n//boards; r=np.arange(n)%b; v+=np.where(r==0,-.9,np.where(r==1,.28,np.where(r==b-1,-.4,0)))[:,None]
        c=rgb(c0)+(rgb(c1)-rgb(c0))*np.clip(v,0,1)[...,None]; a[...,:3]=np.clip(c,0,255); a[...,3]=255; return a
    def comp(f,m): k=m[...,3]>0; o=f.copy(); s=np.zeros_like(k); s[2:,1:]=k[:-2,:-1]; s&=~k; o[s,:3]=o[s,:3]*.5; o[k]=m[k]; return Image.fromarray(o)
    O['p_wood']=(comp(fill('#0e090e','#1d1418',.10,6),moulding('#6e4528',4.6,None,True,11)),(72,72),2); O['p_dark']=(comp(fill('#0b080d','#171017',.05),moulding('#5c3a26',2.6,None,True,6.5)),(72,72),2)
    O['p_btn']=(comp(fill('#2a1814','#5a3828',.16,4,3),moulding('#7c5030',2.4,None,False)),(72,72),2); O['p_sel']=(comp(fill('#6a2414','#c4602e',.16,4,4),moulding('#e0a04c',2.6,GOLD,True,6)),(72,72),2); O['p_slot']=(comp(fill('#171016','#2b1e22',.06),moulding('#54382a',2.2,None,False)),(72,72),2)
    e=np.minimum.outer(np.minimum(np.arange(n),n-1-np.arange(n)),np.full(n,999)); d=np.minimum(e,e.T).astype(float); R=noise(n,n,3,2,2); rag=d-3.2-R*1.3; 
    mid=slice(48,96); rag[:,mid]=np.minimum(e[:,mid],999)-3.2-np.round(noise(n,n,5,1,2.4)*1.1)[:,mid]; t=noise(n,n,6,4,4)*.035+noise(n,n,7,1,1.4)*.02; v=.78+t-.40*np.exp(-np.maximum(rag,0)/9.); v[:4]-=.04; p=smooth(pal('#5a3518','#936236','#c29a5c','#dcbf86','#eedaac','#f8ebc8'),12); a=np.zeros((n,n,4),np.uint8); a[...,:3]=p[np.clip(np.floor(np.clip(v,0,.999)*12+dz(n,n)*.7),0,11).astype(int)]; a[rag>0,3]=255; a[(rag>0)&(rag<1.6),:3]=(58,30,16); O['p_parch']=(Image.fromarray(a),(72,72),2)
    r=np.array(O['p_parch'][0].resize((120,40),0)); q=Image.fromarray(a).crop((0,0,144,144)); w=Image.new('RGBA',(120,40)); w.alpha_composite(q.crop((0,0,60,20)),(0,0)); w.alpha_composite(q.crop((84,0,144,20)),(60,0)); w.alpha_composite(q.crop((0,124,60,144)),(0,20)); w.alpha_composite(q.crop((84,124,144,144)),(60,20)); O['ribbon']=(w,(60,20),2)
    m=Model(); oc=[(25,11),(11,25),(-11,25),(-25,11),(-25,-11),(-11,-25),(11,-25),(25,-11)]; pts=[A_((x*.96,y*.96,0)) for x,y in oc]; m.poly((0,0,-3),[(x*.96,y*.96) for x,y in oc],.6,M('#241824','none',0)); wd=M('#8a5a34','wood',.15,.3,light=2)
    for a_,b_ in zip(pts,pts[1:]+pts[:1]): m.part(); m.limb(a_,b_,2.5,2.5,wd); m.part(); m.limb(a_*.90+A_((0,0,1)),b_*.90+A_((0,0,1)),.8,.8,GOLD)
    for p_ in pts: m.part(); m.ball(p_+A_((0,0,2)),1.7,BRASS)
    hf=np.array(bake(m,56,56,28,28,pitch=0,l=(-.4,.6,.7))); hy,hx=np.mgrid[0:112,0:112]-55.5; ho=np.maximum(np.maximum(abs(hx),abs(hy)),(abs(hx)+abs(hy))*.7071); hf[ho<42]=0; O['hudframe']=(Image.fromarray(hf),(56,56),2); O['white']=(Image.new('RGBA',(4,4),(255,255,255,255)),(2,2),1); return O
def worldmap():
    """The Frontier on parchment, with sculpted hills, mesas, woods and ruins."""
    W,H=1120,560; Y,X=np.mgrid[0:H,0:W].astype(float); e=np.minimum(np.minimum(X,W-1-X),np.minimum(Y,H-1-Y)); rag=e-5-noise(H,W,2,5,5)*2.4-np.clip(noise(H,W,12,14,14)-1.3,0,9)*9; v=.72+noise(H,W,3,40,60)*.045+noise(H,W,5,2,3)*.022-.42*np.exp(-np.maximum(rag,0)/15); fold=np.minimum(np.abs(X-W/3),np.abs(X-2*W/3)); v-=.07*np.exp(-(fold/2.2)**2); v+=.04*np.exp(-((fold-4)/2)**2); v-=.06*np.exp(-((Y-H/2)/2.2)**2)
    for cx,cy,r in((250,420,46),(900,90,38)): v-=.05*np.exp(-((np.hypot(X-cx,Y-cy)-r)/3)**2)
    p=smooth(pal('#5a3518','#936236','#c29a5c','#dcbf86','#eedaac','#f8ebc8'),14); c=p[np.clip(np.floor(np.clip(v,0,.999)*14+dz(H,W)*.8),0,13).astype(int)]
    def wash(cx,cy,rx,ry,col,s,k=.62): n=noise(H,W,s,17,24)*.24+noise(H,W,s+1,4,6)*.07; q=1-np.sqrt(((X-cx)/rx)**2+((Y-cy)/ry)**2)+n*.8; a=np.clip(np.floor(np.clip(q*3.2,0,1)*5+dz(H,W)*.9)/5,0,1)[...,None]*k*(rag>8)[...,None]; c[:]=c*(1-a)+c/235*rgb(col)*a
    wash(300,170,230,130,'#9aa05c',3); wash(240,400,190,110,'#98957e',6); wash(840,170,230,130,'#dc8a50',9); wash(880,390,200,130,'#cc6440',12); wash(564,330,190,110,'#dcb464',15)
    t=np.linspace(0,1,1500); rx=352-120*t+36*np.sin(t*9); ry=H-(500-380*t**1.1+16*np.sin(t*14)); ry=np.clip(ry,20,H-14)
    for dx,col,r in((0,'#35606e',5),(0,'#5a94a2',3.4),(-1.2,'#9ccdd2',1)):
        for x,y in zip(rx,ry): y0,y1,x0,x1=int(y-r),int(y+r)+1,int(x-r),int(x+r)+1; s=np.s_[y0:y1,x0:x1]; k=((X[s]-x)**2+(Y[s]-y)**2)<r*r; c[s][k]=rgb(col)
    a=np.zeros((H,W,4),np.uint8); a[...,:3]=np.clip(c,0,255); a[rag>0,3]=255; a[(rag>0)&(rag<2.2),:3]=(58,30,16); o=Image.fromarray(a); R=R_(6)
    def st(i,x,y): b=i.getbbox(); i=i.crop(b); q=np.array(i).astype(float); q[...,:3]=q[...,:3]*.80+np.array((150,104,58))*.20; i=Image.fromarray(q.astype(np.uint8)); sh=Image.new('RGBA',(i.width+8,7)); z=np.array(sh); yy,xx=np.mgrid[0:7,0:i.width+8]; z[((xx-(i.width+8)/2)/((i.width+8)/2))**2+((yy-3)/3.2)**2<1]=(60,32,20,110); paste(o,Image.fromarray(z),x-i.width/2+1,y-4); paste(o,i,x-i.width/2,y-i.height)
    def mount(h,seed,snow): m=Model(); q=R_(seed); s=stone('#747c92',bump=1.0); [m.rod((q.uniform(-.5,.5)*h*k,0,q.uniform(-3,3)),(q.uniform(-.2,.2)*h*k,h*f,0),h*.55*f,.5,s,x=nrm((1,0,q.uniform(-.6,.6))),ro=.2,blend=1.6,sq=2) for k,f in((0,1),(1,.7),(1,.62),(1.3,.45))]; m.ball((0,h*1.02,0),(h*.34,h*.42,h*.5),M('#e8eff4','none',0,light=1.1),op=2,on=s); return bake(m,h*2.2,h*1.2,h*1.1,1,ppu=2,ss=2,pitch=.1,l=(-.5,.55,.65))
    for k,(x,y,h) in enumerate(((196,452,15),(244,444,21),(296,456,27),(348,448,19),(394,440,13))): st(mount(h*1.15,k,1),x,H-y+40)
    def mesa(w,h,seed,col='#b4502e'): m=Model(); q=R_(seed); s=stone(col,bump=.9); [m.rod((x*w,0,z),(x*w*.96,h*f,z),w*r*1.15,w*r*.9,s,ro=.5,blend=.5,sq=1) for x,f,r,z in((-.2,1,.36,0),(.2,.86,.3,1),(.48,.5,.2,3),(-.55,.42,.18,3))]; return bake(m,w*2,h*1.3,w,1,ppu=2,ss=2,pitch=.14,l=(-.5,.55,.65))
    for k,(x,y,w,h) in enumerate(((784,444,16,18),(832,452,24,26),(884,444,19,16),(940,436,15,11),(808,186,17,15),(858,206,22,20),(944,208,24,19),(996,178,15,13),(902,146,14,11))): st(mesa(w,h,k,'#b4502e' if k<4 else '#9a3c2a'),x,H-y+30)
    pn=[bake(*things.pine(f'pine{v}',ht=(15,18,21)[v])[:5],ppu=1.7,ss=2,outline=1) for v in range(3)]; P_=sorted([(300+196*q*math.cos(t),H-(376+84*q*math.sin(t))+20) for t,q in zip(R.uniform(0,6.28,66),R.uniform(.3,1,66))],key=lambda p:p[1]); [st(pn[k%3],x,y) for k,(x,y) in enumerate(P_)]
    dt=[bake(*things.deadtree(f'deadtree{v}')[:5],ppu=.30,ss=3,outline=1) for v in range(2)]; [st(dt[k%2],x,H-y) for k,(x,y) in enumerate(((184,178),(276,150),(216,134),(300,196)))]; cc=bake(*things.cactus('cactus0')[:5],ppu=.34,ss=3); [st(cc,x,y) for x,y in((700,150),(760,120),(1010,130),(690,236),(980,300),(470,350),(620,390))]
    a=np.array(o)
    for p0,p1 in(((280,120),(120,96)),((120,96),(150,190)),((280,120),(440,96)),((440,96),(425,196)),((280,120),(425,196))):
        L=int(math.hypot(p1[0]-p0[0],p1[1]-p0[1])*2)
        for k in range(20,L-20):
            t=k/L; 
            if k%13<7: x=int((p0[0]+(p1[0]-p0[0])*t)*2); y=int(H-(p0[1]+(p1[1]-p0[1])*t+math.sin(t*3.14)*8)*2); a[y-1:y+2,x-1:x+2]=(112,40,26,255)
    o=Image.fromarray(a); m=Model(); ik_=M('#6a3a22','none',0,.1,light=1.9)
    for k in range(8): t=k*math.pi/4; l=23 if k%2==0 else 12; d=A_((math.cos(t),math.sin(t),0)); z=A_((-d[1],d[0],0)); m.part(); m.poly((0,0,0),[(0,0),(4,3.2),(l,0)],.6,ik_,(d,z,A_((0,0,1.)))); m.part(); m.poly((0,0,0),[(0,0),(4,3.2),(l,0)],.6,M('#d8b070','none',0,light=1.2),(d,-z,A_((0,0,-1.))))
    m.part(); m.arc((0,0,-1),15,.55,3.15,ik_); m.arc((0,0,-1),17,.3,3.15,ik_); m.ball((0,0,1),1.8,BRASS); c_=bake(m,56,56,28,28,pitch=0,outline=0,ss=3); paste(o,c_,44,H-96-56-4); return {'worldmap':(o,(0,0),2)}
def weapons(n):
    """Tintable layers for the workbench (big) and for the hand, trimmed, with the pivot on the trigger axis."""
    O={}
    for size,ppg,ol in(('big',2.,1),('hand',.43 if guns.ALL[n][0]=='r' else .50,1)):
        for k,i in guns.layers(n,ppg,outline=ol).items(): O[f'w_{n}_{k}_{size}']=(i,(guns.CX*ppg,guns.CY*ppg),2)
    return O
