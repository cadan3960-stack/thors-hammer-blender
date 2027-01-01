# Writes obj/sizes.txt: picture sizes and sound lengths the game asks for before the browser has fetched the files.
import os,struct,wave,sys
here=os.path.dirname(os.path.abspath(__file__)); res=os.path.join(here,'../../../Assets/DeadMansDraw/Resources'); out=[]
def ogg(b):
    i=b.rfind(b'OggS'); g=struct.unpack('<q',b[i+6:i+14])[0]; j=b.find(b'\x01vorbis'); r=struct.unpack('<I',b[j+12:j+16])[0] if j>0 else 48000; return g/r
for d,_,fs in os.walk(res):
    for f in sorted(fs):
        p=os.path.join(d,f); k=os.path.relpath(p,res).replace(os.sep,'/'); base,ext=os.path.splitext(k)
        if ext=='.png': b=open(p,'rb').read(24); out.append('%s|%d,%d'%(base,*struct.unpack('>II',b[16:24])))
        elif ext=='.wav': w=wave.open(p); out.append('%s|%.4f'%(base,w.getnframes()/w.getframerate()))
        elif ext=='.ogg': out.append('%s|%.4f'%(base,ogg(open(p,'rb').read())))
os.makedirs(os.path.join(here,'obj'),exist_ok=True); open(os.path.join(here,'obj/sizes.txt'),'w').write('\n'.join(out)); print(len(out),'sizes')
