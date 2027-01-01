"""Layered weapon art. Each layer is drawn in neutral grey so the game can tint it: finish, grip, engraving and charm
changes made at the gunsmith are therefore visible both in the inspect view and in the character's hand."""
from raster import *
import math
GM=ramp('#2a2a30','#5c5c64','#92929a','#c6c6cc','#fcfcff'); GW=ramp('#3a3a3a','#6a6a6a','#9c9c9c','#cccccc','#f6f6f6'); EN=ramp('#6a6a6a','#a0a0a0','#d8d8d8','#ffffff','#ffffff')
def cv(s): return Canvas(int(190*s)+6,int(74*s)+6,int(52*s)+3,int(34*s)+3,light=(.1,.85,.5))
class P:
    def __init__(p,c,s): p.c,p.s=c,s
    def poly(p,pts,r,**k): p.c.poly([(x*p.s,y*p.s) for x,y in pts],r,**k)
    def tube(p,x0,x1,y,rad,r,bias=0):
        s=p.s; c=p.c; m=(c.X>=x0*s)&(c.X<=x1*s)&(np.abs(c.Y-y*s)<=max(rad*s,.9)); v=(c.Y-y*s)/max(rad*s,.9)
        c._put(m,.30+.62*np.exp(-((v-.38)/.42)**2)+bias-.12*(v<-.3),r)
    def ell(p,x,y,a,b,r,**k): p.c.ellipse((x*p.s,y*p.s),max(a*p.s,.8),max(b*p.s,.8),r,**k)
    def line(p,a,b,col): p.c.line((a[0]*p.s,a[1]*p.s),(b[0]*p.s,b[1]*p.s),col)
REV=dict( # barrel length, bore radius, frame scale, cylinder, lug
 frontier=dict(bl=66,br=4.2,cy=(13,9.5),lug=0), iron=dict(bl=60,br=6,cy=(15,12),lug=1), ranger=dict(bl=78,br=4.4,cy=(13,10),lug=1),
 outlaw=dict(bl=84,br=5.4,cy=(16,12.5),lug=1), antique=dict(bl=70,br=5,cy=(14,11),lug=0,cap=1))
def revolver(q,s,barrel,layer):
    c=cv(s);p=P(c,s); bl=q['bl']*(1,1.22,.72)[barrel]; br=q['br']; a,b=q['cy']; d=GM[0]
    if layer=='m':
        p.tube(22,22+bl,7,br,GM); 
        if q['lug']: p.tube(22,22+bl*.62,7-br-1.8,2.2,GM,-.12)
        else: p.tube(22,22+bl*.55,7-br-1.2,1.5,GM,-.16)
        p.poly([(18+bl,11.4),(21+bl,11.4),(20.5+bl,15),(19+bl,15)],GM)
        if barrel==1: p.tube(17+bl,23+bl,7,br+1,GM,.05)
        if barrel==2:
            for k in range(3): p.line((28+k*7,8.5),(31+k*7,8.5),d)
        p.poly([(-12,12),(24,13.5),(26,10),(26,-3),(18,-7),(-6,-8),(-13,-3),(-15,6)],GM,ny=.4)   # frame
        p.ell(8,4.5,a*.86,b,GM); 
        if s>.5:
            for k in(-5,0,5): p.line((8-a*.6,4.5+k),(8+a*.6,4.5+k+.4),d); p.ell(8+a*.5,4.5+k,1.4,1.2,GM,bias=-.3)
            p.ell(8,4.5,1.6,1.6,GM,bias=.2)
        p.poly([(-12,11),(-8,14),(-12,20),(-17,22),(-15.5,18.5),(-17,13)],GM,ny=.4) # hammer
        if q.get('cap'): p.poly([(20,13),(26,13),(24,17),(21,17)],GM)
        if s>.5:
            for t in range(24): # trigger guard
                an=math.pi+math.pi*t/23; p.ell(3+10*math.cos(an),-7+9*math.sin(an),1.3,1.3,GM,edge=False)
            p.poly([(3,-6),(6,-6),(4,-13),(2,-14)],GM)
        else: p.poly([(-6,-7),(12,-7),(8,-14),(-2,-14)],GM,bias=-.2)
    elif layer=='g':
        p.poly([(-12,3),(-4,-7),(-10,-16),(-16,-30),(-30,-31),(-32,-26),(-24,-12),(-16,2)],GW,ny=.3,folds=(.55/max(s,.3)*s,.07,0))
        if s>.5: p.ell(-15,-12,2,2,GW,bias=.3); 
    elif layer in('e1','e2','e3'):
        n=int(layer[1]); col=lambda k:EN[k]
        if s>.5:
            if n==1:
                for k in range(0,int(bl)-16,7): p.ell(28+k,7.6,1.3,1.1,EN,edge=False)
                for t in range(40): an=t/40*7; p.c.px((-6+t*.14*math.cos(an)*1.1)*s,(2+t*.14*math.sin(an))*s,col(3))
            elif n==2:
                for t in range(120): x=24+t/120*(bl-8); p.c.px(x*s,(7.5+2.2*math.sin(t*.42))*s,col(3)); p.c.px(x*s,(7.5+2.2*math.cos(t*.42))*s,col(1))
                for t in range(50): an=t/50*9; p.c.px((-5+t*.12*math.cos(an))*s,(1+t*.14*math.sin(an))*s,col(3))
            else:
                x=30
                while x<bl+12: p.poly([(x,4.5),(x+3,9),(x+6,4.5)],EN,edge=False); x+=9
                p.ell(-4,3,4.2,4.2,EN); p.ell(-5.6,3.4,1,1.2,GM,bias=-.5); p.ell(-2.4,3.4,1,1.2,GM,bias=-.5); p.poly([(-6,-1),(-2,-1),(-2.6,-3.4),(-5.4,-3.4)],EN)
        else: p.line((26,8),(20+bl,8),col(3)); p.c.px(-4*s,2*s,col(3))
    elif layer=='d':  # leather wrap with bone charm
        p.poly([(-15,-10),(-8,-14),(-12,-22),(-20,-18)],GW,bias=-.1); 
        if s>.5:
            for k in range(3): p.line((-16-k*1.5,-11-k*3.4),(-8-k*2,-15-k*3),GW[0])
            p.line((-28,-31),(-32,-34),GW[3]); p.ell(-31,-33,2.4,1.6,EN)
    return c.finish(rim=None,outline=(14,9,16))
def longgun(kind,s,barrel,layer):
    c=cv(s);p=P(c,s); k=(1,1.14,.8)[barrel]
    G=dict(double=dict(bl=92,br=4,dbl=1,st=1),sawed=dict(bl=46,br=4,dbl=1,st=0),heavy=dict(bl=98,br=5.6,dbl=0,st=1,pump=1),
           hunting=dict(bl=98,br=3.4,st=1,bolt=1),lever=dict(bl=88,br=3.6,st=1,lever=1,tube=1),long=dict(bl=116,br=3.4,st=1,bolt=1,scope=1))[kind]
    bl=min(G['bl']*k,130); br=G['br']
    if layer=='m':
        p.tube(14,14+bl,6,br,GM)
        if G.get('dbl'): p.tube(14,14+bl,6-br*1.2,br*.9,GM,-.12)
        if G.get('tube'): p.tube(20,10+bl*.86,6-br*1.9,2.4,GM,-.1)
        p.poly([(10+bl,6+br),(13+bl,6+br),(12.5+bl,6+br+3),(11+bl,6+br+3)],GM)
        p.poly([(-16,9),(18,10.5),(20,7),(20,-2),(8,-5),(-12,-5),(-18,1)],GM,ny=.45)
        if barrel==1: p.tube(9+bl,15+bl,6,br+1.2,GM,.06)
        if G.get('bolt'): p.tube(-10,8,10.5,2,GM); p.poly([(-8,10),(-5,10),(-9,2),(-12,2)],GM); p.ell(-11,1,2.4,2.4,GM)
        if G.get('dbl'): p.poly([(-14,9),(-10,10),(-15,16),(-18,15)],GM); p.poly([(-8,10),(-4,10.5),(-9,16.5),(-12,15.5)],GM)
        if G.get('scope'): p.tube(-14,34,16.5,3,GM); p.tube(28,38,16.5,4.4,GM); p.tube(-18,-10,16.5,4,GM); p.poly([(-2,10),(1,10),(1,14),(-2,14)],GM); p.poly([(18,9),(21,9),(21,14),(18,14)],GM)
        if s>.5:
            if G.get('lever'):
                for t in range(40): an=math.pi+math.pi*t/39; p.ell(-4+(13)*math.cos(an),-5+9*math.sin(an),1.4,1.4,GM,edge=False)
            else:
                for t in range(26): an=math.pi+math.pi*t/25; p.ell(0+9*math.cos(an),-5+7.5*math.sin(an),1.2,1.2,GM,edge=False)
            p.poly([(-1,-4),(2,-4),(0,-10),(-2,-10)],GM)
    elif layer=='g':
        if G['st']: p.poly([(-14,8),(-12,-5),(-22,-8),(-47,-19),(-50,-17),(-50,3),(-46,5),(-26,3)],GW,ny=.45,folds=(.35,.06,0))
        else: p.poly([(-14,8),(-11,-5),(-18,-18),(-27,-20),(-30,-15),(-22,0)],GW,ny=.35)
        if G.get('pump'): p.poly([(40,1),(72,1),(72,-7),(70,-8),(42,-8),(40,-7)],GW,ny=.6,folds=(1.4,.12,0))
        elif G.get('dbl'): p.poly([(20,-1),(50 if kind=='double' else 36,-1),(44 if kind=='double' else 32,-7),(20,-6)],GW,ny=.5)
        else: p.poly([(18,2),(bl*.62,2),(bl*.6,-3.5),(20,-6)],GW,ny=.5)
    elif layer in('e1','e2','e3'):
        n=int(layer[1])
        if s>.5:
            for t in range(60):
                an=t/60*(8+n*3); p.c.px((-2+t*.13*math.cos(an)*1.3)*s,(2+t*.07*math.sin(an))*s,EN[3])
            for x in range(24,int(bl),(9,6,11)[n-1]):
                if n==1: p.ell(x,6.5,1.3,1.1,EN,edge=False)
                elif n==2: p.line((x,5),(x+3,8),EN[3]); p.line((x+3,8),(x+6,5),EN[1])
                else: p.poly([(x,4),(x+3,8.5),(x+6,4)],EN,edge=False)
        else: p.line((22,7),(8+bl,7),EN[3])
    elif layer=='d':
        if G['st']: p.poly([(-30,2),(-38,3),(-38,-14),(-30,-11)],GW,bias=-.1)
        else: p.poly([(-17,-4),(-14,-9),(-20,-14),(-25,-9)],GW,bias=-.1)
        if s>.5: p.ell(-34,-17,1.6,2.6,EN)
    return c.finish(rim=None,outline=(14,9,16))
def export(add):
    for s,t in((1.0,'big'),(.235,'hand')):
        for k,q in REV.items():
            for b in range(3): add(f'w_{k}_m{b}_{t}',revolver(q,s,b,'m'),(52*s+3,34*s+3))
            for l in('g','e1','e2','e3','d'): add(f'w_{k}_{l}_{t}',revolver(q,s,0,l),(52*s+3,34*s+3))
        for k in('double','sawed','heavy','hunting','lever','long'):
            for b in range(3): add(f'w_{k}_m{b}_{t}',longgun(k,s*(1 if s==1 else 1.12),b,'m'),None)
            for l in('g','e1','e2','e3','d'): add(f'w_{k}_{l}_{t}',longgun(k,s*(1 if s==1 else 1.12),0,l),None)
PIV=lambda s:(52*s+3,34*s+3)
