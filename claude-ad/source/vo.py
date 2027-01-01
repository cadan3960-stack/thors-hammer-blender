import sys,os,numpy as np,soundfile as sf,onnxruntime as ort
sys.path.insert(0,'../src')
from lines import L
from kokoro_onnx import Kokoro
k=Kokoro('k.onnx','v.bin');v=sys.argv[1];os.makedirs(v,exist_ok=True)
for i,(t,c,s,sp) in enumerate(L):
    a,sr=k.create(s or c,voice=v,speed=sp,lang='en-us')
    e=np.where(np.abs(a)>.01)[0];a=a[max(0,e[0]-480):e[-1]+2400];sf.write(f'{v}/{i:02d}.wav',a,sr)
    nx=L[i+1][0] if i+1<len(L) else 120;print(f'{i:2d} {t:6.1f} dur {len(a)/sr:4.2f} end {t+len(a)/sr:6.2f} gap {nx-t-len(a)/sr:5.2f}', '<<<' if nx-t-len(a)/sr<.25 else '',c)
