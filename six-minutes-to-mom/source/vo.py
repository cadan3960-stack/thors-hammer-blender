import sys,numpy as np,soundfile as sf,re
from scipy.signal import resample_poly
from script import B,key
import os
from kokoro_onnx import Kokoro
k=Kokoro('../tts/k.onnx','../tts/v.bin');g=k.get_voice_style
V=dict(C=(g('am_puck'),1.12,1.13),L=(.75*g('bm_fable')+.25*g('bm_george'),1.10,1.04),H=(.6*g('am_michael')+.4*g('am_eric'),1.03,.96),M=(.6*g('bf_emma')+.4*g('bf_isabella'),.98,1.03))
w,n=int(sys.argv[1]),int(sys.argv[2])
for i,x in enumerate(B):
    if i%n!=w or not x['who'] or os.path.exists(f'vo/{key(x)}.wav'): continue
    def rec(who):
        v,sp,p=V[who];a,sr=k.create(x.get('say') or x['line'],voice=v,speed=sp/(p*x.get('pi',1))*x.get('sp',1),lang='en-gb' if who in 'LM' else 'en-us');p=p*x.get('pi',1);q=int(round(p*100));a=resample_poly(a,100,q);e=np.where(abs(a)>.01)[0];a=a[max(0,e[0]-900):e[-1]+1500];return a/np.sqrt((a[abs(a)>.02]**2).mean())*.12
    a=rec(x['who'])
    if x.get('also'): c=rec(x['also']);o=np.zeros(max(len(a),len(c)+1400));o[:len(a)]+=a*.8;o[1400:1400+len(c)]+=c*.8;a=o
    sf.write(f'vo/{key(x)}.wav',a,24000)
