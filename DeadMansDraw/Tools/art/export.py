#!/usr/bin/env python3
"""Regenerates every texture in Assets/DeadMansDraw/Resources/Art.  Usage: python3 export.py"""
import os,sys,time
from multiprocessing import Pool
from rig import *; from looks import *
import weapons,portrait,horse,env,build,props,ui,fonts
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/DeadMansDraw/Resources/Art'); A=anims()
def chars(name):
    S=[]; look=LOOKS[name]; an=list(A) if name=='rook' else (ENEMY_ANIMS if name in ENEMIES else NPC_ANIMS)
    for k in an:
        for v in((0,1) if (k in NOARM and name in(*ENEMIES,'rook')) else (0,)):
            for i,p in enumerate(A[k]):
                q=dict(p); 
                if v: q.update(arms=False,holstered=False)
                im=draw(look,q); 
                oy=24
                if k=='dodge' or (k=='die' and i>=2): oy=min(40,120-im.getbbox()[3]+1)
                S.append((f'{name}/{k}{"_na" if v else ""}/{i}',im,(72,oy)))
    S.append((f'{name}/arm/0',arm_sprite(look),(6,9))); S.append((f'{name}/armf/0',arm_sprite(look,True),(6,9)))
    return S
def joints(look,pose):
    L=dict(DEF);L.update(look);P=dict(P0);P.update(pose);H=L['h'];B=L['bulk'];le=math.radians(P['lean']);hx,hy=P['hip']
    f=lambda u,v:((hx+u*math.cos(le)+v*math.sin(le))*(.55+.45*H),(hy-u*math.sin(le)+v*math.cos(le))*H)
    return (*f(-.6*B,17.5),*f(2.5*B,16.5))
def ports(name):
    S=[(f'face_{name}',portrait.bust(LOOKS[name]),(0,0)),(f'face_{name}_t',portrait.bust(LOOKS[name],1),(0,0))]
    if name in ENEMIES or name=='rook': S+= [(f'eyes_{name}',portrait.eyes(LOOKS[name]),(0,0))]
    return S
def trim(im,pv):
    b=im.getbbox() or (0,0,1,1); return im.crop(b),(pv[0]-b[0],pv[1]-(im.height-b[3]))
def pack(items,base,size=2048):
    """Shelf packer. items: (name,img,pivot). Returns index lines."""
    items=sorted(items,key=lambda t:(-t[1].height,-t[1].width)); pages=[]; cur=None; L=[]
    for n,im,pv in items:
        w,h=im.size
        if cur is None: cur=[Image.new('RGBA',(size,size)),0,0,0]; pages.append(cur)
        if cur[1]+w+2>size: cur[1]=0; cur[2]+=cur[3]+2; cur[3]=0
        if cur[2]+h+2>size: cur=[Image.new('RGBA',(size,size)),0,0,0]; pages.append(cur)
        cur[0].paste(im,(cur[1]+1,cur[2]+1)); L.append((n,f'{base}{len(pages)-1}',cur[1]+1,cur[2]+1,w,h,pv[0],pv[1])); cur[1]+=w+2; cur[3]=max(cur[3],h)
    hs={}
    for k,(im,*_) in enumerate(pages):
        u=im.getbbox()[3]+2; H=64
        while H<u: H*=2
        im.crop((0,0,size,H)).save(f'{OUT}/{base}{k}.png',optimize=True); hs[f'{base}{k}']=H
    return [f'{n}|{t}|{x}|{hs[t]-y-h}|{w}|{h}|{round(px,1)}|{round(py,1)}' for n,t,x,y,w,h,px,py in L]
def bake_fonts():
    sheet=Image.new('RGBA',(1024,SH)); x=y=m=0; L=[]
    for fn,name,s in FONTS:
        H,G=fonts.strike(fn,s); L.append(f'#{name}|{H}')
        for ch,a,adv in G:
            b=Image.fromarray(a).getbbox(); h,w=a.shape
            if b is None: L.append(f'{ord(ch)}|0|0|0|0|0|0|{adv:.2f}'); continue
            x0,y0,x1,y1=b; w,h=x1-x0,y1-y0
            if x+w+2>1024: x=0;y+=m+2;m=0
            o=np.zeros((h,w,4),np.uint8); o[a[y0:y1,x0:x1]]=255; sheet.paste(Image.fromarray(o,'RGBA'),(x+1,y+1)); L.append(f'{ord(ch)}|{x+1}|{SH-(y+1)-h}|{w}|{h}|{x0-1}|{H-(y1-1)}|{adv:.2f}'); x+=w+2; m=max(m,h)
    open(f'{OUT}/font_index.txt','w').write('\n'.join(L)); return sheet
SH=200
FONTS=(('body','body',1400/75),('mid','mid',27),('rye','head',13),('rye','title',20),('rye','huge',34))
def main():
    t=time.time(); os.makedirs(OUT,exist_ok=True)
    with Pool(4) as P:
        rb=P.apply_async(build.buildings); rl=P.apply_async(env.layers); rr=P.apply_async(build.rooms); rp=P.apply_async(props.all_props); ru=P.apply_async(ui.all_ui); rlogo=P.apply_async(ui.logo); rh=P.apply_async(ui.hero); rm=P.apply_async(ui.worldmap)
        cs=P.map(chars,list(LOOKS),chunksize=1); ps=P.map(ports,list(LOOKS),chunksize=2)
        idx=[]; C=[]
        for s in cs: C+= [(n,*trim(i,p)) for n,i,p in s]
        H=horse.poses()
        for c in horse.COATS:
            for k,v in H.items(): C+= [(f'horse_{c}/{k}/{i}',*trim(horse.horse(c,p),(62,14))) for i,p in enumerate(v)]
        idx+=pack(C,'chars'); print('chars',len(C),time.time()-t)
        U=[]
        for s in ps: U+=[(n,i,p) for n,i,p in s]
        for n,i in ru.get().items(): U.append((n,i,(i.width/2,i.height/2)))
        W=[]; weapons.export(lambda n,i,p:W.append((n,i,(52*(1 if n.endswith('big') else .235)+3,34*(1 if n.endswith('big') else .235)+3)))); U+=W
        for k in('rook',): U+=[(f'holster_{i}',im,(0,0)) for i,im in enumerate(portrait.holster(LOOKS[k]))]
        for n,r in(('logo',rlogo),('hero',rh),('worldmap',rm)): i=r.get(); U.append((n,i,(0,0)))
        U.append(('fontsheet',bake_fonts(),(0,0)))
        idx+=pack(U,'ui'); print('ui',len(U),time.time()-t)
        Q=[]
        for n,(i,p) in rp.get().items(): Q.append((n,*trim(i,p or (i.width/2,1))))
        Q.append(('wwhite',Image.new('RGBA',(4,4),(255,255,255,255)),(2,2)))
        for s in range(6): i=env.cloud(s+3,*((180,52),(130,40),(220,60),(90,28),(160,46),(200,50))[s]); Q.append((f'cloud{s}',i,(i.width/2,0)))
        for n,(a,g) in rb.get().items():
            Q.append((f'b_{n}',a,(a.width/2,2)));
            if g.getbbox(): Q.append((f'b_{n}_glow',*trim(g,(a.width/2,2))))
        idx+=pack(Q,'world'); print('world',len(Q),time.time()-t)
        for n,i in {**rl.get(),**rr.get()}.items():
            i.save(f'{OUT}/{n}.png',optimize=False,compress_level=7)
    J=[]
    for n in LOOKS:
        if n in ENEMIES or n=='rook':
            for k in NOARM: J+= [f'{n}/{k}/{i}|'+'|'.join(f'{v:.1f}' for v in joints(LOOKS[n],p)) for i,p in enumerate(A[k])]
    open(f'{OUT}/joints.txt','w').write('\n'.join(J))
    open(f'{OUT}/atlas_index.txt','w').write('\n'.join(idx)); print('done',time.time()-t)
if __name__=='__main__': main()
