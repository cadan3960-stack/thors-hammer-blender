import json,numpy as np,soundfile as sf
from script import B,key
from scipy.signal import butter,sosfilt
T=dict(C=0.,L=0.);fix=dict(C=0.,L=0.);fl=dict(C=0.,L=0.)
for i,x in enumerate(B):
    x['v']=sf.info(f'vo/{key(x)}.wav').duration if x['who'] else 0
    f=x['v'] if x['who'] else 0; g=(x.get('sec') if not x['who'] else x.get('gap',.2)+x.get('pre',0)); x['g']=g; fix[x['own']]+=f; fl[x['own']]+=g
k={o:(180-fix[o])/fl[o] for o in 'CL'}; print('speech',{o:round(v,1) for o,v in fix.items()},'gap scale',{o:round(v,3) for o,v in k.items()})
t=0;out=[]
for i,x in enumerate(B):
    s=k[x['own']]; d=x['v']+x['g']*s; y={'k':key(x)}|{q:x[q] for q in x if q not in('say','v','g','sec','gap','pre')}; y.update(t=round(t,4),d=round(d,4),vs=round(t+x.get('pre',0)*s,4),vd=round(x['v'],3))
    if x['who']:
        a,sr=sf.read(f'vo/{key(x)}.wav'); n=int(np.ceil(x['v']*24))+1; w=sr//24; a=np.r_[a,np.zeros(w*2)]; e=np.array([np.sqrt((a[j*w:(j+1)*w+w//2]**2).mean()) if j*w<len(a) else 0 for j in range(n)]); hi=sosfilt(butter(2,1800,'high',fs=sr,output='sos'),a); h=np.array([np.sqrt((hi[j*w:(j+1)*w]**2).mean()) if j*w<len(a) else 0 for j in range(n)]); y['m']=[round(float(min(1,(v/.15)**.8)),2) for v in e]; y['wd']=[round(float(np.clip(q/(v+.01)*1.6,0,1)),2) for q,v in zip(h,e)]
    out.append(y); t+=d
json.dump(out,open('web/tl.json','w')); print(len(out),'beats, total',round(t,3),'switches',[round(a['t'],1) for p,a in zip(out,out[1:]) if p['own']!=a['own']])
