# ambientCG (CC0) scans -> game textures. usage: build_mats.py <scan dir> <assets/tex>
import sys,os,re,json,numpy as np
from PIL import Image
SRC,OUT=sys.argv[1:3]; F=os.listdir(SRC)
def find(i,k):
    c=[f for f in F if f.startswith(i+'_1K') and re.search(k+r'\.(jpg|png)$',f)]; return Image.open(os.path.join(SRC,sorted(c,key=len)[0])) if c else None
WALL=['Bricks074','Bricks082C','Bricks101','Bricks006','Bricks053','Bricks054','Bricks038','Bricks019','Granite002B','Concrete034','Bricks061','Bricks066','Asphalt025B','Bricks082B','Concrete024','Bricks093']
meta={}
def sq(im,n,mode):
    im=im.convert(mode); w,h=im.size
    if w>h*1.5: t=Image.new(mode,(w,w)); [t.paste(im,(0,y)) for y in range(0,w,h)]; im=t
    return im.resize((n,n),Image.LANCZOS)
for k,i in enumerate(WALL):
    c=sq(find(i,'Color'),512,'RGB'); n=find(i,'NormalGL'); n=sq(n,512,'RGB') if n else Image.new('RGB',(512,512),(128,128,255)); r=find(i,'Roughness'); r=sq(r,512,'L') if r else Image.new('L',(512,512),210)
    g=np.asarray(c.convert('L'),float); p=np.abs(np.fft.rfft(g.mean(1)-g.mean())); p[:5]=0; rows=int(p[:120].argmax()); nn=np.asarray(n).copy(); nn[...,2]=np.asarray(r)
    c.save(f'{OUT}/w_{k:02d}_d.webp',quality=84,method=6); Image.fromarray(nn).save(f'{OUT}/w_{k:02d}_n.webp',quality=88,method=6); meta[i]=dict(rows=rows,mean=[round(v) for v in np.asarray(c).reshape(-1,3).mean(0)])
for i,o,n in(('Asphalt026A','road',1024),('Asphalt021','roadcrack',1024),('Concrete023','walk',1024),('Ground037','soil',512),('Grass004','grass',1024),('Bark012','bark',512)):
    c=find(i,'Color'); print(o,i,bool(c)); 
    if c: sq(c,n,'RGB').save(f'{OUT}/{o}_d.webp',quality=84,method=6); sq(find(i,'NormalGL'),n,'RGB').save(f'{OUT}/{o}_n.webp',quality=86,method=6)
# manhole covers: colour+alpha atlas 2x2
at=Image.new('RGBA',(512,512))
for q,i in enumerate(('ManholeCover001','ManholeCover003','ManholeCover005','ManholeCover006')):
    c=find(i,'Color'); o=find(i,'Opacity')
    if c: c=c.convert('RGB').resize((256,256)); c.putalpha(o.convert('L').resize((256,256)) if o else 255); at.paste(c,(q%2*256,q//2*256))
at.save(f'{OUT}/manhole.webp',quality=86)
print(json.dumps(meta))
