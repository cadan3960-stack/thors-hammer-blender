"""UI kit, item icons, title art and the world map."""
from rig import *
from build import planks,rect
from env import noise2,quant,img,noise1,mesas
from fonts import text_img
from weapons import revolver,REV
W=lambda h:autoramp(h)
PARCH=ramp('#6e4a2a','#a07a48','#c8a468','#dcc088','#ecd8a8')
def done(c,o=None,inner=1): return c.finish(outline=o,inner=inner)
def panel(kind):
    n=72; c=Canvas(n,n,0,0)
    if kind=='parch':
        nz=noise2(n,n,3,6,6); e=np.minimum(np.minimum(c.X,n-c.X),np.minimum(c.Y,n-c.Y)); rag=np.minimum(np.minimum(c.X-1.2-noise1(n,1,((3,1),))[:,None]*.5,n-1.2-c.X-noise1(n,2,((3,1),))[:,None]*.5),np.minimum(c.Y-1.2-noise1(n,3,((3,1),))[None]*.5,n-1.2-c.Y-noise1(n,4,((3,1),))[None]*.5)); c._put(rag>0,.72+nz*.0-.45*np.exp(-e/4.)+.0*e,PARCH); return done(c,(44,24,16))
    base=dict(wood=('#120d12','#1b1418'),dark=('#0c090e','#120d13'),btn=('#34201c','#4a2d24'),sel=('#7a3420','#a04a28'),slot=('#1c1418','#281c1e'))[kind]
    b0,b1=np.array(hexc(base[0]),float),np.array(hexc(base[1]),float); m=np.ones((n,n),bool); t=(c.Y/n)[...,None]; c.rgb[:]=b0+(b1-b0)*t; c.a[:]=True
    if kind in('btn','sel'): 
        for y in range(0,n): 
            if kind=='btn' and y%18==0: c.rgb[y]*=.75
    fr=ramp('#2a1612','#54301f','#7e4c2c','#a8703e','#d8a468') if kind!='slot' else ramp('#1a1012','#3a241e','#54362a','#6e4a36','#8a6246')
    w=5 if kind in('wood',) else 3
    for k in range(w):
        col=fr[[1,3,2,1,0][k] if w==5 else [1,3,0][k]]
        c.rgb[k,k:n-k]=col; c.rgb[n-1-k,k:n-k]=col*.8; c.rgb[k:n-k,k]=col; c.rgb[k:n-k,n-1-k]=col*.85
    if kind=='wood':
        for x,y in((0,0),(n-14,0),(0,n-14),(n-14,n-14)):
            sx,sy=(1 if x==0 else -1),(1 if y==0 else -1); X0,Y0=(0 if x==0 else n-1),(0 if y==0 else n-1)
            for i in range(14):
                for j in range(14-i):
                    if i<4 or j<4 or i+j<10: c.rgb[Y0+sy*j,X0+sx*i]=ramp('#2c1a10','#6a4422','#9a6a34','#c8944c')[min(3,(2 if i+j<5 else 1)+(i==1 or j==1)-(i+j>=12 or i==3 or j==3)*1)]
            c.rgb[Y0+sy*4,X0+sx*4]=(240,206,130); c.rgb[Y0+sy*5,X0+sx*4]=(60,34,18); c.rgb[Y0+sy*4,X0+sx*5]=(150,104,52)
    return done(c)
def ribbon():
    c=Canvas(60,20,0,0); c.poly([(0,1),(60,1),(56,10),(60,19),(0,19),(4,10)],PARCH,cyl=.05,ny=.2,bias=.12); rect(c,4,2.4,52,1,PARCH[1:3]); rect(c,4,16.6,52,1,PARCH[1:3]); return done(c,(44,24,16))
def icons():
    O={}
    def n(name,f): c=Canvas(24,24,12,2); f(c); O['ic_'+name]=c.finish(rim=(255,220,170),rim_k=.25)
    bottle=lambda col,cork='#b89a66':lambda c:(c.poly([(-5,0),(5,0),(5,10),(2,14),(2,18),(-2,18),(-2,14),(-5,10)],W(col)),rect(c,-4.4,4,8.8,5,W('#e0d0a8')),rect(c,-1.6,17,3.2,2.4,W(cork)))
    n('tonic',bottle('#3a7a6a')); n('whiskey',bottle('#9a5420')); n('medicine',bottle('#6a4a8a')); n('bigtonic',bottle('#a8342a',cork='#f0c04a'))
    n('bandage',lambda c:(c.ellipse((0,8),8,7,W('#dcd4c0')),c.ellipse((0,8),3,2.6,W('#8a8070')),rect(c,4,1,6,4,W('#dcd4c0')),c.line((-3,13),(3,13),RED[3])))
    n('jerky',lambda c:[c.capsule((-6+k*4,2),(-3+k*4,15),2.2,1.8,W('#7a3a24')) for k in range(3)])
    for nm,col,l in(('ammo_rev','#c98a22',9),('ammo_shell','#b03028',11),('ammo_rifle','#d8a040',14)): n(nm,lambda c,col=col,l=l:[(rect(c,-8+k*6,1,4,l*.66,W(col)),c.poly([(-8+k*6,1+l*.66),(-4+k*6,1+l*.66),(-5+k*6,l+3),(-7+k*6,l+3)],LEATH if nm!='ammo_shell' else GOLD,bias=.2)) for k in range(3)])
    n('dynamite',lambda c:[c.capsule((-5+k*5,2),(-5+k*5,13),2.3,2.3,RED) for k in range(3)]+[rect(c,-8,6,16,3,LEATH),c.line((0,14),(4,19),(220,210,180)),c.px(4,19,(255,220,90))])
    n('knife',lambda c:(c.capsule((-7,2),(-3,6),2,2,LEATH),c.poly([(-4,4),(-1,7),(9,18),(3,8),(-2,3)],STEEL)))
    n('pelt',lambda c:c.poly([(-9,2),(-4,4),(0,0),(4,4),(9,2),(7,9),(9,17),(3,14),(0,18),(-3,14),(-9,17),(-7,9)],W('#9a6a42'),folds=(.8,.14,0)))
    n('meat',lambda c:(c.ellipse((-1,8),8,6,W('#a8382e')),c.ellipse((-2,9),4,2.6,W('#e0a090')),c.capsule((6,11),(10,15),1.4,1.6,BONE)))
    n('doc',lambda c:(c.poly([(-7,0),(7,0),(7,16),(3,18),(-7,18)],PARCH,bias=.1),[c.line((-4,3+k*3),(4-k%2*2,3+k*3),PARCH[0]) for k in range(4)],c.ellipse((3,2.5),2,2,RED)))
    n('map',lambda c:(c.poly([(-9,2),(-3,4),(3,1),(9,3),(9,17),(3,15),(-3,18),(-9,16)],PARCH,bias=.08),c.line((-6,6),(1,10),RED[2]),c.line((4,11),(7,14),RED[3]),c.line((7,11),(4,14),RED[3])))
    n('key',lambda c:(c.ellipse((-4,13),4.4,4.4,GOLD),c.ellipse((-4,13),1.8,1.8,ramp('#1a1012','#1a1012')),c.capsule((-1,10),(7,2),1.2,1.2,GOLD),c.line((5,4),(8,6),GOLD[2])))
    n('photo',lambda c:(rect(c,-8,1,16,17,W('#dccca0'),.1),rect(c,-6,4,12,12,W('#6a5240')),c.ellipse((0,11),3,3,W('#c8a880')),c.poly([(-4,4),(4,4),(3,8),(-3,8)],W('#3a2c28'))))
    n('watch',lambda c:(c.ellipse((0,8),7.4,7.4,GOLD),c.ellipse((0,8),5,5,W('#ece4cc')),c.line((0,8),(0,12),(20,12,14)),c.line((0,8),(3,8),(20,12,14)),rect(c,-1.5,15,3,3.4,GOLD)))
    n('star',lambda c:c.poly([(r*math.cos(math.pi/2+k*math.pi/5),9+r*math.sin(math.pi/2+k*math.pi/5)) for k in range(10) for r in[(9.4 if k%2==0 else 4)]],GOLD,ny=.3))
    n('horseshoe',lambda c:[c.ellipse((7*math.cos(a),9+7.4*math.sin(a)),2.3,2.3,STEEL,edge=False) for a in np.linspace(-.9,4.05,26)])
    n('apple',lambda c:(c.ellipse((-2.6,7),5.4,6.4,RED),c.ellipse((2.6,7),5.4,6.4,RED,edge=False),c.line((0,13),(1,17),LEATH[1]),c.ellipse((4,16),3,1.6,W('#5a8a3a'))))
    n('brush',lambda c:(c.capsule((-7,10),(7,10),3,3,LEATH),[c.line((-7+k*2,2),(-7+k*2,7),(214,190,140)) for k in range(8)]))
    n('skull',lambda c:(c.ellipse((0,11),7.6,7,BONE),rect(c,-4,2,8,5,BONE),[c.ellipse((x,10),2.1,2.3,ramp('#120a0c','#120a0c')) for x in(-3,3)],c.px(0,7,(18,10,12)),[c.line((x,2),(x,4),BONE[0]) for x in(-2,0,2)]))
    n('heart',lambda c:(c.ellipse((-3.6,11),4.6,4.6,RED),c.ellipse((3.6,11),4.6,4.6,RED,edge=False),c.poly([(-8,10),(8,10),(0,1)],RED,edge=False)))
    n('quest',lambda c:(c.ellipse((0,9),9,9,GOLD),rect(c,-1.6,8,3.2,7.4,ramp('#2a1408','#2a1408')),rect(c,-1.6,3.6,3.2,3,ramp('#2a1408','#2a1408'))))
    n('chip',lambda c:(c.ellipse((0,8),8,8,W('#2e5a8a')),[c.ellipse((6.4*math.cos(k*1.047),8+6.4*math.sin(k*1.047)),1.7,1.7,W('#ece4cc'),edge=False) for k in range(6)],c.ellipse((0,8),3.6,3.6,W('#ece4cc'))))
    n('coat',lambda c:c.poly([(-5,18),(5,18),(10,10),(7,8),(8,0),(1,0),(0,8),(-1,0),(-8,0),(-7,8),(-10,10)],W('#4a3a50'),folds=(.8,.08,0)))
    n('boots',lambda c:c.poly([(-5,18),(2,18),(2,7),(9,4),(9,0),(-5,0)],LEATH,bias=.1))
    n('ledger',lambda c:(rect(c,-8,0,16,18,W('#5a1e22')),rect(c,-6,2,13,1.6,PARCH),rect(c,-8,0,3,18,W('#3a1216')),c.ellipse((1.4,10),3,3,GOLD)))
    n('bullet',lambda c:(rect(c,-2.5,1,5,10,GOLD),c.poly([(-2.5,11),(2.5,11),(1.4,16),(0,17),(-1.4,16)],W('#a8643c'))))
    n('lasso',lambda c:[c.ellipse((7*math.cos(a),11+5*math.sin(a)),1.3,1.3,W('#b8905a'),edge=False) for a in np.linspace(0,6.28,30)]+[c.capsule((-5,6),(-8,0),1.3,1.1,W('#b8905a'))])
    for s,pts in dict(spade=0,heart=1,diamond=2,club=3).items():
        c=Canvas(11,11,5.5,1); col=ramp('#8a1418','#b82024') if pts in(1,2) else ramp('#14101a','#201a28')
        if pts==0: c.poly([(-4.5,3.4),(0,9),(4.5,3.4),(2,2),(-2,2)],col,edge=False); rect(c,-.9,0,1.8,4,col)
        if pts==1: c.ellipse((-2,6),2.5,2.5,col);c.ellipse((2,6),2.5,2.5,col);c.poly([(-4.4,5.4),(4.4,5.4),(0,.4)],col)
        if pts==2: c.poly([(-4,4.5),(0,9),(4,4.5),(0,0)],col)
        if pts==3: [c.ellipse(p,2.2,2.2,col) for p in((-2.3,3.8),(2.3,3.8),(0,7))]; rect(c,-.9,0,1.8,4,col)
        O['suit_'+s]=c.finish(outline=None,inner=1)
    return O
def reticles():
    O={}
    c=Canvas(25,25,12.5,12.5); 
    for a in range(4): d=(math.cos(a*1.5708),math.sin(a*1.5708)); c.line((d[0]*5,d[1]*5),(d[0]*10,d[1]*10),(246,232,200))
    c.px(0,0,(230,60,40)); O['cross']=c.finish(inner=1)
    c=Canvas(41,41,20.5,20.5); [c.px(17*math.cos(a),17*math.sin(a),(246,232,200)) for a in np.linspace(0,6.283,120)]; [c.line((math.cos(a)*12,math.sin(a)*12),(math.cos(a)*19,math.sin(a)*19),(224,56,40)) for a in(0,1.571,3.1416,4.712)]; c.px(0,0,(255,240,200)); O['duelret']=c.finish(inner=1)
    c=Canvas(13,15,1,14); c.poly([(0,0),(0,-11),(3,-8.6),(5,-13),(7,-12),(5.2,-8),(9,-7.4)],ramp('#b8a070','#f0e0b0')); O['pointer']=c.finish(inner=1)
    c=Canvas(64,60,32,30); R=np.random.RandomState(4) # burst behind the duel count
    pts=[((27 if k%2==0 else 17)*math.cos(k*6.283/20)*R.uniform(.9,1.1),(27 if k%2==0 else 17)*math.sin(k*6.283/20)*R.uniform(.9,1.1)) for k in range(20)]; c.poly(pts,ramp('#0c0608','#1a0c0e','#2a1214')); O['burst']=c.finish(inner=1); return O
def splat(seed,s=1.0):
    c=Canvas(90,90,45,45); R=np.random.RandomState(seed); B=ramp('#4a0408','#7e0a10','#b01418','#d02a24')
    for _ in range(90): a=R.uniform(0,6.28); r=R.exponential(11)*s; c.ellipse((r*math.cos(a),r*math.sin(a)),max(.8,6*s*math.exp(-r/14)*R.uniform(.5,1.2)),max(.8,5*s*math.exp(-r/14)*R.uniform(.5,1.2)),B,edge=False)
    for _ in range(9): a=R.uniform(0,6.28); c.capsule((8*math.cos(a),8*math.sin(a)),(R.uniform(20,40)*s*math.cos(a),R.uniform(20,40)*s*math.sin(a)),2,.7,B,edge=False)
    return c.finish(outline=None,inner=1)
def skull(w=118,h=128):
    c=Canvas(150,140,75,4); c.dither=.5; hr=W('#4a3026')
    c.poly([(-26,16),(-22,2),(22,2),(26,16),(24,30),(-24,30)],BONE,bias=-.05); 
    for k in range(7): x=-17+k*5.7; c.poly([(x-2.5,4),(x+2.5,4),(x+2.5,13),(x-2.5,13)],BONE,bias=.05); c.poly([(x-2.5,14.4),(x+2.5,14.4),(x+2.2,22),(x-2.2,22)],BONE,bias=.1)
    c.line((-22,13.6),(22,13.6),(40,24,20))
    c.poly([(-32,38),(-28,26),(-16,21),(16,21),(28,26),(32,38),(36,58),(30,80),(-30,80),(-36,58)],BONE,ny=.25)
    for s in(-1,1):
        c.ellipse((s*15,48),10.5,11,ramp('#080408','#12080c','#201014')); c.ellipse((s*13,46),2,2,RED,bias=.2); c.capsule((s*6,58),(s*27,63),3,2.6,BONE,bias=.1); c.ellipse((s*27,33),6,4,BONE,bias=.08); c.poly([(s*18,26),(s*28,24),(s*24,18)],ramp('#1a0e10','#2e1a18'))
    c.poly([(-4.5,30),(0,41),(4.5,30),(1.4,29),(0,32),(-1.4,29)],ramp('#080408','#180c10')); c.line((14,79),(18,68),BONE[0]);c.line((18,68),(14,64),BONE[0]);c.line((18,68),(22,63),BONE[0])
    c.poly([(-36,66),(36,66),(34,92),(26,118),(14,112),(2,120),(-14,112),(-28,116),(-34,92)],hr,ny=.35,folds=(.16,.06,0)); c.capsule((1,117),(5,98),2,1,hr,bias=-.3); c.poly([(-37,68),(37,68),(36,80),(-36,80)],RED)
    c.poly([(-70,84),(-58,70),(-34,61),(0,58),(34,61),(58,70),(70,84),(60,82),(38,72),(0,69),(-38,72),(-60,82)],hr,bias=.06,ny=.55); c.ellipse((26,100),2.2,2.2,ramp('#050305','#050305')); return c.finish(rim=(255,200,130),rim_k=.35)
def distress(im,seed,k=.10):
    a=np.asarray(im).copy(); n=noise2(a.shape[0],a.shape[1],seed,1.3,2.6); a[(n<-1.75)]=0; return Image.fromarray(a,'RGBA')
def bigtext(t,size,r,seed,ol=3):
    b=text_img(t,'rye',size); a=np.asarray(b)[...,3]>0; h,w=a.shape; v=np.linspace(1,0,h)[:,None]*.62+.24+noise2(h,w,seed,2,7)*.07; f=Image.fromarray(quant(np.broadcast_to(v,(h,w)),r,.6,a),'RGBA'); f=distress(f,seed)
    o=Image.new('RGBA',(w+ol*2+2,h+ol*2+4)); s=Image.fromarray(np.dstack([np.full((h,w),12,np.uint8),np.full((h,w),5,np.uint8),np.full((h,w),9,np.uint8),(a*255).astype(np.uint8)]),'RGBA')
    for dx in range(-ol,ol+1):
        for dy in range(-ol,ol+2): 
            if dx*dx+dy*dy<=ol*ol+2: o.alpha_composite(s,(dx+ol,dy+ol))
    o.alpha_composite(f,(ol,ol)); return o
def logo():
    o=Image.new('RGBA',(430,236)); 
    for k,(x,y,s) in enumerate(((20,90,1.3),(330,80,1.35),(120,130,1.0),(250,136,1.1),(80,20,.7),(300,10,.8))): o.alpha_composite(splat(k+3,s),(x,y))
    def gun(ang,flip):
        g=Image.new('RGBA',(200,90)); 
        for l,t in(('g',(150,74,40)),('m',(214,216,224)),('e2',(255,214,120))): 
            a=np.asarray(revolver(REV['ranger'],1.0,1,l)).astype(float); a[...,:3]*=np.array(t)/255; i=Image.fromarray(a.astype(np.uint8),'RGBA'); g.alpha_composite(i,(0,0))
        g=g.rotate(ang,0,expand=True); return g.transpose(0) if flip else g
    g=gun(52,True); o.alpha_composite(g.crop((0,0,g.width,min(g.height,200))),(-8+8,20)); g2=gun(52,False); o.alpha_composite(g2,(430-g2.width,20))
    a=bigtext("DEAD MAN’S",62,ramp('#4a060c','#8a0e16','#bc1c1c','#dc3426','#f45a3a'),5); b=bigtext("DRAW",82,ramp('#7a4c2a','#b88450','#dcb47a','#f0d8a4','#fff4d4'),9); o.alpha_composite(a,(215-a.width//2,2)); o.alpha_composite(b,(215-b.width//2,58)); s=skull(); o.alpha_composite(s,(215-75,102)); return o
def hero():
    """The stranger from behind, coat open to the wind."""
    c=Canvas(250,330,120,2,light=(-.55,.45,.55)); ct=ramp('#0e0a12','#191320','#261d2e','#382b40','#54405a'); hr=ramp('#0e090e','#1a1218','#2a1e26','#3e2e36','#5e4a4c'); c.dither=.5
    for s,x in((-1,-17),(1,20)): c.capsule((x,70),(x*1.25,10),15,10,ramp('#0c0910','#16111a','#221a26','#302632')); c.poly([(x*1.25-10,10),(x*1.25+12+s*4,8),(x*1.25+14+s*6,0),(x*1.25-12,0)],LEATH,bias=-.1)
    c.poly([(-50,205),(-44,130),(-52,80),(-66,44),(-56,30),(-34,40),(-18,28),(2,42),(24,26),(46,36),(74,16),(98,22),(74,64),(54,110),(48,150),(56,205)],ct,folds=(.16,.13,1.1),cyl=.9)
    c.poly([(2,120),(8,44),(-4,40)],ct,bias=-.16); c.poly([(74,16),(98,22),(76,62),(64,70)],ramp('#2a0810','#4e101a','#741a22'))
    c.capsule((-48,196),(-62,132),15,12,ct); c.capsule((-62,132),(-60,92),12,10,ct,-.02); c.ellipse((-60,80),8,10,LEATH); c.capsule((52,196),(66,136),15,12,ct,-.05); c.capsule((66,136),(58,96),12,10,ct,-.05); c.ellipse((57,84),8,10,LEATH,bias=-.1)
    c.poly([(-56,206),(-34,226),(0,232),(38,226),(60,204),(50,180),(0,172),(-46,180)],ct,bias=.05,folds=(.12,.08,0)); c.poly([(-46,118),(46,122),(46,112),(-46,108)],LEATH,bias=-.05); rect(c,-6,109,12,13,GOLD,-.1)
    c.poly([(-24,228),(-14,244),(18,244),(28,226),(20,216),(0,210),(-18,216)],RED,folds=(.35,.14,0),bias=-.06); c.poly([(18,228),(34,214),(52,206),(46,196),(28,204),(14,214)],RED,bias=-.1,folds=(.3,.1,0))
    c.ellipse((1,250),17,20,ramp('#0c070a','#1a1012','#2e1a18','#4a2a20')); c.poly([(-22,256),(24,257),(24,278),(16,299),(7,292),(-4,301),(-16,294),(-22,276)],hr,folds=(.22,.06,0),ny=.3); c.poly([(-23,257),(25,258),(25,266),(-23,265)],ramp('#2a140c','#5e3218','#9a6430','#d8a45a'))
    c.poly([(-58,266),(-44,256),(-20,249),(4,247),(28,250),(50,258),(62,268),(50,267),(28,260),(0,258),(-26,260),(-48,267)],hr,bias=.08,ny=.5); c.ellipse((14,284),2.3,2.3,ramp('#e8883a','#ffc060'))
    g=revolver(REV['ranger'],.62,0,'m').rotate(-82,0,expand=True); gg=revolver(REV['ranger'],.62,0,'g').rotate(-82,0,expand=True); im=c.finish(rim=(255,168,86),rim_k=.62,outline=(8,5,10)); 
    def t(i,k): a=np.asarray(i).astype(float); a[...,:3]*=np.array(k)/255; return Image.fromarray(a.astype(np.uint8),'RGBA')
    im.alpha_composite(t(gg,(120,64,40)),(42,330-112)); im.alpha_composite(t(g,(190,196,214)),(42,330-112)); return im
def worldmap():
    W_,H_=560,280; y,x=np.mgrid[0:H_,0:W_]; e=np.minimum(np.minimum(x,W_-1-x),np.minimum(y,H_-1-y)).astype(float); rag=e-3-noise2(H_,W_,2,3,3)*1.6; v=.70+noise2(H_,W_,3,14,22)*.06+noise2(H_,W_,5,1.5,2)*.03-.4*np.exp(-np.maximum(rag,0)/7)
    o=quant(v,PARCH,.6,rag>0); im=img(o); c=Canvas(W_,H_,0,0); R=np.random.RandomState(6); im2=Image.new('RGBA',(W_,H_))
    def blot(cx,cy,rx,ry,r,s):
        m=((c.X-cx)/rx)**2+((c.Y-cy)/ry)**2+noise2(H_,W_,s,8,10)*.22<1; c._put(m&(rag[:]>4),.5+noise2(H_,W_,s+1,3,6)*.1,r)
    blot(150,200,104,56,ramp('#7a7a48','#94905a','#aca66e'),3); blot(120,90,84,48,ramp('#8a8468','#a29a7c','#b6ac8c'),6); blot(420,200,104,56,ramp('#c47a48','#d8925a','#e6aa70'),9); blot(440,92,86,56,ramp('#a85a3c','#c06e48','#d4885a'),12); blot(282,118,80,46,ramp('#c49a5c','#d4ac6c','#e0bc80'),15)
    # river
    for k in range(900): t=k/900; X=176-60*t+18*math.sin(t*9); Y=250-190*t**1.1+8*math.sin(t*14); c.ellipse((X,max(16,Y)),2.4,1.8,ramp('#4a7a88','#6a9aa4','#8ab8bc'),edge=False)
    def mt(px,py,s,r): c.poly([(px-s,py),(px,py+s*1.25),(px+s,py)],r,cyl=.95,folds=(.8,.12,0))
    G=ramp('#2c303c','#4a5060','#6e7684','#98a0a8','#dce0e0'); MR=ramp('#5a1e20','#8a3428','#b44e34','#d8784a','#f0a468')
    for p in((96,226,15),(120,222,20),(146,228,24),(172,224,17),(196,222,12)): mt(*p,G)
    for px,py,s in((392,222,16),(414,226,24),(440,222,18),(468,216,12)): c.poly([(px-s,py-4),(px-s*.7,py+s),(px-s*.3,py+s*1.3),(px+s*.4,py+s*1.2),(px+s*.7,py+s*.7),(px+s,py-4)],MR,folds=(.7,.12,0))
    for px,py,s in((404,92,15),(428,106,20),(470,104,22),(496,88,14),(450,70,13)): c.poly([(px-s,py-4),(px-s*.8,py+s*.9),(px+s*.7,py+s),(px+s,py-4)],MR,bias=-.06,folds=(.6,.14,0))
    for k in range(44): a=R.uniform(0,6.28); q=R.uniform(.35,1); px,py=150+96*q*math.cos(a),188+44*q*math.sin(a); c.poly([(px-3.4,py),(px,py+10),(px+3.4,py)],ramp('#1e3a28','#2e5636','#4a7a48'))
    for px,py in((92,92),(138,76),(108,70)): c.line((px,py),(px,py+10),(70,56,50)); c.line((px,py+5),(px-4,py+10),(70,56,50)); c.line((px,py+6),(px+4,py+11),(70,56,50))
    for a,b in(((280,120),(120,96)),((120,96),(150,190)),((280,120),(440,96)),((440,96),(425,196)),((280,120),(425,196))):
        n=int(math.hypot(b[0]-a[0],b[1]-a[1])/7)
        for k in range(1,n): t=k/n; X=a[0]+(b[0]-a[0])*t; Y=a[1]+(b[1]-a[1])*t+math.sin(t*3.14)*8; c.line((X,Y),(X+2,Y),(110,58,38))
    cx,cy=50,48 # compass
    for k in range(8): a=k*math.pi/4; l=22 if k%2==0 else 11; c.poly([(cx+l*math.cos(a),cy+l*math.sin(a)),(cx+4*math.cos(a+.8),cy+4*math.sin(a+.8)),(cx,cy),(cx+4*math.cos(a-.8),cy+4*math.sin(a-.8))],ramp('#4a2418','#7a4428','#a87044'))
    [c.px(cx+15*math.cos(a),cy+15*math.sin(a),(90,50,34)) for a in np.linspace(0,6.28,90)]
    im.alpha_composite(c.finish(outline=None,inner=.8)); return im
def nodes():
    O={}
    for n,k in(('town',0),('ghost',1),('camp',2),('mtn',3),('mesa',4)):
        c=Canvas(26,24,13,2); c.ellipse((0,2),11,3,W('#5a3a28')); r=W('#7a5034' if k!=1 else '#6a6a68')
        if k<2: [(c.poly([(x-4,1),(x+4,1),(x+4,9+h),(x-4,9+h)],r),c.px(x,4,(250,200,90) if k==0 else (10,8,12))) for x,h in((-6,0),(0,5),(6,1))]
        if k==2: c.poly([(-9,1),(0,15),(9,1)],W('#c8a878')); c.poly([(-3,1),(0,10),(3,1)],ramp('#1a1012','#2a1a1a'))
        if k==3: c.poly([(-10,1),(0,17),(10,1)],W('#5a6474')); c.poly([(-4,11),(0,17),(4,11),(0,9)],W('#dce4e8'))
        if k==4: c.poly([(-9,1),(-7,13),(6,14),(9,1)],W('#b0502e'),folds=(.8,.1,0))
        O['node_'+n]=c.finish()
    c=Canvas(16,20,8,2); c.ellipse((0,11),5.5,5.5,RED); c.poly([(-4,8),(4,8),(0,0)],RED,edge=False); c.ellipse((0,11),2,2,W('#f0e0c0')); O['pin']=c.finish(); return O
def hudframe():
    c=Canvas(56,56,28,28); m=np.hypot(c.X,c.Y)<26; o=(np.abs(c.X)+np.abs(c.Y))<36; f=(np.maximum(np.abs(c.X),np.abs(c.Y))<25)&o; c._put(f,.55+(c.Y-c.X)*.008,ramp('#2a1612','#54301f','#8a5a34','#c08a4c','#e8c07c')); i=(np.maximum(np.abs(c.X),np.abs(c.Y))<21)&((np.abs(c.X)+np.abs(c.Y))<30); c.rgb[i]=(34,22,32)
    for x,y in((-15,15),(15,15),(-15,-15),(15,-15)): c.ellipse((x*1.06,y*1.06),1.6,1.6,GOLD)
    return c.finish(inner=1)
def all_ui():
    O={'p_'+k:panel(k) for k in('wood','dark','btn','sel','slot','parch')}; O['ribbon']=ribbon(); O.update(icons()); O.update(reticles()); O.update(nodes()); O['hudframe']=hudframe()
    for k in range(3): O[f'splat{k}']=splat(k+11,.8)
    a=np.full((4,4,4),255,np.uint8); O['white']=Image.fromarray(a,'RGBA'); return O
