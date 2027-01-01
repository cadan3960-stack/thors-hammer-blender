"""Dialogue busts (64x64) and duel eye close-ups, driven by the same costume data as the full-body rig."""
from rig import *; from looks import LOOKS
import random
def bust(look,talk=0):
    L=dict(DEF);L.update(look); c=Canvas(64,64,30,0); sk=L['skin'];B=min(L['bulk'],1.25); w=9.5+1.5*B
    sl=L['coatc'] if L['coat'] in('duster','tail','jacket','dress','shawl','poncho') else L['shirt']; c.dither=.5
    if L['hair'] is not None and 'long' in L['extra']: c.poly([(-13,42),(4,44),(6,20),(-4,8),(-17,10),(-15,30)],L['hair'],bias=-.06,folds=(.9,.14,0))
    c.poly([(-27*B,0),(-25*B,10),(-15*B,17),(-4,20),(8,19),(18*B,15),(24*B,8),(25*B,0)],sl,folds=(.35,.06,0))
    if L['coat'] not in('shirt','poncho'): 
        c.poly([(-5,19),(10,18.5),(12,0),(-3,0)],L['vest'] if L['coat'] not in('apron','dress') else L['shirt']); c.poly([(0,19),(9,18.5),(7,4),(4,0),(2,6)],L['shirt'])
        if L['coat'] not in('dress','apron'):
            c.poly([(-12,18.5),(-3,21),(1,12),(-3,4),(-5,11)],sl,bias=.12); c.poly([(10,18.5),(15,16.5),(12,4),(9,11)],sl,bias=.02)
    if L['coat']=='apron': c.poly([(-9,13),(14,12),(15,0),(-10,0)],L['coatc']); c.line((-9,13),(-12,18),L['coatc'][1]); c.line((14,12),(15,16),L['coatc'][1])
    if L['armor']: c.poly([(-14,17),(16,15),(20,0),(-17,0)],STEEL,cyl=.95); [c.ellipse((x,y),1.3,1.3,STEEL,bias=.2) for x,y in((-10,12),(12,11),(-11,4),(14,4))]
    if L['badge']:
        for k in range(5):
            a=math.pi/2+k*2*math.pi/5; b=a+.63; c.flat([(13+5*math.cos(a),7+5*math.sin(a)),(13+2.4*math.cos(b),7+2.4*math.sin(b)),(13,7),(13+2.4*math.cos(a-.63),7+2.4*math.sin(a-.63))],GOLD[3-(k%2)])
    if 'bandolier' in L['extra']:
        for i in range(12): c.capsule((-16+i*2.5,15-i*1.3),(-15.4+i*2.5,17.6-i*1.3),1.2,1,GOLD,bias=-.05)
    c.capsule((0,14),(1,26),6.2*min(B,1.1),5.8,sk,-.14)
    c.poly([(-w,42),(w-2,43),(w-.4,36),(w+.2,32),(w+2.6,27.5),(w+.4,26),(w-.6,20),(w-4,16.2),(1,15.4),(-6,19),(-w+1,26)],sk,cyl=.82,ny=.12)
    c.ellipse((-w+3.5,30),2.2,3.4,sk,bias=-.05)
    # shadow of the brim, eyes, brows
    if L['hat']!='none':
        m=(c.Y>33.5)&(c.Y<44)&(c.X>-w)&(c.X<w+1)&c.a; c.rgb[m]=c.rgb[m]*.62+np.array((30,10,30))*.2
    blk=(18,10,16); ec=(150,235,215) if 'glow' in L['extra'] else (238,232,216)
    for ex,ww in((1.2,3),(7,2)):
        for x in range(ww+1): c.px(ex+x-.5,31.2,ec)
        c.px(ex+ww-1,31.2,(70,40,24) if 'glow' not in L['extra'] else (240,255,250)); c.px(ex+ww-1,32.2,blk)
        for x in range(ww+2): c.px(ex+x-1,32.3,blk); c.px(ex+x-1,35-(x==0)*-.8,np.array(L['beardc'] if L['hair'] is None else L['hair'])[1]); c.px(ex+x-.5,30,sk[1])
    c.line((6,31),(8.4,26.6),sk[4]);c.line((5.4,25.6),(8,25.4),sk[1])
    if L['beard']!='full': c.line((2,20.6-talk*.4),(8,20.6),sk[0]); 
    if talk: c.flat([(2.6,20.8),(7.6,20.8),(7,18.4),(3.4,18.4)],(60,14,20))
    if L['hair'] is not None:
        c.poly([(-w-1,42),(-2,44),(-4,37),(-w+5,35),(-w+3,24),(-w-2,26)],L['hair'],bias=-.04,folds=(1,.1,0))
        if L['hat']=='none': c.poly([(-w-1.5,36),(-w,46),(-3,51),(6,50),(w+.5,44),(w-.6,38),(5,42),(-3,42)],L['hair'],ny=.45,folds=(.8,.12,0))
        if 'bun' in L['extra']: c.ellipse((-w-2,46),5,4.6,L['hair'])
    bc=L['beardc']
    if L['beard']=='full': c.poly([(-7,28),(-2,25),(3,23.4),(9.4,23.6),(w,21),(8,13),(2,7),(-4,12)],bc,folds=(1.1,.16,0)); c.line((3,20),(7,20),(70,20,24) if talk else sk[0])
    elif L['beard']=='must': c.poly([(-1,23.4),(4,24.6),(9.8,23.6),(10.6,20),(8,21),(4,21.4),(0,20.6),(-2,18.4)],bc,bias=.06,folds=(1.3,.12,0))
    elif L['beard']=='goatee': c.poly([(1,19),(8,19),(7,11),(4,8),(2,12)],bc,folds=(1.2,.14,0)); c.line((1,23),(8,23),bc[1])
    elif L['beard']=='stubble':
        R=random.Random(3)
        for _ in range(46):
            x,y=R.uniform(-6,9),R.uniform(16,24); c.px(x,y,sk[1]) if y<22+abs(x)*.1 else None
    if 'scar' in L['extra']: c.line((1,34),(3,22),(222,130,110)); c.line((0,30),(3,31),(222,130,110))
    if 'patch' in L['extra']: c.poly([(0,34.5),(5,34.5),(4.6,29),(1,28.6)],ramp('#08060a','#141018','#241e2a')); c.line((0,34),(-w,39),blk); c.line((5,34),(w,39),blk)
    if 'glasses' in L['extra']:
        for ex in(2.4,8): 
            for t in range(20): a=t/20*6.283; c.px(ex+2.9*math.cos(a),31.4+2.6*math.sin(a),GOLD[3])
    if 'helm' in L['extra']:
        c.poly([(-w-1,41),(w,41),(w+1.4,30),(w,19),(4,13.5),(-5,16),(-w,24)],STEEL,cyl=.95); c.flat([(-1,33.4),(w+.6,33.4),(w+.6,30),(-1,30)],(8,6,12))
        for x in(1,2,7,8): c.px(x,31.6,(255,170,80))
        for x,y in((-6,36),(-6,24),(2,36)): c.ellipse((x,y),1.2,1.2,STEEL,bias=.2)
        for y in(25,22,19): c.line((3,y),(9,y),STEEL[0])
    if L['mask'] is not None:
        c.poly([(-w-.5,27),(0,28.4),(w+2.8,29),(w+1,20),(4,10),(-3,13),(-w,20)],L['mask'],folds=(.9,.15,0)); c.poly([(-w,26),(-w+1,20),(-19,13),(-21,19)],L['mask'],bias=-.1)
        for x,y in((-4,24),(1,21),(5,25),(7,20),(2,16)): c.px(x,y,(250,214,170)); c.px(x+1,y,(250,214,170))
    if L['neck'] is not None: c.poly([(-9,20),(0,18),(10,20.5),(11,15),(5,6),(0,10),(-9,14)],L['neck'],folds=(.9,.15,0))
    hx,hr=L['hat'],L['hatc']; bd=L['band'] if L['band'] is not None else LEATH
    if hx=='cowboy':
        c.poly([(-11,39),(11,40),(10.5,50),(7,58.6),(2.4,56),(-3,59.4),(-9,56),(-11,48)],hr,ny=.3,folds=(.4,.06,0)); c.line((1,56),(2.4,49),hr[0]); c.line((2,56),(3,50),hr[0])
        c.poly([(-11.6,39),(11.6,40),(11.2,44),(-11.4,43)],bd); c.poly([(-27,45),(-21,39.5),(-9,36.6),(8,36.8),(20,39.8),(27,44.6),(22,43.6),(10,40.6),(-10,40.4),(-22,44)],hr,bias=.06,ny=.5)
        if 'notch' in L['extra']: c.ellipse((7,50.5),1.6,1.6,ramp('#0a0610','#0a0610')); c.px(8,52,hr[4])
        if 'quill' in L['extra']: c.capsule((-8,42),(-19,61),.9,1.6,BONE)
    elif hx=='flat': c.poly([(-10.5,39),(10.5,39),(10.5,52),(-10.5,52)],hr,ny=.25); c.poly([(-10.8,39),(10.8,39),(10.8,43),(-10.8,43)],bd); c.poly([(-25,40.5),(-22,37.5),(22,37.5),(25,40.5),(22,41.6),(-22,41.6)],hr,bias=.08,ny=.5)
    elif hx=='bowler': c.ellipse((0,42),11.4,12.6,hr); c.poly([(-11.6,38),(11.6,38),(11.6,42.4),(-11.6,42.4)],bd); c.poly([(-17,42),(-14,37.4),(14,37.4),(17,42),(13,39.8),(-13,39.8)],hr,bias=.1,ny=.5)
    elif hx=='top': c.poly([(-10.6,39),(10.6,39),(11.6,63.5),(-11.6,63.5)],hr,cyl=.95); c.poly([(-10.8,39),(10.8,39),(11,46),(-11,46)],bd); c.poly([(-20,42),(-16,37),(16,37),(20,42),(15,40.4),(-15,40.4)],hr,bias=.1,ny=.5)
    elif hx=='veil':
        c.ellipse((-1,43),12,8.6,hr); c.poly([(-22,42),(-18,38),(18,38),(22,40.6),(12,41.6),(-12,42)],hr,bias=.1,ny=.5)
        for k in range(5): a=k*1.26; c.ellipse((6+3*math.cos(a),48+3*math.sin(a)),2.8,2.6,bd)
        for x in range(-10,13):
            for y in range(20,38):
                if (x+y)%3==0 or (x-y)%3==0: 
                    if (x*x/144+(y-30)**2/110)<1: c.px(x,y,hr[1])
    elif hx=='bonnet': c.poly([(-13,20),(-15,40),(-7,50),(6,50),(14,44),(11,39),(0,40),(-6,37),(-6,20)],hr,ny=.35,folds=(.6,.14,0))
    elif hx=='cap': c.ellipse((-1,42),11.6,9,hr); c.poly([(5,42.6),(18,39),(17,37),(3,38.6)],hr,bias=-.08)
    return c.finish(rim=L['rim'],rim_k=.5)
def eyes(look,mood=0):
    """Extreme close-up, 320x52: brim, brow, eyes, bridge of the nose."""
    L=dict(DEF);L.update(look); W,H=320,52; c=Canvas(W,H,160,26,light=(.3,.5,.7)); sk=L['skin'];hr=L['hatc']; c.dither=1.1
    R=random.Random(hash(str(sorted(look.keys())))%999)
    X,Y=c.X,c.Y; br=L['beardc'] if L['hair'] is None else L['hair']
    helm='helm' in L['extra']; base=STEEL if helm else sk
    sh=.60-.0000165*X*X-.012*np.maximum(Y-2,0)+.05*np.sin(X*.045+1)-.06*(np.abs(X)>105)
    sh+=.16*np.exp(-((X-4)/9)**2)*(Y<8)-.10*np.exp(-((X+14)/8)**2)*(Y<10)        # nose bridge
    for ex in(-52,52):
        sh-=.20*np.exp(-(((X-ex)/40)**2+((Y-1)/13)**2)); sh+=.10*np.exp(-(((X-ex)/36)**2+((Y+17)/6)**2))
        s=1 if ex>0 else -1
        for k in range(4): # crow's feet
            d=Y-(-2-k*3.5)-(X-ex)*s*(.08+.03*k)*-1; sh-=.13*((np.abs(d)<.9)&((X-ex)*s>30)&((X-ex)*s<50+k*3))
        sh-=.14*((np.abs(Y+11-((X-ex)/30)**2*3)<1)&(np.abs(X-ex)<28))
    c._put(np.ones((H,W),bool),sh,base,False)
    if helm: c.flat([(-120,10),(120,10),(120,-10),(-120,-10)],(8,6,12))
    nar=.55+.45*mood; ec=(160,240,222) if 'glow' in L['extra'] else (236,226,206)
    ir=ramp('#1a2c34','#3a6a78','#7ab0b8') if 'glow' not in L['extra'] else ramp('#2a7a6a','#7ae0c0','#e0fff0')
    for ex in(-52,52):
        if 'patch' in L['extra'] and ex<0:
            c.poly([(ex-34,15),(ex+32,15),(ex+24,-14),(ex-20,-16)],ramp('#0a080c','#16121a','#26202c')); c.poly([(ex+30,16),(ex+34,12),(160,26),(150,26)],ramp('#0a080c','#16121a','#26202c')); continue
        s=1 if ex>0 else -1; top=lambda u:6*nar*(1-u*u)+.9*u*s*-1; bot=lambda u:-4.6*(1-u*u)*nar
        u=(X-ex)/25; m=(np.abs(u)<1)&(Y-1<top(u))&(Y-1>bot(u)); c.rgb[m]=ec
        m2=m&(((X-ex-5)**2+(Y-1)**2)<44); c._put(m2,.5+(Y-1)*-.06,ir,False); c.rgb[m&(((X-ex-5)**2+(Y-1)**2)<9)]=(6,4,8); c.rgb[m&(((X-ex-3)**2+(Y-3)**2)<2.4)]=(255,255,250)
        lid=(np.abs(u)<1.06)&(np.abs(Y-1-top(u)-.8)<1.5); c.rgb[lid]=sk[0]*.35; m3=(np.abs(u)<1)&(np.abs(Y-1-bot(u)+.6)<.8); c.rgb[m3]=sk[0]*.8
        c.rgb[m&(Y-1>top(u)-2)]*=.55
        if not helm:
            b=(np.abs(X-ex)<35)&(np.abs(Y-(13.5+(X-ex)*s*.10-(((X-ex)/30)**2)*2))<(3.6-abs(0)-.0016*(X-ex)**2)); c._put(b,.42+.2*np.sin(X*1.3+Y*.9),br if 'veil'!=L['hat'] else dkb,False)
    if 'scar' in L['extra']:
        for k in range(40): c.ellipse((34+k*.35,20-k*1.05),1.5,1.2,ramp('#9a4a3a','#d88a72','#f0b098'),edge=False)
    if 'glasses' in L['extra']:
        for ex in(-52,52):
            d=np.hypot((X-ex)/1.35,Y); c.rgb[np.abs(d-25)<1.2]=GOLD[3]
    if L['mask'] is not None: c.poly([(-165,-16),(-60,-20),(0,-17),(60,-20),(165,-16),(165,-30),(-165,-30)],L['mask'],folds=(.08,.14,0))
    if L['hat']=='veil': m=(((X+Y).astype(int)%9==0)|((X-Y).astype(int)%9==0)); c.rgb[m]=c.rgb[m]*.35+np.array((34,26,44))*.65
    if L['hat']!='none':
        cur=20-(X/160)**2*9; m=Y>cur; c._put(m,.36+(Y-cur)*.03+.04*np.sin(X*.2),hr,False); c.rgb[(Y<=cur)&(Y>cur-7)]*=.42; c.rgb[(Y<=cur-7)&(Y>cur-12)]*=.7; c.rgb[np.abs(Y-cur)<.9]=np.array(L['rim'])*.8
    return c.finish(outline=None,inner=1)
dkb=autoramp('#2a1c20')
def holster(look):
    """Close-up of a gun hand hovering by the holster, 120x120 x3 fingers-twitch frames."""
    out=[]; L=dict(DEF);L.update(look); g=L['glove'] if L['glove'] is not None else L['skin']; sl=L['coatc'] if L['coat']!='shirt' else L['shirt']
    for f in range(3):
        c=Canvas(110,110,55,55); c.dither=.6
        c.poly([(-60,60),(-20,60),(-14,-60),(-60,-60)],L['pants'],bias=-.1,folds=(.15,.08,0)); c.poly([(-60,60),(-34,60),(-24,-60),(-60,-60)],sl,bias=-.12,folds=(.2,.1,0))
        c.poly([(-60,30),(60,22),(60,8),(-60,16)],LEATH,ny=.3)
        for x in range(-50,60,9): c.capsule((x,24-x*.06),(x,15-x*.06),2.6,2.2,GOLD)
        c.poly([(-20,18),(20,14),(16,-36),(8,-54),(-8,-54),(-16,-34)],LEATH,bias=.1,cyl=.9,folds=(.12,.05,0)); c.line((-15,10),(-11,-32),GOLD[2]); c.line((15,8),(12,-32),GOLD[1])
        c.poly([(-10,16),(10,14),(8,30),(-6,30)],STEEL,ny=.3); c.poly([(-4,28),(8,27),(0,48),(-14,58),(-22,52),(-12,40)],ramp('#2a0f0c','#5a2418','#8f4226','#bd6a3c','#e0a068'),folds=(.5,.08,0))
        y=3*(f==1)-2*(f==2); c.capsule((58,62),(34,44+y),15,11,sl); c.ellipse((24,38+y),12,10,g)
        for k in range(4): c.capsule((17+k*3.6,33-k*3+y),(4+k*3+(f*2 if k%2 else -f),24-k*6+y+f*1.5),3.5,2.7,g,bias=-.03*k)
        c.capsule((20,45+y),(6,42+y-f),3.8,3,g,bias=.06); out.append(c.finish(rim=L['rim'],outline=None))
    return out
