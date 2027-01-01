# Pictures to lossless WebP and music to MP3 for the browser build; only files that changed are redone.
import os,subprocess,json,shutil
from concurrent.futures import ThreadPoolExecutor
here=os.path.dirname(os.path.abspath(__file__)); res=os.path.join(here,'../../../Assets/DeadMansDraw/Resources'); out=os.path.join(here,'bin/site'); jobs=[]
for d,_,fs in os.walk(res):
    for f in sorted(fs):
        p=os.path.join(d,f); k=os.path.relpath(p,res).replace(os.sep,'/'); b,e=os.path.splitext(k)
        if e in('.png','.wav','.ogg'): jobs.append((p,b,e))
def run(j):
    from PIL import Image
    p,b,e=j; o=b.replace('/','_')+{'.png':'.webp','.wav':'.wav','.ogg':'.mp3'}[e]; q=os.path.join(out,o)
    if not os.path.exists(q) or os.path.getmtime(q)<os.path.getmtime(p):
        if e=='.png': Image.open(p).convert('RGBA').save(q,'WEBP',lossless=True,exact=True,quality=40,method=3)
        elif e=='.wav': shutil.copyfile(p,q)
        else: subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-c:a','libmp3lame','-q:a','4',q],check=True)
    return dict(p=b,f=o,k='img' if e=='.png' else 'snd',n=os.path.getsize(q))
os.makedirs(out,exist_ok=True)
with ThreadPoolExecutor(3) as x: a=list(x.map(run,jobs))
json.dump(sorted(a,key=lambda i:-i['n']),open(os.path.join(out,'assets.json'),'w')); print(len(a),'files',sum(i['n'] for i in a)//1024,'KB')
