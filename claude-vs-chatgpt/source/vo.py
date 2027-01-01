import sys,numpy as np,soundfile as sf
from script import L
from kokoro_onnx import Kokoro
k=Kokoro('../tts/k.onnx','../tts/v.bin');V=.68*k.get_voice_style('am_onyx')+.32*k.get_voice_style('am_michael')
w,n=int(sys.argv[1]),int(sys.argv[2])
for i,(t,c,s,sp) in enumerate(L):
    if i%n!=w: continue
    a,sr=k.create(s or c,voice=V,speed=sp,lang='en-us');e=np.where(abs(a)>.008)[0];a=a[max(0,e[0]-2200):e[-1]+3000];sf.write(f'vo/{i:02d}.wav',a,sr)
    nx=L[i+1][0] if i+1<len(L) else 360;g=nx-t-len(a)/sr;print(f'{i:02d} {t:6.1f} dur {len(a)/sr:4.2f} gap {g:5.2f}','<<<TIGHT' if g<.45 else '',c[:50])
