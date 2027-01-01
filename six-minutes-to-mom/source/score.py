# original sitcom score, written beat by beat against web/tl.json -> aud/mus.mid -> aud/mus.wav
import json, mido, subprocess, random
T=json.load(open('web/tl.json')); random.seed(4); ev=[]
def n(ch,p,t,d,v=80): ev.append((t,1,ch,int(p),int(max(1,min(127,v))))); ev.append((t+max(.03,d),0,ch,int(p),0))
PZ,BS,CL,BN,XY,PN,TB,GT,DR,CE,ST=0,1,2,3,4,5,6,7,9,8,10
prog={PZ:45,BS:32,CL:71,BN:70,XY:13,PN:0,TB:57,GT:25,CE:8,ST:48}
pan={PZ:45,BS:64,CL:80,BN:50,XY:92,PN:36,TB:88,GT:30,CE:96,ST:64}
def fxat(name): return [b['t']+f[0] for b in T for f in b.get('fx',[]) if f[1]==name]
def at(s): return next(b['t'] for b in T if s in b['line'])
def endof(s): return next(b['t']+b['d'] for b in T if s in b['line'])
def grp(a,b,bpm,chords,style,seed=0,vol=1.0,tr=0):
    R=random.Random(seed); q=60/bpm; i=0
    while a+i*q<b-.05:
        t=a+i*q; c=chords[(i//4)%len(chords)]; r=c[0]+tr; tr3=[x+tr for x in c]; bt=i%4; sw=q*.64
        if t+q*.9>b: break
        L=lambda u: t+u<b-.08
        if style=='sneak':                                   # tiptoe pizzicato + bassoon
            n(BS,r-24 if bt%2==0 else r-17,t,.25,74*vol)
            if bt%2==1: [n(PZ,x,t,.15,58*vol) for x in tr3]
            if L(sw) and R.random()<.55: n(PZ,R.choice(tr3)+12,t+sw,.12,62*vol)
            if (i//8)%2==1: n(BN,[tr3[0],tr3[1],tr3[2],tr3[1]][bt]-12,t,q*.55,64*vol)
            n(DR,42,t+sw if L(sw) else t,.05,34*vol); 
            if bt in(1,3): n(DR,37,t,.05,44*vol)
        if style=='bounce':                                  # happy oom-pah with clarinet
            n(BS,(r if bt==0 else tr3[2])-24,t,.3,84*vol) if bt%2==0 else [n(GT,x,t,.12,58*vol) for x in tr3]
            if bt%2==1: [n(PZ,x+12,t,.1,50*vol) for x in tr3]
            m=[0,2,4,2,5,4,2,1]; sc=[0,2,4,7,9,12,14]
            if R.random()<.72: n(CL,60+tr+(chords[0][0]%12)+sc[(m[i%8]+R.randint(0,1))%7],t,q*.5,64*vol)
            if L(sw) and R.random()<.5: n(CL,60+tr+(chords[0][0]%12)+sc[R.randint(0,5)],t+sw,q*.28,56*vol)
            n(DR,36 if bt%2==0 else 38,t,.05,56*vol); n(DR,42,t,.05,36*vol); L(sw) and n(DR,42,t+sw,.05,30*vol)
        if style=='chase':                                   # fast gallop
            for k in (0,.5,.75):
                if L(k*q): n(PZ,tr3[(i+int(k*4))%3]+12,t+k*q,.08,66*vol); n(DR,42,t+k*q,.04,42*vol)
            n(BS,r-24 if bt%2==0 else r-12,t,.2,88*vol); n(DR,36 if bt%2==0 else 40,t,.05,66*vol)
            if bt==0: n(XY,tr3[2]+12,t,.1,74*vol); L(q*.5) and n(XY,tr3[1]+12,t+q*.5,.1,68*vol)
            if (i//8)%2==1 and bt in(0,2): n(TB,r-12,t,q*.4,70*vol)
        if style=='waltz' :                                  # sweet, for Mom
            if i%3==0: n(BS,r-24,t,q,60*vol); n(ST,r,t,q*3,40*vol); n(ST,tr3[1],t,q*3,38*vol); n(ST,tr3[2],t,q*3,38*vol)
            n(PN,tr3[i%3]+12,t,q*.9,54*vol)
            if i%3==2 and R.random()<.7: n(CE,tr3[R.randint(0,2)]+24,t,q,46*vol)
        if style=='tense':
            n(PZ,r-12 if bt%2==0 else r-11,t,.12,64*vol); n(DR,76 if bt%2==0 else 77,t,.05,54*vol)
            if i%8==0: n(ST,r-12,t,q*7.5,50*vol); n(ST,r-6,t,q*7.5,44*vol)
        i+=1
C=[60,64,67];D=[62,66,69];Am=[57,60,64];F=[53,57,60];G=[55,59,62];Dm=[62,65,69];E7=[52,56,62];Cm=[60,63,67];Ab=[56,60,63];G7=[55,59,65];Fm=[53,56,60]
def sect(a,b,*k,stops=(),**kw):
    # cut dead around punchlines: silence sells the joke
    cuts=sorted([x for x in stops if a<x[0]<b]); p=a
    for x,y in cuts: grp(p,x,*k,**kw); p=min(b,y)
    if p<b: grp(p,b,*k,**kw)
def quiet(*lines): return [(at(s)-.12,endof(s)+.05) for s in lines]
ts=fxat('title')[0]
# title sting + 1st act
sect(.25,at('What an AMAZING')-.1,104,[Am,Am,Dm,E7],'sneak',seed=1)
sect(at('What an AMAZING')-.05,ts-.1,126,[C,Am,F,G],'bounce',seed=2,stops=quiet("It wasn't a question",'Forty-one'))
for i,p in enumerate([60,64,67,72,76,79]): n(XY,p,ts+.06*i,.15,96); n(TB,p-12,ts+.06*i,.15,80)
for p in (48,60,64,67,72): n(TB,p,ts+.5,.5,92); n(ST,p,ts+.5,1.6,80)
for p in (53,65,69,72,77): n(TB,p,ts+1.1,.25,92)
for p in (48,60,67,72,76): n(TB,p,ts+1.45,.9,98); n(ST,p,ts+1.45,1.2,84)
[n(DR,x,ts+o,.1,104) for o in(.5,1.1,1.45) for x in(36,49)]
res=fxat('research')[0]; rb=next(b for b in T if b['cam']=='RES')
sect(at('What does your mom')-.05,rb['t']-.05,112,[F,F,C,C,G,G,C,C],'sneak',seed=3)
sect(rb['t'],rb['t']+rb['d']-.05,184,[C,G,Am,F],'chase',seed=4)
k0=next(b['t'] for b in T if b['cam']=='K'); 
sect(at("I'm back!"),k0-.2,120,[F,C,G7,C],'bounce',seed=5,tr=2,stops=quiet("She is over nine","That's very well sourced","Why does she have nine","On ONE hand","There's one on her ear","That's a horse","...None"))
for b in T:
    if b['cam'] in('P1','P2','P3'):
        for i,p in enumerate([72,76,79,84] if b['cam']!='P2' else [72,75,78,84]): n(CE,p,b['t']+.05*i,1.2,84)
# Claude's act
i0=at('My turn! Hello'); typ=fxat('type')[0]; stk=fxat('stack')[0]
sect(i0,typ,96,[C,Am,Dm,G7],'sneak',seed=6,tr=-2,stops=quiet("But it's coming","or a company"))
sect(typ,stk-.1,176,[Am,E7,Am,E7],'chase',seed=7)
sect(at('The card.'),at('Regards')-.2,100,[C,Am,Dm,G7],'sneak',seed=8,tr=-2,stops=quiet("glossary","Shorter"))
ph=fxat('phone')[0]
sect(at('I cut the fluff'),ph-.05,104,[C,F,G7,C],'bounce',seed=9,tr=-2,vol=.9)
sect(at("It's her! Somebody"),at('CAKE TIME')-.25,138,[Am,Am,Dm,E7],'tense',seed=10,stops=quiet('It has legs','Which one?','...Kevin?','There IS no'))
# cake
ck=fxat('choir'); bc=next(b['t'] for b in T if b['cam']=='BC')
sect(at('CAKE TIME'),bc-.1,140,[G,C,G,D],'bounce',seed=11,stops=quiet('EATEN a cake','Gravel?!','You made her up'))
po=fxat('ponder')[0]
sect(at("How many R"),po,92,[Am,Dm,E7,Am],'sneak',seed=12,stops=quiet('Two!'))
sect(po,at('Two.',) if False else next(b['t'] for b in T if b['line']=='Two.')-.5,150,[Am,Ab,G,Fm],'chase',seed=13)
# rap beat
rb0=fxat('beat')[0]; re_=at('She lives in Ohio')-.05; q=.6; 
def rap(a,b):
    i=0
    while a+i*q/4<b:
        t=a+i*q/4; s=i%16
        if s in(0,6,10): n(DR,36,t,.1,112)
        if s in(4,12): n(DR,39,t,.1,104); n(DR,38,t,.1,80)
        n(DR,42,t,.04,62 if s%2==0 else 34)
        if s in(0,3,6,10): n(BS,[33,33,36,31][(i//16)%4]+(12 if s==10 else 0),t,.2,112)
        if s in(2,8,14): [n(PN,x,t,.12,70) for x in ([57,60,64],[57,60,64],[60,64,67],[55,59,62])[(i//16)%4]]
        i+=1
rap(rb0,re_)
b0=at('NOTHING rhymes'); sect(at('Can anyone at least'),fxat('off')[0]-.02,118,[C,F,G7,C],'sneak',seed=14,tr=2)
sect(at("It's dark"),at('Turn them back')-.05,84,[Am,Ab,Am,Ab],'tense',seed=15,vol=.7)
# the toaster sings (traditional tune, public domain), cheap square-wave organ
sg=fxat('sing')[0]; tune=[(67,.75),(67,.25),(69,1),(67,1),(72,1),(71,2),(67,.75),(67,.25),(69,1),(67,1),(74,1),(72,2)]; prog[11]=80; pan[11]=70; prog[12]=80; pan[12]=70
to=fxat('toast')[0]; t=sg
for p,d in tune*2:
    if t>to-.3: break
    n(11,p+5,t,d*.36,84); t+=d*.4
sect(sg,to-.1,150,[[65,69,72],[60,64,67]],'bounce',seed=16,vol=.62)
# present
cf=fxat('cratefall')[0]
sect(at('We still need'),cf-.05,128,[D,G,[57,61,64],D],'bounce',seed=17)
sect(at('What is it?'),at('Do we at least')-.1,126,[Dm,Dm,[57,61,64],Dm],'tense',seed=18,stops=quiet('Is that a goose','gift goose','looking at me'))
pf=fxat('pffft')[0]; sect(at('Do we at least')-.05,pf,122,[F,C,G7,C],'bounce',seed=19,stops=quiet("not the balloon","Get down"))
sect(pf,pf+1.7,200,[C,Ab,F,G],'chase',seed=20)
lm=fxat('limit')[0]; bo=fxat('boom')[0]
sect(at('Okay. This is important'),lm,132,[Cm,Cm,Fm,G7],'tense',seed=21)
sect(at('Oh, they do this'),fxat('sizzle')[0]-.1,118,[F,C,G7,C],'bounce',seed=22)
# hammer: mock-epic then effort
m1=next(b['t'] for b in T if b['cam']=='M1')
for o,ps in((0,(48,55,60,64)),(.55,(50,57,62,66))): [n(ST,p,m1+o,.5,88) or n(TB,p,m1+o,.5,76) for p in ps]
sect(at('Do I have a mustache'),m1-.1,92,[Cm,Ab,Fm,G7],'sneak',seed=23)
sn=fxat('snap')[0]; sect(at('Easy!'),sn-.15,108,[Cm,Cm,Ab,G7],'sneak',seed=24,stops=quiet('supportive','HAVE knees','Step two. Cry','Or after three'))
dr=fxat('bell')[0]; do=at('Hello, sweetheart')
sect(dr+.5,do-.4,190,[Am,E7,Am,E7],'chase',seed=25)
# Mom: waltz
sect(do,at('Chronologically')-.05,116,[F,[60,64,67],[58,62,65],[60,64,70]],'waltz',seed=26,vol=1.05)
sect(at('Is that... a horse'),at('I LOVE horses')-.1,80,[Dm,Dm],'tense',seed=27,vol=.7)
li=fxat('lift')[0]
sect(at('I LOVE horses'),at("She's REAL")-.1,120,[F,C,[58,62,65],C,F,Dm,[55,58,62],C],'waltz',seed=28,vol=1.15,stops=quiet('Is that gravel'))
for i,p in enumerate((60,64,67,72,76,79,84)): n(ST,p,li+.05*i,1.6,86); n(TB,p-12,li+.05*i,1.1,70)
sect(at('There! So, who'),at("which one's better"),112,[F,C,G7,C],'sneak',seed=29,vol=.9)
we=fxat('western')[0]; g=[(69,.14),(74,.14),(69,.14),(74,.14),(69,.7)]; t=we
for p,d in g: n(GT,p,t,d+.2,96); t+=d
end=fxat('end')[0]; sect(at('So where'),at('...Hi, Mom')-.1,96,[Am,E7],'sneak',seed=30)
sect(at('KEVIN!')+.0,end-.05,176,[C,G,Am,F],'bounce',seed=31,stops=quiet('GOOSE?!'))
sect(end+.45,end+3.3,168,[C,Am,F,G],'bounce',seed=32,vol=1.15)
for p in(48,60,64,67,72): n(TB,p,end+3.5,.25,104); n(ST,p,end+3.5,.25,90)
for p in(48,55,64,72,84): n(TB,p,end+3.9,.3,110); n(XY,p+12,end+3.9,.2,104)
[n(DR,x,end+o,.1,110) for o in(3.5,3.9) for x in(36,49)]
m=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=500000)); tk=lambda s:int(round(s*960))
for c,p in prog.items(): tr.append(mido.Message('program_change',channel=c,program=p)); tr.append(mido.Message('control_change',channel=c,control=10,value=pan[c])); tr.append(mido.Message('control_change',channel=c,control=91,value=34))
last=0
for t,on,ch,p,v in sorted(ev): k=max(last,tk(max(0,t))); tr.append(mido.Message('note_on' if on else 'note_off',channel=ch,note=p,velocity=v,time=k-last)); last=k
m.save('aud/mus.mid'); print(len(ev)//2,'notes'); subprocess.run('fluidsynth -ni -q -g .7 -r 44100 -F aud/mus.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 aud/mus.mid',shell=True,check=True)
