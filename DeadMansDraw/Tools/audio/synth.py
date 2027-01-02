#!/usr/bin/env python3
"""Synthesises the complete original soundtrack and effects set (no samples are used).  Usage: python3 synth.py [sfx|music]"""
import numpy as np,os,sys,subprocess,wave,re
from scipy.signal import lfilter,butter,sosfilt,fftconvolve
from multiprocessing import Pool
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/DeadMansDraw/Resources/Audio'); SR=32000
R=np.random.RandomState(1)
def T(d): return np.arange(int(d*SR))/SR
def noise(d): return R.uniform(-1,1,int(d*SR))
def filt(x,f,t='low',o=2): return sosfilt(butter(o,np.clip(np.array(f)/(SR/2),.0005,.98),t,output='sos'),x)
def env(d,a=.002,k=6.): t=T(d); return np.minimum(t/a,1)*np.exp(-t*k)
def mixin(buf,x,at,g=1.,pan=0.):
    i=int(at*SR); 
    if i>=buf.shape[1]: return
    n=min(len(x),buf.shape[1]-i); buf[0,i:i+n]+=x[:n]*g*min(1,1-pan); buf[1,i:i+n]+=x[:n]*g*min(1,1+pan)
def add(*xs):
    n=max(map(len,xs)); o=np.zeros(n)
    for x in xs: o[:len(x)]+=x
    return o
def at(x,t): return np.concatenate([np.zeros(int(t*SR)),x])
def verb(x,d=1.6,wet=.3,lp=3800):
    ir=filt(np.random.RandomState(5).randn(int(d*SR))*np.exp(-T(d)*5.2/d),lp); ir/=np.sqrt((ir**2).sum()); return add(x,fftconvolve(x,ir)*wet)
NOTE={k:i for i,k in enumerate('C C# D D# E F F# G G# A A# B'.split())}; NOTE.update({'Db':1,'Eb':3,'Gb':6,'Ab':8,'Bb':10})
def hz(n): m=re.match(r'([A-G][#b]?)(-?\d)',n); return 440*2**((NOTE[m[1]]+12*(int(m[2])+1)-69)/12)
# ---------------------------------------------------------------- instruments
def pluck(f,d,bright=.5,dec=.996,body=True):
    n=int(d*SR); P=SR/f; p=int(P-.5); fr=P-.5-p; b=np.zeros(n); ex=filt(R.uniform(-1,1,p+1),900+6500*bright); ex-=ex.mean(); b[:len(ex)]=ex[:n]
    a=np.zeros(p+3); a[0]=1; g=dec**(110/max(f,60))*.9995; a[p]-=g*.5*(1-fr); a[p+1]-=g*.5; a[p+2]-=g*.5*fr; y=lfilter([1],a,b)
    if body: y=y+.5*filt(y,[90,240],'band')+.3*filt(y,[380,620],'band')
    return y/(np.abs(y).max()+1e-9)*np.minimum(1,(n-np.arange(n))/(.03*SR))
def piano(f,d): t=T(d); y=sum(np.sin(2*np.pi*f*k*(1+.0006*k*k)*t+k)*np.exp(-t*(2.2+k*.9))/k**1.1 for k in range(1,9)); y+=.5*sum(np.sin(2*np.pi*f*1.006*k*t)*np.exp(-t*(2.4+k))/k for k in range(1,6)); return y/3*np.minimum(1,t/.002)
def whistle(f,d): t=T(d); v=1+.006*np.sin(2*np.pi*5.4*t)*np.clip(t*3-.4,0,1); gl=1-.05*np.exp(-t*26); ph=2*np.pi*np.cumsum(f*v*gl)/SR; e=np.minimum(t/.06,1)*np.clip((d-t)/.09,0,1); return (np.sin(ph)+.07*np.sin(2*ph)+.05*filt(noise(d)[:len(t)],[f*.9,f*1.2],'band')*4)*e*.8
def saw(f,t,n=14): return sum(np.sin(2*np.pi*f*k*t+k*.7)/k for k in range(1,n) if f*k<SR*.45)
def harm(f,d): t=T(d); tr=1+.22*np.sin(2*np.pi*5.1*t); e=np.minimum(t/.05,1)*np.clip((d-t)/.07,0,1); y=saw(f,t,12)+.7*saw(f*1.004,t,12); return filt(y,[350,3000],'band')*e*tr*.45
def pad(f,d,lp=900): t=T(d); e=np.clip(t/min(1.4,d*.4),0,1)*np.clip((d-t)/min(1.2,d*.35),0,1); return filt(sum(saw(f*q,t,9) for q in(.996,1,1.005)),lp)*e*.35
def choir(f,d): t=T(d); e=np.clip(t/.35,0,1)*np.clip((d-t)/.4,0,1); x=sum(saw(f*q,t+.00014*np.sin(2*np.pi*(4.6+q)*t),16) for q in(.995,1,1.006)) ; return (filt(x,[420,760],'band')+.5*filt(x,[950,1300],'band'))*e*.55
def brass(f,d): t=T(d); e=np.minimum(t/.045,1)*np.clip((d-t)/.08,0,1)*(.75+.25*np.exp(-t*5)); v=1+.005*np.sin(2*np.pi*5.6*t)*np.clip(t*3-.6,0,1); ph=np.cumsum(f*v)/SR; y=sum(np.sin(2*np.pi*k*ph)/k**(.9+.5*np.exp(-t*12)) for k in range(1,13) if f*k<SR*.45); return filt(y,[280,4200],'band')*e*.42
def bell(f,d=4.): t=T(d); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in((.5,.5,.7),(1,1,1),(1.19,.6,1.3),(1.5,.35,1.7),(2,.5,2.2),(2.74,.3,3.2),(4.1,.2,5)))*np.minimum(1,t/.002)*.35
def kick(f=52,d=.5): t=T(d); return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*34))/5))*np.exp(-t*8)
def tom(f=88,d=.6): t=T(d); return np.sin(2*np.pi*(f*t+5*(1-np.exp(-t*22))/3))*np.exp(-t*6.5)+.12*filt(noise(d),1800)*np.exp(-t*40)
def snare(d=.22): t=T(d); return filt(noise(d),[900,7000],'band')*np.exp(-t*20)*.9+np.sin(2*np.pi*185*t)*np.exp(-t*24)*.5
def shaker(d=.07): return filt(noise(d),5200,'high')*env(d,.012,48)*.8
def block(f=900): t=T(.09); return np.sin(2*np.pi*f*t)*np.exp(-t*60)+.5*np.sin(2*np.pi*f*1.52*t)*np.exp(-t*80)
# ---------------------------------------------------------------- sequencer
CH={'m':(0,3,7),'':(0,4,7),'7':(0,4,7,10),'m7':(0,3,7,10),'sus':(0,5,7),'dim':(0,3,6),'5':(0,7,12)}
def chord(s,o=3):
    m=re.match(r'([A-G][#b]?)(.*)',s); b=hz(m[1]+str(o)); return [b*2**(i/12) for i in CH[m[2]]]
class Song:
    def __init__(s,bpm,bars,beats=4,tail=0): s.b=60/bpm; s.beats=beats; s.len=bars*beats*s.b; s.N=int(s.len*SR); s.buf=np.zeros((2,s.N+SR*8))
    def put(s,x,beat,g=1,pan=0): mixin(s.buf,x,beat*s.b,g,pan)
    def mel(s,txt,inst,start=0,g=.3,pan=0,leg=1.):
        b=start
        for tok in txt.split():
            n,d=tok.split(':'); d=float(d)
            if n!='-': s.put(inst(hz(n),d*s.b*leg),b,g,pan)
            b+=d
    def chords(s,prog,per,fn):
        for i,c in enumerate(prog): fn(c,i*per)
    def out(s,name,wet=.25,rd=1.8,gain=.84,loop=True):
        L=[verb(c,rd,wet)[:s.N+SR*8] for c in s.buf]; x=np.array(L)
        if loop: t=x[:,s.N:]; x=x[:,:s.N].copy(); k=min(t.shape[1],s.N); x[:,:k]+=t[:,:k]
        else: x=x*np.clip((x.shape[1]-np.arange(x.shape[1]))/(SR*2),0,1)
        x=np.array([filt(c,35,'high') for c in x]); x/=np.abs(x).max()+1e-9; x=np.tanh(x*1.5)/np.tanh(1.5)*gain; save(name,x,True)
def save(name,x,music=False):
    os.makedirs(OUT,exist_ok=True); x=np.atleast_2d(x); w=f'{OUT}/{name}.wav'
    with wave.open(w,'wb') as f: f.setnchannels(x.shape[0]); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x,-1,1).T*32000).astype('<i2').tobytes())
    if music: subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-c:a','libvorbis','-q:a','2.5',f'{OUT}/{name}.ogg'],check=True); os.remove(w)
def arp(s,prog,per,pat,g=.22,o=3,inst=None,d=2.2,step=.5,pan=-.25,bright=.45):
    for i,c in enumerate(prog):
        ns=chord(c,o); ns=ns+[n*2 for n in ns]+[ns[0]*4]
        for k in range(int(per/step)):
            p=pat[k%len(pat)]
            if p!='.': s.put((inst or (lambda f,d:pluck(f,d,bright)))(ns[int(p)],d*s.b*.6),i*per+k*step,g*(1.15 if k%4==0 else .9)*R.uniform(.9,1.1),pan)
def strum(s,c,b,g=.16,o=3,up=False,d=.5,pan=.3):
    ns=chord(c,o)+[2*n for n in chord(c,o)[:2]]
    for j,n in enumerate(ns[::-1] if up else ns): mixin(s.buf,pluck(n,d,.7,.99),b*s.b+j*.011,g,pan)
def m_menu():
    s=Song(74,16); P='Dm Bb F C Dm Bb Gm A Dm F C Gm Bb F A Dm'.split(); arp(s,P,4,'03143121',.24); 
    for i,c in enumerate(P): s.put(pluck(chord(c,2)[0],3,.3),i*4,.34); s.put(pad(chord(c,3)[0],4.4*s.b),i*4,.20,-.3); s.put(pad(chord(c,3)[2],4.4*s.b),i*4,.16,.3)
    s.mel('-:16 A4:1.5 D5:.5 F5:2 E5:1 D5:1 C5:2 D5:1.5 A4:.5 Bb4:2 A4:4 A4:1.5 D5:.5 F5:2 G5:1 F5:1 E5:2 D5:1.5 E5:.5 F5:1 D5:1 D5:3 -:1 ',whistle,0,.24,.1)
    for b in(0,16,32,48): s.put(bell(hz('D3')),b,.20,.2)
    for i in range(8,16): s.put(tom(70),i*4,.3); s.put(tom(70),i*4+2.5,.16); s.put(tom(92),i*4+3,.2)
    s.out('mus_menu',.34,2.6)
def m_town():
    s=Song(108,16); P='G C G D G C D G Em C G D C G D G'.split()
    for i,c in enumerate(P):
        s.put(pluck(chord(c,2)[0],.9,.4),i*4,.36); s.put(pluck(chord(c,2)[2]*.5*(2 if chord(c,2)[2]<90 else 1),.9,.4),i*4+2,.32)
        for k in(1,3): strum(s,c,i*4+k,.13); strum(s,c,i*4+k+.5,.07,up=True)
        for k in range(8): s.put(shaker(),i*4+k*.5,.09 if k%2 else .05,.4)
    s.mel('D5:1 B4:.5 G4:.5 A4:1 B4:1 C5:1.5 B4:.5 A4:1 G4:1 B4:1 D5:1 E5:1 D5:1 A4:3 -:1 D5:1 B4:.5 G4:.5 A4:1 B4:1 C5:1 E5:1 D5:1 C5:1 B4:1 A4:1 F#4:1 A4:1 G4:3 -:1',harm,0,.17,.2,.9)
    s.mel('-:32 E5:.5 D5:.5 B4:1 G4:1 B4:1 C5:.5 D5:.5 E5:1 G5:1 E5:1 D5:1.5 B4:.5 G4:2 A4:3 -:1 E5:1 C5:1 G4:1 C5:1 D5:1 B4:1 G4:2 A4:1 B4:1 C5:1 A4:1 G4:3 -:1',lambda f,d:pluck(f,d+.3,.8),0,.26,-.2); s.out('mus_town',.18,1.2)
def m_saloon():
    s=Song(122,16); P='C C F C C A7 D7 G7 C C F C F C G7 C'.split()
    for i,c in enumerate(P):
        for k in(0,2): s.put(piano(chord(c,2)[0 if k==0 else 2],.5),i*4+k,.34,-.2)
        for k in(1,3): [s.put(piano(f,.3),i*4+k,.13,-.1) for f in chord(c,4)]
    s.mel('E5:.5 G5:.5 A5:.5 G5:1 E5:.5 C5:1 D5:.5 E5:.5 G5:1 E5:2 A5:.5 C6:.5 A5:.5 F5:1 A5:.5 F5:1 G5:1 E5:1 C5:2 E5:.5 G5:.5 A5:.5 G5:1 E5:.5 G5:1 C#5:.5 E5:.5 G5:.5 A5:1 G5:.5 E5:1 F#5:.5 A5:.5 C6:.5 A5:1 F#5:.5 D5:1 G5:.5 F5:.5 D5:.5 B4:1.5 -:1 E5:.5 G5:.5 A5:.5 G5:1 E5:.5 C5:1 D5:.5 E5:.5 G5:1 E5:2 A5:.5 C6:.5 A5:.5 F5:1 A5:.5 F5:1 G5:1 E5:1 C5:2 A5:1 F5:.5 A5:.5 C6:1 A5:1 G5:1 E5:.5 G5:.5 C6:2 B5:.5 G5:.5 F5:.5 D5:.5 B4:1 G4:1 C5:1 E5:.5 G5:.5 C6:2',piano,0,.26,.2); s.out('mus_saloon',.14,.8)
def m_desert():
    s=Song(70,16); P='Am Am F G Am Am Dm E Am C G Dm F C E Am'.split(); arp(s,P,4,'0.2.3.1.',.24,step=.5,d=4)
    for i,c in enumerate(P): s.put(pluck(chord(c,2)[0],4,.25),i*4,.26); s.put(pad(chord(c,3)[0],4.5*s.b,600),i*4,.2,-.4); s.put(pad(chord(c,3)[1]*2,4.5*s.b,700),i*4,.08,.4)
    s.mel('-:8 E5:3 D5:.5 C5:.5 D5:4 -:8 F5:2 E5:1 D5:1 E5:4 -:4 G5:2 E5:2 D5:3 C5:1 A4:4 -:4 E5:2 D5:1 C5:1 B4:4 A4:4',whistle,0,.13,.35); s.mel('-:20 A3:1 C4:1 E4:2 -:16 A3:1 G3:1 E3:2 -:20',harm,0,.09,-.4); s.out('mus_desert',.45,3.2)
def m_canyon():
    s=Song(88,12); P='Em Em C B7 Em Em Am B7 Em G C B7'.split(); arp(s,P,4,'0..2.1.0',.24,2,bright=.3)
    for i,c in enumerate(P):
        s.put(pad(chord(c,2)[0],4.4*s.b,420),i*4,.34); 
        for k,g in((0,.4),(1.5,.22),(2,.3),(3.5,.2)): s.put(tom(62 if k<2 else 80),i*4+k,g,-.2)
        s.put(block(700),i*4+1,.06,.5); s.put(block(900),i*4+3,.06,.5)
    s.mel('-:16 B4:2 E5:1 F#5:1 G5:3 F#5:1 E5:2 C5:2 B4:4 -:16',brass,0,.14,.25); s.out('mus_canyon',.36,2.6)
def m_ghost():
    s=Song(58,12); 
    for i,c in enumerate('Bbm Gb Bbm Ebm Bbm Gb Fdim F Bbm Ebm Gb Bbm'.split()): [s.put(pad(f*q,4.8*s.b,520),i*4,.17,p) for f,q,p in((chord(c,2)[0],1,0),(chord(c,3)[1],1.003,-.5),(chord(c,3)[2],.997,.5))]; s.put(choir(chord(c,3)[0],4.4*s.b),i*4,.06)
    s.mel('F5:2 Gb5:1 F5:5 -:4 Db5:2 C5:2 -:4 Bb4:3 -:1 F5:2 Gb5:1 A5:1 Bb5:4 -:8 Db5:1 C5:1 Bb4:2 -:8',lambda f,d:bell(f*.5,3.5),0,.15,.2); s.mel('-:18 Bb2:1 Db3:1 F3:4 -:10 Bb2:1 A2:1 Bb2:4',lambda f,d:pluck(f,d+2,.3),0,.25,-.3); t=T(s.len+8)[:s.buf.shape[1]]; w=filt(noise(len(t)/SR+.01)[:len(t)],[240,620],'band')*(.5+.5*np.sin(2*np.pi*t/s.len*3))*.10; s.buf[0]+=w; s.buf[1]+=np.roll(w,900); s.out('mus_ghost',.5,4)
def m_ridge():
    s=Song(80,16,3); P='D A Bm G D A G A D Bm G A G D A D'.split()
    for i,c in enumerate(P):
        ns=chord(c,3)+[2*n for n in chord(c,3)]
        for k,j in enumerate((0,2,3,4,3,2)): s.put(pluck(ns[j],1.6,.45),i*3+k*.5,.24*(1.2 if k==0 else .9),-.25)
        s.put(pluck(chord(c,2)[0],2.4,.3),i*3,.28); s.put(pad(chord(c,3)[0]*2,3.5*s.b,900),i*3,.10,.4); s.put(pad(chord(c,3)[2],3.5*s.b,700),i*3,.10,-.4)
    s.mel('-:12 A4:1 D5:1 F#5:1 E5:2 C#5:1 D5:1 B4:1 G4:1 A4:3 F#5:2 E5:1 D5:2 B4:1 G4:1 B4:1 D5:1 C#5:3 B4:1 D5:1 G5:1 F#5:2 D5:1 E5:1 D5:1 C#5:1 D5:3',lambda f,d:add(whistle(f,d)*.7,pad(f,d+.3,1400)*.6),0,.2,.15); s.out('mus_ridge',.36,2.6)
def m_combat():
    s=Song(138,16); P='Em Em C D Em Em Am B7 Em G D A C G B7 Em'.split()
    for i,c in enumerate(P):
        for k in(0,1,2,3): s.put(kick(50),i*4+k,.5); 
        for k in(1,3): s.put(snare(),i*4+k,.24)
        for k in range(16): 
            if k%4!=1: s.put(tom(84 if k%4 else 64,.25),i*4+k*.25,.13,.2)
        for k in(0,.5,.75,1,1.5,1.75,2,2.5,2.75,3,3.5,3.75): strum(s,c,i*4+k,.10 if k%1 else .15,2,d=.22)
        s.put(pluck(chord(c,1)[0]*2,.5,.6),i*4,.42);s.put(pluck(chord(c,1)[0]*2,.5,.6),i*4+1.5,.34);s.put(pluck(chord(c,1)[2]*2,.5,.6),i*4+2.5,.34)
    s.mel('E5:1.5 B4:.5 E5:1 G5:1 F#5:1 E5:1 D5:1 B4:1 C5:1.5 D5:.5 E5:1 G5:1 F#5:3 -:1 E5:1.5 B4:.5 E5:1 G5:1 A5:1 G5:1 F#5:1 E5:1 C5:1 E5:1 A5:1 G5:1 F#5:3 -:1',brass,0,.17,.2); s.mel('-:32 B5:1 G5:1 E5:2 D5:1 G5:1 B5:2 A5:1.5 F#5:.5 D5:2 E5:1 C#5:1 A4:2 C5:1 E5:1 G5:2 B5:1 G5:1 D5:2 D#5:1 F#5:1 A5:1 B5:1 E5:3 -:1',lambda f,d:add(brass(f,d),whistle(f*2,d)*.35),0,.17,.1); s.out('mus_combat',.18,1.2)
def m_duel():
    s=Song(60,12); 
    for i in range(12):
        b=i*4; s.put(kick(44),b,.34); s.put(kick(44),b+.32,.24); s.put(kick(44),b+2,.3); s.put(kick(44),b+2.32,.2)
        for k in range(4): s.put(block(1500+300*(k%2)),b+k,.05,.3)
    for b,c in((0,'D2'),(16,'D2'),(32,'Bb1')): s.put(pad(hz(c),16.5*s.b,300),b,.4); s.put(pad(hz(c)*1.5,16.5*s.b,420),b,.16,.4)
    s.mel('-:6 A4:1 D5:1 -:12 A4:1 Bb4:1 A4:2 -:10 D5:.5 F5:.5 E5:3 -:10',lambda f,d:pluck(f,d+2.5,.7,.997),0,.24,-.2); s.put(bell(hz('D3'),5),0,.22); s.put(bell(hz('D3'),5),32,.2); s.mel('-:36 A5:3 -:9',whistle,0,.07,.5); s.out('mus_duel',.5,3.6)
def m_boss():
    s=Song(148,16); P='Cm Cm Ab G Cm Cm Fm G Cm Eb Ab Db Fm Cm G Cm'.split()
    for i,c in enumerate(P):
        for k in(0,.75,1.5,2,2.75,3.5): s.put(kick(46),i*4+k,.52)
        for k in(1,3): s.put(snare(.3),i*4+k,.26)
        for k in range(8): s.put(tom((58,58,76,58,92,58,76,104)[k],.35),i*4+k*.5,.22,(-.3,.3)[k%2])
        for k in np.arange(0,4,.5): s.put(pluck(chord(c,2)[0]*(1 if k%1==0 else 1),.3,.7,.985),i*4+k,.3)
        for f in chord(c,3): s.put(choir(f,3.8*s.b),i*4,.11)
        strum(s,c,i*4,.18,2); strum(s,c,i*4+2.5,.14,2)
    s.mel('G4:1 C5:1 Eb5:2 D5:1 C5:1 G4:2 Ab4:1 C5:1 Eb5:1 F5:1 D5:3 -:1 G4:1 C5:1 Eb5:2 F5:1 Eb5:1 C5:2 F5:1 Ab5:1 G5:1 F5:1 G5:3 -:1 C6:2 G5:1 Eb5:1 Bb5:2 G5:2 Ab5:1 Eb5:1 C5:2 Db5:1 F5:1 Ab5:2 C6:2 Ab5:2 G5:2 Eb5:2 D5:1 F5:1 B5:2 C6:3 -:1',brass,0,.2,.1)
    for b in(0,16,32,48): s.put(bell(hz('C3'),4),b,.24)
    s.out('mus_boss',.24,1.7)
def m_story():
    s=Song(64,12); P='Dm Am Bb F Gm Dm A A Bb C Dm Dm'.split(); arp(s,P,4,'02343230',.26,pan=0)
    for i,c in enumerate(P): s.put(pad(chord(c,3)[0],4.5*s.b,800),i*4,.16,-.4); s.put(pad(chord(c,3)[2],4.5*s.b,800),i*4,.14,.4); s.put(pad(chord(c,4)[1],4.5*s.b,1200),i*4,.06)
    s.mel('-:16 D5:2 Bb4:1 A4:1 F4:3 G4:1 A4:4 -:4 F5:2 D5:2 E5:2 C5:2 D5:4 -:4',lambda f,d:pad(f,d+.4,1800),0,.24); s.out('mus_story',.42,3)
def m_stings():
    s=Song(100,3); [s.put(brass(hz(n),d*s.b),b,.3) for n,b,d in(('D5',0,.5),('D5',.5,.5),('A5',1,1.5),('G5',2.5,.5),('F#5',3,1),('A5',4,4))]; [s.put(brass(hz(n),4*s.b),4,.16,.3) for n in('D4','F#4','D5')]; [strum(s,'D',b,.2,2,d=2) for b in(0,1,3,4)]; [s.put(snare(),b,.2) for b in(3,3.25,3.5,3.75)]; s.put(kick(),4,.5); s.out('mus_victory',.3,2,loop=False)
    s=Song(56,3); [s.put(bell(hz('D3'),6),b,.3) for b in(0,4)]; s.mel('A4:1 F4:1 E4:1 D4:5',whistle,1,.2); [s.put(pad(hz(n),8*s.b,500),0,.22) for n in('D2','A2','F3')]; s.out('mus_death',.45,3,loop=False)
# ---------------------------------------------------------------- effects
def n1(x,g=.9): return x/(np.abs(x).max()+1e-9)*g
def shot(body,crack,dec,lp,tail=.5,g=.95):
    d=.9+tail; x=filt(noise(d),lp)*env(d,.0006,dec)+np.sin(2*np.pi*(body*T(d)+9*(1-np.exp(-T(d)*60))/6))*env(d,.0006,dec*.8)*1.1+filt(noise(d),2600,'high')*env(d,.0003,70)*crack; x=np.tanh(x*2.4); return n1(verb(x,1.1+tail,.34,2600),g)
def chirps(d,n,f0,f1,l=.09,seed=3):
    Q=np.random.RandomState(seed); o=np.zeros(int(d*SR))
    for _ in range(n):
        f=Q.uniform(f0,f1); t=T(l); y=np.sin(2*np.pi*(f*t+Q.uniform(-4000,4000)*t*t))*np.sin(np.pi*t/l)**2; i=Q.randint(0,len(o)-len(y)*4)
        for k in range(Q.randint(1,4)): o[i+k*len(y):i+(k+1)*len(y)]+=y*Q.uniform(.2,.8)
    return o
def loopy(x,f=1.): n=int(f*SR); w=np.linspace(0,1,n); y=x[:-n].copy(); y[:n]=y[:n]*w+x[-n:]*(1-w); return y
def wind(d,lo,hi,sp,seed=0): t=T(d); m=.55+.3*np.sin(2*np.pi*t*sp+seed)+.15*np.sin(2*np.pi*t*sp*2.7+1); return filt(noise(d),[lo,hi],'band')*m
def metal(f,d=.3,k=14): t=T(d); return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*k*(1+i*.3))/(i+1) for i,r in enumerate((1,1.71,2.43,3.3,4.6)))
def sfx():
    S={}; t=T; C=lambda g=1:filt(noise(.03),2200,'high')*env(.03,.0005,160)*g
    S['shot_rev']=shot(95,.9,13,3800); S['shot_heavy']=shot(64,1,8.5,3000,.8); S['shot_shotgun']=shot(56,.7,8,2400,.9); S['shot_rifle']=shot(110,1.5,11,5600,1.0); S['shot_far']=n1(filt(shot(80,.3,9,1400,1),900),.5)
    S['dry']=n1(add(C(),metal(2100,.06,70)*.3),.5); S['cock']=n1(add(C(),at(C(1.2),.07),at(metal(1500,.08,60)*.4,.07)),.6); S['reload']=n1(add(metal(2400,.1,50)*.5,C(.8),at(C(.5),.05)),.55); S['reload_end']=n1(add(C(),at(metal(900,.16,30),.02),at(C(1.4),.11)),.7)
    S['draw']=n1(add(filt(noise(.16),[700,3000],'band')*env(.16,.05,16),at(metal(1300,.1,40)*.5,.10),at(C(),.11)),.7); S['holster']=n1(add(filt(noise(.2),[300,1700],'band')*env(.2,.03,18),at(C(.4),.12)),.5); S['throw']=n1(filt(noise(.25),[500,2200],'band')*np.sin(np.pi*t(.25)/.25)**2,.5)
    S['explosion']=n1(verb(np.tanh((filt(noise(2.2),900)*env(2.2,.002,2.6)*1.6+np.sin(2*np.pi*(38*t(2.2)+6*(1-np.exp(-t(2.2)*18))))*env(2.2,.002,3)*1.3)*2),1.8,.4,1500),.98)
    f=t(.4); S['ricochet']=n1((np.sin(2*np.pi*(3600*f-2900*f*f))*.7+filt(noise(.4),3000,'high')*.2)*env(.4,.002,9),.5); S['hit_flesh']=n1(filt(noise(.16),900)*env(.16,.001,30)+np.sin(2*np.pi*90*t(.16))*env(.16,.001,26),.7); S['hit_wood']=n1(add(filt(noise(.14),[300,2600],'band')*env(.14,.0006,34),block(420)*.8),.6); S['hit_dirt']=n1(filt(noise(.18),1300)*env(.18,.002,26),.5); S['hit_metal']=n1(add(metal(820,.5,9),C(1.5)),.6)
    S['glass']=n1(sum(at(metal(R.uniform(2400,6000),.3,18)*R.uniform(.2,1),R.uniform(0,.18))[:int(.5*SR)] if 0 else np.pad(at(metal(R.uniform(2400,6000),.3,18)*R.uniform(.2,1),R.uniform(0,.18)),(0,SR))[:int(.55*SR)] for _ in range(12)),.5)
    for i in(1,2): S[f'step_dirt{i}']=n1(filt(noise(.11),[180+i*60,1500],'band')*env(.11,.008,38),.32); S[f'step_wood{i}']=n1(add(tom(120+i*22,.12)*.9,filt(noise(.06),1600)*env(.06,.002,60)*.5),.36)
    S['jump']=n1(filt(noise(.14),[300,1400],'band')*env(.14,.03,20),.3); S['land']=n1(add(tom(70,.2),filt(noise(.16),900)*env(.16,.002,24)),.5); S['roll']=n1(filt(noise(.42),[200,1100],'band')*np.sin(np.pi*t(.42)/.42)*(1+.5*np.sin(2*np.pi*9*t(.42))),.45); S['hurt']=n1(add(filt(noise(.2),700)*env(.2,.001,20),filt(saw(132,t(.24),12)*env(.24,.01,13),[300,1500],'band')*1.4),.7); S['die']=n1(add(filt(saw(118,t(.5),12)*(1-t(.5)*.8)*env(.5,.02,6),[260,1200],'band')*1.5,at(tom(60,.4),.42)),.7)
    S['hoof']=n1(add(block(340),tom(110,.1)*.6,filt(noise(.05),900)*env(.05,.002,60)),.5); q=t(1.1); S['neigh']=n1(filt(saw(1,np.cumsum((700+260*np.sin(np.pi*q/1.1)-300*q)*(1+.10*np.sin(2*np.pi*15*q)))/SR,10),[500,3200],'band')*np.sin(np.pi*q/1.1)**.6,.5)
    S['door']=n1(add(filt(saw(1,np.cumsum(90+60*np.sin(9*t(.4)))/SR,20),[500,2200],'band')*np.sin(np.pi*t(.4)/.4)*.5,at(tom(90,.25),.36),at(C(.6),.36)),.55); S['chest']=n1(add(C(),at(filt(saw(1,np.cumsum(140+90*t(.35))/SR,16),[500,2000],'band')*env(.35,.05,6)*.5,.05),at(tom(100,.2),.3)),.55); S['coin']=n1(add(metal(3100,.25,16),at(metal(4150,.3,13),.06)),.45); S['buy']=n1(add(metal(3100,.2,16),at(metal(3700,.2,16),.07),at(metal(4650,.35,11),.14)),.5)
    S['ui_move']=n1(block(620),.28); S['ui_ok']=n1(add(block(520),at(block(780),.05),C(.3)),.4); S['ui_back']=n1(add(block(560),at(block(390),.05)),.34); S['ui_error']=n1(add(tom(130,.14),at(tom(110,.18),.1)),.4); S['page']=n1(filt(noise(.28),2400,'high')*np.sin(np.pi*t(.28)/.28)**2*(1+.6*np.sin(2*np.pi*23*t(.28))),.3); S['card']=n1(filt(noise(.09),2600,'high')*env(.09,.01,40),.4); S['chip']=n1(add(metal(2700,.08,60),at(metal(2950,.09,50),.04)),.4)
    g=lambda L:n1(verb(sum(np.pad(at(pluck(hz(n),1.2,.7),b),(0,3*SR))[:int(2.6*SR)] for n,b in L),1.4,.3),.6); S['quest_new']=g((('D4',0),('A4',.1),('D5',.2),('F5',.34))); S['quest_done']=g((('D4',0),('F#4',.09),('A4',.18),('D5',.27),('F#5',.42),('A5',.42))); S['levelup']=g((('G3',0),('D4',.07),('G4',.14),('B4',.21),('D5',.28),('G5',.4))); S['pickup']=g((('A4',0),('E5',.07)))[:int(.8*SR)]*.8; S['secret']=g((('E4',0),('G4',.14),('B4',.28),('D#5',.42),('F#5',.6)))
    S['bell']=n1(verb(bell(hz('D4'),4),2,.3),.7); S['signal']=n1(add(verb(bell(hz('A5'),2),1,.2),C(3),snare(.2)*.8),.95); S['heart']=n1(add(kick(48,.3),at(kick(42,.35)*.8,.19)),.8); S['tick']=n1(block(1800),.35)
    q=t(.34); cr=filt(saw(1,np.cumsum(620-380*q)/SR,20)*(.6+.4*np.sign(np.sin(2*np.pi*46*q))),[700,3400],'band')*env(.34,.02,5); S['crow']=n1(verb(add(cr,at(cr*.9,.42)),1,.25),.5); q=t(2.6); S['howl']=n1(verb(np.sin(2*np.pi*np.cumsum(330+190*np.sin(np.pi*np.clip(q/2.6,0,1))**.5+5*np.sin(2*np.pi*5*q))/SR)*np.sin(np.pi*q/2.6)**.7,2.4,.6),.5); S['bite']=n1(add(filt(saw(92,t(.25),20),[200,1500],'band')*(1+np.sin(2*np.pi*38*t(.25)))*env(.25,.01,12),at(C(2),.1)),.6)
    S['thunder']=n1(filt(noise(4),240)*env(4,.03,1.1)*(1+.7*np.sin(2*np.pi*2.3*t(4))*np.exp(-t(4)))+filt(noise(4),1500)*env(4,.01,7)*.25,.85); S['whip']=n1(add(filt(noise(.14),[900,3600],'band')*(t(.14)/.14)**3,at(C(6),.135)),.7); S['punch']=n1(add(tom(80,.2),filt(noise(.1),1600)*env(.1,.001,40)),.7); S['glint']=n1(metal(5200,.5,9)*np.minimum(1,t(.5)/.03),.3); S['fuse']=n1(filt(noise(.5),4200,'high')*(.7+.3*np.sign(np.sin(2*np.pi*31*t(.5)))),.2); S['laugh']=n1(sum(np.pad(at(filt(saw(112-k*5,t(.13),14)*env(.13,.02,12),[350,1300],'band'),k*.17),(0,SR*2))[:int(1.3*SR)] for k in range(6)),.6); S['bodyfall']=n1(add(tom(56,.3),at(filt(noise(.2),800)*env(.2,.004,20),.03)),.6); S['eat']=n1(add(C(2),at(filt(noise(.08),1800)*env(.08,.004,40),.12),at(filt(noise(.08),1500)*env(.08,.004,40),.24)),.4); S['gulp']=n1(add(tom(210,.1),at(tom(180,.1),.16),at(tom(160,.12),.32)),.45)
    for i,f in enumerate((96,138,190)): S[f'voice{i}']=n1(filt(saw(f,t(.06),16)*np.sin(np.pi*t(.06)/.06),[350,1700],'band'),.28)
    d=9; S['amb_wind']=loopy(wind(d,180,620,.22))*.9; S['amb_town']=loopy(n1(wind(d,200,500,.2)*.5+chirps(d,16,2600,4200)*.25+filt(noise(d),[250,800],'band')*.05*(1+np.sin(2*np.pi*.7*t(d))),.5)); nt=t(d); S['amb_night']=loopy(n1(np.sin(2*np.pi*4300*nt)*(np.sin(2*np.pi*28*nt)>0)*(np.sin(2*np.pi*1.45*nt)>.1)*.25+np.sin(2*np.pi*3850*nt)*(np.sin(2*np.pi*23*nt)>.2)*(np.sin(2*np.pi*.9*nt+1)>.3)*.15+wind(d,150,420,.15)*.5,.36)); S['amb_rain']=loopy(n1(filt(noise(d),[900,7000],'band')*.6+filt(noise(d),400)*.6+np.where(R.rand(len(nt))>.9994,R.uniform(-3,3,len(nt)),0),.5)); S['amb_sand']=loopy(n1(wind(d,300,1900,.35)+wind(d,100,300,.2)*1.4+filt(noise(d),4200,'high')*.2,.8))
    m=sum(filt(noise(d),[a,a*1.5],'band')*np.clip(np.interp(nt,np.arange(0,d+1,.19),R.randn(len(np.arange(0,d+1,.19)))),0,2) for a in(190,260,340,480,620)); S['amb_saloon']=loopy(n1(m+sum(np.pad(at(metal(R.uniform(2500,4200),.2,26)*.5,R.uniform(0,7)),(0,SR*9))[:len(nt)] for _ in range(7)),.42)); S['amb_forest']=loopy(n1(wind(d,300,1100,.2)*.45+chirps(d,34,2400,5600,.07,7)*.4,.42)); S['amb_cave']=loopy(n1(wind(d,70,220,.13)*1.2+verb(sum(np.pad(at(np.sin(2*np.pi*R.uniform(900,1700)*t(.07))*env(.07,.001,60),R.uniform(0,6)),(0,SR*9))[:len(nt)] for _ in range(9)),2,1.2)[:len(nt)]*.7,.5)); S['amb_ghost']=loopy(n1(wind(d,240,420,.24)*1.1+wind(d,500,640,.11,2)*.7,.5))
    for k,v in S.items(): save(('sfx_' if not k.startswith('amb_') else '')+k,v,k.startswith('amb_'))
    print(len(S),'sfx')
def sfx2():
    """Sounds for the Sight, kill chains, digging and the train. Kept apart so the others come out exactly as before."""
    S={}; t=T
    q=t(1.3); S['sight_on']=n1(verb(add(np.sin(2*np.pi*np.cumsum(420*np.exp(-q*2.6)+46)/SR)*env(1.3,.01,2.2),filt(noise(1.3),[200,1400],'band')*np.exp(-q*4)*.5,at(kick(44,.6),.02)),1.6,.45,2400),.8)
    q=t(.7); S['sight_off']=n1(verb(np.sin(2*np.pi*np.cumsum(70+260*(q/.7)**2)/SR)*np.sin(np.pi*q/.7)**1.5+filt(noise(.7),[400,2400],'band')*(q/.7)**3*.35,1,.3),.5)
    S['steady']=n1(verb(add(bell(hz('D5'),1.4),at(bell(hz('A5'),1.4),.12)),1.2,.35),.45); S['chain']=n1(add(bell(hz('A4'),.7),metal(2600,.16,26)*.3,block(520)*.5),.5)
    S['dig']=n1(add(filt(noise(.3),[250,2400],'band')*env(.3,.02,11),at(metal(640,.14,40)*.35,.02),at(filt(noise(.4),[200,1400],'band')*env(.4,.06,9)*.8,.34),at(filt(noise(.3),900)*env(.3,.01,14)*.7,.62)),.7)
    q=t(1.8); e=np.clip(q/.12,0,1)*np.clip((1.8-q)/.35,0,1); v=1+.012*np.sin(2*np.pi*6*q); S['whistle']=n1(verb(sum(np.sin(2*np.pi*np.cumsum(f*v)/SR) for f in(311,370,466,554))*e+filt(noise(1.8),[700,3200],'band')*e*.5,2.2,.5),.6)
    d=8; nt=t(d); beat=.52; k=np.zeros(len(nt))
    for b in np.arange(0,d-.4,beat):
        for o,g in((0,1),(.11,.75)): x=(tom(74,.18)*.8+filt(noise(.18),[300,1500],'band')*env(.18,.002,30)*.7)*g; i=int((b+o)*SR); k[i:i+len(x)]+=x[:len(k)-i]
    for b in np.arange(0,d-.3,beat/2): x=filt(noise(.24),[500,2600],'band')*np.sin(np.pi*t(.24)/.24)**2*.5; i=int(b*SR); k[i:i+len(x)]+=x[:len(k)-i]
    S['amb_train']=loopy(n1(k+filt(noise(d),[80,420],'band')*.5+filt(noise(d),[900,2600],'band')*.07,.6),.52)
    for k_,v_ in S.items(): save(('sfx_' if not k_.startswith('amb_') else '')+k_,v_,k_.startswith('amb_'))
    print(len(S),'more sfx')
if __name__=='__main__':
    M=[m_menu,m_town,m_saloon,m_desert,m_canyon,m_ghost,m_ridge,m_combat,m_duel,m_boss,m_story,m_stings]; w=sys.argv[1] if len(sys.argv)>1 else ''
    with Pool(4) as P:
        J=([P.apply_async(f) for f in M] if w not in('sfx','sfx2') else [])+([P.apply_async(sfx)] if w not in('music','sfx2') else [])+([P.apply_async(sfx2)] if w!='music' else []); [j.get() for j in J]
