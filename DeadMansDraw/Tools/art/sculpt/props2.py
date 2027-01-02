"""Rolling stock, the gang hideouts' furniture, treasure and a few more signs of life. Same conventions as things.py."""
from things import *
import things
P2={}
def prop(*names):
    def d(f): 
        for n in names: P2[n]=f
        return f
    return d
GRN=W('#3f5a44',light=1.8); OX=W('#7a2c24',light=1.8); CREAM=W('#c8a86a',light=1.5); STEELB=M('#3d4254','metal',.05,.6,light=2); RUST=M('#6a4436','metal',.14,.3,light=1.8); PANE=Mat(np.tile(A_((255,206,122.)),(3,1)),emit=.9); COAL=M('#1c1a22','stone',.8,.35,light=2.2)
BONE=things.BN_
def truck(m,xs,z=12,wheels=False):
    for x in xs: m.part(); m.box((x,13,z),(24,3.4,2.4),STEELB,ro=.6); m.part(); m.box((x,17,z),(8,4,3),STEELB,ro=.6); [m.limb((x+e*9,12,z+2),(x+e*9,17,z+2),2.1,2.1,STEEL) for e in(-1,1)]
def under(m,L,dark=None):
    m.part(); m.box((0,22,0),(L,3.4,15),W(WD2,light=1.6),ro=.5); m.part(); m.box((0,18,11),(L-50,2,2),STEELB); [m.limb((-L+52,18,12),(0,11.5,12),.9,.9,STEEL),m.limb((0,11.5,12),(L-52,18,12),.9,.9,STEEL)]; [m.part() and m.box((e*(L+3),20,0),(5,2.4,4),STEELB,ro=.5) for e in(-1,1)]; [m.ball((e*(L+7),19,2),(2.6,3,3),STEEL) for e in(-1,1)]
def roofline(m,L,y,mat):
    m.part(); m.tube((0,y,0),(8,19),(8,19),L+3,mat,((0,1,0),(1,0,0),(0,0,-1)),ro=.6); m.part(); m.box((0,y+8.2,0),(L-4,1.1,6),W(OLD),ro=.2); [m.box((x,y+5.6,8),(1,3.2,1),STEELB) for x in np.linspace(-L+14,L-14,9)]; m.part(); m.box((0,y-2,18.8),(L+3,1.6,1),BRASS if 0 else W(WD2,light=1.6))
def ladderv(m,x,y0,y1,z):
    m.part(); [m.limb((x+e*3.4,y0,z),(x+e*3.4,y1,z),.6,.6,STEELB) for e in(-1,1)]; [m.limb((x-3.4,y,z),(x+3.4,y,z),.5,.5,STEELB) for y in np.arange(y0+3,y1,5)]
@prop('tr_coach')
def coach(n):
    m=Model(); L=120; under(m,L); truck(m,(-86,86)); wall(m,-L,L,25,50,14,OX,5,4,t=1.2); wall(m,-L,L,76,86,14,OX,5,6,t=1.2); m.part(); m.box((0,52,15.4),(L,1.5,1.4),CREAM,ro=.3); m.part(); m.box((0,77,15.4),(L,1.5,1.4),CREAM,ro=.3)
    for i in range(10):
        x=-99+i*22; m.part(); m.box((x,64.5,13),(8.2,11,.6),PANE); m.part(); m.box((x+11,64.5,14),(2.8,12,1.4),OX,ro=.3); m.part(); m.box((x,64.5,14.2),(.6,11,.6),W(WD2)); m.box((x,68,14.2),(8.2,.6,.6),W(WD2)); m.part(); m.cloth((x-6,75,13.6),(x-7,62,13.8),M('#a83a2c','cloth',.3),(0,0,1),(.5,2.8),(.5,1.5),th=.4,amp=.4,n=4,solid=1)
    m.part(); m.box((-113,64.5,14),(7,12,1.4),OX); roofline(m,L,89,W('#4a3a34',light=1.7)); ladderv(m,-L+8,26,92,17); m.part(); m.box((0,38,16),(44,4,.5),CREAM,ro=.2); [m.box((x,38,16.7),(2.2,2.2,.3),W(WD2)) for x in range(-36,40,8)]; return m,258,104,129,2,dict(pitch=.06)
@prop('tr_box')
def boxcar(n):
    m=Model(); L=120; under(m,L); truck(m,(-86,86)); w=W('#84502c',light=1.6); wall(m,-L,L,25,86,13,w,7,8,True,t=1.3); [post(m,x,25,87,4,W(WD2,light=1.6),15) for x in(-L+2,-62,62,L-2)]; m.part(); m.box((0,27,15),(L,2,1.6),STEELB); m.part(); m.box((0,84,15),(L,2,1.6),STEELB)
    wall(m,-27,27,28,80,17,W('#6c4026',light=1.6),7,12,True,t=1.2); [plank(m,(a,31,18.6),(b,78,18.6),4,1.2,W(WD2,light=1.6)) for a,b in((-25,0),(25,0))]; m.part(); m.box((0,82,18),(62,1.2,1.4),STEELB); [m.tube((x,82,19),2.2,2.2,.6,STEEL,((1,0,0),(0,0,1),(0,-1,0))) for x in(-20,20)]; m.part(); m.box((20,54,19.4),(1.2,5,1),STEEL,ro=.4)
    roofline(m,L,89,W('#5a4438',light=1.6)); ladderv(m,L-10,26,92,16.5); return m,258,104,129,2,dict(pitch=.06)
@prop('tr_gold')
def goldcar(n):
    m=Model(); L=120; under(m,L); truck(m,(-86,86)); i=M('#434a60','metal',.05,.55,light=1.9); m.part(); m.box((0,55,0),(L,31,13),i,ro=1.0)
    for x in range(-110,111,22): m.part(); m.box((x,55,13.4),(1.6,31,1.1),STEELB,ro=.3); [m.ball((x,y,14.8),.9,STEEL) for y in range(28,86,8)]
    for y in(26,55,84): m.part(); m.box((0,y,13.6),(L,1.8,1.2),STEELB,ro=.3)
    m.part(); m.box((0,54,15),(19,24,1.4),i,ro=.8); m.part(); m.tube((6,54,17),7,6.4,1.2,BRASS,((1,0,0),(0,0,1),(0,-1,0))); m.part(); [m.limb((6,54,18.6),(6+6*math.cos(k*1.047),54+6*math.sin(k*1.047),18.6),.8,.9,GOLD) for k in range(6)]; m.ball((6,54,19),2,GOLD); [m.part() and m.box((x,68,13.6),(8,3,.5),BLACK) for x in(-77,-55,55,77)]; m.part(); m.box((-66,42,14.6),(28,5,.5),GOLD,ro=.3); roofline(m,L,89,M('#39405a','metal',.05,.5,light=1.8)); ladderv(m,-L+8,26,92,16.5); ladderv(m,L-8,26,92,16.5); return m,258,104,129,2,dict(pitch=.06)
@prop('tr_flat')
def flat(n):
    m=Model(); L=120; under(m,L); truck(m,(-86,86)); m.part(); m.box((0,27,0),(L,2,16),W(OLD,light=1.5),ro=.4); [m.box((x,27,16),(.5,2.2,.5),W(WD2)) for x in range(-112,116,8)]; [post(m,x,22,40,3,W(WD2,light=1.6),16) for x in(-112,-56,0,56,112)]; [m.part() and m.limb((x,38,16),(x+56,38,16),.7,.7,ROPE) for x in(-112,56)]; return m,258,44,129,2,dict(pitch=.08)
@prop('tr_tender')
def tender(n):
    m=Model(); L=70; under(m,L); truck(m,(-38,38)); m.part(); m.box((0,47,0),(L,22,14),M('#2f4a3c','metal',.06,.5,light=1.9),ro=1.2); [m.part() and m.box((x,47,14.3),(1,21,.8),BRASS) for x in(-L+6,L-6)]; m.part(); m.box((0,66,14.4),(L-6,.9,.7),BRASS); m.box((0,30,14.4),(L-6,.9,.7),BRASS); R=R_(3)
    for k in range(70): x,z=R.uniform(-62,62),R.uniform(-9,11); m.part() if k%3==0 else None; m.ball((x,69+R.uniform(0,9)*(1-abs(x)/75),z),(R.uniform(3,5),R.uniform(2.6,4),R.uniform(3,5)),COAL,blend=.2)
    m.part(); m.box((0,48,14.8),(30,7,.4),OX,ro=.3); m.box((0,48,15.1),(27,4.6,.3),GOLD,ro=.2); return m,160,86,80,2,dict(pitch=.08)
@prop('tr_loco')
def loco(n):
    m=Model(); bl=M('#2b2f3e','metal',.05,.8,light=2.2,contrast=1.3); gr=M('#2f4a3c','metal',.06,.55,light=1.9); rd=M('#a42c20','metal',.05,.5,light=1.8)
    m.part(); m.box((10,24,0),(128,4,12),rd,ro=.6); m.part(); m.tube((34,50,0),17.5,17.5,76,bl,((0,1,0),(1,0,0),(0,0,-1)),ro=.8)
    for x in(-34,-4,26,56,86): m.part(); m.tube((x,50,0),18.3,18.3,1.3,BRASS,((0,1,0),(1,0,0),(0,0,-1)))
    m.part(); m.tube((104,50,0),19.5,19.5,9,bl,((0,1,0),(1,0,0),(0,0,-1)),ro=1); m.part(); m.rod((98,66,0),(98,90,0),6.5,5.6,bl); m.rod((98,88,0),(98,104,0),6,13,bl); m.rod((98,104,0),(98,109,0),13.4,11,BRASS); m.part(); m.tube((56,70,0),9,7.4,8,BRASS,ro=3); m.ball((56,78,0),(7.4,6,7.4),BRASS,blend=1); m.part(); m.tube((22,70,0),8,6.6,7,bl,ro=2.4); m.ball((22,77,0),(6.4,5,6.4),BRASS,blend=1); m.part(); m.limb((0,66,3),(0,76,3),1,1,BRASS); m.ball((0,78,3),(3,3.4,3),GOLD)
    m.part(); m.box((120,76,0),(7,7.5,7),bl,ro=.8); m.ball((127,76,2),(3,5.4,5.4),LAMP); m.part(); m.tube((120,85,0),4.6,3,1.6,BRASS)
    # cab
    wall(m,-110,-50,28,56,13,gr,7,3,t=1.3); m.part(); m.box((-80,57,14.8),(31,1.6,1.4),BRASS); [post(m,x,56,92,5,gr,12) for x in(-108,-80,-52)]; m.part(); m.box((-94,74,4),(11,17,.5),PANE); m.part(); m.box((-66,74,4),(11,17,.5),PANE); m.part(); m.tube((-80,94,0),(7,19),(7,19),38,gr,((0,1,0),(1,0,0),(0,0,-1)),ro=.6); m.part(); m.box((-80,42,15.4),(20,6,.5),BRASS,ro=.3); m.box((-80,42,16),(17,3.8,.4),OX)
    for x,r in((-86,17),(-44,17),(-2,17)):
        m.part(); m.arc((x,18,15),r-2,2,3.15,rd); m.arc((x,18,15.4),r,1,3.15,STEEL); m.part(); [m.limb((x,18,15),(x+(r-3)*math.cos(k*.5236),18+(r-3)*math.sin(k*.5236),15),.9,.8,rd) for k in range(12)]; m.ball((x,18,16),(4,4,2.4),BRASS)
    for x in(48,84): m.part(); m.arc((x,12,14),9.5,1.6,3.15,rd); [m.limb((x,12,14),(x+9*math.cos(k*.785),12+9*math.sin(k*.785),14),.8,.7,rd) for k in range(8)]; m.ball((x,12,15),(2.6,2.6,2),BRASS)
    m.part(); m.limb((-86,11,18.4),(-2,11,18.4),1.9,1.9,STEEL); m.part(); m.limb((-2,11,19.4),(52,24,19.4),1.6,1.6,STEEL); m.part(); m.tube((64,24,14),8,8,13,bl,((0,1,0),(1,0,0),(0,0,-1)),ro=.8); [m.tube((x,24,14),8.5,8.5,1,BRASS,((0,1,0),(1,0,0),(0,0,-1))) for x in(53,75)]
    m.part(); [m.limb((122,24,z),(150,3,z*.3),1.5,1.3,rd) for z in np.linspace(-14,14,8)]; m.part(); m.limb((122,24,-14),(122,24,14),2,2,rd); m.part(); m.limb((150,3,-5),(150,3,5),1.8,1.8,rd); m.part(); m.limb((-46,58,17.6),(112,58,20),.8,.8,BRASS); return m,286,122,122,2,dict(pitch=.06)
@prop('tr_wheel')
def trwheel(n): m=Model(); r=10; m.arc((0,0,0),r-1.4,1.7,3.15,STEELB); m.arc((0,0,.8),r,.9,3.15,STEEL); m.part(); [m.limb((0,0,0),(8*math.cos(k*.785+.2),8*math.sin(k*.785+.2),0),1.1,.9,STEELB) for k in range(8)]; m.ball((0,0,1),(3,3,2),STEEL); return m,26,26,13,13,dict(pitch=0)
@prop('gatling')
def gatling(n):
    m=Model(); w=W(WD); wheel(m,(2,13,-9),12.5); m.part(); m.limb((-4,14,0),(-30,2.6,0),2.4,2,w); m.part(); m.box((0,22,0),(7,4,5),IRON,ro=.6); m.part(); m.box((-2,31,0),(9,6,5.4),BRASS,ro=.8); m.limb((-12,31,3),(-12,25,5),.9,.9,STEEL); m.ball((-12,24.4,5),1.6,w)
    for k in range(6): a=k*1.047; m.part(); m.limb((6,31+3.2*math.sin(a),3.2*math.cos(a)),(33,31+3.2*math.sin(a),3.2*math.cos(a)),1.25,1.15,STEELB)
    for x in(10,31): m.part(); m.tube((x,31,0),5.2,5.2,1,BRASS,((0,1,0),(1,0,0),(0,0,-1)))
    m.part(); m.box((-1,41,0),(2.6,6,3),STEEL,ro=.4); wheel(m,(2,13,9),12.5); return m,76,54,38,2,dict(pitch=.1)
@prop('digx','dighole')
def dig(n):
    m=Model(); e=M('#7a5232','stone',.9,.03,light=1.4); R=R_(4); hole=n=='dighole'; m.ball((0,-1,0),(17,5 if not hole else 4,11),e)
    for k in range(40): a=R.uniform(0,6.28); q=R.uniform(.5,1.05); m.ball((17*q*math.cos(a),R.uniform(.6,2.6),11*q*math.sin(a)),R.uniform(1,2.4),e,blend=.6)
    if hole: m.part(); m.ball((0,3.6,2),(11,2.6,7),BLACK); [m.ball((x,3,z),(5,4,4),e,blend=1) for x,z in((-15,2),(15,1))]; m.part(); m.limb((17,2,-2),(24,30,-4),1,1,W(WD)); m.box((16,1,-2),(4,5,.6),STEEL,rotz(-.2),ro=.5)
    else: m.part(); [m.limb((a,4.4,3),(-a,6.4,-3+6*(a>0)*0),1.8,1.8,W('#b8a47c')) for a in(-9,9)]
    return m,64,42,32,3,dict(pitch=.3)
@prop('palisade')
def palisade(n):
    m=Model(); R=R_(7); w=W('#6a4a30',light=1.6)
    for k in range(13): x=-54+k*9; h=62+R.uniform(-5,6); m.part(); m.rod((x,0,R.uniform(-1,1)),(x+R.uniform(-.8,.8),h,0),4.5,4.1,w); m.rod((x,h,0),(x,h+9,0),4.1,.4,w,blend=.3)
    for y in(18,48): m.part(); m.limb((-58,y,5),(58,y+R.uniform(-2,2),5),2.3,2.3,W(WD2,light=1.6)); [m.part() and m.arc((-54+k*18,y,5),3.1,.7,3.15,ROPE,((0,0,1),(0,1,0),(-1,0,0))) for k in range(7)]
    return m,126,82,63,2
@prop('tower')
def tower(n):
    m=Model(); w=W(WD,light=1.5); d=W(WD2,light=1.6); [m.part() and m.limb((e*26,0,z),(e*18,96,z*.8),2.8,2.4,d) for e in(-1,1) for z in(-8,8)]; [plank(m,(-24,a,9),(20,a+32,8),3.4,1.4,d) for a in(8,48)]; [plank(m,(24,a,9.6),(-20,a+32,8.6),3.4,1.4,d) for a in(8,48)]; m.part(); m.box((0,97,0),(30,2,13),w,ro=.4); wall(m,-30,30,99,114,11,w,5,5,t=1.1); [post(m,x,99,142,3.4,d,10) for x in(-28,28)]; m.part()
    for k in range(6): m.part(); plank(m,(-36,140+k*3.4,13-k*2.2),(36,140+k*3.4,13-k*2.2),5,1.4,w,(0,.5,1))
    m.part(); m.ball((0,128,8),(3,3.6,3),LAMP); m.limb((0,131,8),(0,140,6),.4,.4,STEELB); ladderv(m,0,0,97,11); return m,84,172,42,2
@prop('gate')
def gate(n):
    m=Model(); i=STEELB; [m.part() and m.box((e*58,40,0),(7,40,7),stone('#6c6a78'),ro=.8) for e in(-1,1)]; [m.part() and m.box((e*58,82,0),(9,3,9),stone('#7c7a88'),ro=.8) for e in(-1,1)]; [m.part() and m.ball((e*58,90,0),(5.4,6.4,5.4),BONE,blend=0) for e in(-1,1)]; [(m.ball((e*58+f*2,90.6,5),(1.5,1.7,1.2),INK),m.ball((e*58,87.6,5.2),(.6,1,.6),INK)) for e in(-1,1) for f in(-1,1)]
    pts=[A_((52*math.cos(t),84+26*math.sin(t),0)) for t in np.linspace(0,3.1416,15)]; m.part(); [m.limb(a,b,1.3,1.3,i) for a,b in zip(pts,pts[1:])]; pts=[A_((52*math.cos(t),84+14*math.sin(t),0)) for t in np.linspace(0,3.1416,15)]; m.part(); [m.limb(a,b,1,1,i) for a,b in zip(pts,pts[1:])]; [m.part() and m.limb((x,84+14*math.sqrt(max(0,1-(x/52)**2)),0),(x,84+26*math.sqrt(max(0,1-(x/52)**2)),0),.7,.7,i) for x in range(-44,45,8)]; m.part(); m.limb((0,110,0),(0,124,0),1.4,1.2,i); m.limb((-5,118,0),(5,118,0),1.2,1.2,i); return m,140,128,70,2
@prop('bones')
def bones(n):
    m=Model(); b=BONE
    for k in range(7): x=-22+k*7; h=22-abs(k-3)*2.6; m.part(); pts=[A_((x+2*math.sin(t),h*math.sin(t)+1,11*math.cos(t)-2)) for t in np.linspace(.15,2.9,9)]; [m.limb(a,c,1.5,1.3,b) for a,c in zip(pts,pts[1:])]
    m.part(); [m.ball((-27+k*6,h_,-2),(3,2.4,2.6),b) for k,h_ in enumerate((18,20,22,23,23,22,20,18,15))]; m.part(); m.ball((34,8,2),(9,6.4,6),b); m.limb((36,7,2),(48,4,3),4.4,2.6,b,blend=2); m.part(); [m.limb((31,12,2+e*4),(24,20,2+e*13),2,.5,b) for e in(-1,1)]; m.ball((38,8.6,7),(2,1.8,1),INK); return m,104,38,46,2,dict(pitch=.12)
@prop('telegraph')
def telegraph(n): m=Model(); w=W(WD2,light=1.6); post(m,0,0,128,4.4,w); [plank(m,(-20,y,3),(20,y,3),3.6,2,w) for y in(112,120)]; [m.part() and m.tube((x,y+4,3),1.7,1.3,2.2,M('#4a9a8a','metal',0,.9)) for x in(-17,-8,8,17) for y in(112,120)]; return m,48,134,24,2
@prop('banner')
def banner(n): m=Model(); post(m,0,0,84,3,W(WD2,light=1.6)); m.part(); m.limb((-1,82,2),(26,82,2),1.2,1.1,W(WD)); m.part(); m.cloth((12,81,3),(13,42,4),M('#8a1f1c','cloth',.3,light=1.5),(0,0,1),(1.2,12.5),(1.6,10.5),th=.4,amp=1.0,n=5,solid=1); m.ball((12,62,6),(5,5,2.6),BONE); m.box((12,57,6),(2.8,2.6,1.6),BONE,ro=.6); [m.ball((12+e*2,62,8.2),(1.3,1.5,.8),INK) for e in(-1,1)]; return m,48,90,14,2
@prop('goldbars')
def bars(n): m=Model(); [(m.part(),m.box((x,y,z),(7,2.4,3.4),GOLD,ro=.7)) for x,y,z in((-9,2.4,2),(8,2.4,1),(-1,7.4,1.6),(0,2.4,-5))]; return m,40,18,20,2,dict(pitch=.3)
@prop('vault')
def vault(n):
    m=Model(); i=M('#525a72','metal',.05,.7,light=2); m.box((0,46,-6),(44,46,4),STEELB,ro=1); m.part(); F=((1,0,0),(0,0,1),(0,-1,0)); m.tube((0,46,2),38,36,4,i,F,ro=1.4); m.part(); m.arc((0,46,6),33,1.7,3.15,BRASS); [m.ball((36*math.cos(k*.5236),46+36*math.sin(k*.5236),5.6),2,STEEL) for k in range(12)]; m.part(); m.arc((0,46,10),15,1.6,3.15,BRASS); [m.part() and m.limb((0,46,9),(19*math.cos(k*1.257+.3),46+19*math.sin(k*1.257+.3),10),1.7,1.5,BRASS) for k in range(5)]; m.ball((0,46,11),5,GOLD); m.part(); m.tube((0,20,7),5,4.4,1.6,STEEL,F); [m.part() and m.box((-41,y,2),(5,6,5),STEELB,ro=.8) for y in(22,70)]; return m,96,96,48,2,dict(pitch=.05)
def render(n,ss=3):
    r=P2[n](n); m,w,h,ox,oy=r[:5]; o=dict(rim=(255,176,104),amb=.17,key=.60,fill=.09); o.update(r[5] if len(r)>5 else {}); return bake(m,w,h,ox,oy,ss=ss,**o),(ox*SC.PPU,oy*SC.PPU)
