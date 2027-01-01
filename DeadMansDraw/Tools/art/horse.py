"""Side-view horse rig (facing right). Rider is a separate sprite seated at SADDLE."""
from rig import *
COATS={'bay':('#7a4426','#1e1216'),'black':('#2e2832','#16121a'),'pale':('#d8c8a4','#f4ecd4'),'roan':('#8a5a50','#4a2c2c'),'grey':('#8a8890','#d0ccd0'),'wild':('#a06a38','#5a341c')}
def horse(coat,pose,saddle=True):
    c=Canvas(132,100,62,14); co=autoramp(COATS[coat][0]); mn=autoramp(COATS[coat][1]); bob=pose.get('bob',0); pt=math.radians(pose.get('pitch',0)); nk=math.radians(pose.get('neck',0))
    def B(x,y): return (x*math.cos(pt)-(y-36)*math.sin(pt),36+bob+x*math.sin(pt)+(y-36)*math.cos(pt))
    def leg(root,f,bias,hind):
        h=B(*root); tgt=(f[0]+root[0],f[1]+3); k,ft=ik(h,tgt,17,16,-1 if hind else 1)
        c.capsule(h,k,6.4 if hind else 5.0,3.3,co,bias); c.capsule(k,ft,3.0,2.2,co,bias); a=math.radians(f[2] if len(f)>2 else 0)
        c.capsule((ft[0],ft[1]+1.5),(ft[0]+1.5*math.cos(a),ft[1]-1),2.5,2.4,mn,bias); c.poly([(ft[0]-2.6,ft[1]-.4),(ft[0]+2.8,ft[1]-.4),(ft[0]+3.8,ft[1]-3.2),(ft[0]-2.6,ft[1]-3.2)],ramp('#140e14','#2e2428','#54444a'))
    L=pose['legs']; t=pose.get('tail',0)
    leg((-17,33),L[1],-.16,True); leg((15,32),L[3],-.16,False)
    c.poly([B(-23,44),B(-27,43),(-34-t,34+bob),(-36-t*1.4,18+bob),(-31-t,15+bob),(-28-t*.5,28+bob)],mn,folds=(1,.16,0))
    c.ellipse(B(0,38),22,10.8,co,pt); c.ellipse(B(-15,39),11,11,co,pt); c.ellipse(B(14,38.5),10.5,11.5,co,pt); c.ellipse(B(0,30),16,5.4,co,pt,bias=-.14,edge=False)
    nb=B(17,42); ne=(nb[0]+17*math.cos(.95+nk),nb[1]+21*math.sin(.95+nk)); 
    c.poly([B(8,47),B(20,31),(ne[0]+4,ne[1]-5),(ne[0]-4,ne[1]+4)],co,ny=.25)
    hd=-.62+nk*.6; H=lambda u,v:(ne[0]+u*math.cos(hd)-v*math.sin(hd),ne[1]+u*math.sin(hd)+v*math.cos(hd))
    c.poly([H(-5,5),H(4,5),H(17,2.6),H(18.6,-.6),H(17,-3.4),H(8,-4.4),H(1,-7.4),H(-5,-5)],co,ny=.3); c.poly([H(13,2.8),H(18.6,.4),H(18,-3),H(13,-3.6)],mn,bias=.1)
    c.poly([H(-4,4),H(-1,4.4),H(-3.4,11)],co); c.px(*H(4,2),(12,8,12)); c.px(*H(5,2),(12,8,12)); c.px(*H(4,2.9),(230,220,200)); c.px(*H(16,1),(10,6,10))
    c.poly([H(-3,7),H(1,4),H(-5,1),B(13,44),B(5,49),(ne[0]-9+t*-.3,ne[1]-4),(ne[0]-7,ne[1]+6)],mn,folds=(1,.18,0))
    leg((-14,33),L[0],.02,True); leg((17,32),L[2],.02,False)
    for a,b in((H(12,3.4),H(12,-3.8)),(H(1,5),H(3,-6)),(H(1,1),H(12,0))): c.line(a,b,LEATH[2])
    c.px(*H(12,-3),GOLD[3])
    if saddle:
        c.poly([B(-11,49),B(8,49),B(9,37),B(-10,36)],autoramp('#8a2e28'),folds=(.7,.08,0)); c.line(B(-10,38),B(9,39),GOLD[2])
        c.poly([B(-9,48),B(-10,53.4),B(-5,51),B(3,50.6),B(6,55),B(8,54),B(7,46),B(3,42),B(-6,43)],LEATH,bias=.08,ny=.4); c.line(B(0,42),B(1,29),LEATH[1]); c.line(B(-2,29),B(4,29),STEEL[3]); c.ellipse(B(-15,47),5,3,autoramp('#8a7a56'))
        c.line(H(12,-3),B(5,52),LEATH[1])
    return c.finish(rim=(255,178,112),rim_k=.42)
def poses():
    A={}; s=lambda p,a,l:(math.cos(p)*a,max(0,math.sin(p))*l)
    A['idle']=[dict(legs=[(0,0),(-4,0),(0,0),(-3,0)],bob=2+b*.5,neck=n,tail=tl) for b,n,tl in((0,0,0),(1,-2,1),(1,-3,2),(0,-1,0))]
    A['graze']=[dict(legs=[(0,0),(-4,0),(4,0),(-5,0)],bob=1,neck=-82+b,tail=b) for b in(0,4)]
    A['walk']=[dict(legs=[s(cyc(i,8),8,4),s(cyc(i,8)+3.14,8,4),s(cyc(i,8)+1.57,8,4),s(cyc(i,8)+4.71,8,4)],bob=1.6+abs(math.sin(cyc(i,8)))*.8,neck=-4+math.sin(2*cyc(i,8))*3,tail=2) for i in range(8)]
    g=[]
    for i in range(8):
        p=cyc(i,8); f=lambda o,a:(math.cos(p+o)*a,max(0,math.sin(p+o))*12+3*max(0,math.sin(p+.6)))
        g.append(dict(legs=[f(0,20),f(.55,20),f(2.5,21),f(3.05,21)],bob=math.sin(p+.8)*3,pitch=math.sin(p)*5,neck=-16-math.sin(p)*7,tail=8+math.sin(p)*2))
    A['gallop']=g; A['rear']=[dict(legs=[(0,0),(-5,0),(8,22),(3,18)],bob=5,pitch=24,neck=6,tail=2)]
    return A
