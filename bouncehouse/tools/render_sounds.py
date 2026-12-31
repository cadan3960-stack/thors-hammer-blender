"""Renders every sampled instrument and drum kit from the FluidR3 GM soundfont (MIT)
into one mp3 per instrument plus js/soundmap.js.
Needs: fluidsynth, fluid-soundfont-gm, lame, numpy.   Run: python3 tools/render_sounds.py"""
import json, os, struct, subprocess, tempfile, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'sounds')
SR = 44100
GAP = .12
# id: (program, low, high, seconds, sustained)
I = {
 'piano':(0,26,98,3.2,0),'honky':(3,36,90,2.4,0),'rhodes':(4,31,91,3,0),'fmep':(5,36,91,2.8,0),'harpsi':(6,36,86,2.2,0),'clav':(7,33,84,1.8,0),
 'celesta':(8,60,100,2.2,0),'musicbox':(10,60,98,2.4,0),'vibes':(11,50,90,3,0),'marimba':(12,45,92,1.5,0),'xylo':(13,62,98,1.1,0),'bells':(14,55,82,3.6,0),'dulcimer':(15,48,84,2.4,0),
 'organ':(16,36,90,2.6,1),'church':(19,36,86,3,1),'accordion':(21,48,88,2.6,1),'harmonica':(22,55,88,2.4,1),
 'nylon':(24,38,84,2.6,0),'steel':(25,38,84,2.8,0),'jazzgtr':(26,38,82,2.4,0),'clean':(27,38,84,2.8,0),'muted':(28,38,82,.9,0),'overdrive':(29,38,84,2.8,1),'dist':(30,33,84,2.8,1),
 'upright':(32,26,60,2,0),'finger':(33,26,62,2.4,0),'pick':(34,26,62,2.2,0),'fretless':(35,26,62,2.4,0),'slap':(36,26,62,2,0),
 'violin':(40,55,96,2.8,1),'viola':(41,48,86,2.8,1),'cello':(42,36,76,2.8,1),'pizz':(45,38,88,1,0),'harp':(46,36,94,2.6,0),'timpani':(47,36,60,2.4,0),'strings':(48,34,94,3.2,1),
 'choir':(52,43,84,3.2,1),'oohs':(53,45,84,2.8,1),
 'trumpet':(56,54,88,2.4,1),'trombone':(57,40,74,2.4,1),'tuba':(58,28,58,2.2,1),'mutetpt':(59,54,86,2.2,1),'horn':(60,38,76,2.6,1),'brass':(61,38,86,2.6,1),
 'sopsax':(64,56,88,2.4,1),'alto':(65,50,84,2.4,1),'tenor':(66,44,78,2.4,1),'oboe':(68,58,90,2.4,1),'bassoon':(70,34,70,2.4,1),'clarinet':(71,50,90,2.4,1),
 'piccolo':(72,72,102,2,1),'flute':(73,60,96,2.6,1),'recorder':(74,60,94,2.2,1),'panflute':(75,58,92,2.4,1),'shaku':(77,55,86,2.6,1),'ocarina':(79,60,92,2.2,1),
 'sitar':(104,42,80,2.8,0),'banjo':(105,48,84,1.8,0),'shamisen':(106,48,82,1.6,0),'koto':(107,45,86,2.4,0),'kalimba':(108,53,91,1.6,0),'bagpipe':(109,55,81,2.4,1),'fiddle':(110,55,92,2.4,1),'steelpan':(114,53,88,1.8,0),
}
PADS = [36,38,37,39,42,46,45,47,50,49,51,54,56,70,63,64]
KITS = {'k_studio':0,'k_room':8,'k_power':16,'k_electro':24,'k_jazz':32,'k_brush':40,'k_orch':48}

def vlq(n):
    b=[n&127]; n>>=7
    while n: b.insert(0,(n&127)|128); n>>=7
    return bytes(b)
def midi(ch, prog, notes):
    # 1 tick = 1 ms : 500 ticks per quarter at 120 bpm
    ev=[(0,bytes([0xB0|ch,7,110])),(0,bytes([0xB0|ch,91,0])),(0,bytes([0xB0|ch,93,0])),(0,bytes([0xC0|ch,prog]))]
    for t,d,p,v in notes: ev+=[(t,bytes([0x90|ch,p,v])),(t+d,bytes([0x80|ch,p,0]))]
    ev.sort(key=lambda e:e[0]); tr=b''; last=0
    for t,b in ev: tr+=vlq(t-last)+b; last=t
    tr+=vlq(1500)+b'\xff\x2f\x00'
    return b'MThd'+struct.pack('>IHHH',6,0,1,500)+b'MTrk'+struct.pack('>I',len(tr))+tr
def synth(name, ch, prog, notes, slots):
    d=tempfile.mkdtemp(); m=f'{d}/a.mid'; w=f'{d}/a.wav'
    open(m,'wb').write(midi(ch,prog,notes))
    subprocess.run(['fluidsynth','-ni','-R','0','-C','0','-g','0.5','-r',str(SR),'-F',w,SF,m],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    f=wave.open(w); a=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,2).astype(float).mean(1)/32768
    out=[]; pos=[]; n=0; g=int(GAP*SR)
    for t,dur in slots:
        s=a[int(t*SR/1000):int(t*SR/1000)+int(dur*SR)].copy()
        s=np.pad(s,(0,max(0,int(dur*SR)-len(s))))
        pk=np.abs(s).max() or 1
        on=max(0,int(np.argmax(np.abs(s)>pk*.004))-40); s=s[on:]
        fo=int(.06*SR); s[-fo:]*=np.linspace(1,0,fo)
        s*= .8/pk if not name.startswith('k_') else 1
        out+=[np.zeros(g),s]; pos.append([round((n+g)/SR,4),round(len(s)/SR,4)]); n+=g+len(s)
    x=np.concatenate(out+[np.zeros(g)])
    if name.startswith('k_'): x*=.9/np.abs(x).max()
    f=wave.open(w,'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype('<i2').tobytes()); f.close()
    subprocess.run(['lame','--quiet','-m','m','-V','5' if not name.startswith('k_') else '3',w,f'{OUT}/{name}.mp3'],check=True)
    return pos
def inst(k):
    prog,lo,hi,dur,sus=I[k]
    n=max(2,round((hi-lo)/5)+1); ps=[round(lo+i*(hi-lo)/(n-1)) for i in range(n)]
    step=int(dur*1000)+1500; hold=int(dur*1000)
    pos=synth(k,0,prog,[(100+i*step,hold,p,96) for i,p in enumerate(ps)],[(100+i*step,dur) for i in range(n)])
    return k,{'sus':sus,'n':[[p]+q for p,q in zip(ps,pos)]}
def kit(k):
    dur={49:2.2,51:1.8,46:1.1,45:1,47:1,50:1}
    pos=synth(k,9,KITS[k],[(100+i*4000,1500,p,112) for i,p in enumerate(PADS)],[(100+i*4000,dur.get(p,.7)) for i,p in enumerate(PADS)])
    return k,{'n':[[p]+q for p,q in zip(PADS,pos)]}
if __name__=='__main__':
    with ThreadPoolExecutor(6) as ex: m=dict(list(ex.map(inst,I))+list(ex.map(kit,KITS)))
    open(os.path.join(ROOT,'js','soundmap.js'),'w').write('// Written by tools/render_sounds.py: [midi note, start seconds, length seconds] inside each sounds/<id>.mp3\nconst SOUNDMAP={\n'+',\n'.join(f'{json.dumps(k)}:{json.dumps(v,separators=(",",":"))}' for k,v in m.items())+'\n};\n')
