"""Sculpted props, wildlife and effects. PROPS: name -> function returning (model, width, height, origin x, origin y[, bake options]) in game units."""
from body import *
R_=np.random.RandomState
def W(c,**k): return M(c,'wood',k.pop('bump',.22),.06,var=k.pop('var',.14),contrast=1.2,**k)
def stone(c,**k): return M(c,'stone',k.pop('bump',.5),.05,contrast=1.25,**k)
WD='#7c5234'; WD2='#55361f'; OLD='#6d6258'
ROPE=M('#b0905c','hair',.15); HAY=M('#d0a04a','leaf',.55,light=1.6); GLASS=M('#34485c','metal',.0,.8,0,light=1.8); CANVAS=M('#d2c19a','cloth',.35,light=1.35); SOOT=M('#2a2730','metal',.06,.5,light=1.9); BLACK=Mat(np.tile(A_((9,6,12.)),(3,1)),emit=1); FLAME=[Mat(np.tile(A_(c),(3,1)),emit=1) for c in((214,64,22.),(246,138,38.),(255,208,84.),(255,248,206.))]; LAMP=Mat(np.tile(A_((255,206,110.)),(3,1)),emit=1)
def vb(d=(0,1,0),x=(0,0,1)):  # basis whose x axis runs along d (for plank grain)
    d=nrm(d); y=nrm(A_(x,float)-d*np.dot(x,d)) if abs(np.dot(d,x))<.99 else nrm(np.cross(d,(1,0,0))); return (d,y,np.cross(d,y))
VX=((0,1,0),(-1,0,0),(0,0,1)); ZX=((0,0,1),(0,1,0),(-1,0,0))
def plank(m,a,b,w,t,mat,n=(0,0,1),ro=.25,**k):
    """Board from a to b, w wide, t thick, its face turned towards n."""
    a,b=A_(a,float),A_(b,float); x=nrm(b-a); z=nrm(A_(n,float)-x*np.dot(n,x)); m.box((a+b)/2,(np.linalg.norm(b-a)/2,w/2,t/2),mat,(x,np.cross(z,x),z),ro=ro,**k)
def nails(m,pts): [m.ball(p,.55,IRON) for p in pts]
def wall(m,x0,x1,y0,y1,z,mat,ph=6,seed=1,vert=False,miss=0,t=1.6,jit=.35):
    """A real plank wall: uneven boards, butt joints, nails, optional missing boards."""
    R=R_(seed); m.part(); a0,a1,b0,b1=(y0,y1,x0,x1) if not vert else (x0,x1,y0,y1); n=max(1,int(round((a1-a0)/ph))); ph=(a1-a0)/n
    for i in range(n):
        c=a0+(i+.5)*ph; cuts=sorted([b0]+[b0+(b1-b0)*q for q in R.uniform(.12,.88,R.randint(0,1+int((b1-b0)/70)+1))]+[b1])
        for p,q in zip(cuts,cuts[1:]):
            if q-p<4: continue
            if miss and R.rand()<miss: 
                if R.rand()<.5: continue
                q=p+(q-p)*R.uniform(.3,.7)
            m.part(); zz=z+R.uniform(-jit,jit); tl=R.uniform(-.006,.006)*(4 if miss else 1); u=((p+q)/2,c) if not vert else (c,(p+q)/2); h=((q-p)/2-.12,ph/2-.16,t); B=(((math.cos(tl),math.sin(tl),0),(-math.sin(tl),math.cos(tl),0),(0,0,1))) if not vert else ((math.sin(tl),math.cos(tl),0),(-math.cos(tl),math.sin(tl),0),(0,0,1))
            m.box((*u,zz),h,mat,B,ro=.3)
            if q-p>12: [m.ball((e,c+R.uniform(-.8,.8),zz+t) if not vert else (c+R.uniform(-.8,.8),e,zz+t),.34,IRON) for e in(p+1.6,q-1.6)]
def post(m,x,y0,y1,w,mat,z=0,chamfer=True): m.part(); m.box((x,(y0+y1)/2,z),((y1-y0)/2,w/2,w/2),mat,VX,ro=.45)
def wheel(m,c,r,mat=None,ax=(0,0,1),tilt=0):
    mat=mat or W(WD2); c=A_(c,float); F=(rotz(tilt)); F=(A_((math.cos(tilt),math.sin(tilt),0)),A_((-math.sin(tilt),math.cos(tilt),0)),A_((0,0,1)))
    if ax!=(0,0,1): F=basis(ax); F=(F[0],F[2],F[1])
    m.part(); m.arc(c,r,1.35,3.15,mat,F); m.part(); m.arc(c,r+1.3,.5,3.15,IRON,F); m.part()
    for k in range(10): a=k*.6283+.2; d=F[0]*math.cos(a)+F[1]*math.sin(a); m.limb(c+d*2,c+d*(r-.6),.85,.6,mat)
    m.part(); m.rod(c-F[2]*2.2,c+F[2]*2.6,2.7,2.3,mat); m.rod(c+F[2]*1.6,c+F[2]*3.2,1.6,1.3,IRON)
P={}
def prop(*names):
    def d(f): 
        for n in names: P[n]=f
        return f
    return d
# ------------------------------------------------------------------ containers
@prop('barrel')
def barrel(n,at=None,m=None):
    m=m or Model(); w=W(WD); m.part(); R=R_(3)
    for k in range(14):
        a=k*.4488; d=A_((math.cos(a),0,math.sin(a))); t=A_((-math.sin(a),0,math.cos(a))); m.part()
        for y0,y1,r0,r1 in((1,11,9.6,11.6),(11,22,11.6,11.6),(22,32,11.6,9.6)): m.limb(d*(r0-1.3)+A_((0,y0,0)),d*(r1-1.3)+A_((0,y1,0)),2.62,2.62,w,blend=.3,seed=(k*.371)%1)
    for y,r in((4.5,11.0),(13,12.5),(20,12.5),(28.5,11.0)): m.part(); m.tube((0,y,0),r+.15,r+.15,1.15,IRON,ro=.2); m.ball((3,y,r),.6,STEEL)
    m.part(); m.tube((0,32.1,0),9.4,9.4,.6,W(WD2)); m.tube((0,33,0),10.9,10.7,.9,w,shell=.9); return m,32,42,16,2
def crate_(m,x,y,s,col,z=0,seed=1,mark=None):
    w=W(col); d=W(col,var=.05,light=1.9); h=s/2; wall(m,x-h+1,x+h-1,y+1,y+s-1,z+h-1.5,w,s/5,seed,False,t=.9); m.part(); m.box((x,y+h,z),(h-.8,h-.8,h-1),w,ro=.4)
    for e in(-1,1): m.part(); m.box((x+e*(h-1.9),y+h,z+h-.3),(h,1.9,1.1),d,VX,ro=.3); m.part(); m.box((x,y+h+e*(h-1.9),z+h),(h,1.9,1.1),d,ro=.3)
    m.part(); plank(m,(x-h+4,y+4,z+h-.1),(x+h-4,y+s-4,z+h-.1),3.4,1.4,d); nails(m,[(x+a*(h-1.9),y+h+b*(h-1.9),z+h+1) for a in(-1,1) for b in(-1,1)]); m.part()
    for k in range(5): m.box((x-h+(k+.5)*s/5,y+s,z),(s/10-.15,.8,h),w,ro=.2)
@prop('crate')
def crate(n): m=Model(); crate_(m,0,0,29,WD,seed=4); return m,38,38,19,2,dict(pitch=.14)
@prop('crate_big')
def crateb(n): m=Model(); crate_(m,0,0,43,'#8a6038',seed=7); return m,52,54,26,2,dict(pitch=.14)
@prop('tntcrate')
def tnt(n):
    m=Model(); crate_(m,-1,0,25,WD,seed=2); crate_(m,1.5,25.6,21,'#90643a',seed=5,z=-1); rd=M('#b02a1e','cloth',.1,.1)
    for k in range(5): m.part(); m.rod((-7+k*3.7,46.5,2),(-7+k*3.7,52+(k%2),1),1.75,1.75,rd); m.limb((-7+k*3.7,52+(k%2),1),(-5+k*3.5,56,2),.35,.3,ROPE)
    m.part(); m.box((1.5,36,10.6),(6.5,4,.5),M('#c03020','none',0)); return m,40,62,20,2,dict(pitch=.12)
@prop('ammobox')
def ammo(n): m=Model(); g=W('#54704a'); m.box((0,4.4,0),(10,4.2,6),g,ro=.5); m.part(); m.box((0,9,0),(10.4,1,6.4),g,ro=.3); m.part(); m.box((0,6.5,6.2),(1.6,1.8,.6),BRASS); [m.box((x,4.5,0),(1,4.6,6.3),IRON) for x in(-7,7)]; [m.rod((-5+k*2.4,10.2,1),(-3.5+k*2.4,10.6,3),.75,.6,BRASS) for k in range(4)]; return m,28,18,14,2,dict(pitch=.2)
@prop('chest','chest_open')
def chest(n):
    op=n=='chest_open'; m=Model(); w=W('#7a4a2a'); wall(m,-16,16,1,15,8,w,4.6,3,t=1); m.part(); m.box((0,8,0),(16,7.4,8),w,ro=.4); g=BRASS
    for x in(-14.6,-5,5,14.6): m.part(); m.box((x,8,.6),(1.3,7.8,9),g,ro=.25); [m.ball((x,y,9.7),.55,GOLD) for y in(3,8,13)]
    if op:
        m.part(); m.box((0,15.4,0),(14,1.2,6.5),BLACK); m.part(); R=R_(2)
        for k in range(44): x,z=R.uniform(-12.5,12.5),R.uniform(-5,6.5); m.tube((x,16+R.uniform(0,2.6)*(1-abs(x)/14),z),1.35,1.35,.42,GOLD,basis((R.uniform(-.6,.6),1,R.uniform(.1,1)))); 
        m.part(); m.tube((0,22,-8),(4.5,16.4),(4.5,16.4),.1,w) if 0 else None; m.part(); m.box((0,22.5,-8.4),(16,7,1.3),w,((1,0,0),(0,.97,-.24),(0,.24,.97)),ro=.5); [m.box((x,22.5,-7.4),(1.3,7.4,1.3),g,((1,0,0),(0,.97,-.24),(0,.24,.97)),ro=.2) for x in(-14.6,0,14.6)]; m.ball((4,20,2),(1.4,1.6,1.4),M('#3fae8a','metal',0,1)); m.ball((-6,19.4,3),(1.3,1.3,1.3),M('#c02040','metal',0,1))
    else:
        m.part(); m.tube((0,15.6,0),(9,8.6),(9,8.6),16,w,ZX if 0 else ((0,1,0),(1,0,0),(0,0,-1)),ro=.5); 
        for x in(-14.6,-5,5,14.6): m.part(); m.tube((x,15.6,0),(9.9,9.5),(9.9,9.5),1.3,g,((0,1,0),(1,0,0),(0,0,-1)),ro=.25)
        m.part(); m.box((0,14.6,10),(2.4,3,1),GOLD,ro=.3); m.ball((0,14.2,11),(.7,1,.4),INK)
    return m,40,38,20,2,dict(pitch=.16)
@prop('safe')
def safe(n): m=Model(); i=M('#39465a','metal',.06,.5,light=1.8); m.box((0,18.5,0),(17,16.5,12),i,ro=1.2); m.part(); m.box((0,18.5,12.2),(14.4,14,1),i,ro=.5); [m.ball((a*12.6,18.5+b*12.2,13.2),.9,BRASS) for a in(-1,1) for b in(-1,1)]; m.part(); m.tube((2,20,14),4.4,4.0,1.2,STEEL,((1,0,0),(0,0,1),(0,-1,0))); m.ball((2,20,15.4),1.5,BRASS); m.part(); [m.limb((-7,20,15),(-7+4*math.cos(k*1.57),20+4*math.sin(k*1.57),15),.6,.7,BRASS) for k in range(4)]; m.box((0,30.5,13.3),(8,1.5,.5),GOLD); [m.limb((-15.2,y,11),(-15.2,y+4,11),1.2,1.2,STEEL) for y in(8,25)]; [m.box((x,1.2,0),(3,1.4,9),SOOT) for x in(-13,13)]; return m,42,42,21,2,dict(pitch=.1)
@prop('hay')
def hay(n):
    m=Model(); R=R_(5); m.box((0,14.5,0),(24,13.5,12),HAY,ro=2.2); m.part()
    for k in range(150): x,y=R.uniform(-24,24),R.uniform(2,28); a=R.uniform(-.5,.5); L=R.uniform(2,5); z=12+R.uniform(0,.7) if y<27 else R.uniform(-8,11); m.limb((x,y,z),(x+L*math.cos(a),y+L*math.sin(a),z+.6),.3,.2,HAY)
    for x in(-12,12): m.part(); m.box((x,14.5,0),(.8,13.9,12.6),ROPE,ro=.3)
    return m,58,38,29,2,dict(pitch=.14)
@prop('bedroll')
def bedroll(n): m=Model(); b=M('#8a6a44','cloth',.4); m.rod((-11,4.6,0),(11,4.6,0),4.4,4.4,b,x=(0,1,0),ro=.6); m.part(); m.rod((-11.3,4.6,0),(11.3,4.6,0),2.6,2.6,M('#b0443a','cloth',.3),x=(0,1,0)); [m.tube((x,4.6,0),4.8,4.8,.7,leather(LEATH),((0,1,0),(1,0,0),(0,0,-1))) for x in(-6,6)]; return m,32,16,16,2,dict(pitch=.12)
# ------------------------------------------------------------------ vehicles and structures
@prop('wagon','wagon_broken')
def wagon(n):
    br=n!='wagon'; m=Model(); w=W('#84562f'); d=W(WD2); tl=-.10 if br else 0
    for s in((-18,) if not br else ()): wheel(m,(-34,15,s),14.5); wheel(m,(34,13,s),12.5)
    wall(m,-54,54,22,42,15,w,5,3,miss=.18 if br else 0); m.part(); m.box((0,30,0),(53,8,14),w,ro=.5); [post(m,x,20,45,3,d,16.6) for x in(-53,-18,18,53)]; m.part(); m.box((0,43.4,15),(55.5,1.5,2),d); m.part(); m.box((0,20,0),(56,2,5),d); [m.ball((x,y,18.4),.7,IRON) for x in(-53,-18,18,53) for y in(25,39)]
    if not br:
        m.part(); m.tube((0,46,0),(54,16),(52,15),2,CANVAS,ro=.5)
        for i in range(6):
            x=-55+i*22; lean=(i-2.5)*.10; 
            if i<5: m.part(); m.tube((x+11,55,0),(20,15.8),(20,15.8),11.4,CANVAS,((0,1,0),(1,0,0),(0,0,-1)),ro=.5) ; m.ball((x+11,66,0),(12.2,18,15.5),CANVAS,blend=3)
            m.part(); m.arc((x,48,0),27 if 0 else 1,.1,.1,CANVAS)
        for i in range(6): x=-55+i*22; m.part(); m.tube((x*1.0,56,0),(28.6,17.2),(28.6,17.2),.9,M('#b8a67e','cloth',.3),((0,1,0),(1,0,0),(0,0,-1)),ro=.4)
        m.part(); m.tube((56.5,57,0),(20,11),(20,11),1,BLACK,((0,1,0),(1,0,0),(0,0,-1))) if 0 else None
        wheel(m,(-34,15,20),14.5); wheel(m,(34,13,20),12.5); m.part(); m.limb((54,20,0),(73,10,6),1.8,1.5,d); m.limb((70,10.6,-3),(71,11.6,13),1.1,1.1,d)
        m.part(); barrel_=m; m.rod((-62,24,4),(-62,39,4),5.2,5.2,W(WD)); [m.tube((-62,y,4),5.6,5.6,.7,IRON) for y in(27,36)]; m.part(); m.rod((-8,26,18),(-8,36,18),3,2.4,SOOT); m.ball((-8,37,18),1,SOOT)
        return m,152,92,82,2,dict(pitch=.07)
    for i,x in enumerate((-50,-26,0,28)): 
        m.part(); h=(1,.7,1,.45)[i]; pts=[A_((x+3*math.sin(t)*h,44+34*math.sin(t)*h,15*math.cos(t))) for t in np.linspace(0,3.14*(1 if h==1 else .55),9)]; [m.limb(a,b,.9,.9,d) for a,b in zip(pts,pts[1:])]
    m.part(); m.cloth((-38,80,2),(-44,40,9),CANVAS,(1,0,0),(10,8),(15,7),th=.5,amp=2.2,n=7,open0=.9,open1=.5,hem=4); m.part(); m.cloth((-6,76,0),(-14,46,10),CANVAS,(1,0,0),(9,6),(12,5),th=.5,amp=2.4,n=6,open0=1.4,open1=1.1,hem=5)
    wheel(m,(-36,15,19),14.5); m.part(); transform(m,rotz(tl),(-36,0,0)); wheel(m,(46,5,16),13,ax=(.25,1,.35)); m.part(); plank(m,(10,2,22),(40,3,26),4,1.4,w,(0,1,.4)); plank(m,(24,1,12),(70,8,16),3,2,d,(0,1,.5)); return m,146,92,72,3,dict(pitch=.1)
@prop('watertower')
def watertower(n):
    m=Model(); d=W(WD2); w=W('#8a6040'); 
    for z in(-20,20):
        for x in(-1,1): m.part(); m.limb((x*33,0,z*1.1),(x*25,92,z*.8),2.7,2.3,d)
        for y0,y1 in((6,46),(46,88)): m.part(); q=lambda s,y:(s*(33-8*y/92),y,z*1.05+2*np.sign(z)); m.limb(q(-1,y0),q(1,y1),1.2,1.2,d); m.limb(q(1,y0),q(-1,y1),1.2,1.2,d); m.limb(q(-1,y1),q(1,y1),1.5,1.5,d)
    wall(m,-38,38,92,96,24,w,4,2); m.part(); m.box((0,94,0),(39,1.8,24),w); m.part()
    for k in range(30): a=k*.2094; m.part(); d0=A_((math.cos(a),0,math.sin(a))); m.box(A_((0,121,0))+d0*29,(25,3.15,1.6),w,(A_((0,1,0)),np.cross(d0,(0,1,0)),d0),ro=.5)
    for y in(99,110,123,137): m.part(); m.tube((0,y,0),31.2,31.2,1.1,IRON,ro=.2); m.box((5,y,31.5),(1.6,1.6,.8),STEEL)
    R=R_(4); sh=W('#5b4a4c',var=.25)
    for j in range(7): r0=36-j*5.0; y=145+j*3.5; m.part(); m.tube((0,y+1,0),r0,r0-5,2.0,sh,ro=.3); [m.box((math.cos(a)*(r0-1.8),y+.9,math.sin(a)*(r0-1.8)),(2.4,1.9,.7),sh,(A_((-math.sin(a),0,math.cos(a))),nrm((-math.cos(a)*.75,.66,-math.sin(a)*.75)),np.cross(A_((-math.sin(a),0,math.cos(a))),nrm((-math.cos(a)*.75,.66,-math.sin(a)*.75)))),ro=.3) for a in np.arange(.1,3.1,5.0/max(r0,6))]
    m.ball((0,170,0),1.8,BRASS); m.part(); m.rod((16,98,30),(28,82,38),2.4,2.1,IRON); m.rod((28,82,38),(29,76,39),2.2,2.6,IRON); m.part(); [m.limb((-20+2*e*3,6,30),(-20+2*e*3,140,32.5),.8,.8,d) for e in(-1,1)]; [m.limb((-25.5,8+k*7,30.5),(-14.5,8+k*7,30.5),.6,.6,d) for k in range(19)]; return m,98,178,49,3,dict(pitch=.07)
@prop('windmill')
def windmill(n):
    m=Model(); d=W('#6a4830'); q=lambda sx,sz,y:A_((sx*(24-20*y/152),y,sz*(18-15*y/152)))
    for sz in(-1,1):
        for sx in(-1,1): m.part(); m.limb(q(sx,sz,0),q(sx,sz,152),1.9,1.4,d)
        for k in range(6): y=k*25; m.part(); m.limb(q(-1,sz,y),q(1,sz,y+25),.8,.7,d); m.limb(q(1,sz,y),q(-1,sz,y+25),.8,.7,d); m.limb(q(-1,sz,y+25),q(1,sz,y+25),1,1,d)
    m.part(); m.box((0,153,0),(7,1.2,6),d); m.rod((0,152,0),(0,160,0),3.4,3,IRON); m.part(); m.rod((0,160,-4),(0,160,9),2.2,2,IRON); m.limb((-3,160,0),(-22,160,0),.8,.8,IRON); tv=W('#8a3a30'); m.part(); m.poly((-28,160,0),[(8,1.6),(-10,10),(-12,0),(-10,-10),(8,-1.6)],.6,tv); [m.limb((-37,160+k*5,.8),(-21,160+k*2,.8),.4,.4,IRON) for k in(-1,1)]; m.part(); m.limb((0,0,0),(0,150,0),.6,.6,IRON); return m,80,178,44,3,dict(pitch=.05)
@prop('blades')
def blades(n):
    m=Model(); b=M('#8f979f','metal',.12,.5,light=1.8)
    for k in range(16): a=k*math.pi/8; d=A_((math.cos(a),math.sin(a),0)); t=A_((-math.sin(a),math.cos(a),0)); z=A_((0,0,1)); nn=nrm(z*.85+t*.5); tt=np.cross(nn,d); m.part(); m.poly(d*21,[(-11,-1.9),(12,-4.3),(12,4.3),(-11,1.9)],.45,b,(d,tt,nn),ro=.1); m.limb(d*3,d*12,.6,.6,IRON)
    m.part(); [m.arc((0,0,-1),r,.5,3.15,IRON) for r in(14,26)]; m.ball((0,0,1),(3.6,3.6,2.6),IRON); m.ball((0,0,3),1.5,BRASS); return m,74,74,37,37,dict(pitch=0)
@prop('well')
def well(n):
    m=Model(); R=R_(3); s=stone('#857c80')
    for j in range(5):
        for k in range(13): a=(k+.5*(j%2))*.4833; m.part(); m.box((math.cos(a)*18.5,3+j*5.1,math.sin(a)*14),(4.5+R.uniform(-.5,.4),2.45,3.2),s,basis((0,1,0),(-math.sin(a)*1.2,0,math.cos(a))) if 1 else I3,ro=1.1)
    m.part(); m.tube((0,24,0),(17,12.5),(17,12.5),2.4,BLACK); d=W(WD2)
    for x in(-19,19): post(m,x,20,58,3.4,d,0)
    m.part(); m.rod((-21,47,0),(22,47,0),2.4,2.4,d,x=(0,1,0)); m.tube((0,47,0),3.3,3.3,5,ROPE,((0,1,0),(1,0,0),(0,0,-1))); m.limb((22,47,0),(25,47,0),.9,.9,IRON); m.limb((25,47,0),(25,41,2),.9,.9,IRON); m.limb((25,41,2),(29,41,2),1,1,d); m.limb((2,45,2.6),(2,37,3),.5,.5,ROPE); m.part(); m.rod((2,29,3),(2,36,3),3.4,4.2,W(WD)); [m.tube((2,y,3),4.1,4.1,.5,IRON) for y in(31,35)]; m.arc((2,36,3),3.8,.35,1.5,IRON)
    sh=W('#6e4038',var=.25)
    for j in range(5):
        for s_ in range(9): x=-26+s_*6.5; y=58+j*3.4; z=15-j*3.2; m.part(); m.box((x+(j%2)*1.5,y,z),(3.1,3.0,.8),sh,((1,0,0),(0,.72,-.69),(0,.69,.72)),ro=.25)
    m.part(); m.box((0,75,0),(29,1.2,1.6),d); return m,68,82,34,3,dict(pitch=.14)
@prop('mine')
def mine(n):
    m=Model(); R=R_(6); s=stone('#6b5f68',bump=.9)
    for k in range(34): a=R.uniform(0,3.14); r=R.uniform(.72,1.0); x=math.cos(a)*50*r*1.05; y=math.sin(a)**.8*92*r; m.part() if k%2 else None; m.box((x*.95,y*.95,R.uniform(-12,2)-6),(R.uniform(10,17),R.uniform(8,15),R.uniform(8,12)),s,basis((x*.03+R.uniform(-.5,.5),1,R.uniform(-.3,.3)),(1,R.uniform(-.4,.4),R.uniform(-.3,.3))),ro=3,blend=1.2)
    m.ball((0,40,-10),(44,46,10),s,blend=3); m.part(); m.box((0,31,0),(31,33,30),s,op=1,ro=2); m.part(); m.box((0,30,-22),(36,40,4),BLACK); d=W('#7a5232')
    for x in(-32,32): post(m,x,0,64,7,d,12)
    m.part(); m.box((0,68,12),(42,4.4,4.4),d,ro=.6); m.part(); plank(m,(-34,54,14),(-22,66,14),4,3,d); plank(m,(34,54,14),(22,66,14),4,3,d); post(m,-21,0,58,4,d,-8); post(m,21,0,58,4,d,-8); m.part(); m.box((0,60,-8),(26,2.6,2.6),d); m.part(); wall(m,-15,15,72,82,16,W('#8a6a48'),5,3); nails(m,[(x,68,16.8) for x in(-32,32)]); m.part(); m.limb((20,58,14),(20,52,14),.4,.4,IRON); m.ball((20,49.5,14),(2.2,3,2.2),LAMP); m.tube((20,52.6,14),2.6,1.4,.8,IRON)
    return m,140,116,70,3,dict(pitch=.06)
@prop('cave')
def cave(n):
    m=Model(); R=R_(9); s=stone('#9a4a34',bump=1.1)
    for k in range(40): a=R.uniform(0,3.14); r=R.uniform(.70,1.0); x=math.cos(a)*62*r; y=math.sin(a)**.8*90*r; m.part() if k%2 else None; m.box((x*.95,y*.95,R.uniform(-12,2)-6),(R.uniform(10,17),R.uniform(8,15),R.uniform(8,12)),s,basis((x*.03+R.uniform(-.5,.5),1,R.uniform(-.3,.3)),(1,R.uniform(-.4,.4),R.uniform(-.3,.3))),ro=3,blend=1.2)
    m.ball((0,40,-10),(56,46,10),s,blend=3); m.part(); m.ball((0,16,0),(31,46,40),s,op=1,blend=4); m.part(); m.box((0,30,-24),(40,40,4),BLACK); [m.limb((x,62-abs(x)*.5,-2),(x+1,48-abs(x)*.5-R.uniform(0,6),0),2.6,.4,s,blend=.6) for x in(-18,-8,4,15)]; m.part(); [m.ball((R.uniform(-40,40),2,R.uniform(8,16)),(R.uniform(2,5),R.uniform(1.6,3.4),3),s) for _ in range(10)]; return m,164,112,82,3,dict(pitch=.06)
@prop('tent','tent_red')
def tent(n):
    m=Model(); c=M('#c9b382' if n=='tent' else '#99422f','cloth',.5,light=1.4); pk=lambda y:(56-y)/56
    for s in(-1,1): m.part(); R=basis(nrm((-s*.62,.78,0)),(0,0,1)); m.box((s*24,28,-4),(18,35.5,.6),c,((0,0,1),nrm((-s*.64,.77,0)),np.cross((0,0,1),nrm((-s*.64,.77,0)))),ro=.3)
    for s in(-1,1): # front flaps, tied back
        m.part(); m.cloth((s*3,55,14),(s*33,1.5,16),c,(1,0,0),(2.0,1.2),(13,1.8),th=.5,amp=.8,n=5,solid=1)
    m.part(); m.poly((0,27,8),[(-24,-27),(24,-27),(0,27)],1,BLACK); m.part(); m.limb((0,0,15.5),(0,63,15.5),1.4,1.1,W(WD2)); [m.limb((0,57,14),(s*46,1,24),.4,.4,ROPE) for s in(-1,1)]; [m.limb((s*46,4,24),(s*45,-1,24),.9,.6,W(WD)) for s in(-1,1)]; m.part(); m.limb((-9,6,17),(-2,6,18),0.1,.1,ROPE); return m,102,68,51,3,dict(pitch=.08)
@prop('fence')
def fence(n):
    m=Model(); R=R_(2); w=W('#80583a'); [post(m,x,0,32+R.uniform(-1,2),4.4,w) for x in(-48,-16,16,48)]
    for y in(11,23.5): 
        for a,b in((-54,-15),(-17,17),(15,54)): m.part(); plank(m,(a,y+R.uniform(-.8,.8),2.8),(b,y+R.uniform(-.8,.8),2.8),4.2,1.6,w)
    nails(m,[(x,y,4) for x in(-48,-16,16,48) for y in(11,23.5)]); return m,112,38,56,2
@prop('hitch')
def hitch(n): m=Model(); w=W('#7a5234'); [post(m,x,0,29,4.6,w) for x in(-25,25)]; m.part(); m.limb((-32,27,0),(32,27.5,0),2.5,2.3,w); m.part(); m.arc((8,24,0),3.4,.45,3.1,ROPE,((1,0,0),(0,-1,0),(0,0,-1))); m.limb((9,21,1),(13,10,2),.5,.5,ROPE); return m,72,36,36,2
@prop('trough')
def trough(n):
    m=Model(); w=W(WD); wall(m,-32,32,3,17,8,w,4.7,3); m.part(); m.box((0,9,0),(32,7,7.5),w); m.box((0,16,0),(29.5,4,5.6),w,op=1); m.part(); m.box((0,14.6,0),(29.4,.6,5.6),M('#4f8a96','metal',.05,1.2,light=2)); [post(m,x,0,20,4,W(WD2),8) for x in(-32,32)]; [post(m,x,0,20,4,W(WD2),-7) for x in(-32,32)]; return m,76,28,38,2,dict(pitch=.24)
@prop('log')
def log(n): m=Model(); b=M('#5d3f29','wood',.6); m.rod((-22,6.4,0),(20,6.4,0),6.2,5.8,b,x=(0,1,0),ro=.6); m.limb((-6,10,0),(-11,16,3),1.6,1.0,b,blend=.8); m.part(); m.tube((20.4,6.4,0),5.3,5.1,.5,W('#c09a62'),((0,1,0),(1,0,0),(0,0,-1))); return m,56,22,28,2,dict(pitch=.1)
@prop('stump')
def stump(n): m=Model(); b=M('#5d3f29','wood',.6); m.tube((0,7,0),(11,9),(9,7.4),7,b,ro=.5); [m.limb((7*math.cos(a),3,7*math.sin(a)),(13*math.cos(a),.6,11*math.sin(a)),2.4,1,b,blend=1.5) for a in(.3,1.3,2.5,3.1)]; m.part(); m.tube((0,14.2,0),(8.2,6.6),(8,6.4),.5,W('#c09a62')); [m.arc((0,14.5,0),r,.2,3.15,W(WD),((1,0,0),(0,0,1),(0,-1,0))) for r in(2.5,4.6,6.4)]; return m,32,22,16,2,dict(pitch=.28)
@prop('minecart')
def minecart(n):
    m=Model(); i=M('#4d5663','metal',.12,.45,light=1.8); m.poly((0,17,0),[(-15,-9),(15,-9),(19,10),(-19,10)],11,i,ro=.5); [m.box((x,17,11.2),(1.1,9.4,.9),i,((1,.0,0),(0,1,0),(0,0,1))) for x in(-9,0,9)]; m.part(); m.box((0,27,0),(20,1.2,12),i); nails(m,[(x,y,12.3) for x in(-9,0,9) for y in(10,17,24)])
    for x in(-10,10): m.part(); m.tube((x,5,11),5,5,1.3,SOOT,((1,0,0),(0,0,1),(0,-1,0))); m.tube((x,5,12.4),1.8,1.4,.8,STEEL,((1,0,0),(0,0,1),(0,-1,0)))
    R=R_(4); s=stone('#7a6c66'); [(m.part(),m.ball((R.uniform(-15,15),28+R.uniform(0,3.5),R.uniform(-7,8)),(R.uniform(2.6,5),R.uniform(2,4),3.5),s)) for _ in range(20)]; [m.ball((R.uniform(-10,10),31,R.uniform(0,8)),1.3,GOLD) for _ in range(6)]; return m,46,42,23,2,dict(pitch=.12)
@prop('rail')
def rail(n): m=Model(); w=W(WD2); [(m.part(),m.box((-122+k*18.8,1.6,0),(4,1.7,11),w,((1,0,.02),(0,1,0),(0,0,1)))) for k in range(14)]; [(m.part(),m.box((0,4.6,z),(130,.7,1.5),STEEL),m.box((0,6.6,z),(130,1.1,1.0),STEEL)) for z in(-6,8)]; return m,262,14,131,2,dict(pitch=.12)
@prop('ladder')
def ladder(n): m=Model(); w=W('#875c38'); [(m.part(),m.box((x,69.5,0),(69.5,1.9,1.7),w,VX,ro=.5)) for x in(-9.4,9.4)]; [(m.part(),m.limb((-10.5,7+k*11.3,.6),(10.5,7+k*11.3,.6),1.5,1.5,w),m.ball((-9.4,7+k*11.3,2.2),.5,IRON),m.ball((9.4,7+k*11.3,2.2),.5,IRON)) for k in range(12)]; return m,28,142,14,1
# ------------------------------------------------------------------ signs, lights, graves
@prop('poster')
def poster(n):
    m=Model(); d=W(WD2); [post(m,x,0,66,4.6,d,-1) for x in(-27,27)]; wall(m,-33,33,23,63,1.6,W(WD),8,4); pa=M('#dcc492','plaster',.12,light=1.25); ink=M('#3a2418','none',0)
    for k,(x,y,s,a) in enumerate(((-18,42,1,.04),(3,45,1.05,-.05),(22,40,.85,.08))):
        m.part(); R=(A_((math.cos(a),math.sin(a),0)),A_((-math.sin(a),math.cos(a),0)),A_((0,0,1))); q=lambda u,v:A_((x,y,3.9))+R[0]*u*s+R[1]*v*s; m.box(q(0,0),(8.6*s,13*s,.35),pa,R,ro=.1); m.box(q(0,9.6),(6.6*s,1.2*s,.6),ink,R,op=2,on=pa); m.part(); m.ball(q(0,1.4),(2.9*s,3.4*s,.6),M('#8a6248','skin'),R); m.ball(q(0,4.2),(2.9*s,1.8*s,.9),ink,R); m.box(q(0,3.6),(5*s,.6*s,.9),ink,R); m.ball(q(0,-2.6),(4.4*s,1.8*s,.6),ink,R); m.box(q(0,-6.6),(5.6*s,.5*s,.7),ink,R); m.box(q(0,-9.4),(6*s,1.3*s,.7),M('#a82a1c','none',0),R); m.ball(q(0,12),.6,IRON)
    m.part(); rf=W('#5a3c2c'); m.box((0,68,2),(37,1.4,6),rf,((1,0,0),(0,.9,.3),(0,-.3,.9))); m.box((0,70.6,0),(34,1.2,3),rf); return m,82,78,41,2
@prop('signpost')
def signpost(n):
    m=Model(); R=R_(3); w=W('#8c6440'); post(m,0,0,60,4.4,W(WD2)); 
    for y,s,t in((50,1,.05),(38,-1,-.03),(27,1,-.06)): m.part(); m.poly((s*3,y,3),[(-18,4.6),(15,4.6),(23,0),(15,-4.6),(-18,-4.6),(-15,0)],1.2,w,(A_((s*math.cos(t),math.sin(t),0)),A_((-s*math.sin(t),math.cos(t),0)),A_((0,0,s)))); [m.box((s*3-9+k*4.2,y+t*(k*4-9)*s,4.2),(1.3,.5+(k%2)*.9,.35),M('#2c1a12','none',0)) for k in range(5)]; nails(m,[(0,y+2,4.3),(0,y-2,4.3)])
    return m,62,66,31,2
def lantern_(m,p,s=1,lit=True):
    p=A_(p,float); m.part(); m.tube(p+A_((0,1.2,0))*s,4.6*s,4*s,1.2*s,SOOT); m.part(); m.tube(p+A_((0,7,0))*s,3.3*s,3.0*s,4.6*s,LAMP if lit else GLASS); m.part(); [m.limb(p+A_((3.9*math.cos(a),2,3.9*math.sin(a)))*s,p+A_((3.6*math.cos(a),12,3.6*math.sin(a)))*s,.4*s,.4*s,SOOT) for a in(.3,1.35,2.4,-.5)]; m.part(); m.tube(p+A_((0,13,0))*s,4.4*s,1.6*s,1.6*s,SOOT); m.rod(p+A_((0,14,0))*s,p+A_((0,17,0))*s,1.5*s,1.1*s,SOOT); m.arc(p+A_((0,16.4,0))*s,3.8*s,.35*s,1.7,STEEL,sq=1.3)
@prop('lantern')
def lantern(n): m=Model(); lantern_(m,(0,0,0)); return m,18,28,9,1
@prop('lamp')
def lamp(n): m=Model(); i=SOOT; m.tube((0,2,0),5,3.6,2,i); m.part(); m.rod((0,3,0),(0,76,0),2,1.3,i); [m.tube((0,y,0),2.6,2.4,1,i) for y in(8,30,70)]; m.part(); m.poly((0,83,0),[(-4,-6),(4,-6),(6,6),(-6,6)],5,LAMP,ro=.2); m.part(); [m.limb((s*4,77,4.5),(s*6,89,6),.6,.6,i) for s in(-1,1)]; m.limb((0,77,5.2),(0,89,6),.4,.4,i); m.box((0,76.4,0),(5,.8,5),i); m.part(); m.tube((0,91.5,0),8,2.4,2.6,i); m.ball((0,95.5,0),1.5,BRASS); m.part(); m.limb((-9,71,0),(9,71,0),.7,.7,i); return m,26,100,13,1
@prop('grave0','grave1','grave2','grave3')
def grave(n):
    v=int(n[-1]); m=Model(); s=stone('#8b8790',bump=.35); e=M('#5b463a','plaster',.8); m.ball((0,-1,6),(18,5,11),e); [m.ball((R_(v).uniform(-14,14),2,8+k),(2,1.2,2),e,blend=.5) for k in range(4)]; c=M('#3b3842','none',0); m.part()
    if v==0: m.box((0,11,0),(9.5,11,3.4),s,ro=.9); m.tube((0,20.5,0),(9.5,8.6),(9.5,8.6),3.4,s,((1,0,0),(0,0,1),(0,-1,0)),blend=.5); m.box((0,1.5,1),(12,2,5),s,ro=.6); [m.box((R_(k).uniform(-1,1),21-k*3.6,3.5),(6-abs(k-1.5),.55,.5),c,op=2,on=s) for k in range(4)]; m.limb((0,25,3.4),(0,21.6,3.4),.5,.5,c,op=2,on=s)
    elif v==1: w=W(OLD); transform(m,I3); post(m,0,0,34,4,w); m.part(); plank(m,(-11,24,1.5),(11,22.5,1.5),4,2,w); nails(m,[(0,23.2,3)]); m.part(); m.arc((1,19,2.6),5,.5,3.14,M('#6a7a4a','leaf',.4),sq=1)
    elif v==2: m.box((0,3,0),(13,3,7),s,ro=.7); m.part(); m.box((0,8,0),(9,2.4,5.4),s,ro=.5); m.part(); m.tube((0,24,0),(6.4,4.6),(4,3),14,s,ro=.5,sq=4); m.tube((0,40.4,0),(4.2,3.2),(.5,.5),3,s,sq=4); [m.box((0,y,4.4),(.6,2.6,.7),c,op=2,on=s) for y in(30,)]; m.box((0,31,4.4),(2,.6,.8),c,op=2,on=s); [m.box((0,20-k*3,5),(3,.5,1),c,op=2,on=s) for k in range(3)]
    else: 
        m.box((0,12,0),(9,13,3),s,ro=1); m.ball((9,25,0),(8,6,8),s,op=1,blend=.8); m.limb((-3,22,3.2),(2,8,3.2),.4,.3,s,op=1,blend=.2); transform(m,rotz(-.14),(0,0,0),start=6); m.part(); m.box((15,2,7),(4,2,3),s,((.9,.3,.2),(-.3,.95,0),(-.2,0,.97)),ro=.8)
    return m,42,48,21,3,dict(rim=(170,190,220),pitch=.1)
@prop('coffin','coffin_open')
def coffin(n):
    m=Model(); w=W('#63402a'); o=n!='coffin'; pts=[(-8,-35),(8,-35),(16,15),(9,35),(-9,35),(-16,15)]; m.poly((0,36,0),pts,5,w,ro=.4)
    if o: m.poly((0,36,4),[(x*.82,y*.93) for x,y in pts],5,w,op=1); m.part(); m.poly((0,36,-2.4),[(x*.84,y*.94) for x,y in pts],1,M('#6a2030','cloth',.7)); m.part(); m.ball((0,60,0),(6,3.6,2.4),M('#b8a48c','cloth',.4))
    else: m.part(); m.poly((0,36,5.4),[(x*1.04,y*1.01) for x,y in pts],1.1,w,ro=.3); m.part(); m.box((0,48,6.8),(1.1,11,.7),BRASS); m.box((0,51,6.8),(6,1.1,.7),BRASS); nails(m,[(x*.92,36+y*.95,6.6) for x,y in pts])
    for s in(-1,1): m.part(); m.arc((s*13.5,34,5.2),2.4,.5,3.1,BRASS)
    return m,40,76,20,2,dict(rim=(170,210,210))
@prop('skull')
def skull(n):
    m=Model(); b=M('#dccba0','stone',.14,.1,light=1.3); m.ball((0,10,0),(7.4,6.2,6.5),b); m.ball((0,5,4),(4.6,5.6,4.6),b,blend=1.6); m.ball((0,1,6),(3.3,2.8,3),b,blend=1); 
    for s in(-1,1): pts=[(s*6,12,0),(s*11,13,0),(s*15.5,16.5,1),(s*17.5,21.5,2)]; [m.limb(p,q,r,r2,b,blend=.6) for p,q,r,r2 in zip(pts,pts[1:],(2.4,2,1.3),(2,1.3,.3))]; m.ball((s*3.9,8.6,6),(1.9,1.8,3),BLACK,op=1,blend=.3); m.ball((s*3.9,8.6,3.6),(1.9,1.8,1),BLACK); m.ball((s*1.1,2.3,9),(.6,1,1.5),BLACK,op=2)
    return m,40,26,20,1
# ------------------------------------------------------------------ plants and rocks
@prop('cactus0','cactus1','cactus2')
def cactus(n):
    v=int(n[-1]); m=Model(); c=M('#44764a','cloth',.05,.06,light=1.7,contrast=1.3); sp=M('#e8d8a0','none',0,light=1.1); R=R_(v)
    def limb(pts,r):
        m.part()
        for a,b in zip(pts,pts[1:]):
            a,b=A_(a,float),A_(b,float); F=basis(b-a,(0,0,1)) if abs((b-a)[2])<.9*np.linalg.norm(b-a) else basis(b-a)
            m.limb(a,b,r*.86,r*.86,c,blend=.5)
            for k in range(11): t=k*.5712; d=F[0]*math.cos(t)+F[2]*math.sin(t); m.limb(a+d*r*.80,b+d*r*.80,r*.24,r*.24,c,blend=.22)
            for k in range(6):
                t=k*.5712-1.43; d=F[0]*math.cos(t)+F[2]*math.sin(t); d=d if d[2]>0 else -d
                for j in range(int(np.linalg.norm(b-a)/4.5)): p=a+(b-a)*((j+.5+(k%2)*.4)/max(1,np.linalg.norm(b-a)/4.5))+d*r*1.04; [m.limb(p,p+(d+A_((e*.7,.5,0)))*1.5,.2,.08,sp) for e in(-1,1)]
    H=(80,54,36)[v]; limb([(0,0,0),(0,H-7,0)],7.4)
    if v==0: limb([(-5,31,1),(-16,33,3),(-20,38,3),(-20.5,57,3)],4.9); limb([(5,42,1),(15,44,2),(19,49,2),(19.5,68,1)],4.6)
    if v==1: limb([(4,22,1),(12,24,2),(15.5,28,2),(16,41,2)],4.3)
    if v==2: limb([(-9,0,2),(-10,17,2)],5.4); limb([(9,0,3),(10,21,3)],5.2)
    m.part(); f=M('#d8476a','leaf',.3); ps=[(0,H+.5,2)] if v!=0 else [(0,81,2),(-20.5,62,4)]
    for p in ps: [m.ball(A_(p)+A_((math.cos(a)*1.6,.4,math.sin(a)*1.6)),(1.3,1.5,1.3),f) for a in np.arange(0,6.2,1.25)]; m.ball(A_(p)+A_((0,1.2,0)),1,GOLD)
    return m,58,92,29,2
def rocks(n):
    k=int(n[-1]); g=n.startswith('rockg'); w,h=((26,14),(46,26),(76,42))[k]; m=Model(); R=R_(k+(9 if g else 3)); s=stone('#847c82' if g else '#a8523a',bump=.8)
    for i in range((4,7,12)[k]): 
        x=R.uniform(-.36,.36)*w; r=(1-abs(x)/w*1.3); m.part() if i%3==0 else None; B=basis((R.uniform(-.35,.35),1,R.uniform(-.2,.4)),(1,R.uniform(-.3,.3),R.uniform(-.4,.4))); m.box((x,h*.36*r,R.uniform(-5,6)),(w*R.uniform(.13,.24),h*R.uniform(.36,.58)*r,w*.16),s,B,ro=2.4+k,blend=.8)
    m.part(); [m.box((R.uniform(-.5,.5)*w,1,8),(R.uniform(1,2.6),R.uniform(.8,2),2),s,basis((R.uniform(-.5,.5),1,0)),ro=.6) for _ in range(3+k*2)]
    return m,w+14,h*1.35+8,(w+14)/2,2,dict(pitch=.1)
for g in('rock','rockg'): [P.__setitem__(f'{g}{k}',rocks) for k in range(3)]
@prop('bush','bushg')
def bush(n):
    m=Model(); R=R_(4); g=n=='bushg'; lf=[M(c,'leaf',.5,0,var=.2) for c in(('#47743c','#5a8a44','#36602f') if g else ('#8a7438','#a48c48','#6c5a2c'))]; tw=M('#5a4028','wood',.1)
    for k in range(9): a=R.uniform(-1.1,1.1); m.limb((0,0,0),(18*math.sin(a),16*math.cos(a),R.uniform(-3,6)),.9,.4,tw)
    for k in range(190):
        a=R.uniform(-1.35,1.35); r=R.uniform(.35,1)**.6; p=A_((21*math.sin(a)*r,3+17*math.cos(a)*r,R.uniform(-5,9))); d=nrm(p-A_((0,2,0))+R.uniform(-5,5,3)); m.part() if k%5==0 else None; m.ball(p,(2.5,.8,1.2),lf[k%3],vb(d))
    return m,54,28,27,2
@prop('grass0','grass1','grass2','fern0','fern1','fern2')
def grass(n):
    v=int(n[-1]); f=n.startswith('fern'); m=Model(); R=R_(v+(5 if f else 0)); H=(12,15,19)[v] if not f else (13,17,21)[v]; cs=[M(c,'none',0,0,light=1.5,var=.25) for c in(('#4c7c3c','#68984a','#345c30') if f else ('#b08c48','#cfae62','#8a682f'))]
    for k in range(30 if not f else 9):
        x=R.uniform(-9,9) if not f else R.uniform(-3,3); b=(x*.5+R.uniform(-3,3)) if not f else (k-4)*3.1; h=H*R.uniform(.55,1)*(1 if not f else 1-abs(k-4)*.08); z=R.uniform(-3,4); pts=[A_((x+b*t*t,h*(t if not f else math.sin(t*1.75)*.98),z+t)) for t in np.linspace(0,1,5)]; m.part()
        for i,(p,q) in enumerate(zip(pts,pts[1:])): m.limb(p,q,.55*(1-i*.2),.55*(1-(i+1)*.22),cs[k%3])
        if f:
            for i in range(1,9): t=i/9; p=A_((x+b*t*t,h*math.sin(t*1.75)*.98,z+t)); [m.limb(p,p+A_((e*(3.4*(1-t)+1)*.8,-(1-t)*1.2+.7,.5)),.5,.2,cs[k%3]) for e in(-1,1)]
    return m,40,H+6,20,1,dict(outline=0)
@prop('pine0','pine1','pine2')
def pine(n,snow=0,ht=None):
    v=int(n[-1]); H=ht or (104,142,186)[v]; m=Model(); R=R_(v+2); bk=M('#4e3526','wood',.5); lf=[M(c,'leaf',.5,0,var=.22,cool=(20,24,58)) for c in('#2f5f46','#3c7450','#265040')]; sn=M('#dfe9f2','none',0,light=1.1); m.limb((0,0,0),(0,H*.9,0),H*.024,.8,bk); [m.limb((0,3,0),(s*5,0,3),2,1,bk,blend=1) for s in(-1,1)]
    n_=max(4,int(H/8.5))
    for i in range(n_):
        t=i/(n_-1); y=H*.15+t*H*.80; L=(H*.25*(1-t)**.8+2.2); nb=max(5,int(11*(1-t*.5))); off=R.rand()*6
        for k in range(nb):
            a=off+k*6.283/nb+R.uniform(-.2,.2); d=A_((math.cos(a),0,math.sin(a)*.75)); l=L*R.uniform(.82,1.08); m.part() if k%2==0 else None; p0=A_((0,y+L*.16,0)); p1=d*l+A_((0,y-L*.24,0)); mt=lf[(i+k)%3]
            m.limb(p0,p1,1.9+L*.05,.5,mt)
            for j in(.35,.6,.85): q=p0+(p1-p0)*j; s=A_((-d[2],0,d[0])); w=l*(1-j)*.42+1.3; [m.limb(q,q+s*e*w+d*w*.5+A_((0,-w*.35,0)),1.25,.3,mt) for e in(-1,1)]
            if snow and R.rand()<.6: m.limb(p0+(p1-p0)*.4+A_((0,1.3,0)),p1+A_((0,1,0)),1.0,.4,sn)
    m.limb((0,H*.9,0),(0,H,0),1.5,.3,lf[0]); return m,H*.62+8,H+6,(H*.62+8)/2,2
@prop('deadtree0','deadtree1','deadtree2')
def deadtree(n):
    v=int(n[-1]); m=Model(); R=R_(v*7+3); b=M('#6b5a55','wood',.7,light=1.6); H=(78,104,120)[v]
    def br(p,d,l,w,k):
        q=p; 
        for s in range(3): d=nrm(d+R.uniform(-.22,.22,3)*A_((1,.5,.8))); q2=q+d*l/3; m.limb(q,q2,w*(1-s*.1),w*(.9-s*.1),b,blend=w*.5); q=q2
        if k and w>.45:
            for j in range(2 if k<3 else 3): a=R.uniform(.35,.95)*(-1)**j; nd=nrm(A_((d[0]*math.cos(a)-d[1]*math.sin(a),d[0]*math.sin(a)+d[1]*math.cos(a),d[2]+R.uniform(-.4,.4)))); br(q-d*l*.1*j,nd,l*R.uniform(.58,.8),w*.62,k-1)
    br(A_((0,0,0.)),A_((R.uniform(-.12,.12),1,0)),H*.36,5.4,4); [m.limb((0,5,0),(s*11,-.5,z),3,1.1,b,blend=2) for s,z in((-1,3),(1,5),(.3,8))]; m.ball((1,H*.2,5),(1.6,2.6,2),BLACK,op=1,blend=.5); return m,128,H+14,64,2,dict(rim=(190,190,220))
@prop('fire_0','fire_1','fire_2','fire_3')
def fire(n):
    f=int(n[-1]); m=Model(); R=R_(f+3); lg=M('#3c261c','wood',.5); s=stone('#77707a')
    for k in range(11): a=k*.571; m.part(); m.ball((14*math.cos(a),1.8,8.5*math.sin(a)),(2.9,2.3,2.5),s)
    m.part(); [m.limb(A_((math.cos(a)*10,2,math.sin(a)*7)),A_((-math.cos(a)*3,8,-math.sin(a)*3)),1.9,1.6,lg) for a in(.3,1.5,2.7,3.8,5.2)]; m.part()
    for j,(w,h,z) in enumerate(((7.5,25,3),(5.2,18,6.5),(3.2,11,9),(1.6,6,11))):
        for k in range(3): x=(k-1)*w*.62; hh=h*R.uniform(.65,1.05)*(1 if k==1 else .68); sw=R.uniform(-3,3); pts=[A_((x,5,z)),A_((x+sw*.5-1,5+hh*.35,z)),A_((x+sw,5+hh*.7,z)),A_((x+sw*.3+1,5+hh,z))]; [m.limb(p,q,w*.5*r,w*.5*r2,FLAME[j]) for p,q,r,r2 in zip(pts,pts[1:],(1,.85,.5),(.85,.5,.08))]
    for k in range(4): m.ball((R.uniform(-9,9),26+R.uniform(0,8),6),.5,FLAME[1+k%3])
    return m,40,40,20,2,dict(pitch=.16)
# ------------------------------------------------------------------ furniture
@prop('bar')
def bar(n):
    m=Model(); w=W('#6a3524'); t=W('#94562e',light=1.9); d=W('#4a241a'); wall(m,-94,94,4,40,10,w,11,4,vert=True); m.part(); m.box((0,21,0),(94,19,9),w)
    for k in range(6): x=-78+k*31.2; m.part(); m.box((x,23,11.6),(13,13.5,1),d,ro=.4); m.part(); m.box((x,23,12.4),(10.4,10.6,.9),w,ro=.6)
    m.part(); m.box((0,2.6,2),(96,2.6,12),d,ro=.5); m.part(); m.box((0,41.4,2),(99,2,14),t,ro=.9); m.part(); m.limb((-94,9,18),(94,9,18),1,1,BRASS); [m.limb((x,9,18),(x,9,11),.8,.8,BRASS) for x in(-90,-45,0,45,90)]; G=lambda c:M(c,'metal',0,1.1,light=2)
    for x,c in((-74,'#3a7048'),(-66,'#8e4a26'),(52,'#b8923c')): m.part(); m.rod((x,43.4,4),(x,51,4),1.9,1.9,G(c)); m.rod((x,51,4),(x,55.5,4),1.5,.7,G(c),blend=.5); m.limb((x,55,4),(x,56.5,4),.8,.8,W('#b08a5a')); m.box((x,47,5.9),(1.3,1.5,.3),M('#e0d2ac','none',0))
    for x in(-50,-8,26,72): m.part(); m.tube((x,45.6,7),1.5,1.9,2.2,G('#a8c0c4')); m.tube((x,44.8,7),1.3,1.5,1.2,G('#c8892e'))
    m.part(); m.cloth((6,44.5,8),(6,36,16.4),M('#d8ccb4','cloth',.4),(1,0,0),(5,1),(5,.6),th=.4,amp=.6,n=5,solid=1); return m,204,62,102,2,dict(pitch=.16)
@prop('barshelf')
def barshelf(n):
    m=Model(); w=W('#5a2e20'); t=W('#8a5230'); wall(m,-80,80,0,86,-6,W('#3e2019'),10,5,vert=True); [post(m,x,0,88,6,w,-2) for x in(-78,-44,44,78)]; m.part(); m.box((0,90,0),(84,2.4,7),t); m.box((0,86,-1),(81,2,5),w); m.part(); m.box((0,48,-3),(40,32,1),M('#56707e','metal',0,1,light=2.3)); m.part(); [m.box((0,y,-1),(42,1.8,2),t) for y in(15,81)]; [m.box((x,48,-1),(1.8,33,2),t) for x in(-41,41)]; m.part(); m.ball((0,86,2),(9,5,2),BRASS); R=R_(2)
    G=[M(c,'metal',0,1.1,light=2) for c in('#3a7048','#9a5226','#c09a40','#5c3c74','#b0382a','#a8c0c4')]
    for y in(14,38,60):
        for s in(-1,1):
            m.part(); m.box((s*61,y,0),(16,1.2,6),t); x=-73 if s<0 else 48
            while x<(-47 if s<0 else 75): h=R.uniform(7,11); c=G[R.randint(6)]; m.part(); m.rod((x,y+1,1),(x,y+h,1),1.8,1.8,c); m.rod((x,y+h,1),(x,y+h+4,1),1.4,.7,c); m.limb((x,y+h+4,1),(x,y+h+5,1),.7,.7,W('#b08a5a')); m.box((x,y+h*.5,2.9),(1.2,1.6,.3),M('#e0d2ac','none',0)); x+=4.6
    return m,176,100,88,2
@prop('table')
def table(n):
    m=Model(); t=W('#8f5a34'); m.tube((0,25,0),25,25,1.5,t,ro=.5); m.part(); m.rod((0,3,0),(0,24,0),3,2.2,W(WD2)); m.ball((0,12,0),3.6,W(WD2),blend=1); [m.limb((0,6,0),(13*math.cos(a),1.2,13*math.sin(a)),1.9,1.5,W(WD2),blend=1) for a in(.5,2.6,4.7)]; G=lambda c:M(c,'metal',0,1.1,light=2); m.part(); m.rod((9,27,2),(9,34,2),2,2,G('#3a7048')); m.rod((9,34,2),(9,39,2),1.5,.7,G('#3a7048')); m.part(); m.tube((-2,28.6,8),1.4,1.8,2,G('#c8892e')); cd=M('#ece0c4','none',0,light=1.1)
    for k,(x,z,a) in enumerate(((-12,4,.3),(-9,7,-.2),(-14,8,.8),(4,13,.1))): m.part(); m.box((x,26.8,z),(1.9,.25,2.7),cd,((math.cos(a),0,math.sin(a)),(0,1,0),(-math.sin(a),0,math.cos(a))),ro=.1)
    [m.tube((-4+k*.3,27+k*.8,-4),1.6,1.6,.35,M(('#b0302a','#e8dcc0')[k%2],'none',0)) for k in range(6)]; return m,58,44,29,2,dict(pitch=.24)
@prop('chair')
def chair(n): m=Model(); w=W('#74492b'); [(m.part(),m.limb((x,0,z),(x*.94,44 if z<0 else 18,z*(1.0 if z>0 else .8)),1.35,1.2,w)) for x in(-8,8) for z in(-7,7)]; m.part(); m.box((0,18.5,0),(9.4,1.3,8.6),w,ro=.6); [(m.part(),m.box((0,y,-6.4),(8,1.6,.8),w,ro=.3)) for y in(27,34,41)]; [m.limb((-8,8,z),(8,8,z),.8,.8,w) for z in(-7,7)]; return m,26,50,13,2,dict(pitch=.14)
@prop('piano')
def piano(n):
    m=Model(); w=W('#54281f',light=1.9); m.box((0,27,-4),(38,26,8),w,ro=.6); m.part(); m.box((0,54,-3),(40,1.6,10),w,ro=.5); m.part(); m.box((0,25,8),(38,2.4,8),w,ro=.5); iv=M('#f0e6d0','none',0,.2,light=1.1); m.part(); m.box((0,28,9.4),(34,.7,5.6),iv); [m.box((-33+k*2.3,28,9.4),(.14,.9,5.7),INK,op=2,on=iv) for k in range(30)]; m.part(); [m.box((-31.8+k*2.3,29,7.4),(.6,.6,3.2),INK) for k in range(29) if k%7 not in(2,6)]
    for s in(-1,1): m.part(); m.rod((s*35,3,13),(s*35,23,13),2.2,1.8,w); m.ball((s*35,12,13),2.9,w); m.part(); m.box((s*35,1.6,4),(3,1.6,12),w); m.part(); m.rod((s*24,44,6),(s*24,48,6),.6,.6,BRASS); m.rod((s*24,48,6),(s*24,51,6),1,.9,M('#efe4c8','none',0)); m.ball((s*24,52.3,6),(.6,1.2,.6),FLAME[2])
    m.part(); m.box((0,42,4.8),(18,8,.8),W('#3a1a16')); m.box((0,40,6.2),(9,6,.4),M('#e8dcc0','none',0)); [m.box((0,36+k*2.4,6.7),(7.6,.25,.2),INK) for k in range(4)]; [m.box((s*29,40,4.6),(5,9,.5),W('#6c3626')) for s in(-1,1)]; m.part(); [m.ball((x,5,7),(1.2,.6,2.4),BRASS) for x in(-3,3)]; return m,88,62,44,2,dict(pitch=.14)
@prop('shelf')
def shelf(n):
    m=Model(); w=W('#6d4527'); wall(m,-48,48,0,82,-7,W('#4c3020'),9,7,vert=True); [post(m,x,0,84,4.4,w) for x in(-48,0,48)]; R=R_(8); cs=['#a8563a','#c8b080','#4a7070','#8f8c54','#7c4a5c','#dac8a0','#5a6a8a','#b58432']
    for y in(3,24,45,66):
        m.part(); m.box((0,y,0),(50,1.4,7.5),w); x=-43
        while x<42:
            if abs(x)<4: x=5
            k=R.randint(4); c=cs[R.randint(8)]; m.part()
            if k==0: r=R.uniform(2.6,3.6); h=R.uniform(7,11); m.rod((x,y+1.5,2),(x,y+h,2),r,r,M(c,'metal',0,.7)); m.rod((x,y+h,2),(x,y+h+1.4,2),r*.9,r*.9,BRASS); m.box((x,y+h*.55,2+r),(r*.6,h*.22,.3),M('#ecdfbe','none',0)); x+=r*2+1.6
            elif k==1: a=R.uniform(3.6,5.4); h=R.uniform(3.6,6.4); m.box((x+2,y+1.4+h,1),(a,h,4.6),W(c),ro=.4); m.box((x+2,y+1.4+h,5.7),(a*.6,h*.45,.3),M('#ecdfbe','none',0)); x+=a*2+2
            elif k==2: [m.rod((x-3+j*.2,y+2.6+j*2.4,1),(x+6,y+2.6+j*2.4,1),1.3,1.3,M(cs[(j+R.randint(8))%8],'cloth',.2),x=(0,1,0)) for j in range(5)]; x+=11
            else: m.ball((x+1,y+5.4,2),(3.9,4.4,3.6),M('#c0a070','cloth',.6)); m.rod((x+1,y+9,2),(x+1,y+11,2),1.3,2,M('#c0a070','cloth',.4)); x+=9.4
    m.part(); m.box((0,86,0),(52,1.7,8.6),w); return m,110,94,55,2
@prop('counter')
def counter(n):
    m=Model(); w=W('#7f5433'); wall(m,-50,50,3,29,9,w,8.3,8,vert=True); m.part(); m.box((0,16,0),(50,13,8),w); m.part(); m.box((0,30.6,1),(54,1.8,12.5),W('#a06c40'),ro=.8); m.part(); m.box((0,2,1),(51.5,2,10.5),W(WD2)); i=M('#4f5260','metal',.08,.6,light=2); m.part(); m.box((32,37.5,0),(8.6,5,6),i,ro=.8); m.tube((32,42,0),(6.4,5),(5,4),2.6,i,blend=.6); m.part(); m.box((32,33.6,4),(9.6,1.2,8),i); [m.ball((27+k*3.3,35.6+j*1.6,8-j*1.4),.9,BRASS) for k in range(4) for j in range(2)]; m.limb((41,37,2),(44,43,3),.7,.7,STEEL); m.ball((44,43.6,3),1.2,RD:=M('#a82a1c','none',0,.3)); m.box((32,42.6,4.6),(4,1.5,.6),M('#ecdfbe','none',0))
    m.part(); m.box((-30,33.2,3),(6.5,.9,4.6),M('#d8c8a0','none',0)); m.box((-30,34.2,3),(6.2,.3,4.3),M('#f0e6cc','none',0,light=1.1)); m.part(); m.tube((-8,36.4,2),3.2,3.2,4,M('#a8c4c8','metal',0,1.2,light=2)); [m.ball((-8+R_(k).uniform(-2,2),34+k*.8,3.6),.9,M(('#c03048','#e0b040','#50a070')[k%3],'none',0,.4)) for k in range(7)]; m.tube((-8,40.8,2),3.5,3.3,.7,BRASS); return m,112,50,56,2,dict(pitch=.18)
@prop('bed')
def bed(n):
    m=Model(); w=W('#6e4226'); 
    for x,h in((-37,40),(37,27)): [post(m,x,0,h,4,w,z) for z in(-12,12)]; m.part(); m.box((x,h*.62,0),(1.2,h*.28,12),w); [m.ball((x,h+1.4,z),2.4,w) for z in(-12,12)]; m.part(); m.limb((x,h-2,-12),(x,h-2,12),1.6,1.6,w)
    m.part(); m.box((0,12,11),(36,3,1.4),w); m.part(); m.box((0,17.5,0),(35,4.6,11.4),M('#ddd0b6','cloth',.5,light=1.2),ro=2); qs=[M(c,'cloth',.5,var=.1) for c in('#9a3e38','#c8a860','#4f6e78','#c9b899')]
    m.part(); m.box((11,21,1),(25,2.2,12.2),qs[0],ro=1.4)
    for i in range(7):
        for j in range(4): m.box((-10+i*7,23,-8+j*6.2),(3.3,.8,2.9),qs[(i*2+j)%4],ro=.3); m.part()
        m.box((-10+i*7,16.5,13.3),(3.4,5,.6),qs[(i+1)%4],ro=.3)
    m.part(); m.ball((-26,24,0),(8,3.4,9),M('#efe6d4','cloth',.5,light=1.1)); return m,86,48,43,2,dict(pitch=.2)
@prop('cell')
def cell(n):
    m=Model(); m.box((0,48,-16),(56,48,1),M('#26222e','stone',.5)); i=M('#525a68','metal',.1,.5,light=2); [(m.part(),m.rod((-54+k*9,1,0),(-54+k*9,94,0),1.5,1.5,i)) for k in range(13)]
    for y in(3,46,92): m.part(); m.box((0,y,.4),(57,1.9,2.2),i,ro=.4); nails(m,[(-54+k*9,y,2.6) for k in range(13)])
    m.part(); m.box((23,46,2.6),(6.5,7.5,2),i,ro=.5); m.ball((23,47.4,4.8),(1.1,1.1,.5),INK); m.box((23,44.6,4.8),(.5,2,.5),INK); m.part(); [m.box((x,48,2.4),(1.4,46,1.4),i) for x in(13.5,31.5)]; m.part(); m.box((-24,18,-9),(22,1.4,6),W(WD2)); m.ball((-38,21,-8),(5,2,5),M('#b8ac94','cloth',.4)); return m,122,102,61,2
@prop('gunrack')
def gunrack(n):
    import guns
    m=Model(); w=W('#6e452a'); wall(m,-42,42,0,66,-3,w,8,3); [post(m,x,0,69,4,W(WD2),0) for x in(-42,42)]; m.part(); m.box((0,69,0),(46,2,6),W('#8a5a34'))
    for k,nm in enumerate(('hunting','double','lever')):
        g=guns.build(nm); g.p=[a.copy() for a in g.p]; transform(g,I3,start=0,scale=1.78 if nm!='long' else 1.5); s=1.78
        for a in g.p: scale_prim(a,s)
        col={id(guns.GM):M('#5a6270','metal',.03,.8,light=2.1),id(guns.GD):SOOT,id(guns.GW):M('#8a4a26','wood',.12,.3),id(guns.GB):BLACK}; inv={v:i for i,v in g.mi.items()}
        off=len(m.p); m.grp+=1; gb=m.grp
        for a in g.p:
            a[1]=m.mat(col.get(inv[int(a[1])],SOOT)); a[4]+=gb
            if a[7]: a[7]=m.mat(col.get(inv[int(a[7])-1],SOOT))+1
            a[8]+=-9; a[9]+=13+k*19; a[10]+=5
            if a[0] in(0,5): a[11]+=-9; a[12]+=13+k*19; a[13]+=5
            m.p.append(a)
        m.grp=gb+200
        for x in(-24,22): m.part(); m.limb((x,10+k*19,0),(x,9+k*19,8),1.3,1.2,BRASS); m.limb((x,9+k*19,8),(x,13+k*19,9),1.2,1,BRASS)
    return m,98,76,49,2
def scale_prim(a,s):
    """Scale the size parameters of one form (positions are handled by transform)."""
    t=int(a[0]); p=a[8:]; idx={0:(6,7),1:(12,13,14),2:(12,13,14,15),3:(12,13,14,15,16,17,18),4:(12,13,14,15,16,17),5:(6,7,8,12,13,14,15,16,17,22,24),6:(12,13),7:tuple([12,13]+list(range(15,15+2*int(p[14]))))if t==7 else ()}[t]
    for i in idx: p[i]*=s
    a[2]*=s; a[5]/=s
@prop('desk')
def desk(n):
    m=Model(); w=W('#704428',light=1.9); m.box((0,15,0),(33,14,11),w,ro=.5); m.part(); m.box((0,30,0),(36,1.6,13.5),W('#945e38',light=1.9),ro=.7)
    for s in(-1,1):
        for j in range(3): m.part(); m.box((s*22,24-j*9,11.4),(9,3.8,.9),W('#85552f'),ro=.4); m.ball((s*22,24-j*9,12.8),1,BRASS)
    m.part(); m.box((0,13,11.2),(11,13,.9),BLACK); m.part(); m.box((-14,32,3),(7,.4,5),M('#efe4ca','none',0,light=1.1),((.96,0,.25),(0,1,0),(-.25,0,.96))); m.box((-9,32.5,1),(6,.4,4.6),M('#dccda8','none',0)); m.part(); m.rod((2,31.6,2),(2,34.6,2),1.7,1.4,SOOT); m.limb((2,34,2),(5.4,43,3),.3,.9,M('#e8dcc4','hair',.2)); m.part(); m.tube((20,32.4,0),4,3,1,BRASS); m.rod((20,33,0),(20,36,0),1,1,BRASS); m.ball((20,37.6,0),(2.9,2.4,2.9),BRASS); m.part(); m.ball((20,42,0),(2.6,3.4,2.6),LAMP); m.tube((20,46.4,0),1.8,1.4,2,GLASS); return m,76,54,38,2,dict(pitch=.18)
@prop('cabinet')
def cabinet(n):
    m=Model(); w=W('#9c8a6c'); m.box((0,37,0),(20,36,8),w,ro=.5); m.box((0,52,5),(16,16.5,6),w,op=1); m.part(); m.box((0,74.5,0),(22.5,1.8,10),w); m.box((0,34.6,0),(21.5,1.2,9.6),w); R=R_(6)
    for s in(-1,1): m.part(); m.box((s*9.6,17,8.3),(8.6,14,.8),W('#b09c7a'),ro=.4); m.ball((s*2.4,18,9.6),.9,BRASS)
    for y in(37,46.5,57): 
        m.part(); m.box((0,y,2.5),(16,.7,5),w)
        for k in range(6): c=('#a84a3a','#4a7f8c','#c8b060','#5a8a5a','#8a5a8a','#d8cfc0')[R.randint(6)]; h=R.uniform(4,6.5); m.part(); m.rod((-13+k*5.2,y+.8,3),(-13+k*5.2,y+h,3),1.7,1.7,M(c,'metal',0,1,light=2)); m.rod((-13+k*5.2,y+h,3),(-13+k*5.2,y+h+1.4,3),.9,.9,W('#b08a5a'))
    m.part(); [m.box((x,52,8.4),(1.1,17,.7),w) for x in(-16,0,16)]; [m.box((0,y,8.4),(16.6,1,.7),w) for y in(36,68.6)]; m.part(); m.box((0,71.6,8.6),(1,2.2,.4),RDX:=M('#b8281e','none',0)); m.box((0,71.6,8.6),(2.2,1,.4),RDX); return m,50,82,25,2
@prop('stove')
def stove(n):
    m=Model(); i=SOOT; m.tube((0,17.5,0),(11.5,10),(12.5,11),12,i,ro=1.5); m.part(); m.tube((0,30.6,0),(15,12.5),(14.6,12.2),1.4,i); m.tube((0,5,0),(14,11.6),(13,11),1.5,i); [m.limb((s*9,4,6),(s*12,0,8),1.6,1.2,i) for s in(-1,1)]; m.part(); m.box((0,17,10.8),(7,5.6,1),i,ro=.6); m.box((0,16.4,11.8),(4.9,3.2,.6),FLAME[1]); [m.box((-4+k*2.6,16.4,12.3),(.45,3.4,.5),i) for k in range(4)]; m.ball((6.6,17,12),.9,BRASS); m.part(); m.rod((0,31,-3),(0,92,-3),3.6,3.6,i); [m.tube((0,y,-3),4.1,4.1,.9,i) for y in(40,58,76)]; kt=M('#6f8f9a','metal',.03,.9,light=2); m.part(); m.ball((6,35.6,4),(4.2,3.8,4.2),kt); m.limb((9.4,36,4),(13,39.4,4),1,.6,kt,blend=.5); m.arc((6,38,4),3.6,.4,1.5,i); m.ball((6,39.6,4),.8,i); return m,36,96,18,2,dict(pitch=.14)
@prop('rug')
def rug(n): m=Model(); [m.tube((0,.6+k*.12,0),(r,r*.34),(r,r*.34),.3,M(c,'cloth',.3)) for k,(r,c) in enumerate(((70,'#7c262a'),(64,'#c89a4c'),(60,'#2f4a5a'),(50,'#8a2e30'),(36,'#c89a4c'),(33,'#7c262a'),(14,'#c89a4c')))]; return m,146,30,73,14,dict(pitch=.42,outline=1)
@prop('chandelier')
def chandelier(n):
    m=Model(); w=W('#8a5c36'); m.arc((0,0,0),27,2,3.15,w,((1,0,0),(0,0,1),(0,-1,0))); m.part(); [m.limb((27*math.cos(a),1,27*math.sin(a)),(0,26,0),.45,.45,IRON) for a in(.5,1.6,2.7,3.8,4.9,6.0)]; m.limb((0,26,0),(0,36,0),.7,.7,IRON); [m.limb((27*math.cos(a),0,27*math.sin(a)),(-27*math.cos(a),0,-27*math.sin(a)),1.4,1.4,w) for a in(.4,1.45,2.5)]
    for k in range(8): a=k*.785+.3; p=A_((27*math.cos(a),2,27*math.sin(a))); m.part(); m.tube(p,2.4,2.8,.7,IRON); m.rod(p,p+A_((0,6,0)),1.3,1.1,M('#f0e6ca','none',0,light=1.1)); m.ball(p+A_((0,8,0)),(1,2,1),FLAME[2]); m.ball(p+A_((0,7.4,.8)),(.5,1,.5),FLAME[3])
    return m,66,48,33,12,dict(pitch=.26)
@prop('target')
def target(n):
    m=Model(); w=W(WD2); [m.limb((s*10,0,2),(s*3,46,-3),1.5,1.3,w) for s in(-1,1)]; m.limb((0,0,-10),(0,44,-4),1.4,1.2,w); A=((1,0,0),(0,0,1),(0,-1,0)); m.part(); m.tube((0,38,0),17.5,17.5,1.6,M('#c8a860','leaf',.3),A); cs=(('#efe2c4',16),('#b8281e',12.6),('#efe2c4',9),('#b8281e',5.6),('#e8b030',2.4)); [(m.part(),m.tube((0,38,1.5+k*.2),r,r,.3,M(c,'plaster',.05),A)) for k,(c,r) in enumerate(cs)]; [m.ball((x,y,2.8),(.8,.8,.5),INK) for x,y in((5,44),(-7,35),(2,33),(-3,46))]; return m,40,60,20,2
def platform(n):
    _,k,w=n.split('_'); w=int(w); m=Model(); R=R_(w)
    if k=='wood':
        t=W('#8c6038'); d=W(WD2)
        for i in range(int(w/8)): m.part(); m.box((-w/2+4+i*8,-1.4,0),(3.9,1.4,9),t,((1,0,R.uniform(-.02,.02)),(0,1,0),(0,0,1)),ro=.35)
        m.part(); m.box((0,-5,8),(w/2,2.3,1.3),d); nails(m,[(-w/2+4+i*8,-5,9.3) for i in range(int(w/8))]); [(m.part(),plank(m,(x,-6,6),(x,-22,-6),4,3,d,(0,.4,1)),) for x in np.arange(-w/2+8,w/2-4,44)]; m.part(); m.box((0,-3.4,-8),(w/2,2.4,1.3),d); return m,w+6,30,w/2+3,25,dict(pitch=.12)
    s=stone({'red':'#a24a34','stone':'#6e6470','sand':'#b8743f'}[k],bump=1.1)
    m.box((0,-4,0),(w/2-1,3.8,10),s,ro=1.6)
    for i in range(int(w/7)): x=-w/2+5+i*(w-10)/max(1,int(w/7)-1); dpt=10+16*math.sin(math.pi*(x/w+.5))**.7*R.uniform(.6,1.1); m.part() if i%2 else None; m.box((x,-3-dpt*.5,R.uniform(-3,5)),(R.uniform(5,9),dpt*.55,R.uniform(6,9)),s,basis((R.uniform(-.22,.22),1,R.uniform(-.2,.2)),(1,0,R.uniform(-.4,.4))),ro=1.8,blend=.7)
    m.part(); tp=M({'red':'#d07048','stone':'#8a8088','sand':'#e0a05c'}[k],'plaster',.5); m.box((0,-.9,0),(w/2,1.1,10.6),tp,ro=.8); g=M('#b08c48' if k!='stone' else '#5a7a58','none',0,light=1.4)
    for i in range(int(w/5)): x=R.uniform(-w/2+3,w/2-3); [m.limb((x+j*.8,0,9),(x+j*1.8+R.uniform(-1,1),R.uniform(2,5),9.5),.4,.15,g) for j in range(-1,2)]
    return m,w+10,42,w/2+5,34,dict(pitch=.12)
for k in('wood','red','stone','sand'): [P.__setitem__(f'plat_{k}_{w}',platform) for w in(64,96,144,208)]
@prop('bridge')
def bridge(n):
    m=Model(); R=R_(5); w=W('#85592f',var=.3)
    for k in range(33): m.part(); m.box((-129+k*8.05,-1.4,0),(3.5,1.2,11),w,((1,R.uniform(-.03,.03),R.uniform(-.03,.03)),(0,1,0),(0,0,1)),ro=.35)
    for z in(-10,11):
        pts=[A_((x,13+13*(x/130)**2,z)) for x in np.linspace(-130,130,27)]; m.part(); [m.limb(a,b,.95,.95,ROPE) for a,b in zip(pts,pts[1:])]; [m.limb(p,A_((p[0],-1,z)),.45,.45,ROPE) for p in pts[::2]]; m.part(); [m.limb(A_((x,-3,z)),A_((x+13,-3,z)),.9,.9,ROPE) for x in range(-130,130,13)]
    return m,264,40,132,8,dict(pitch=.1)
# ------------------------------------------------------------------ small things and effects
@prop('knife')
def knife(n): m=Model(); m.poly((3,0,0),[(-3,-1.3),(4,-1.3),(8,.4),(3.5,1.4),(-3,1.2)],.35,STEEL,ro=.1); m.part(); m.box((-.4,0,0),(.6,2.1,.9),BRASS); m.limb((-1.4,0,0),(-7.2,-.2,0),1.2,1.35,W('#6a3a20')); m.ball((-8,-.2,0),1.4,BRASS); return m,24,10,11,5,dict(pitch=0)
@prop('dynamite')
def dynamite(n): m=Model(); rd=M('#b8281c','cloth',.1,.1); [(m.part(),m.rod((-6,y,z),(5,y,z),1.7,1.7,rd,x=(0,1,0),ro=.3)) for y,z in((-1.5,0),(1.6,0),(0,1.8))]; m.part(); m.tube((-.5,0,.6),3.8,3.2,1,SOOT,((0,1,0),(1,0,0),(0,0,-1))); m.limb((5,0,1),(8,3,1),.4,.4,ROPE); m.ball((8.8,4,1),1.1,FLAME[2]); return m,24,16,10,7,dict(pitch=0)
@prop('casing')
def casing(n): m=Model(); m.rod((-2,0,0),(1.6,0,0),1,1,BRASS,x=(0,1,0)); m.rod((-2.3,0,0),(-1.8,0,0),1.25,1.25,BRASS,x=(0,1,0)); return m,7,5,3.5,2.5,dict(pitch=0)
@prop('card')
def card(n): m=Model(); m.box((0,0,0),(3.4,4.8,.3),M('#f0e6ce','none',0,light=1.1),ro=.2); m.ball((0,0,.3),(1.3,1.6,.3),M('#b8281e','none',0)); return m,12,14,6,7,dict(pitch=0)
@prop('coin')
def coin(n): m=Model(); A=((1,0,0),(0,0,1),(0,-1,0)); m.tube((0,0,0),4.6,4.6,.7,GOLD,A); m.part(); m.tube((0,0,.7),3.3,3.3,.3,BRASS,A); m.ball((0,.2,1),(1.3,1.8,.5),GOLD); return m,14,14,7,7,dict(pitch=0)
@prop('moneybag')
def moneybag(n): m=Model(); c=M('#b89258','cloth',.6); m.ball((0,6,0),(7.4,6,6),c); m.ball((0,10.5,0),(4.4,3.6,4),c,blend=2); m.cloth((0,12,0),(0,17.5,0),c,(1,0,0),(2.2,2),(4.6,3.8),th=.5,amp=.7,n=7); m.part(); m.tube((0,12.6,0),2.9,2.9,.7,leather(LEATH)); g=M('#3a6a3c','none',0); m.part(); m.limb((0,3.2,5.6),(0,9,5.2),.4,.4,g); m.arc((0,7.3,5.6),1.5,.4,1.7,g,((0,1,0),(-1,0,0),(0,0,1))); m.arc((0,4.8,5.8),1.5,.4,1.7,g,((0,-1,0),(1,0,0),(0,0,1))); [m.tube((8+k*3,1+k*.3,4),1.9,1.9,.5,GOLD,basis((.3,1,.5))) for k in range(2)]; return m,28,22,12,1
def tumble(n):
    f=int(n[-1]); m=Model(); R=R_(8); t=[M(c,'none',0,var=.3,light=1.5) for c in('#a07a44','#c8a060','#6c4c28')]; rot=-f*.39
    for k in range(70):
        u=nrm(R.normal(size=3)); v_=nrm(np.cross(u,R.normal(size=3))); w=np.cross(u,v_); r=R.uniform(7,12); a0=R.uniform(0,6.28); L=R.uniform(.9,2.2); pts=[(v_*math.cos(a0+s*L/4)+w*math.sin(a0+s*L/4))*r for s in range(5)]; m.part() if k%6==0 else None; [m.limb(p,q,.45,.4,t[k%3]) for p,q in zip(pts,pts[1:])]
    transform(m,rotz(rot)); return m,30,30,15,15,dict(pitch=0)
[P.__setitem__(f'tumble_{f}',tumble) for f in range(4)]
@prop('crow_0','crow_1','crow_2','crow_3')
def crow(n):
    f=int(n[-1]); m=Model(); b=M('#23202e','hair',.15,.5,light=2.2); m.ball((0,0,0),(5.4,2.6,2.5),b,(A_((.97,.22,0)),A_((-.22,.97,0)),A_((0,0,1)))); m.ball((5,2.6,0),(2.3,2.1,1.9),b,blend=.8); m.limb((6.6,2.6,0),(9.8,2.0,0),.9,.2,M('#3c3a40','none',0,.5)); m.ball((5.8,3.2,1.7),.4,GOLD); m.cloth((-4,-.6,0),(-10,-1.6,0),b,(0,0,1),(1.4,.6),(2.6,.4),solid=1); wy=(9,2.5,-6,-1)[f]
    for s in(-1,1): m.part(); [m.limb((1.4-k*1.1,1,s*1.6),(-.5-k*2.4,1+wy*(1-k*.09),s*(7.5-abs(wy)*.45)),1.2,.35,b,blend=.2) for k in range(5)]
    return m,26,24,13,9,dict(pitch=.12)
def quad(n):
    """Deer and wolves on one skeleton: shoulder blade, elbow, wrist and hip, stifle, hock all where a real animal has them, under one skin."""
    k,p,f=n.rsplit('_',2) if n.count('_')==2 else (n.split('_')[0],n.split('_')[1],0); f=int(f); dr=k=='deer'; m=Model(); Z_=A_((0,0,1.)); R=R_(7)
    fur=M('#7d5032' if dr else '#605b6a','hair',.17 if dr else .30,.05,light=1.55); lt=M('#ead9b8' if dr else '#c9c2c0','hair',.25,light=1.2); dk=M('#5c3822' if dr else '#37333f','hide' if dr else 'hair',.12 if dr else .3,light=1.6); hoof=M('#241a20','none',0,.4); nose=M('#1a1218','none',0,.7)
    tuft=lambda a,d,l,r,mt,bl=.5: m.limb(a,A_(a)+nrm(d)*l,r,r*.16,mt,blend=bl)
    if p=='dead':
        m.ball((-1,6.6,0),(15,6.2,7),fur); m.ball((-10,7,0),(8,6.6,6.6),fur,blend=3); m.ball((10,6.6,1),(8.4,6.4,6.6),fur,blend=3); m.ball((0,3.6,3),(12,3.2,5),lt,blend=2)
        m.limb((14,7,2),(24,4.4,4),4.6 if dr else 5.4,2.8 if dr else 4,fur,blend=2.5); m.ball((26,4.2,4),(3.8,3,3),fur,blend=1.5); m.limb((28,3.9,4.4),(33,2.8,5),2.1,1.3,fur,blend=1); m.ball((33.8,2.9,5.2),(1,.9,1),nose); m.limb((26.6,4.9,6.4),(28.2,4.5,6.8),.3,.2,INK); m.limb((23.6,6.4,4.4),(20,8.6,6),1.5,.4,fur,blend=.6)
        for x,y in((-12,0),(-8,2),(6,1),(10.5,3)): m.part(); b=(x+6,2.6,10+y*.4); m.limb((x,5.4,5),b,3.0,1.6,fur,blend=2); m.limb(b,(x+13,1.5,12+y*.4),1.3,.9,fur if not dr else dk,blend=.6); m.ball((x+14.4,1.3,12.2+y*.4),(1.5,1,1.1),hoof if dr else fur,blend=.3)
        if dr:
            tuft((-15,8,0),(-1,-.3,.1),6,2,lt)
            for z in(3,6): m.part(); a=A_((24.5,6.4,z)); b=a+A_((-5,7.4,z*.5-1)); m.limb(a,b,.85,.7,BN_); m.limb(b,b+A_((3.4,5,1)),.7,.25,BN_); m.limb(a+(b-a)*.4,a+(b-a)*.4+A_((3.6,2.6,0)),.6,.2,BN_)
        else:
            m.limb((-15,7.4,0),(-25,4,2),2.6,3.4,fur,blend=1.5); m.limb((-25,4,2),(-33,2.2,3),3.3,.6,dk,blend=1.5); [tuft((x,11.4+R.uniform(-.6,.4),R.uniform(-2,3)),(-1,.45,0),R.uniform(3,5),1.1,dk) for x in np.linspace(-10,16,11)]
        return m,76,26,38,2
    N=dict(idle=4,walk=6,run=6,bite=2).get(p,1); ph=6.283*f/N; run=p=='run'; still=p in('idle','bite'); bt=p=='bite'; LN=21 if dr else 15.5; top=LN+(6.5 if dr else 4.2)
    bob=(math.sin(ph*2)*2.0 if run else math.sin(ph*2)*.35 if not still else .3*(f%2)); pt=(math.sin(ph)*.11 if run else 0)-(.07 if bt else 0); ar=math.sin(ph+.6)*1.6 if run else 0; RB=rotb(pt)
    B=lambda x,y,z=0:A_((x*math.cos(pt)-(y-top)*math.sin(pt),top+bob+x*math.sin(pt)+(y-top)*math.cos(pt),z)); bg=[0]
    th=1.0 if dr else .98
    def lg(x,z,o,hind):
        a=0 if still else math.cos(ph+o)*(15 if run else 6.5); l=0 if still else max(0,math.sin(ph+o))*(9 if run else 3.8); far=z<0; h=B(x,top+(1.5 if hind else .5),z*.72); ft=A_((x+a-(3.2 if hind else -.4)+((3.4 if hind else -3.0) if far and still else 0),1.5+l)); tl=max(-.9,min(.9,-a*.035-l*.05)); c0=LN*(.40 if hind else .36); up2=A_((math.sin(tl)*-1-(.20 if hind else -.03)-(l*.05 if hind else -l*.02),1.)); up2=up2/np.linalg.norm(up2); hk=ft+up2*c0
        kn,hk2=ik((h[0],h[1]),(hk[0],hk[1]),LN*.44,LN*.40,1 if hind else -1); H_=A_((h[0],h[1],z*.72)); K=A_((*kn,z*.95)); J=A_((*hk2,z)); F=A_((ft[0],ft[1],z)); ml=dk if far and not dr else fur; m.part()
        if not far: m.grp=bg[0]
        if hind: m.ball(H_+A_((-.6,-.5,0)),(6.6*th,7.2*th,3.9),fur,RB,blend=2.6); m.limb(H_+A_((0,-1,0)),K,5.4*th,2.9*th,fur,blend=2.6); m.limb(K,J,2.7*th,1.35,fur,blend=1.6); m.limb(K-A_((1.2,0,0)),J-A_((.5,0,0)),1.6,.7,fur,blend=1.2); m.ball(J+A_((-.5,.2,0)),(1.5,1.7,1.25),fur,blend=.8)
        else: m.ball(H_+A_((0,1.5,0)),(5.0*th,7.4*th,3.5),fur,RB,blend=2.6); m.limb(H_+A_((0,-1,0)),K,4.1*th,2.3*th,fur,blend=2.2); m.limb(K,J,2.1*th,1.4,fur,blend=1.4); m.ball(J,(1.45,1.7,1.3),fur,blend=.7)
        m.limb(J,F+A_((0,1.3,0)),1.25 if dr else 1.45,.95 if dr else 1.25,fur,blend=.7)
        if dr: m.ball(F+A_((.1,1.5,0)),(1.25,1.2,1.1),dk,blend=.4); m.part(); m.rod(F+A_((.3,1.0,0)),F+A_((1.1,-1.3,0)),1.05,1.5,hoof,x=(1,0,0),ro=.3)
        else: m.ball(F+A_((1.1,-.2,0)),(2.4,1.25,1.6),fur,blend=.8); [m.limb(F+A_((2.0,-.5,e)),F+A_((3.3,-.9,e)),.55,.35,fur,blend=.3) for e in(-.8,0,.8)]; [tuft(K+(J-K)*t+A_((-1.2,0,0)),(-1,-.8,0),2.4,.8,fur) for t in(0,.35)]
    lg(-13 if dr else -12.5,-3.4,1.6 if not run else .5,True); lg(11.5,-3.2,4.7 if not run else 3.4,False); bg[0]=m.part()
    # one continuous trunk: deep chest, tucked waist, muscled croup
    m.ball(B(8,top+2.4),(9.6,8.0 if dr else 7.0,5.4),fur,RB); m.ball(B(-1,top+3.4+ar*.5),(12,5.8 if dr else 5.0,4.9),fur,RB,blend=4); m.ball(B(-11.5,top+3.3),(7.8,6.9 if dr else 5.8,4.9),fur,RB,blend=4); m.ball(B(12.5,top+4.6),(5.6,6.4 if dr else 5.8,4.5),fur,RB,blend=3); m.ball(B(7,top+7.4),(6,2.4,2.6),fur,RB,blend=2.5)
    m.ball(B(1.5,top-3.9),(15,3.3,7),lt,RB,op=2,on=fur); m.ball(B(-1,top+(10.4 if dr else 8.4)),(20,(3.6 if dr else 3.5),9),dk,RB,op=2,on=fur)
    if dr:
        gz=p=='idle' and f in(2,3); nk=B(23,top-9,0) if gz else B(20.5,top+19.5,0); nb=B(12.5,top+6); mid=(nb+nk)/2+(A_((1.5,1.8,0)) if gz else A_((1.6,-1.2,0))); m.limb(nb,mid,5.4,3.9,fur,blend=3); m.limb(mid,nk,3.9,2.7,fur,blend=2); hd=nrm((.42,-.9,0)) if gz else nrm((.90,-.42,0)); up=A_((-hd[1],hd[0],0)); hb=(hd,up,Z_); q=lambda a,b,c=0:nk+hd*a+up*b+Z_*c
        m.ball(q(1,.9),(3.9,3.3,2.8),fur,hb,blend=1.6); m.ball(q(1.6,-1.3),(2.7,2.3,2.1),fur,hb,blend=1); m.limb(q(3.4,.7),q(8.6,-.9),2.3,1.45,fur,blend=1.2); m.ball(q(9.3,-1.0),(1.3,1.25,1.2),fur,hb,blend=.5); m.ball(q(8.2,-2.4),(2.4,1.0,2.2),lt,hb,op=2,on=fur); m.ball(mid+A_((1.6,-2,0)),(1.6,4.4,3.4),lt,(nrm(nk-nb),nrm(A_((-(nk-nb)[1],(nk-nb)[0],0))),Z_),op=2,on=fur); m.part(); m.ball(q(10.2,-.5),(.85,.8,.95),nose)
        m.ball(q(3.3,1.6,2.35),(1.15,1.0,.6),INK,hb); m.ball(q(3.6,2.0,2.9),.28,WHITE); m.limb(q(5.4,-2.2,1.2),q(9,-2.0,1.0),.18,.15,INK)
        for z in(-1,1):
            m.part(); ed=nrm(-hd*.75+up*.55+Z_*z*.75); e0=q(-1.6,2.6,z*2.0); m.limb(e0,e0+ed*3.0,.9,1.5,fur,blend=.3); m.limb(e0+ed*3.0,e0+ed*6.0,1.5,.3,fur,blend=.5); m.limb(e0+ed*1.5+Z_*.9*z+hd*.3,e0+ed*4.6+Z_*.9*z+hd*.3,.6,.3,lt)
            bn=BN_; a=q(-.4,3.2,z*1.2); pts=[a,a+up*5-hd*3.4+Z_*z*2.2,a+up*10.5-hd*4.0+Z_*z*4.2,a+up*15-hd*.4+Z_*z*4.6]; m.part(); [m.limb(x_,y_,r1,r2,bn,blend=.2) for x_,y_,r1,r2 in zip(pts,pts[1:],(1.0,.85,.65),(.85,.65,.22))]
            for t_,(u_,v_),l_ in((pts[0]+(pts[1]-pts[0])*.3,(.9,.55),4.4),(pts[1],(.85,.75),6.2),(pts[1]+(pts[2]-pts[1])*.75,(.8,.9),5.6)): m.limb(t_,t_+nrm(hd*u_+up*v_)*l_,.62,.18,bn,blend=.2)
        m.part(); tuft(B(-18,top+6.4),(-.75,.35 if run else -.8,0),6,2.0,lt)
    else:
        nk=B(20,top+(7.6 if not run else 5.2)+(-4.4 if bt else 0)); nb=B(12,top+4.6); m.limb(nb,nk,6.4,4.8,fur,blend=3.5); hd=nrm((.96,-.20-(.12 if bt else 0),0)); up=A_((-hd[1],hd[0],0)); hb=(hd,up,Z_); q=lambda a,b,c=0:nk+hd*a+up*b+Z_*c
        for a_ in range(9):      # ruff
            t=a_/8; c=nb+(nk-nb)*(.15+.8*t); m.part() if a_%3==2 else None; tuft(c+A_((-1,-4.6+t*.8,2.0)),(-.75,-1,.35),4.6,1.5,fur,1.0); tuft(c+A_((-2,-.6,4.0)),(-1,-.55,.3),4.8,1.5,fur if a_%2 else lt,1.0); tuft(c+A_((-1,4.6-t*.4,0)),(-1,.55,0),4.4,1.4,dk,.9)
        m.part(); m.ball(q(2,.7),(4.5,4.0,3.9),fur,hb,blend=1.5); m.ball(q(3.0,-1.0,0),(3.2,2.6,3.5),fur,hb,blend=1); m.limb(q(4.8,.5),q(11.0,-.2),2.35,1.35,fur,blend=1.1); m.ball(q(2,-2.6),(5,2.0,4.4),lt,hb,op=2,on=fur); m.limb(q(5.5,-.9,0),q(11.5,-1.2,0),1.35,1.0,lt,op=2,on=fur); m.limb(q(1,4.4),q(8,1.9),1.5,.7,dk,op=2,on=fur); m.part(); m.ball(q(12.1,.3),(1.05,.95,1.05),nose)
        op=.62 if bt and f else .30 if bt else .06; jd=nrm(hd*math.cos(op)-up*math.sin(op)); jb=q(4.2,-1.9); m.part(); m.limb(jb,jb+jd*6.2,1.45,.8,lt,blend=.3)
        if bt: m.part(); m.limb(q(5.4,-1.5),q(9.6,-1.7),1.1,.7,M('#7a1a24','none',0,.3)); [m.limb(q(6.0+t_*1.35,-.7,1.25),q(6.1+t_*1.35,-2.4-(t_==3)*1.0,1.25),.38,.08,WHITE) for t_ in range(4)]; [m.limb(jb+jd*(2.6+t_*1.2)+up*.7+Z_*.8,jb+jd*(2.7+t_*1.2)+up*2.2+Z_*.8,.32,.08,WHITE) for t_ in range(3)]; [m.limb(q(6.2+t_*1.2,1.6,1.4),q(5.6+t_*1.3,2.5,1.5),.22,.1,INK) for t_ in range(2)]
        else: m.limb(q(5.0,-1.3,2.0),q(10.6,-1.1,1.0),.2,.15,INK)
        m.ball(q(4.9,1.5,2.35),(1.15,.6,.5),INK,hb); m.ball(q(5.05,1.5,2.75),(.62,.45,.35),Mat(np.tile(A_((255,200,70.)),(3,1)),emit=1)); m.limb(q(3.6,2.5,2.5),q(6.0,1.9,2.3),.5,.35,fur,blend=.3)
        for z in(-1,1): m.part(); e0=q(-.4,3.3,z*2.3); ed=nrm(up*1.0-hd*(.75 if bt or run else .15)+Z_*z*.18); m.limb(e0,e0+ed*5.4,1.9,.25,fur,blend=.8); m.limb(e0+ed*.8+Z_*1.3+hd*.5,e0+ed*3.8+Z_*.7+hd*.3,.8,.15,dk)
        m.part(); [tuft(B(x,top+8.0-abs(x-4)*.06+(.8 if x>2 else 0),R.uniform(-1.6,2.2)),(-1,.34,0),R.uniform(3.2,5.2)+(1.6 if bt else 0),1.25,dk,.9) for x in np.linspace(-14,14,17)]; [tuft(B(x,top-3.0+abs(x)*.10,2.2),(-.8,-1,0),R.uniform(2.4,4),1.1,lt,.8) for x in np.linspace(-6,12,9)]; [tuft(B(x,top+y_,4.4),(-1,-.35,.2),3.4,.9,fur,.7) for x,y_ in((-10,4),(-5,2),(0,4.4),(4,1.6),(9,3.6),(-13,1),(6,-1))]
        ty=6 if run else (-9 if not bt else 3); m.part(); a=B(-17.5,top+5); b=a+A_((-7,ty*.55-1,0)); c=b+A_((-8,ty*.5,0)); m.limb(a,b,2.0,3.2,fur,blend=1.5); m.limb(b,c,3.2,.7,fur,blend=1.5); [tuft(a+(c-a)*t+A_((0,-1.0+(k_%2)*2.0,1.2)),nrm(c-a)*1.0+A_((0,-.30+(k_%2)*.5,.1)),4.6,1.4,(fur,dk)[k_%2] if t<.75 else dk,.8) for k_,t in enumerate(np.linspace(.15,.95,9))]
    lg(-13.5 if dr else -13,3.7,0,True); lg(11,3.6,3.1 if not run else 2.9,False); return m,80,66 if dr else 38,40,2
def rotb(a): return (A_((math.cos(a),math.sin(a),0)),A_((-math.sin(a),math.cos(a),0)),A_((0,0,1)))
BN_=M('#cdb88c','wood',.15,.1,light=1.35)
for p,n_ in(('idle',4),('walk',6),('run',6)): [P.__setitem__(f'{k}_{p}_{f}',quad) for k in('deer','wolf') for f in range(n_)]
P['wolf_bite_0']=P['wolf_bite_1']=P['deer_dead_0']=P['wolf_dead_0']=quad
def render(n,ss=3):
    r=P[n](n); m,w,h,ox,oy=r[:5]; o=dict(rim=(255,176,104),amb=.17,key=.60,fill=.09); o.update(r[5] if len(r)>5 else {}); return bake(m,w,h,ox,oy,ss=ss,**o),(ox*SC.PPU,oy*SC.PPU)
