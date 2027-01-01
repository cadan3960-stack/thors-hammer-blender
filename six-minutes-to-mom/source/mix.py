import numpy as np, soundfile as sf, json
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
T=json.load(open('web/tl.json')); SR=44100; N=SR*360; rng=np.random.default_rng(3); fx=np.zeros((N,2)); pi2=2*np.pi
tm=lambda d: np.arange(int(d*SR))/SR
def filt(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
nz=lambda d: rng.normal(size=int(d*SR))
def sw(f,d,h=(1,)): ph=pi2*np.cumsum(f)/SR; return sum(a*np.sin((k+1)*ph) for k,a in enumerate(h))
def put(t,x,g=1,pan=0):
    i=int(t*SR); x=np.array(x)*g; r=min(len(x)//4,90); x[:r]*=np.linspace(0,1,r); x[-r:]*=np.linspace(1,0,r); k=min(len(x),N-i)
    if k>0: fx[i:i+k,0]+=x[:k]*(1-max(0,pan)); fx[i:i+k,1]+=x[:k]*(1+min(0,pan))
def bell(f,d=1.2,dec=4): t=tm(d); return sum(a*np.sin(pi2*f*r*t)*np.exp(-t*dec*(1+.6*r)) for r,a in ((1,1),(2.01,.5),(2.76,.35),(5.4,.2)))
def thud(f=70,d=.4): t=tm(d); return sw(f*(1+2*np.exp(-t*40)),d)*np.exp(-t*12)+.5*filt(nz(d),80,900)*np.exp(-t*30)
def boing(f0,d=.7,up=1): t=tm(d); return sw(f0*(1+up*.5*t/d+.20*np.sin(pi2*(14+10*t)*t)*np.exp(-t*3)),d,(1,.4,.2))*np.exp(-t*4.5)
def brass(ps,d,g=1): 
    t=tm(d); o=0
    for p in ps: f=440*2**((p-69)/12); o=o+sw(np.full(len(t),f)*(1+.006*np.sin(pi2*5.5*t)),d,[1/(k+1)**.9 for k in range(9)])
    return o*np.minimum(1,t*40)*np.exp(-t*1.6)/len(ps)
def honk(d=.38,f=330): t=tm(d); x=sw(f*(1+.18*np.sin(np.pi*t/d)-.10*t/d)*(1+.02*np.sin(pi2*38*t)),d,[1/(k+1)**.45 for k in range(14)]); return filt(np.tanh(2*x),500,3400)*np.sin(np.pi*np.minimum(1,t/d))**.4
def whoosh(d=.5,a=300,b=3000): t=tm(d); x=nz(d); return (filt(x,a,a*3)*(1-t/d)+filt(x,b/2,b)*t/d)*np.sin(np.pi*t/d)**2
def crack(d=.12,a=900,b=7000): t=tm(d); return filt(nz(d),a,b)*np.exp(-t*45)
def snd(n,t,b):
    P=lambda x,g=1,p=0,o=0: put(t+o,x,g,p)
    if n=='slap': P(crack(.1,500,5000),.5); P(thud(150,.15),.4); P(bell(1400,.5,9),.10)
    elif n=='whirl':
        for i in range(9): P(whoosh(.18,400,3600),.30,(-1)**i*.4,i*.13)
    elif n=='tada': P(brass((60,64,67),.14),.34); P(brass((60,64,67,72),.9),.36,0,.17); P(filt(nz(1.2),4000,12000)*np.exp(-tm(1.2)*4),.10,0,.17)
    elif n=='choir':
        d=1.9;x=0;q=tm(d)
        for p in (60,64,67,72,76): x=x+filt(sw(440*2**((p-69)/12)*(1+.008*np.sin(pi2*5*q+p)),d,[1/(k+1) for k in range(10)]),500,1400)
        P(x*np.sin(np.pi*q/d)**.5,.09)
    elif n=='scratch': d=.32;q=tm(d); P(filt(nz(d),700,4200)*(np.abs(np.sin(pi2*6*q*(1+q)))),.55); P(sw(900*np.exp(-q*5)+150,d,(1,.5,.3)),.16)
    elif n=='sting': P(brass((48,54,60,63),1.1),.42); P(thud(55,.8),.6)
    elif n=='neigh': d=1.15;q=tm(d);f=(1150-620*q/d)*(1+.10*np.sin(pi2*13*q)); P(filt(sw(f,d,[1/(k+1)**.6 for k in range(8)])+.5*nz(d),600,4500)*np.sin(np.pi*np.minimum(1,q/d+.05))**.7*(.7+.3*np.sin(pi2*13*q)),.22)
    elif n=='type':
        for i in range(int(min(b['d'],2.5)*17)): P(crack(.04,1200,8000),.13*rng.uniform(.6,1),.2,i/17+rng.uniform(0,.02))
    elif n=='stack': P(whoosh(.2,200,1200),.3); P(thud(48,.8),1.0,0,.16); P(crack(.3,200,3000),.5,0,.16)
    elif n=='rip': d=.55;q=tm(d); P(filt(nz(d),900,8000)*(.5+.5*np.sign(np.sin(pi2*(40+90*q)*q))),.35)
    elif n=='phone':
        for o in(0,.55): q=tm(.42); P((np.sin(pi2*1318*q)+np.sin(pi2*1568*q))*(.5+.5*np.sign(np.sin(pi2*22*q)))*np.exp(-q*1.2),.15,0,o)
    elif n=='beep': q=tm(.18); P(np.sin(pi2*880*q),.15); P(np.sin(pi2*660*q),.15,0,.2)
    elif n=='whoosh': P(whoosh(.45),.45)
    elif n=='puff': P(filt(nz(.6),200,2200)*np.exp(-tm(.6)*7),.38)
    elif n=='egg':
        for i in range(3): P(crack(.06,1500,7000),.4,0,i*.18+.12); P(sw(np.linspace(500,160,int(.1*SR)),.1),.25,0,i*.18+.16)
    elif n=='gravel':
        for i in range(70): P(crack(.05,500+rng.random()*900,6000),.28*rng.random(),rng.uniform(-.4,.4),rng.random()*.95)
    elif n=='ding': P(bell(2093,1.5,3),.22)
    elif n=='ponder':
        for i in range(8): P(bell(600*2**(rng.integers(0,12)/12),.4,9),.11,rng.uniform(-.6,.6),i*.24)
    elif n in('off','on'): P(crack(.05,800,5000),.6); P(thud(120,.12),.4)
    elif n=='off2': pass
    elif n=='toast': P(boing(260,.35),.3); P(whoosh(.28,500,3000),.4); P(thud(210,.16),.8,-.3,.30); P(boing(420,.6),.22,-.3,.32)
    elif n=='limit': 
        for i,f in enumerate((784,659,523,392)): P(bell(f,.5,6),.17,.2,i*.11)
        q=tm(.9); P(sw(300*np.exp(-q*2.4)+50,.9,(1,.5,.3,.2))*(1-q/.9),.2,.2,.1)
    elif n=='squeak':
        for i,o in enumerate((0,.24,.5,.74)): q=tm(.17); P(sw(1900+500*np.sin(np.pi*q/.17)*(-1)**i,.17,(1,.3))*np.sin(np.pi*q/.17),.10,.2,o)
    elif n=='cakein': P(filt(nz(.4),200,1400)*np.sin(np.pi*tm(.4)/.4),.3)
    elif n=='sizzle': d=min(1.,b['d']); q=tm(d); P(filt(nz(d),3000,11000)*(q/d),.3,.3); P(sw(300+900*(q/d)**2,d,(1,.3))*(q/d),.14,.3)
    elif n=='boom': P(thud(38,2.0),1.5); q=tm(2.2); P(np.tanh(3*filt(nz(2.2),40,1500))*np.exp(-q*3.2),.75); [P(filt(nz(.14),200,1800)*np.exp(-tm(.14)*28),.5*rng.random()+.2,rng.uniform(-.8,.8),.35+.13*i+rng.random()*.08) for i in range(13)]
    elif n=='strain': d=min(1.6,b['d']); q=tm(d); P(filt(sw(150+90*q/d+14*np.sin(pi2*9*q),d,[1/(k+1)**.5 for k in range(12)]),200,1700)*(.5+.5*np.sin(pi2*26*q))*np.sin(np.pi*q/d),.18)
    elif n=='unroll': P(filt(nz(.5),1500,8000)*np.sin(np.pi*tm(.5)/.5)*(.6+.4*np.sin(pi2*30*tm(.5))),.3); P(boing(300,.4),.15,0,.45)
    elif n=='snap': P(crack(.1),.8); P(boing(180,.5),.5); P(whoosh(.6,400,4200),.5,0,.1); q=tm(.7); P(sw(500+1400*q/.7,.7,(1,.2))*(1-q/.7),.13,0,.1)
    elif n=='crash':
        for i in range(40): P(crack(.16,400+rng.random()*2500,9000),.6*rng.random(),rng.choice((-.8,.8)),rng.exponential(.12))
        P(thud(60,.7),.9); [P(bell(900*rng.uniform(1,3),.8,6),.09,rng.uniform(-.9,.9),.1+.1*i) for i in range(8)]; q=tm(.9); P(sw(700+60*np.sin(pi2*7*q*(1-q*.5)),.9)*np.exp(-q*4),.06,.7,.7)
    elif n=='bell': P(bell(659,1.2,3),.3,-.4); P(bell(523,1.6,2.6),.3,-.4,.45)
    elif n=='door': q=tm(.6); P(filt(sw(210+120*q+40*np.sin(pi2*6*q),.6,[1/(k+1)**.5 for k in range(10)]),300,2500)*np.sin(np.pi*q/.6),.13,-.5); P(thud(90,.3),.6,-.5,.55)
    elif n=='drip': [P(sw(np.linspace(500,1300,int(.07*SR)),.07)*np.sin(np.pi*tm(.07)/.07),.24,.1,i*.6) for i in range(2)]
    elif n=='crunch':
        for i in range(3): [P(crack(.06,600,5000),.5*rng.random(),0,i*.28+rng.random()*.12) for _ in range(7)]
    elif n=='lift': P(whoosh(.5,300,3500),.45); P(bell(1568,1.2,3),.12,0,.35)
    elif n=='tink': [(P(bell(2637,.5,9),.3,0,o),P(crack(.04),.3,0,o)) for o in(0,.5)]
    elif n=='western': d=1.6;q=tm(d); P(filt(nz(d),300,900)*np.sin(np.pi*q/d)*(.6+.4*np.sin(pi2*.9*q)),.16); [P(crack(.03,2000,7000),.3,0,o) for o in(0,.5,1.)]
    elif n=='buzz': q=tm(1.0); P(np.tanh(3*sw(np.full(len(q),138.),1.0,(1,.6,.5,.4,.3))),.30)
    elif n=='end': P(crack(.05),.0); P(crack(.09,1500,9000),.6,0,.5); P(filt(nz(.5),3000,9000)*np.exp(-tm(.5)*9),.15,0,.5)
    elif n=='title': P(whoosh(.5),.3)
    elif n=='research':
        for i in range(10): P(sw(np.linspace(500+70*i,900+90*i,int(.07*SR)),.07),.15,rng.uniform(-.6,.6),i*.2); 
    elif n=='beat': P(crack(.2,400,4000),.2)
    elif n=='cratefall': P(sw(np.linspace(1500,500,int(.2*SR)),.2),.10); P(thud(52,.7),1.0,.3,.18); P(crack(.3,200,2500),.55,.3,.18)
    elif n=='honk': P(honk(),.42,.35); (rng.random()<.6) and P(honk(.26,350),.36,.35,.42)
    elif n=='bonk': P(bell(420,.35,12),.5); P(thud(170,.2),.7); P(boing(330,.7),.25,0,.05)
    elif n=='inflate':
        for i in range(4): q=tm(.34); P(filt(nz(.34),600+300*i,2400+600*i)*np.sin(np.pi*q/.34),.3,-.2,i*.40); P(sw(250+140*i+200*q/.34,.34,(1,.5,.3))*np.sin(np.pi*q/.34),.09,-.2,i*.40)
    elif n=='pffft': d=1.7;q=tm(d); P(filt(np.tanh(3*sw((260+90*np.sin(pi2*3.1*q)+60*np.sin(pi2*7*q))*(1-.45*q/d),d,[1/(k+1)**.4 for k in range(14)]))+.5*nz(d),250,3600)*(.6+.4*np.sign(np.sin(pi2*33*q)))*(1-.5*q/d),.30)
    elif n=='sing': P(crack(.05),.3); P(boing(300,.3),.2)
    else: print('no sound for',n)
for b in T:
    for o,n in b.get('fx',[]): snd(n,b['t']+o,b)
# little footsteps when anyone hops somewhere
pos={'C':(-.1,0),'L':(1.75,.1),'H':(-1.85,.1),'M':(-4.3,.2)}
for b in T:
    for k,p in (b.get('mv') or {}).items():
        d=np.hypot(p[0]-pos[k][0],p[1]-pos[k][1])
        if d>.2:
            D=min(.75,.28+d*.16); n=max(2,round(d*1.4))
            for i in range(n): t=tm(.09); put(b['t']+D*(i+1)/n,sw((520 if k=='C' else 300)*(1+.7*t/.09),.09)*np.sin(np.pi*t/.09) if k=='C' else thud(140,.09),.11 if k=='C' else .28,.2)
        pos[k]=p
# voices
vo=np.zeros(N); cues=[]; panv=np.zeros((N,2))
for b in T:
    if not b['who']: continue
    x,sr=sf.read(f"vo/{b['k']}.wav"); x=resample_poly(x,147,80); k=int(.005*SR); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k); x*=.125/np.sqrt((x[abs(x)>.02]**2).mean())
    if b.get('tel'): x=np.tanh(3*filt(x,420,3000))*.17
    a=b['vs'] if not b.get('tel') else b['vs']; j=int(a*SR); m=min(len(x),N-j); vo[j:j+m]+=x[:m]; cues.append((a,a+m/SR,b['line'],b['who']))
vo=sosfilt(butter(2,75,'high',fs=SR,output='sos'),vo); vo=vo+.35*sosfilt(butter(1,3000,'high',fs=SR,output='sos'),vo); e=np.sqrt(np.maximum(0,fftconvolve(vo**2,np.ones(1500)/1500,'same'))); vo=vo*np.where(e>.09,(np.maximum(e,1e-6)/.09)**-.4,1)
ir=rng.normal(size=(int(.45*SR),2))*np.exp(-tm(.45)*13)[:,None]; ir=np.stack([filt(ir[:,c],250,6000) for c in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(vo,ir[:,c])[:N] for c in(0,1)],1)*.07; fx+=.14*np.stack([fftconvolve(fx[:,c],ir[:,c])[:N] for c in(0,1)],1)
m,_=sf.read('aud/mus.wav'); mus=np.zeros((N,2)); k=min(len(m),N); mus[:k]=m[:k]; mr=np.sqrt((mus[abs(mus[:,0])>.003]**2).mean()); mus*=.075/mr
D=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); raw=mus+fx*.85; gd=np.zeros(N); act=np.zeros(N)
for a,z,_,_ in cues: i,j=int((a-.10)*SR),int((z+.05)*SR); gd[max(0,i):j]=min(-3.,D(vo[max(0,i):j])-11-D(raw[max(0,i):j])); act[max(0,i):j]=1
k=int(.11*SR); w=np.hanning(k)/np.hanning(k).sum(); gd=fftconvolve(gd,w,'same')[:,None]; act=np.clip(fftconvolve(act,w,'same'),0,1)[:,None]; bed=raw*10**(gd/20); mid=np.stack([filt(bed[:,c],1100,6500) for c in(0,1)],1); bed=bed-mid*(1-10**(-7/20))*act
o=bed+vo[:,None]+wet; o=np.tanh(o*1.05)/1.05; o[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None]; sf.write('aud/mix.wav',o.astype(np.float32),SR,subtype='FLOAT')
R=[(D(vo[int(a*SR):int(z*SR)])-D(bed[int(a*SR):int(z*SR)]),c) for a,z,c,_ in cues]; print('voice over bed min %.1f med %.1f'%(min(R)[0],np.median([r for r,_ in R])),[c for r,c in R if r<9])
ts=lambda x:f'{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(x%1*1000):03d}'; NM={'C':'ChatGPT','L':'Claude','H':'Jo','M':'Mom'}
open('out/captions.srt','w').write('\n'.join(f'{i+1}\n{ts(a)} --> {ts(min(z+.25,cues[i+1][0]) if i+1<len(cues) else z+.25)}\n{NM[w]}: {c}\n' for i,(a,z,c,w) in enumerate(cues)))
