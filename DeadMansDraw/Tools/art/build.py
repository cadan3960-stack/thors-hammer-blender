"""Buildings and interiors: plank-by-plank facades with separate window-glow overlays for night."""
from raster import *
from env import noise2,quant,img
import math
from fonts import text_img
def planks(c,x,y,w,h,col,ph=6,seed=0,vert=False,wear=.5,miss=0):
    R=np.random.RandomState(seed); r=autoramp(col,6,.3,1.35); n=int(h/ph) if not vert else int(w/ph)
    for i in range(n+1):
        b=R.uniform(-.07,.07); a0=(y+i*ph) if not vert else (x+i*ph); a1=min(a0+ph,(y+h) if not vert else (x+w))
        if a1<=a0: continue
        if vert: m=(c.X>a0)&(c.X<a1)&(c.Y>y)&(c.Y<y+h); t=(c.X-a0)/ph; g=np.sin(c.Y*.35+i*9+np.sin(c.X*1.7+i))
        else: m=(c.Y>a0)&(c.Y<a1)&(c.X>x)&(c.X<x+w); t=(c.Y-a0)/ph; g=np.sin(c.X*.28+i*7+np.sin(c.Y*1.9+i))
        if miss and R.rand()<miss:
            j=R.uniform(x,x+w*.7) if not vert else R.uniform(y,y+h*.7); L=R.uniform(12,w*.5 if not vert else h*.5); q=c.X if not vert else c.Y; m&=~((q>j)&(q<j+L))
        v=.50+b+.05*g*wear-.20*(t<.2)+.10*(t>.78); c._put(m,v,r,False)
        for _ in range(int((w if not vert else h)/60)):
            p=R.uniform(0,1); 
            if vert: 
                yy=y+p*h; mm=m&(np.abs(c.Y-yy)<.6)
            else: xx=x+p*w; mm=m&(np.abs(c.X-xx)<.6)
            c.rgb[mm]*=.62
def rect(c,x,y,w,h,col,bias=0):
    r=col if isinstance(col,np.ndarray) else autoramp(col); m=(c.X>x)&(c.X<x+w)&(c.Y>y)&(c.Y<y+h); v=np.full_like(c.X,.5+bias); v+=.2*(c.Y>y+h-1.1)-.2*(c.Y<y+1)+.1*(c.X<x+1)-.1*(c.X>x+w-1.1); c._put(m,v,r,False)
def window(c,g,x,y,w,h,trim,broken=False,curtain=None):
    rect(c,x-2,y-2,w+4,h+4,trim,.06); rect(c,x,y,w,h,ramp('#10121e','#1a2034','#28344c','#3e5068')); 
    for k in range(3): c.line((x+2+k*3,y+h*.3),(x+5+k*3,y+h*.8),(66,84,108))
    if curtain: c.flat([(x,y),(x,y+h),(x+w*.34,y+h),(x+w*.16,y)],hexc(curtain)); c.flat([(x+w,y),(x+w,y+h),(x+w*.66,y+h),(x+w*.84,y)],hexc(curtain))
    if broken: c.flat([(x+2,y+3),(x+w*.5,y+h*.8),(x+w*.7,y+h*.3)],(5,5,10)); c.line((x-2,y+h*.3),(x+w+2,y+h*.7),hexc(trim)); c.line((x-2,y+h*.3-1),(x+w+2,y+h*.7-1),hexc(trim))
    else:
        rect(c,x+w/2-.9,y,1.8,h,trim); rect(c,x,y+h/2-.9,w,1.8,trim)
        if g is not None:
            m=(g.X>x)&(g.X<x+w)&(g.Y>y)&(g.Y<y+h)&~((np.abs(g.X-x-w/2)<.9)|(np.abs(g.Y-y-h/2)<.9)); g._put(m,.62+.3*(g.Y-y)/h,ramp('#7a3a10','#c06a1c','#f0a038','#ffd070'),False)
    rect(c,x-3,y-4,w+6,2.4,trim,.14)
def door(c,x,y,w,h,col,style='door'):
    rect(c,x-2.5,y,w+5,h+2.5,autoramp(col)*.7)
    if style=='bat':
        rect(c,x,y,w,h,ramp('#0a070c','#120c12','#1c1218'))
        for s in(0,1):
            q=x+s*w/2; c.poly([(q+.5,y+h*.22),(q+w/2-.5,y+h*.22),(q+w/2-.5,y+h*.66+(0 if s==0 else 4)*0),(q+w/4,y+h*.74),(q+.5,y+h*.66)],autoramp(col),cyl=.3)
            for k in range(4): c.line((q+3,y+h*.3+k*5),(q+w/2-3,y+h*.3+k*5),autoramp(col)[1])
    elif style=='hole': rect(c,x,y,w,h,ramp('#050408','#0a080e','#120e14')); c.poly([(x+w*.5,y),(x+w,y),(x+w,y+h*.9),(x+w*.7,y+h*.8)],autoramp(col),bias=-.1)
    else:
        planks(c,x,y,w,h,col,5,3,True); rect(c,x+2,y+h*.55,w-4,h*.34,autoramp(col)*.8,-.04); rect(c,x+2,y+4,w-4,h*.36,autoramp(col)*.8,-.04); c.px(x+w-4,y+h*.48,(240,200,90)); c.px(x+w-4,y+h*.48-1,(160,110,40))
def sign(c,x,y,text,size,bg,fg,w=None):
    t=text_img(text,'rye',size,hexc(fg)); W=w or t.width+12; h=t.height+6; planks(c,x-W/2,y,W,h,bg,5,9); 
    for a in(0,h-1.6): rect(c,x-W/2-1,y+a,W+2,1.8,autoramp(bg)*.6)
    for a in(0,W-1.6): rect(c,x-W/2-1+a,y,1.8,h,autoramp(bg)*.6)
    A=np.asarray(t); oy=int(c.h-(y+h/2+c.oy)-t.height/2); ox=int(x+c.ox-t.width/2); s=c.rgb[oy:oy+t.height,ox:ox+t.width]; m=A[...,3]>0; s2=c.rgb[oy+1:oy+1+t.height,ox:ox+t.width]; s2[m]*=.45; s[m]=A[m][:,:3]
def facade(w,wallh,top,col,trim,name=None,size=16,porch=True,floors=1,doorstyle='door',dx=.5,wins=(.2,.8),ruin=False,seed=1,signbg='#3a2018',signfg='#e8c88a',curtain=None,front='step',porchh=98,balcony=False):
    """Returns (image, glow). Origin is bottom-centre at street level."""
    P=18; H=int(wallh+top+40); c=Canvas(w+2*P,H,P,2); g=Canvas(w+2*P,H,P,2); miss=.22 if ruin else 0
    if ruin: planks(c,2,6,w-4,wallh-4,'#1a1418',6,seed)
    planks(c,0,6,w,wallh-6,col,6,seed,miss=miss,wear=1)
    if top:
        planks(c,-1,wallh,w+2,top*.72,col,6,seed+1,miss=miss*.7)
        if front=='step': planks(c,w*.2,wallh+top*.72,w*.6,top*.28,col,6,seed+2,miss=miss)
        elif front=='peak': c.poly([(-4,wallh+top*.70),(w+4,wallh+top*.70),(w/2,wallh+top+14)],autoramp(col),cyl=.3,folds=(1.0,.05,0))
        cy=wallh+top*.72; rect(c,-4,cy-2,w+8,4,trim,.1)
        for k in range(int(w/12)): rect(c,-1+k*12+2,cy-5,3,3.4,trim)
        if front=='step': rect(c,w*.2-3,wallh+top-2,w*.6+6,4,trim,.12)
    for a in(0,w-5): rect(c,a,6,5,wallh-6,trim,-.03)
    rect(c,-3,0,w+6,7,autoramp('#5a4234')); 
    for k in range(int(w/15)): c.line((k*15+4,0),(k*15+4,6),(40,26,26))
    dw=32; X=w*dx; door(c,X-dw/2,6,dw,66,trim if doorstyle!='bat' else '#8a5430',doorstyle if not ruin else 'hole')
    for q in wins: window(c,g,w*q-11,30,22,34,trim,ruin and (int(q*100)%3!=0),curtain)
    if floors==2:
        n=max(2,int(w/56))
        for k in range(n): window(c,g,w*(k+.5)/n-10,porchh+20,20,28,trim,ruin and k%2==0,curtain)
    if name: sign(c,w/2,wallh+ (top*.18 if top else -24),name,size,signbg,signfg)
    if porch:
        y=porchh; r=autoramp('#4a3230'); c.poly([(-10,y-3),(w+10,y-3),(w+3,y+10),(-3,y+10)],autoramp(col)*.82,cyl=.2,ny=.6,folds=(.5,.09,0)); rect(c,-11,y-5,w+22,3.4,trim,.08)
        m=(c.Y<y-5)&(c.Y>y-20)&(c.X>0)&(c.X<w)&c.a; c.rgb[m]*=.6; m=(c.Y<=y-20)&(c.Y>y-26)&(c.X>0)&(c.X<w)&c.a; c.rgb[m]*=.8
        n=max(2,round(w/66))
        for k in range(n+1):
            px=-7+k*(w+10)/n
            if ruin and k%3==1: continue
            rect(c,px,0,4.4,y-5,trim,.04); c.poly([(px-5,y-5),(px+9,y-5),(px+4.4,y-13),(px,y-13)],autoramp(trim)); rect(c,px-1,0,6.4,4,trim)
        if balcony:
            for k in range(int(w/8)+2): rect(c,-7+k*8,y+10,2,15,trim,.05)
            rect(c,-9,y+24,w+18,3,trim,.14)
    gl=g.finish(outline=None,inner=1); return c.finish(rim=(255,190,130),rim_k=.3),gl
def church(ruin):
    c=Canvas(180,240,90,2); g=Canvas(180,240,90,2); col='#8a8478' if ruin else '#c8bca0'; tr='#4a4440'
    planks(c,-60,4,120,92,col,6,4,miss=.16 if ruin else 0); c.poly([(-70,94),(70,94),(0,140)],autoramp('#4a4048'),cyl=.3,ny=.5,folds=(.5,.08,0)); planks(c,-17,90,34,70,col,6,5,miss=.1); c.poly([(-22,158),(22,158),(0,206)],autoramp('#3e363e'),ny=.4); rect(c,-1.4,200,3,26,'#6a5a48'); rect(c,-8,214,16,3,'#6a5a48')
    rect(c,-10,120,20,26,ramp('#06050a','#0e0c14','#16121c')); c.poly([(-6,122),(6,122),(4,136),(-4,136)],GOLDB,cyl=.9); door(c,-17,4,34,62,tr,'hole' if ruin else 'door'); c.poly([(-17,66),(17,66),(10,75),(0,79),(-10,75)],autoramp(tr))
    for x in(-48,30): window(c,g,x,30,18,42,tr,ruin and x<0)
    return c.finish(rim=(255,190,130),rim_k=.3),g.finish(outline=None,inner=1)
GOLDB=ramp('#3a2410','#6e4a1a','#a87c2e','#d8b050')
def stable():
    c=Canvas(290,190,145,2); g=Canvas(290,190,145,2); planks(c,-120,2,240,86,'#8a4a34',7,7,True); c.poly([(-134,84),(134,84),(96,126),(50,150),(-50,150),(-96,126)],autoramp('#5a3a34'),cyl=.25,ny=.4,folds=(.35,.09,0)); planks(c,-52,84,104,48,'#8a4a34',7,8,True)
    rect(c,-44,2,88,76,ramp('#0c080c','#160e12','#221618')); 
    for s in(-1,1): planks(c,s*66-22,2,44,76,'#a06040',7,9,True); c.line((s*66-20,4),(s*66+20,76),(60,30,26)); c.line((s*66+20,4),(s*66-20,76),(60,30,26))
    rect(c,-12,98,24,22,ramp('#0c080c','#160e12','#221618')); rect(c,-2,118,4,10,'#4a3228'); sign(c,0,82,'STABLE',12,'#3a2018','#e8c88a'); c.ellipse((-20,8),16,7,autoramp('#c89a4a')); c.ellipse((22,7),14,6,autoramp('#c89a4a'))
    return c.finish(rim=(255,190,130),rim_k=.3),g.finish(outline=None,inner=1)
def cabin(ruin=False):
    c=Canvas(190,150,95,2); g=Canvas(190,150,95,2)
    for k in range(12): c.capsule((-66,5+k*7),(66,5+k*7),3.8,3.8,autoramp('#6e4a34' if not ruin else '#5a5048'),bias=-.03*(k%2)); c.ellipse((-68,5+k*7),3.6,3.6,autoramp('#a07a50')); c.ellipse((68,5+k*7),3.6,3.6,autoramp('#a07a50'))
    c.poly([(-84,84),(84,84),(58,126),(-58,126)],autoramp('#4e3a38'),cyl=.3,ny=.5,folds=(.45,.1,0)); rect(c,34,112,16,28,autoramp('#6a6068')); door(c,-42,2,32,66,'#5a3a2a'); window(c,g,12,30,28,26,'#4a3024'); return c.finish(rim=(200,200,220),rim_k=.3),g.finish(outline=None,inner=1)
def tent(col):
    c=Canvas(110,70,55,2); c.poly([(-46,0),(-8,54),(8,54),(48,0)],autoramp(col),cyl=.6,folds=(.3,.1,0)); c.poly([(-16,0),(0,50),(14,0)],ramp('#0e090d','#1a1014','#2a1a1c')); c.poly([(-16,0),(0,50),(-4,0)],autoramp(col),bias=-.15); rect(c,-1,50,2,10,'#6a4a30'); return c.finish(rim=(255,190,130),rim_k=.3)
def room(w,h,wall,floor,wains,seed=1,stone=False):
    """Interior shell: back wall, wainscot, floorboards. Floor line is at y=40."""
    c=Canvas(w,h,0,0)
    if stone: 
        v=.45+noise2(h,w,seed,9,12)*.1-.2*(np.abs(noise2(h,w,seed+2,9,13))<.09); c._put(np.ones((h,w),bool),v,autoramp(wall,6),False)
    else: planks(c,0,40,w,h-40,wall,12,seed,True); planks(c,0,40,w,44,wains,9,seed+1,True); rect(c,0,83,w,4,autoramp(wains)*.8,.1)
    for k in range(0,w,160): rect(c,k,40,8,h-40,autoramp(wains)*.7,.02)
    rect(c,0,h-14,w,14,autoramp(wains)*.55); rect(c,0,h-20,w,5,autoramp(wains)*.8,.1)
    planks(c,0,0,w,40,floor,8,seed+3); m=c.Y<40; c.rgb[m]*=(.72+.28*(c.Y/40))[m][:,None]; rect(c,0,38,w,3,autoramp(floor),.2)
    sh=np.clip((c.Y-h*.45)/(h*.55),0,1); c.rgb*=(1-.5*sh)[...,None]; return c.finish(outline=None,inner=1)
def buildings():
    B={}; f=facade
    B['saloon']=f(250,174,40,'#8a5a3c','#4a2c24','SALOON',22,floors=2,doorstyle='bat',wins=(.14,.3,.7,.86),balcony=True,seed=2,curtain='#7a2a24')
    B['sheriff']=f(150,118,34,'#7a6a58','#3e3230','SHERIFF',15,dx=.3,wins=(.62,.85),seed=3)
    B['store']=f(190,120,46,'#7c8468','#3c3a30','GENERAL STORE',13,wins=(.16,.33,.67,.84),seed=4)
    B['gunsmith']=f(150,118,40,'#6a4a3e','#33201e','GUNSMITH',14,dx=.66,wins=(.18,.4),seed=5,signfg='#f0d070')
    B['hotel']=f(210,178,34,'#9a7a54','#5a3a30','HOTEL',20,floors=2,wins=(.15,.3,.7,.85),balcony=True,seed=6,curtain='#c8b898',signbg='#4a1e22')
    B['doctor']=f(130,116,32,'#a8a08a','#4e4a48','DOCTOR',13,dx=.7,wins=(.2,.42),seed=7,curtain='#e0d8c8',signbg='#e0d4b8',signfg='#5a1a1e')
    B['barber']=f(110,112,30,'#8a6a5a','#4a2e2c','BARBER',12,dx=.3,wins=(.7,),seed=8)
    B['bank']=f(170,126,44,'#8a7c74','#4a3e44','LAND OFFICE',13,wins=(.15,.32,.68,.85),seed=9,front='peak',signbg='#20242e',signfg='#e8d8a8')
    B['house1']=f(120,106,26,'#90705a','#4a3430',None,front='peak',wins=(.18,.82),seed=10,curtain='#b0a088')
    B['house2']=f(104,102,22,'#6e7a80','#3e3a40',None,front='peak',dx=.3,wins=(.7,),seed=11,curtain='#c0a890')
    B['house3']=f(130,108,0,'#a07a50','#4e3628',None,porch=True,wins=(.2,.8),seed=12)
    B['g_saloon']=f(230,172,36,'#5e5a58','#34302f','SALOON',20,floors=2,wins=(.14,.3,.7,.86),balcony=True,seed=13,ruin=True,signbg='#2a2426',signfg='#8a8070')
    B['g_store']=f(170,116,38,'#55595a','#302e30','MERCY GOODS',12,wins=(.18,.34,.68,.84),seed=14,ruin=True,signbg='#262326',signfg='#7a7468')
    B['g_house1']=f(120,104,24,'#645c56','#36302e',None,front='peak',wins=(.18,.82),seed=15,ruin=True)
    B['g_house2']=f(100,100,20,'#525a60','#2e2e32',None,front='peak',dx=.3,wins=(.7,),seed=16,ruin=True)
    B['g_hotel']=f(190,170,30,'#5c5660','#322e36','HOTEL',18,floors=2,wins=(.15,.3,.7,.85),seed=17,ruin=True,signbg='#241f26',signfg='#857a78')
    B['g_bank']=f(160,122,40,'#5e6064','#33333a','RECORDS',14,wins=(.15,.32,.68,.85),seed=18,ruin=True,front='peak',signbg='#22242a',signfg='#8a8a80')
    B['g_church']=church(True); B['church']=church(False); B['stable']=stable(); B['cabin']=cabin(); B['g_cabin']=cabin(True)
    return B
def rooms():
    return dict(room_saloon=room(960,330,'#6a3a30','#7a5030','#4a2420',1),room_sheriff=room(660,330,'#6a5e50','#6a4a34','#43342e',2),room_store=room(700,330,'#6e7258','#7a5636','#46402e',3),room_gunsmith=room(640,330,'#4e342c','#5e402e','#2e1c1a',4),
      room_hotel=room(700,330,'#7a4a50','#6e4630','#4a2a2c',5),room_doctor=room(600,330,'#8a8a7a','#6e5440','#565046',6),room_stable=room(760,330,'#6a4632','#7a6038','#462c22',7),room_cabin=room(600,330,'#5a4030','#5e4430','#3c2a22',8),
      room_ghost=room(760,330,'#4a4648','#46403c','#2c282a',9),room_bank=room(700,330,'#4e5460','#5a4236','#2e3038',10))
