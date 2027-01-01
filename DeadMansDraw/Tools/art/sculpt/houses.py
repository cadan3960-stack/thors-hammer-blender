"""Sculpted buildings. Each is real carpentry in three dimensions: plank walls, framed windows, porches with posts and braces,
balconies, shingles and raised signboards. Returns the facade plus a separate lamplight layer for the night."""
from things import *
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
PITCH=.13
def shingles(m,x0,x1,y0,z0,y1,z1,mat,row=6,wd=8,seed=1,miss=0):
    """A sloping roof from the eave (y0,z0) up to (y1,z1), covered in overlapping boards."""
    R=R_(seed); L=math.hypot(y1-y0,z1-z0); up=A_((0,(y1-y0)/L,(z1-z0)/L)); n=A_((0,-up[2],up[1])); n=n if n[2]>0 or n[1]>0 else -n; n=-n if n[1]<0 else n; rows=max(1,int(round(L/row))); m.part(); m.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),((x1-x0)/2,L/2,.8),W('#2c1e1e') ,((1,0,0),up,np.cross((1,0,0),up)),ro=.2)
    for j in range(rows):
        x=x0-R.uniform(0,wd*.5); base=A_((0,y0,z0))+up*(j+.5)*L/rows+n*(1.1)
        while x<x1:
            w=wd*R.uniform(.75,1.2); a,b=max(x,x0),min(x+w,x1)
            if b-a>1.5 and not(miss and R.rand()<miss): m.part(); tilt=nrm(up+n*-.10); m.box(base+A_(((a+b)/2,0,0))+n*R.uniform(-.15,.25),((b-a)/2-.14,L/rows*.62,.55),mat,((1,0,0),tilt,np.cross((1,0,0),tilt)),ro=.25)
            x+=w
def sash(m,x,y,w,h,z,trim,lit,broken=False,curtain=None,shutter=None,seed=1):
    """Window w x h with its lower-left corner at x,y."""
    cx,cy=x+w/2,y+h/2; m.part(); m.box((cx,cy,z+.2),(w/2,h/2,1.4),GLASS if not broken else BLACK); m.part(); m.box((cx,cy,z+.7),(w/2-.2,h/2-.2,1.2),lit) if lit else None
    if curtain and not broken:
        for s in(-1,1): m.part(); m.cloth((cx+s*w*.33,y+h-1,z+1.7),(cx+s*w*.40,y+1,z+1.7),curtain,(1,0,0),(w*.20,.8),(w*.13,.8),th=.3,amp=.5,n=7,ph=s,solid=1)
    m.part()
    for e in(-1,1): m.box((cx+e*(w/2+1.2),cy,z+2),(h/2+2.6,1.7,1.5),trim,VX,ro=.3)
    m.part(); m.box((cx,y+h+1.8,z+2.4),(w/2+4.2,1.9,2.1),trim,ro=.3); m.box((cx,y+h+4,z+2.6),(w/2+5.2,.8,2.9),trim,ro=.3); m.part(); m.box((cx,y-1.9,z+2.9),(w/2+4.6,1.5,3.2),trim,ro=.35)
    if not broken: m.part(); m.box((cx,cy,z+1.9),(h/2,.75,.7),trim,VX); m.box((cx,cy,z+2.1),(w/2,.95,.8),trim)
    else:
        R=R_(seed); m.part(); [m.poly((cx+R.uniform(-.3,.3)*w,y+(0 if k%2 else h),z+1.5),[(-3,0),(3,0),(R.uniform(-2,2),(7 if k%2 else -7))],.3,GLASS) for k in range(4)]; d=W(OLD)
        for a,b in((.25,.5),(.72,.55)) if R.rand()<.7 else ((.45,.7),): m.part(); plank(m,(x-4,y+h*a,z+4.2),(x+w+4,y+h*b,z+4.2),4.6,1.4,d); nails(m,[(x-2.5,y+h*a,z+5),(x+w+2.5,y+h*b,z+5)])
    if shutter and not broken:
        for e in(-1,1):
            sx=cx+e*(w/2+6.6); m.part(); m.box((sx,cy,z+1.6),(3.9,h/2+1,1),shutter,ro=.3); [m.box((sx,y+2+k*(h-2)/8,z+2.7),(2.8,.9,.5),shutter,((1,0,0),(0,.8,-.6),(0,.6,.8)),ro=.15) for k in range(8)]
def door_(m,x,y,w,h,z,mat,trim,style,lit=None):
    m.part(); m.box((x,y+h/2,z+.1),(w/2,h/2,1.4),BLACK); m.part(); [m.box((x+e*(w/2+1.8),y+h/2+1,z+2),(h/2+2,2.1,2),trim,VX,ro=.35) for e in(-1,1)]; m.part(); m.box((x,y+h+2.6,z+2.4),(w/2+5.4,2.4,2.6),trim,ro=.35)
    if style=='bat':
        if lit: m.part(); m.box((x,y+h/2,z+.5),(w/2-.4,h/2-.4,1.2),lit)
        for s in(-1,1):
            m.part(); cx=x+s*w*.245; m.poly((cx,y+h*.50,z+4),[(-w*.215,-h*.26),(w*.215,-h*.26),(w*.215,h*.20+(h*.07 if s<0 else 0)),(0,h*.235),(-w*.215,h*.20+(h*.07 if s>0 else 0))],1.2,mat,ro=.3)
            for k in range(6): m.box((cx,y+h*.30+k*h*.072,z+5.4),(w*.155,h*.022,.5),mat,((1,0,0),(0,.8,-.6),(0,.6,.8)),ro=.15)
            m.ball((x+s*2.6,y+h*.5,z+5.6),1,BRASS)
    elif style=='hole':
        m.part(); R=R_(3); q=(nrm((.94,.05,.34)),A_((0,1,0)),nrm((-.34,0,.94))); m.box((x+w*.30,y+h*.44,z+3),(w*.26,h*.43,1.1),mat,q,ro=.3); plank(m,(x-w*.55,y+h*.7,z+5),(x+w*.55,y+h*.52,z+5),5,1.5,W(OLD))
    else:
        m.part(); m.box((x,y+h/2,z+1.7),(w/2-.4,h/2-.4,1.0),mat); d=mat
        for yy,hh in((h*.25,h*.17),(h*.70,h*.20)):
            for e in(-1,1): m.part(); m.box((x+e*w*.235,y+yy,z+2.7),(w*.17,hh,.7),d,ro=.4); m.part(); m.box((x+e*w*.235,y+yy,z+3.1),(w*.12,hh-1.6,.6),d,ro=.4)
        if lit: m.part(); m.box((x,y+h*.72,z+3.4),(w*.30,h*.17,.5),lit); m.part(); m.box((x,y+h*.72,z+3.8),(h*.17,.6,.5),trim,VX); m.box((x,y+h*.72,z+3.8),(w*.3,.6,.5),trim)
        m.part(); m.ball((x+w*.36,y+h*.46,z+4),1.25,BRASS); m.box((x+w*.36,y+h*.46,z+3),(1.1,2.2,.5),BRASS)
def signboard(m,x,y,w,h,z,bg,fr,tilt=0):
    m.part(); R=(A_((math.cos(tilt),math.sin(tilt),0)),A_((-math.sin(tilt),math.cos(tilt),0)),A_((0,0,1))); n=max(2,int(h/8))
    for k in range(n): m.box(A_((x,y,z))+R[1]*(-h/2+(k+.5)*h/n),(w/2,h/n/2-.1,1.2),bg,R,ro=.25)
    m.part()
    for e in(-1,1): m.box(A_((x,y,z+.8))+R[1]*e*(h/2+.6),(w/2+2,1.3,1.7),fr,R,ro=.35)
    for e in(-1,1): m.box(A_((x,y,z+.8))+R[0]*e*(w/2+.6),(1.3,h/2+1.6,1.7),fr,R,ro=.35)
    [m.ball(A_((x,y,z+2.4))+R[0]*a*(w/2+.6)+R[1]*b*(h/2+.6),.9,BRASS) for a in(-1,1) for b in(-1,1)]
def lamp_bracket(m,x,y,z): m.part(); m.limb((x,y+20,z),(x,y+21,z+8),.7,.6,SOOT); m.limb((x,y+21,z+8),(x,y+18,z+8),.35,.35,SOOT); lantern_(m,(x,y,z+8),.95)
LIT=Mat(np.array([(120,58,20.),(190,104,34),(240,164,62),(255,208,112)]),contrast=1,rim=0)
def facade(w,wallh,top,col,trim,name=None,size=16,floors=1,style='door',dx=.5,wins=(.2,.8),ruin=False,seed=1,signbg='#3a2018',signfg='#e8c88a',curtain=None,shutter=None,front='step',porch=True,balcony=False,roofc='#5b3a34',extra=()):
    m=Model(); R=R_(seed); D_=30; PZ=D_; wm=W(col,var=.2); tm=W(trim,light=1.9); dk=W(WD2); cu=M(curtain,'cloth',.3) if curtain else None; sh=W(shutter,light=1.8) if shutter else None; miss=.17 if ruin else 0; lit=None; X0,X1=-w/2,w/2; BY=8
    porch_top=108+PZ*math.sin(PITCH)*.0
    # inner dark behind gaps, then the wall
    m.part(); m.box((0,(wallh+6)/2,-3),(w/2-3,(wallh-6)/2,1),W('#1c1414') if ruin else dk); wall(m,X0,X1,BY,wallh,0,wm,6.4,seed,miss=miss,t=1.4)
    for x in(X0+1,X1-1): m.part(); m.box((x,(BY+wallh)/2,1),((wallh-BY)/2,3.2,2.8),tm,VX,ro=.5)
    yT=wallh
    if top:
        b=top*.70 if front=='step' else top*.62; m.part(); wall(m,X0-1,X1+1,wallh+3,wallh+b,1,wm,6.4,seed+1,miss=miss*.8,t=1.4); m.part(); m.box((0,wallh+b/2,-2),(w/2-1,b/2,1),dk)
        m.part(); m.box((0,wallh+1,3),(w/2+4,2.2,4),tm,ro=.6); m.box((0,wallh+b+1.4,3),(w/2+6,2,5.6),tm,ro=.6); m.part(); m.box((0,wallh+b+4,3),(w/2+7.4,1,7),tm,ro=.4)
        n=int(w/15); [(m.part(),m.poly((X0+4+k*(w-8)/n,wallh+b-2.4,5),[(-1.5,1.8),(1.5,1.8),(1.5,-2),(0,-4.4),(-1.5,-2)],2.6,tm,ro=.3)) for k in range(n+1)]
        if front=='step': wall(m,-w*.31,w*.31,wallh+b+5,wallh+top+6,1,wm,6,seed+2,miss=miss,t=1.4); m.part(); m.box((0,wallh+top+7.4,3),(w*.31+4,1.8,4.6),tm,ro=.5); m.box((0,wallh+top+9.8,3),(w*.31+5.4,.9,6),tm,ro=.4); [(m.part(),m.box((s*w*.31,wallh+(b+top)/2+5,2),((top-b)/2+1,2.4,2.4),tm,VX,ro=.4),m.ball((s*(w*.31),wallh+top+13,3),2.6,tm)) for s in(-1,1)]
        elif front=='peak':
            H=w*.20; 
            for k in range(int(H/6)+1): hw=(w/2-2)*(1-(k+.3)/(H/6+.6)); wall(m,-hw,hw,wallh+b+4+k*6,wallh+b+10+k*6,0,wm,6,seed+5+k,miss=miss) if hw>6 else None
            for s in(-1,1): m.part(); plank(m,(s*(w/2+7),wallh+b+2,4),(0,wallh+b+H+10,4),5,7,tm); [(m.part(),m.box((s*((w/2+5)*(1-j/9)),wallh+b+5+(H+6)*j/9,-3),(5.5,.9,10),W(roofc,var=.3),rotz(-s*math.atan2(H+8,w/2+7)),ro=.3)) for j in range(9)]
            m.part(); m.tube((0,wallh+b+H*.42,2),5.4,5.4,1.4,tm,((1,0,0),(0,0,1),(0,-1,0))); m.tube((0,wallh+b+H*.42,3),3.8,3.8,1.2,GLASS if not ruin else BLACK,((1,0,0),(0,0,1),(0,-1,0)))
    else: shingles(m,X0-7,X1+7,wallh-4,8,wallh+24,-22,W(roofc,var=.3),6.5,9,seed,.12 if ruin else 0)
    # boardwalk
    for k in range(int((w+16)/8)): m.part(); m.box((X0-4+k*8+(w+8-int((w+16)/8)*8)/2+4,6.6,PZ/2),(3.85,1.2,PZ/2+1.5),W('#7b5638',var=.3),ro=.3)
    m.part(); m.box((0,2.9,PZ),(w/2+8,2.6,1.6),dk,ro=.3); dxx=X0+w*dx; m.part(); m.box((dxx,2,PZ+4.5),(21,1.8,4),W('#7b5638'),ro=.4)
    door_(m,dxx,BY,34 if style=='bat' else 31,68,1,W('#8d4f2c' if style=='bat' else trim,light=2),tm,style if not ruin else 'hole',GLASS if style=='door' and not ruin else None)
    for i,q in enumerate(wins): sash(m,X0+w*q-11.5,31,23,35,1.2,tm,lit,ruin and (int(q*100)%3!=0),cu,None,seed+i)
    if floors==2:
        n=max(2,int(w/56)); [sash(m,X0+w*(k+.5)/n-10.5,130 if balcony else 128,21,31,1.2,tm,lit,ruin and k%2==0,cu,sh,seed+k+9) for k in range(n)]
    if porch:
        fy=103; # porch roof front edge: top of fascia sits at the height the game treats as solid
        n=max(2,round(w/62)); xs=[X0-3+k*(w+6)/n for k in range(n+1)]; xs=sorted({round(x if abs(x-dxx)>25 else dxx+(25.5 if x>dxx else -25.5),1) for x in xs}|({round(dxx+25.5,1)} if any(abs(x-dxx)<2 for x in xs) else set())); n=len(xs)-1
        for k,x in enumerate(xs):
            if ruin and k%4==1: m.part(); m.limb((x,7,PZ-3),(x+3,38,PZ-3),2.4,1.6,tm); continue
            m.part(); m.box((x,(8+fy)/2,PZ-3),((fy-8)/2,2.5,2.5),tm,VX,ro=.5); m.part(); m.box((x,11,PZ-3),(3.6,3,3.6),tm,ro=.4); m.box((x,fy-7,PZ-3),(3.5,1.4,3.5),tm,ro=.3)
            for s in(-1,1):
                if (k==0 and s<0) or (k==n and s>0): continue
                m.part(); m.limb((x+s*2,fy-17,PZ-3),(x+s*13,fy-4,PZ-3),1.8,1.8,tm); m.ball((x+s*5.4,fy-8.4,PZ-3),(1.7,1.7,1.2),tm)
        m.part(); m.box((0,fy-1.5,PZ-3),(w/2+8,2.6,2.4),tm,ro=.4)
        if balcony:
            for k in range(int((w+20)/8)): m.part(); m.box((X0-6+k*8,fy+3,PZ/2),(3.85,1.3,PZ/2+2),W('#7b5638',var=.3),ro=.3)
            m.part(); m.box((0,fy+1.6,PZ+1.6),(w/2+11,2.6,1.3),tm,ro=.4); ry=fy+21
            m.part(); m.box((0,ry,PZ-1),(w/2+10,1.4,2),tm,ro=.5); m.box((0,fy+8,PZ-1),(w/2+9,1,1.2),tm,ro=.3)
            for k in range(int((w+14)/7)): x=X0-5+k*7; m.part() if k%3==0 else None; (None if ruin and R.rand()<.25 else (m.rod((x,fy+5,PZ-1),(x,fy+12,PZ-1),.8,1.25,tm),m.rod((x,fy+12,PZ-1),(x,ry,PZ-1),1.25,.8,tm)))
            for x in xs: m.part(); m.box((x,fy+13,PZ-1),(10.5,2.1,2.1),tm,VX,ro=.4); m.ball((x,ry+4,PZ-1),2.5,tm)
        else: shingles(m,X0-9,X1+9,fy+.5,PZ+3,fy+17,1,W(roofc,var=.3),6,8.5,seed+3,.14 if ruin else 0); m.part(); m.box((0,fy+.4,PZ+3.6),(w/2+10,1.7,1),tm,ro=.3)
        if not ruin: [lamp_bracket(m,dxx+s*25,58,1) for s in(-1,1)]
    txt=None
    if name:
        from fonts import text_img
        f=size*2; t=text_img(name,'rye',int(f),(255,255,255)); tw=t.width/SC.PPU+12; th=t.height/SC.PPU*.92+5; sy=wallh+(top*.36 if top else -26); tl=-.035 if ruin else 0
        if front=='peak': sy=wallh+top*.30
        signboard(m,0,sy,tw,th,6.5,W(signbg),tm,tl); txt=(t,0,sy,8,signfg,tl)
    if 'barrels' in extra: pass
    return m,w+34,wallh+top+64+(w*.2 if front=='peak' else 0),(w+34)/2,8,txt
def church(ruin):
    m=Model(); wm=W('#8b8578' if ruin else '#cfc3a6',var=.2,light=1.5); tm=W('#4c4542'); rf=W('#4e434c',var=.3); ms=.14 if ruin else 0; cu=None
    m.part(); m.box((0,50,-4),(58,46,1),W('#1c1414')); wall(m,-60,60,5,94,0,wm,6.2,3,miss=ms); [(m.part(),m.box((x,50,1),(45,3,2.6),tm,VX,ro=.5)) for x in(-60,60)]
    for k in range(8): hw=58*(1-k/8.2); wall(m,-hw,hw,94+k*6,100+k*6,0,wm,6,9+k,miss=ms)
    for s in(-1,1): m.part(); plank(m,(s*72,86,5),(0,150,5),5,8,tm); [(m.part(),m.box((s*70*(1-j/10),90+j*6,-4),(6,.9,11),rf,rotz(-s*.72),ro=.3)) for j in range(10)]
    wall(m,-19,19,92,168,8,wm,6.2,5,miss=ms*.6); [(m.part(),m.box((x,130,9),(39,2.4,2.4),tm,VX,ro=.4)) for x in(-19,19)]; m.part(); m.box((0,169,9),(23,2.2,6),tm,ro=.5); m.part(); m.box((0,122,8.6),(23,1.6,4),tm)
    m.part(); m.tube((0,145,8.6),10,10,2,BLACK,((1,0,0),(0,0,1),(0,-1,0))); m.box((0,138,8.6),(10,8,2),BLACK); m.part(); [m.box((x,140,10),(10,1.4,1.6),tm,VX) for x in(-11,11)]; m.arc((0,146,10.4),11,1.3,1.6,tm); m.box((0,129,10.6),(13.5,1.5,2.6),tm); m.part(); m.tube((0,140,11),(6.4,4),(3,2.4),5,BRASS,ro=.5); m.tube((0,135,11),7,6.4,1,BRASS); m.ball((0,133,11.6),1.5,IRON)
    for j in range(9): hw=24*(1-j/9.4); m.part(); [m.box((x,172+j*4.6,9+(8-j)*.5),(2.6,3,1),rf,((1,0,0),(0,.94,-.34),(0,.34,.94)),ro=.3) for x in np.arange(-hw,hw+.1,5.2)]
    w=W('#7a6a54'); m.part(); m.box((0,222,9),(13,1.4,1.4),w,VX if not ruin else ((math.sin(.12),math.cos(.12),0),(-math.cos(.12),math.sin(.12),0),(0,0,1))); m.box((0 if not ruin else 1,226,9),(7.4,1.4,1.4),w,I3 if not ruin else rotz(-.3))
    door_(m,0,5,36,62,1,W('#5f4030'),tm,'hole' if ruin else 'door'); m.part(); m.poly((0,76,2.6),[(-21,-5),(21,-5),(14,5),(0,11),(-14,5)],1.6,tm,ro=.3)
    for x in(-42,42): 
        sash(m,x-9,30,18,40,1,tm,None,ruin and x<0,None,None,4); m.part(); m.poly((x,77,3),[(-12,-3),(12,-3),(0,10)],1.8,tm,ro=.3)
        if not ruin:
            for k in range(12): m.part(); m.box((x-6+(k%3)*6,34+(k//3)*10,2.4),(2.7,4.6,.5),M(('#a83a3a','#3a6a9a','#c89a3a','#4a8a5a')[(k*5)%4],'metal',0,.9,light=2))
    for k in range(3): m.part(); m.box((0,1.5+k*1.7,16-k*5),(30-k*2,1.5,5),stone('#857c80',bump=.3),ro=.5)
    return m,178,246,89,5,None
def stable(ruin=False):
    m=Model(); wm=W('#8c4630',var=.25); tm=W('#c9b08a',light=1.5); rf=W('#5d4038',var=.3); dk=W(WD2); m.part(); m.box((0,44,-5),(116,42,1),W('#2a1a16')); wall(m,-120,-44,3,88,0,wm,7.6,3,vert=True); wall(m,44,120,3,88,0,wm,7.6,4,vert=True); wall(m,-60,60,80,142,0,wm,7.6,5,vert=True)
    m.part(); m.box((0,40,-26),(46,40,2),W('#241814')); [(m.part(),m.box((x,30,-20),(28,2,2),dk,VX),m.box((0,20,-20),(44,1.6,1.4),dk)) for x in(-20,20)]; m.part(); [m.ball((R_(k).uniform(-38,38),3,-12+k),(11,4.4,8),HAY) for k in range(7)]
    for x in(-120,-45,45,120): m.part(); m.box((x,45,1.6),(44,3.2,2.4),tm,VX,ro=.5)
    m.part(); m.box((0,82,2),(48,3,2.6),tm,ro=.5); m.part(); m.box((0,150,-3.2),(13,10.5,.6),W('#3a2018'),ro=.2)
    # gambrel roof edges
    prof=[(-136,82),(-98,126),(-52,152),(0,164),(52,152),(98,126),(136,82)]
    for (a,b),(c,d) in zip(prof,prof[1:]):
        m.part(); plank(m,(a,b,5),(c,d,5),6,8,tm); an=math.atan2(d-b,c-a); L=math.hypot(c-a,d-b); 
        for j in range(int(L/7)): t=(j+.5)/int(L/7); m.part(); m.box((a+(c-a)*t,b+(d-b)*t+4,-4),(4.2,.9,13),rf,rotz(an+.05),ro=.3)
    for (a,b),(c,d) in zip(prof[:3],prof[1:4]):
        for s in(1,-1):
            for k in range(int(abs(c-a)/7.6)): x=a+(k+.5)*7.6; yy=b+(d-b)*(x-a)/(c-a); m.part(); lo=86 if abs(x)>58 else 140; m.box((s*x,(lo+yy)/2,-.5),((yy-lo)/2+.5,3.6,1.3),wm,VX,ro=.3) if yy>90 and (abs(x)>58 or yy>142) else None
    for s in(-1,1): # open doors with cross braces
        m.part(); cx=s*69; 
        for k in range(6): m.part(); m.box((cx-20+k*8,41,7),(37,3.8,1),wm,VX,ro=.3)
        m.part(); [m.box((cx,y,8.6),(23.5,2.4,1),tm,ro=.3) for y in(6,41,76)]; [m.box((cx+e*22,41,8.6),(37,2.2,1),tm,VX,ro=.3) for e in(-1,1)]; m.part(); plank(m,(cx-20,8,8.8),(cx+20,39,8.8),4,1.4,tm); plank(m,(cx-20,74,8.8),(cx+20,43,8.8),4,1.4,tm)
    m.part(); m.box((0,122,1.4),(14,12,1.4),BLACK); [m.box((x,122,3),(13.5,2,1.6),tm,VX,ro=.3) for x in(-15,15)]; [m.box((0,y,3),(17,2,1.6),tm,ro=.3) for y in(109,135)]; m.part(); [m.ball((R_(k+9).uniform(-9,9),113+R_(k).uniform(0,4),3),(5,3.4,2.6),HAY) for k in range(4)]; m.part(); m.box((0,150,12),(2,2,14),dk); m.limb((0,149,24),(0,132,24),.5,.5,ROPE); m.arc((0,129,24),2.6,.7,2.2,IRON,((1,0,0),(0,-1,0),(0,0,-1)))
    for p in((-26,9,14),(28,9,12)): m.part(); m.box(p,(15,9,9),HAY,ro=2); [m.box((p[0]+e*7,p[1],p[2]),(.7,9.3,9.4),ROPE) for e in(-1,1)]
    from fonts import text_img
    t=text_img('STABLE','rye',26,(255,255,255)); signboard(m,0,95,t.width/2+12,17,5,W('#3a2018'),tm); m.part(); m.arc((48,96,5),4,1.1,2.4,STEEL,((1,0,0),(0,-1,0),(0,0,-1))); m.arc((-48,96,5),4,1.1,2.4,STEEL,((1,0,0),(0,-1,0),(0,0,-1))); return m,292,182,146,5,(t,0,95,7,'#e8c88a',0)
def cabin(ruin=False):
    m=Model(); lg=M('#74492f' if not ruin else '#5f554e','wood',.5,var=.25); en=W('#b58a58' if not ruin else '#857a6c'); rf=W('#54413c' if not ruin else '#47434a',var=.3); tm=W('#4e3322'); st=stone('#857c80')
    for k in range(11): y=5.4+k*7.6; m.part(); m.limb((-66-(k%2)*3,y,0),(66+(k%2)*3,y,0),4.0,4.0,lg); [(m.part(),m.rod((s*(66+(k%2)*3),y,-1),(s*(66+(k%2)*3),y,7),3.9,3.9,lg),m.rod((s*(66+(k%2)*3),y,7),(s*(66+(k%2)*3),y,7.8),3.4,3.2,en)) for s in(-1,1)]; m.limb((-66,y+3.8,1),(66,y+3.8,1),.9,.9,M('#a89880','plaster',.3))
    shingles(m,-82,82,80,18,124,-26,rf,7.5,10,4,.12 if ruin else .0); m.part(); m.box((0,79,19),(84,2,1.6),tm); m.part()
    for j in range(8):
        for i in range(3): m.part(); m.box((36+i*7+(j%2)*2,98+j*5.6,-8),(3.5,2.5,8),st,ro=.9)
    m.part(); m.box((45,143,-8),(14,2,10),st,ro=.8); m.part(); m.box((-26,38,2),(18,36,4),lg,op=1) if 0 else None; door_(m,-26,2,31,66,4,W('#6a432c'),tm,'door' if not ruin else 'hole'); sash(m,14,30,27,25,4,tm,None,ruin,M('#a8543c','cloth',.3),None if ruin else W('#4f6a58'),3)
    if not ruin: lamp_bracket(m,-3,50,4)
    R=R_(3); m.part(); [m.box((-26,1,9),(20,1.3,6),W('#7b5638'),ro=.3)]; [(m.part(),m.rod((52+i*6.2-(j%2)*3,4+j*5,6),(52+i*6.2-(j%2)*3,4+j*5,15),2.9,2.9,lg),m.rod((52+i*6.2-(j%2)*3,4+j*5,15),(52+i*6.2-(j%2)*3,4+j*5,15.6),2.4,2.3,en)) for j in range(4) for i in range(4-j//2)]
    m.part(); m.ball((-46,54,7),(5,4,2.6),M('#d8c8a0','wood',.1)); [(m.limb((-46+s*3,57,7),(-46+s*10,66,8),.9,.6,BN_),m.limb((-46+s*7,62,8),(-46+s*5,69,8),.6,.3,BN_),m.limb((-46+s*10,66,8),(-46+s*12,73,8),.6,.3,BN_)) for s in(-1,1)]; return m,192,156,96,6,None
B={
 'saloon':dict(w=250,wallh=184,top=44,col='#8c5636',trim='#5a3222',name='SALOON',size=22,floors=2,style='bat',wins=(.13,.30,.70,.87),balcony=True,seed=2,curtain='#8a2a22',shutter='#3f5a4a'),
 'sheriff':dict(w=150,wallh=124,top=36,col='#7e6c58',trim='#4a3830',name='SHERIFF',size=14,dx=.3,wins=(.62,.85),seed=3),
 'store':dict(w=190,wallh=124,top=46,col='#75805f',trim='#4c4630',name='GENERAL STORE',size=12,wins=(.14,.31,.69,.86),seed=4,roofc='#6a4636'),
 'gunsmith':dict(w=150,wallh=124,top=42,col='#6c4636',trim='#3c2420',name='GUNSMITH',size=13,dx=.66,wins=(.16,.38),seed=5,signfg='#f0d070'),
 'hotel':dict(w=210,wallh=184,top=38,col='#a07e52',trim='#6a4232',name='HOTEL',size=20,floors=2,wins=(.14,.30,.70,.86),balcony=True,seed=6,curtain='#d8c8a4',signbg='#4a1e22',shutter='#7a3a30'),
 'doctor':dict(w=130,wallh=122,top=34,col='#ada58c',trim='#585250',name='DOCTOR',size=12,dx=.7,wins=(.18,.42),seed=7,curtain='#e6dece',signbg='#dccfae',signfg='#6a1a1e'),
 'barber':dict(w=110,wallh=118,top=32,col='#8c6a58',trim='#563432',name='BARBER',size=11,dx=.3,wins=(.72,),seed=8),
 'bank':dict(w=170,wallh=130,top=44,col='#877c76',trim='#504450',name='LAND OFFICE',size=12,wins=(.14,.31,.69,.86),seed=9,front='peak',signbg='#20242e',signfg='#e8d8a8',roofc='#454050'),
 'house1':dict(w=120,wallh=112,top=18,col='#94705a',trim='#543a32',front='peak',wins=(.17,.83),seed=10,curtain='#b8a890'),
 'house2':dict(w=104,wallh=110,top=18,col='#6c7a82',trim='#464450',front='peak',dx=.3,wins=(.72,),seed=11,curtain='#c8b098'),
 'house3':dict(w=130,wallh=122,top=0,col='#a27a4c',trim='#5c402c',wins=(.19,.81),seed=12,curtain='#8a4a3a'),
 'g_saloon':dict(w=230,wallh=182,top=40,col='#625c58',trim='#3f3836',name='SALOON',size=20,floors=2,wins=(.13,.30,.70,.87),balcony=True,seed=13,ruin=True,signbg='#2a2426',signfg='#8a8070',roofc='#3e383e'),
 'g_store':dict(w=170,wallh=122,top=40,col='#585c5c',trim='#3a3838',name='MERCY GOODS',size=11,wins=(.16,.33,.69,.86),seed=14,ruin=True,signbg='#262326',signfg='#7a7468',roofc='#3e383e'),
 'g_house1':dict(w=120,wallh=110,top=18,col='#665e58',trim='#403836',front='peak',wins=(.17,.83),seed=15,ruin=True,roofc='#3a363e'),
 'g_house2':dict(w=100,wallh=108,top=16,col='#545c62',trim='#383840',front='peak',dx=.3,wins=(.72,),seed=16,ruin=True,roofc='#3a363e'),
 'g_hotel':dict(w=190,wallh=180,top=36,col='#5e5862',trim='#3c3840',name='HOTEL',size=18,floors=2,wins=(.14,.30,.70,.86),seed=17,ruin=True,signbg='#241f26',signfg='#857a78',roofc='#3a363e'),
 'g_bank':dict(w=160,wallh=128,top=42,col='#60626a',trim='#3e3e48',name='RECORDS',size=13,wins=(.14,.31,.69,.86),seed=18,ruin=True,front='peak',signbg='#22242a',signfg='#8a8a80',roofc='#34343e')}
def build_(n):
    if n in B: return facade(**B[n])
    return dict(g_church=lambda:church(True),church=lambda:church(False),stable=stable,cabin=cabin,g_cabin=lambda:cabin(True))[n]()
NAMES=list(B)+['g_church','church','stable','cabin','g_cabin']
def render(n,ss=2):
    m,w,h,ox,oy,txt=build_(n); gh=n.startswith('g_'); im,I=bake(m,w,h,ox,oy,pitch=PITCH,ss=ss,ids=True,rim=(180,196,216) if gh else (255,176,104),amb=.16,key=.58,fill=.10,rimk=.8); k=SC.PPU; H=im.height; a=np.array(im)
    sy=lambda y,z:H-(oy+y*math.cos(PITCH)-z*math.sin(PITCH))*k
    if txt: # carved, painted letters
        t,tx,ty,tz,fg,tl=txt; t=t.rotate(math.degrees(tl),expand=True,resample=0) if tl else t; T=np.asarray(t)[...,3]>0; X=int(round((ox+tx)*k-t.width/2)); Y=int(round(sy(ty,tz)-t.height/2)); f=rgb(fg); sub=a[Y:Y+t.height+1,X:X+t.width+1]; S_=np.zeros(sub.shape[:2],bool); S_[1:1+T.shape[0],1:1+T.shape[1]]=T[:S_.shape[0]-1,:S_.shape[1]-1]; lum=sub[...,:3].mean(-1,keepdims=True)/70; sub[S_,:3]=sub[S_,:3]*.35; T2=np.zeros_like(S_); T2[:T.shape[0],:T.shape[1]]=T; g=np.linspace(1.12,.78,sub.shape[0])[:,None,None]; col=np.clip(f*g*np.clip(.80+.14*lum,.7,1.1),0,255); sub[T2,:3]=np.broadcast_to(col,sub[...,:3].shape)[T2]
        if gh: N=R_(3).rand(*T2.shape); d=T2&(N<.22); sub[d,:3]=sub[d,:3]*.5
    glass=I==m.mi.get(id(GLASS),-9); g=np.zeros_like(a)
    if not gh and glass.any():
        from scipy.ndimage import label,find_objects
        lb,c=label(glass,np.ones((3,3)))
        ramp_=A_([(176,92,30.),(226,142,48),(250,190,84),(255,224,140)])
        for o in find_objects(lb):
            hh=o[0].stop-o[0].start
            if hh<6: continue
            yy=np.linspace(0,1,hh)[:,None]; xx=np.linspace(-1,1,o[1].stop-o[1].start)[None]; v=np.clip(.95-.55*np.abs(yy-.42)-.28*xx*xx,0,.999); dz=np.tile(A_(BAY4),(hh//4+1,xx.shape[1]//4+1))[:hh,:xx.shape[1]]; i=np.clip((v*4+dz*.6).astype(int),0,3); mk=glass[o]; gg=g[o]; gg[mk,:3]=ramp_[i][mk]; gg[mk,3]=255
    return Image.fromarray(a),Image.fromarray(g),(ox*k,sy(0,PZ_(n)) and (oy-PZ_(n)*math.sin(PITCH))*k)
BAY4=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47).tolist()
def PZ_(n): return 33 if n in B else 18
