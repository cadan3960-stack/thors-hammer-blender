"""Sculpted horses: one anatomical rig, six coats, full tack. The rider is a separate sprite seated at the saddle."""
from things import *
import horse as _h
COATS={'bay':('#74401f','#1c1014','#2a1812','blaze'),'black':('#2c2734','#14101a','#1e1a24','star'),'pale':('#dcc79a','#f6ecd0','#b89a6c','none'),'roan':('#85503f','#4c2a28','#5a3430','blaze'),'grey':('#8f8f9a','#d6d4d8','#5a5a66','dapple'),'wild':('#94602e','#4e2e18','#4a2c1a','paint')}
def horse(coat,P,saddle=True):
    c0,c1,c2,mk=COATS[coat]; m=Model(); hd_=M(c0,'hide',.10,.22,light=1.62,contrast=1.3); dk=M(c2,'hide',.14,.1); mn=M(c1,'hair',.35,.3,light=2.0); hf=M('#2c242a','metal',.05,.35,light=2); wt=M('#ece2d0','hide',.1,light=1.15); nz=M('#4a3232' if mk!='none' else '#a87a6a','skin',.03)
    bob=P.get('bob',0); pt=D(P.get('pitch',0)); nk=D(P.get('neck',0)); t=P.get('tail',0); cb,sb=math.cos(pt),math.sin(pt); RB=rotb(pt); ZA=A_((0,0,1.))
    B=lambda x,y,z=0:A_((x*cb-(y-36)*sb,36+bob+x*sb+(y-36)*cb,z))
    bg=[0]
    def leg(root,f,z,hind):
        # thigh and gaskin down to a hock that points back; forearm down to a flat knee; then cannon, fetlock, sloping pastern and hoof
        h=B(*root); ft=A_((f[0]+root[0]-(2.5 if hind else 0),f[1]+4.6)); ab=D(f[2] if len(f)>2 else 0); tl=max(-.85,min(1.0,-f[0]*.030-f[1]*(.045 if hind else -.040))); cu=nrm((-math.sin(tl)-(.16 if hind else .0),1,0)); hk=ft+cu[:2]*0 if 0 else A_((ft[0],ft[1],0))+cu*(11.4 if hind else 10.2)
        kn,hk2=_h.ik((h[0],h[1]),(hk[0],hk[1]),11.6 if hind else 10.9,10.6 if hind else 10.0,1 if hind else -1); K=A_((*kn,z*.95)); J=A_((*hk2,z)); F_=A_((ft[0],ft[1],z)); H=A_((h[0],h[1],z*.8)); m.part(); sock=dk if mk not in('paint','none') else hd_
        if z>0: m.grp=bg[0]
        if hind:
            m.ball(H+A_((-1.4,2.5,0)),(9.6,10.4,5.2),hd_,RB,blend=3.5); m.ball(H+A_((1.8,-3.5,.4)),(6.8,7.6,4.5),hd_,RB,blend=3); m.limb(H+A_((-1.5,-3,0)),K,6.6,3.9,hd_,blend=3.2); m.ball(K+A_((.2,.3,0)),(3.8,3.9,3.0),hd_,blend=1.8); m.limb(K,J,3.7,2.0,hd_,blend=1.8); m.limb(K+A_((-2.0,0,0)),J+A_((-1.2,1.2,0)),2.2,.9,hd_,blend=1.6); m.ball(J+A_((-.5,.3,0)),(2.2,2.7,1.9),hd_,blend=1); m.ball(J+A_((-1.6,1.4,0)),(1.0,1.3,1.0),hd_,blend=.8)
        else:
            m.ball(H+A_((-.5,3.5,0)),(6.8,10.2,4.3),hd_,RB,blend=3.5); m.ball(H+A_((2.6,-2.5,.5)),(5.2,6.2,4.0),hd_,RB,blend=2.5); m.limb(H+A_((-.5,-2,0)),K,5.4,3.5,hd_,blend=3); m.limb(K,J,3.5,2.0,hd_,blend=1.8); m.ball(K*.6+J*.4+A_((.9,0,.3)),(2.6,4.6,2.3),hd_,basis(K-J),blend=1.4); m.ball(J,(2.05,2.5,2.0),hd_,blend=.8)
        d=nrm(F_-J); m.limb(J+d*1.5,F_,1.55,1.35,sock,blend=.9); m.limb(J+d*2-A_((1.25,0,0)),F_-A_((1.0,-.6,0)),.75,.65,sock,blend=.4); m.ball(F_,(1.95,2.0,1.9),sock if mk!='blaze' else wt,blend=.7)
        fx=A_((math.cos(ab),math.sin(ab),0)); dn=A_((fx[1],-fx[0],0)); e=F_+fx*2.0+dn*2.5; m.limb(F_,e,1.6,1.75,sock if mk!='blaze' else wt,blend=.5); m.part(); m.rod(e-fx*.1-dn*.5,e+fx*1.1+dn*2.1,2.2,3.1,hf,x=fx,ro=.4); m.cloth(F_-d*.6-A_((1.5,0,0)),F_+A_((-2.3,-3.0,0)),mn,(1,0,0),(.7,.9),(1.2,1.0),solid=1,amp=.3,n=5)
    L=P['legs']; leg((-17,33),L[1],-4.4,True); leg((15,32),L[3],-4.2,False)
    # tail
    m.part(); r0=B(-25,45); pts=[r0,r0+A_((-5-t*.3,-2,0)),r0+A_((-9-t*.9,-13+t*.5,0)),r0+A_((-9.5-t*1.5,-27+t*1.3,0))]
    for k in range(7): o=A_((math.sin(k*2.1)*1.5,math.cos(k*1.7)*1.2,(k-3)*.55)); m.part() if k%2 else None; [m.limb(p+o*(i*.45),q+o*((i+1)*.5)+A_((0,-(k%3)*(i==2)*2.2,0)),(1.6,2.0,2.2)[i],(2.0,2.2,.4)[i],mn,blend=.4) for i,(p,q) in enumerate(zip(pts,pts[1:]))]
    # body: barrel, ribs, croup, chest, withers, belly
    bg[0]=m.part(); m.ball(B(-1,38.5),(21.5,10.6,8.8),hd_,RB); m.ball(B(-16,40),(11.5,10.8,8.2),hd_,RB,blend=3); m.ball(B(13.5,39),(10.5,11.6,7.9),hd_,RB,blend=3); m.ball(B(9,47),(8,4,4),hd_,RB,blend=3); m.ball(B(19.5,36),(5.2,7.5,6.4),hd_,RB,blend=2); m.ball(B(-2,31),(14,4.5,6.6),hd_,RB,blend=3); m.ball(B(-9.5,30,7.8),(5.5,5.5,3.2),hd_,RB,op=1,blend=3.5); m.limb(B(8.2,47,8.4),B(11.2,33,8.8),.8,.9,hd_,op=1,blend=2.4); m.ball(B(21.5,40,0),(5.6,6.2,5.4),hd_,RB,blend=3)
    # neck and head
    nb=B(15,43); A=.95+nk; ne=nb+A_((18*math.cos(A),22.5*math.sin(A),0)); nd=nrm(ne-nb); nn=A_((-nd[1],nd[0],0))
    for q,(r,zr) in zip(np.linspace(0,1,6),((10.2,6.4),(9.2,5.6),(8.0,4.9),(6.9,4.3),(6.0,3.9),(5.4,3.6))): m.ball(nb+(ne-nb)*q-nn*(1-q)*2.6,(r,6.4,zr),hd_,(nn,-nd,ZA),blend=3.2)
    h=-.62+nk*.6; hf_=A_((math.cos(h),math.sin(h),0)); hu=A_((-math.sin(h),math.cos(h),0)); HB=(hf_,hu,ZA); q=lambda a,b,c=0:ne+(hf_*a+hu*b+ZA*c)*1.10
    m.limb(nb+nn*-5.2+nd*2+ZA*5.0,ne-nn*3.4-nd*1+ZA*3.6,.7,.6,hd_,op=1,blend=2.0); m.ball(q(1.5,.2),(6.6,6.0,4.0),hd_,HB,blend=2); m.ball(q(2.0,-1.6,3.2),(3.6,3.5,1.4),hd_,HB,blend=.9); m.limb(q(6.2,-1.0,2.9),q(12.5,-.9,2.2),.55,.45,hd_,op=1,blend=1.0); m.ball(q(2.4,-2.6,0),(5.0,4.6,4.0),hd_,HB,blend=1.5); m.limb(q(3,1),q(14.5,-.9),4.0,2.9,hd_,blend=1.6); m.ball(q(16.3,-1.5),(3.3,3.0,2.7),hd_,HB,blend=1.2); m.ball(q(15.4,-3.9),(2.5,1.4,1.9),hd_,HB,blend=.6); m.part(); m.ball(q(17.3,-1.7),(2.5,2.8,2.5),nz,HB,blend=.3); m.ball(q(18.0,-.5,1.9),(.9,.75,.6),INK,HB,op=2,on=nz); m.limb(q(14.6,-3.3,1.6),q(18.4,-3.1,1.3),.3,.3,INK,op=2)
    for z in(-1,1): m.limb(q(5,2.3,z*3.0),q(3.0,2.2,z*3.5),1.0,.9,hd_,blend=.5); m.ball(q(4.3,1.5,z*3.3),(1.65,1.35,1.2),INK,HB); m.limb(q(2.7,2.7,z*3.9),q(5.7,2.4,z*3.9),.45,.4,hd_,blend=.2); m.ball(q(4.9,1.9,z*4.25),(.32,.28,.3),WHITE); m.part(); eb=q(-2.6,4.6,z*2.1); m.limb(eb,eb+hu*6.4-hf_*1.2+ZA*z*.8,1.75,.4,hd_,blend=.6); m.limb(eb+hu*1.4+ZA*z*.9,eb+hu*3.8-hf_*.8+ZA*z*1.2,.55,.2,dk)
    if mk=='blaze': m.limb(q(3,4.6),q(15.5,1.6),1.5,1.0,wt,op=2,on=hd_)
    if mk=='star': m.ball(q(4,4.4),(1.5,1.4,1.6),wt,op=2,on=hd_)
    if mk=='paint': [m.ball(B(x,y,z),r,wt,op=2,on=hd_) for x,y,z,r in((-4,42,8,(7,5,5)),(14,34,7,(5,7,4)),(-20,36,7,(4,6,4)),(6,31,7,(6,3,4)))]; m.limb(q(3,4.6),q(15.5,1.6),1.9,1.5,wt,op=2,on=hd_)
    if mk=='dapple': lt=M('#b4b2bc','hide',.1); [m.ball(B(R_(k).uniform(-25,18),R_(k+50).uniform(32,48),8),R_(k+9).uniform(.9,1.9),lt,op=2,on=hd_) for k in range(34)]
    # mane and forelock
    w=t*.28; ml=M(c1,'hair',.35,.35,light=2.4)
    for lay in(0,1):
        for k in range(16-lay*3):
            u=(k+.5*lay)/15; p=nb+(ne-nb)*u+nn*(8.1-u*2.7); m.part() if k%2 else None; ln=.78+.3*((k*7+lay*3)%5)/4; e=p+A_((-4.6-w*1.9-u*1.2,-8.6+w*1.0-(k%3)*1.5,0))*ln+ZA*(7.3-u*2.3+lay*.5); mid_=(p+e)/2+ZA*(3.3-u*.9+lay*.5)+nn*(1.0+w*.25); g=ml if (k+lay)%3==0 else mn; m.limb(p,mid_,1.5,1.45,g,blend=.35); m.limb(mid_,e,1.4,.2,g,blend=.35)
    m.part(); [m.limb(q(-2,5.2,z),q(5.2+abs(z),3.6,z*1.6+1.2),1.3,.3,mn,blend=.3) for z in(-1,0,1)]
    leg((-14.5,33),L[0],4.6,True); leg((16.5,32),L[2],4.4,False)
    # tack
    lt_=leather('#4a2818'); m.part()
    for a in(13.2,2.4): m.tube(q(a,-.6 if a>5 else -.3),(4.1 if a>5 else 6.5,3.3 if a>5 else 4.45),(4.1 if a>5 else 6.5,3.3 if a>5 else 4.45),.5,lt_,(hu,hf_,-ZA),ro=.15)
    m.limb(q(13.2,.2,3.3),q(2.6,.6,4.4),.45,.45,lt_); m.ball(q(13.2,-1.4,3.5),(1,1,.5),SILVER); m.ball(q(2.6,2.8,4.4),.75,SILVER)
    if saddle:
        bl=M('#9c2f26','cloth',.35); bl2=M('#d8b060','cloth',.3); m.part(); m.tube(B(-1,42.2),(9.7,9.7),(9.7,9.7),10.2,bl,(RB[1],RB[0],-ZA),ro=.5,sq=.35); [m.box(B(x,40),(1.0,12,11),bl2,RB,op=2,on=bl) for x in(-9.6,-7,5.2,7.8)]
        sd=leather('#6a361c',light=1.7); m.part(); m.ball(B(-1,50.5),(8.6,2.6,6.6),sd,RB); m.ball(B(-9,53.4),(2.6,4.0,6.4),sd,RB,blend=1.4); m.limb(B(6.4,51),B(8.4,56),2.0,1.3,sd,blend=1); m.ball(B(8.7,56.8),(1.9,1.2,1.9),sd,RB); m.ball(B(-1,54.6),(6.0,2.9,8),sd,RB,op=1,blend=1)
        m.part(); m.poly(B(0,43,9.6),[(-5.5,6),(5.5,6),(7.4,-1),(5,-7.5),(-4,-7.5),(-6.6,-1)],.9,sd,RB,ro=.5); [m.ball(B(x,y,10.7),.6,SILVER) for x,y in((-4.5,47),(5,47),(5.8,42),(-5,42))]; m.part(); m.limb(B(.5,37,10.6),B(1,28.6,10.8),.95,.8,lt_); m.arc(B(1,26.6,11),2.7,.5,3.14,STEEL,((0,0,1),(0,1,0),(-1,0,0)) if 0 else I3,sq=.95); m.box(B(1,24.1,11),(2.8,.55,1.7),STEEL,RB); m.part(); m.tube(B(2.5,35),(9.6,9.1),(9.6,9.1),1.2,lt_,(RB[1],RB[0],-ZA)) if 0 else m.limb(B(3.5,38,9.2),B(3.6,29,7.4),1.0,1.0,lt_)
        m.part(); m.rod(B(-13.5,53,-7),B(-13.5,53,7.5),3.1,3.1,M('#b09a68','cloth',.4),x=(1,0,0)); [m.tube(B(-13.5,53,z),3.5,3.5,.55,lt_,((1,0,0),(0,0,1),(0,-1,0))) for z in(-3.5,3.5)]; m.part(); m.box(B(-14,42.5,9.2),(5.2,5.4,2.2),lt_,RB,ro=1.2); m.box(B(-14,45.5,10.2),(5.5,2.9,1.8),sd,RB,ro=.9); m.ball(B(-14,42.6,12),.8,SILVER)
        m.part(); rp=[q(13,-1.4,3.6),q(8,-7,4.5),B(18,47,6),B(7.5,55,2.5)]; [m.limb(a,b,.42,.42,lt_) for a,b in zip(rp,rp[1:])]; m.arc(B(9,47.5,7.5),3.1,.55,3.1,ROPE); m.arc(B(9.4,47,8.2),2.5,.55,3.1,ROPE)
    return m
def sprite(coat,P,ss=3): return bake(horse(coat,P),124,98,62,8,ss=ss,pitch=.07,outline=2,amb=.19,key=.62,fill=.1),(62*SC.PPU,8*SC.PPU)
poses=_h.poses
