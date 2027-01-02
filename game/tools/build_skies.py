# Poly Haven sky panoramas (CC0) -> web sized upper hemispheres + sun position. usage: build_skies.py <src dir> <out dir>
import sys,json,os
import numpy as np
from PIL import Image
from multiprocessing import Pool
Image.MAX_IMAGE_PIXELS=None
SRC,OUT=sys.argv[1:3]
SK=[('dawn','qwantani_dawn_puresky'),('sunrise','qwantani_sunrise_puresky'),('morning','qwantani_morning_puresky'),('noon','kloofendal_48d_partly_cloudy_puresky'),('late','qwantani_late_afternoon_puresky'),('sunset','qwantani_sunset_puresky'),('dusk','qwantani_dusk_2_puresky'),('night','qwantani_night_puresky'),('overcast','kloofendal_overcast_puresky')]
def one(a):
    k,n=a; im=Image.open(f'{SRC}/{n}.png').convert('RGB'); W,H=im.size
    im=im.resize((4096,2048),Image.LANCZOS); top=im.crop((0,0,4096,1088)) # 5.6 degrees below the horizon kept for blending
    top.save(f'{OUT}/{k}.webp',quality=84,method=5)
    s=np.asarray(im.resize((1024,512),Image.BOX)).astype(np.float32)/255; lin=s**2.2; l=lin@np.array([.21,.72,.07]); up=l[:262]
    t=np.sort(up.ravel())[-40]; ys,xs=np.where(up>=t); w=up[ys,xs]; a=np.angle((w*np.exp(1j*xs/1024*2*np.pi)).sum()); x=(a%(2*np.pi))/(2*np.pi); y=(ys*w).sum()/w.sum()/512
    up3=lin[:256].reshape(-1,3); wt=np.repeat(np.sin((np.arange(256)+.5)/512*np.pi),1024); mean=(up3*wt[:,None]).sum(0)/wt.sum(); hz=lin[236:254].mean((0,1))
    return k,dict(u=round(float(x),4),el=round(90-float(y)*180,2),peak=round(float(up.max()),3),mean=[round(float(v),4) for v in mean],hor=[round(float(v),4) for v in hz]),(W,H)
if __name__=='__main__':
    with Pool(3) as p: r=p.map(one,SK)
    json.dump({k:v for k,v,_ in r},open(f'{OUT}/sky.json','w'),indent=0)
    for k,v,s in r: print(k,v,s,os.path.getsize(f'{OUT}/{k}.webp')//1000,'KB')
    sh=Image.new('RGB',(3*640,3*170))
    for i,(k,v,_) in enumerate(r): sh.paste(Image.open(f'{OUT}/{k}.webp').resize((640,170)),((i%3)*640,(i//3)*170))
    sh.save(f'{SRC}/sheet.png')
