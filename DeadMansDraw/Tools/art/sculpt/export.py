#!/usr/bin/env python3
"""Regenerates every texture in Assets/DeadMansDraw/Resources/Art at two pixels per world unit.
Usage: python3 export.py [--jobs N]. Finished items are cached under __pycache__/art, keyed by the source they depend on."""
import os,sys,time,pickle,hashlib,traceback
os.environ.setdefault('OMP_NUM_THREADS','1')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.append(os.path.dirname(HERE))
import numpy as np
import body,cast,cast2
from PIL import Image
from multiprocessing import Pool
OUT=os.path.join(HERE,'../../../Assets/DeadMansDraw/Resources/Art'); CACHE=os.path.join(HERE,'__pycache__/art')
def dep(*f): return hashlib.md5(b''.join(open(os.path.join(HERE,x),'rb').read() for x in f)).hexdigest()[:12]
BASE=('sculpt.cpp','sculpt.py')
DEPS=dict(char=BASE+('body.py','cast.py','../rig.py'),arms=BASE+('body.py','cast.py','studio.py'),face=BASE+('body.py','cast.py'),gun=BASE+('body.py','guns.py','studio.py'),horse=BASE+('steed.py',),prop=BASE+('things.py',),house=BASE+('houses.py','things.py'),studio=BASE+('body.py','cast.py','guns.py','things.py','houses.py','studio.py','terrain.py'),kit=('uikit.py','sculpt.py','../fonts/rye.ttf'),prop2=BASE+('body.py','things.py','props2.py'),icon2=BASE+('body.py','things.py','icons2.py'),land=('terrain.py','terrain.cpp','houses.py','things.py')+BASE)
def trim(t):
    im,pv,ppu=t; b=im.getbbox() or (0,0,1,1); return im.crop(b),(pv[0]-b[0],pv[1]-(im.height-b[3])),ppu
def make(job):
    kind,a=job[0],job[1:]
    if kind=='char':
        import body,cast
        n,k,v=a; O={}
        for i,p in enumerate(cast.anims()[k]):
            q=dict(p,arms=False,holstered=False) if v else p; im,pv=body.sprite(cast.LOOKS[n],q,k,ss=2); O[f'{n}/{k}{"_na" if v else ""}/{i}']=trim((im,pv,2))
            if v: L=dict(body.DEF);L.update(cast.LOOKS[n]); m=body.figure(L,q,k); h=L['h']; O[f'joint:{n}/{k}/{i}']=tuple(float(x*h) for x in(m.near[0][0],m.near[0][1],m.far[0][0],m.far[0][1]))
        return O
    if kind=='arms': import studio; return {k:trim(v) for k,v in studio.arms(a[0]).items()}
    if kind=='face': import studio; return studio.faces(a[0])
    if kind=='gun': import studio; return {k:trim(v) for k,v in studio.weapons(a[0]).items()}
    if kind=='horse':
        import steed
        return {f'horse_{a[0]}/{a[1]}/{i}':trim((*steed.sprite(a[0],p,ss=2),2)) for i,p in enumerate(steed.poses()[a[1]])}
    if kind=='prop': import things; return {a[0]:trim((*things.render(a[0]),2))}
    if kind=='house':
        import houses; im,g,pv=houses.render(a[0]); O={f'b_{a[0]}':trim((im,pv,2))}
        if g.getbbox(): O[f'b_{a[0]}_glow']=trim((g,pv,2))
        return O
    if kind=='studio':
        import studio; r=getattr(studio,a[0])(*a[1:]); return {f'room_{a[1]}':(r,(0,0),2)} if a[0]=='room' else r
    if kind=='prop2': import props2; return {a[0]:trim((*props2.render(a[0]),2))}
    if kind=='icon2': import icons2; return icons2.icons()
    if kind=='kit': import uikit; return uikit.all_()
    if kind=='land':
        import terrain as T; f,n=a; return {dict(sky='sky_',layer='bg_',ground='gr_',edge='ge_',cave='bg_cave')[f]+(n or ''):((getattr(T,f)(n) if n else T.cave()),(0,0),2)}
def run(job):
    extra=('cast2.py',) if any(x in cast2.LOOKS for x in job[1:]) else ()
    k=dep(*DEPS[job[0]]+extra if job[:2]!=('studio','eyes') else BASE+('body.py','cast.py','studio.py')+extra); f=os.path.join(CACHE,hashlib.md5(repr((k,job)).encode()).hexdigest()+'.pkl')
    if os.path.exists(f): return job,pickle.load(open(f,'rb')),0,None
    t=time.time()
    try: r=make(job)
    except Exception: return job,{},0,traceback.format_exc()[-900:]
    os.makedirs(CACHE,exist_ok=True); tmp=f'{f}.{os.getpid()}'; pickle.dump(r,open(tmp,'wb')); os.replace(tmp,f); return job,r,time.time()-t,None
def jobs():
    import cast,steed,things,houses,guns,terrain,studio
    A=cast.anims(); J=[('kit','ui'),('icon2','all')]
    for n in studio.ROOMS: J.append(('studio','room',n))
    for n in houses.NAMES: J.append(('house',n))
    J+=[('studio',k) for k in('hero','logo','holster','effects','icons','worldmap')]
    for f,N in(('sky',terrain.SKY),('layer',terrain.LAYERS),('ground','sand red dirt grey soil stone canyon'.split()),('edge','sand red dirt grey soil stone canyon'.split()),('cave',[''])): J+=[('land',f,n) for n in N]
    for n in guns.ALL: J.append(('gun',n))
    foes=(*cast.ENEMIES,*cast2.ENEMIES); fight=(*foes,'rook',*cast2.OUTFITS)
    for n in cast.LOOKS:
        for k in (list(A) if n[:4]=='rook' else cast.ENEMY_ANIMS if n in foes else cast.NPC_ANIMS):
            J.append(('char',n,k,0))
            if n in fight and k in cast.NOARM: J.append(('char',n,k,1))
        J.append(('face',n))
        if n in fight: J+=[('studio','eyes',n),('arms',n)]
    for c in steed.COATS: J+=[('horse',c,k) for k in steed.poses()]
    import props2; return J+[('prop',n) for n in things.P]+[('prop2',n) for n in props2.P2]
def pack(items,base,size=4096):
    """Shelf packer. items: (name,image,pivot,ppu). Returns index lines; y counts from the bottom as Unity does."""
    items=sorted(items,key=lambda t:(-t[1].height,-t[1].width)); pages=[]; cur=None; L=[]
    for n,im,pv,ppu in items:
        w,h=im.size
        if cur is None: cur=[Image.new('RGBA',(size,size)),0,0,0]; pages.append(cur)
        if cur[1]+w+2>size: cur[1]=0; cur[2]+=cur[3]+2; cur[3]=0
        if cur[2]+h+2>size: cur=[Image.new('RGBA',(size,size)),0,0,0]; pages.append(cur)
        cur[0].paste(im,(cur[1]+1,cur[2]+1)); L.append((n,f'{base}{len(pages)-1}',cur[1]+1,cur[2]+1,w,h,pv[0],pv[1],ppu)); cur[1]+=w+2; cur[3]=max(cur[3],h)
    hs={}
    for k,(im,*_) in enumerate(pages):
        u=im.getbbox()[3]+2; H=64
        while H<u: H*=2
        im.crop((0,0,size,H)).save(f'{OUT}/{base}{k}.png',compress_level=7); hs[f'{base}{k}']=H
    print(base,len(items),hs,flush=True); return [f'{n}|{t}|{x}|{hs[t]-y-h}|{w}|{h}|{round(px,2)}|{round(py,2)}|{p}' for n,t,x,y,w,h,px,py,p in L]
def bake_fonts():
    import fonts; SH=520; sheet=Image.new('RGBA',(1024,SH)); x=y=m=0; L=[]
    for fn,name,s in (('body','body',1400/75),('mid','mid',27),('rye','head',26),('rye','title',40),('rye','huge',68)):
        H,G=fonts.strike(fn,s); q=2 if fn=='rye' else 1; L.append(f'#{name}|{(H+q-1)//q}|{q}'); H=(H+q-1)//q*q
        for ch,a,adv in G:
            b=Image.fromarray(a).getbbox(); h,w=a.shape
            if b is None: L.append(f'{ord(ch)}|0|0|0|0|0|0|{adv:.2f}'); continue
            x0,y0,x1,y1=b; w,h=x1-x0,y1-y0
            if x+w+2>1024: x=0;y+=m+2;m=0
            o=np.zeros((h,w,4),np.uint8); o[a[y0:y1,x0:x1]]=255; sheet.paste(Image.fromarray(o,'RGBA'),(x+1,y+1)); L.append(f'{ord(ch)}|{x+1}|{SH-(y+1)-h}|{w}|{h}|{x0-1}|{H-(y1-1)}|{adv:.2f}'); x+=w+2; m=max(m,h)
    open(f'{OUT}/font_index.txt','w').write('\n'.join(L)); return sheet
def main():
    import sculpt,terrain; sculpt._lib(); terrain.lib(); t=time.time(); J=jobs(); R={}; bad=[]; done=0; spent=0; N=int(sys.argv[sys.argv.index('--jobs')+1]) if '--jobs' in sys.argv else 4
    with Pool(N) as P:
        for j,r,s,e in P.imap_unordered(run,J,chunksize=1):
            done+=1; spent+=s; R[j]=r
            if e: bad.append((j,e)); print('FAILED',j,e,flush=True)
            if done%40==0: print(f'{done}/{len(J)} {time.time()-t:.0f}s',flush=True)
    if bad: print(len(bad),'items failed; existing art left untouched'); sys.exit(1)
    C=[];U=[];W=[];T=[];Jn=[];whole=[]
    FX=('muzzle','puff','boom','glow','cone','glint','sun','moon','cloud')
    for j in J:
        for n,v in R[j].items():
            if n.startswith('joint:'): Jn.append(n[6:]+'|'+'|'.join(f'{x:.1f}' for x in v)); continue
            it=(n,*v)
            if j[0] in('char','arms','horse'): C.append(it)
            elif j[0]=='land' or j[1]=='room': whole.append(it)
            elif j[0]=='house': T.append(it)
            elif j[0] in('prop','prop2') or j[1]=='effects': W.append(it)
            else: U.append(it)
    U.append(('fontsheet',bake_fonts(),(0,0),1)); W.append(('wwhite',Image.new('RGBA',(4,4),(255,255,255,255)),(2,2),1)); idx=[]
    for im,b in((C,'chars'),(U,'ui'),(W,'world'),(T,'town')): idx+=pack(im,b)
    for n,i,_,_ in whole: i.save(f'{OUT}/{n}.png',compress_level=7)
    open(f'{OUT}/joints.txt','w').write('\n'.join(Jn)); open(f'{OUT}/atlas_index.txt','w').write('\n'.join(idx)); print(f'done {len(idx)} sprites, {len(whole)} scenes in {time.time()-t:.0f}s ({spent:.0f} core-seconds)')
if __name__=='__main__': main()
