#!/usr/bin/env python3
"""Turns data.py, levels.py, missions.py and story.txt into Unity ScriptableObject assets under Resources/Data, after checking every reference.
Run: python3 build.py   (nothing is written if any check fails)"""
import os,re,sys,json,hashlib,shutil
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.normpath(H+'/../../Assets/DeadMansDraw'); OUT=ROOT+'/Resources/Data'
import data as D, missions as MI; from levels import LV
DLG={}
for part in re.split(r'^=== ',open(H+'/story.txt',encoding='utf8').read(),flags=re.M)[1:]: k,_,t=part.partition('\n'); DLG[k.strip()]=t.strip()
def guid(p): return hashlib.md5(('deadmansdraw:'+p).encode()).hexdigest()
ATL={l.split('|')[0] for l in open(ROOT+'/Resources/Art/atlas_index.txt')}; WHOLE={f[:-4] for f in os.listdir(ROOT+'/Resources/Art') if f.endswith('.png')}; SND={os.path.splitext(f)[0] for f in os.listdir(ROOT+'/Resources/Audio') if not f.endswith('.meta')}
E=[]; err=lambda *a:E.append(' '.join(map(str,a)))
LOOKS={a.split('/')[0] for a in ATL if '/' in a}; GOOD=set(D.ITEMS)|set(D.WEAPONS)|{'money'}; flags_set,flags_read=set(),set()
# flags the code raises by itself
flags_set|={'duel_'+d for d in D.DUELISTS}|{'beat_'+b for b in('iron_deputy','black_jack','widow','undertaker')}|{'done_'+m for m in MI.MISSIONS}|{'range_gold','race_won','poker_won'}
CODE_EVENTS={'customized','poker','captured','bounty_paid','race','range','horse','mount','sleep','dodge','headshot','explosion','discover','sight','feat','holding','defended','map','dug','encounter','hideout','safe'}|{'hideout_'+h for h in('hornet_gulch','drowned_fort','bandit_mesa')}|{f'{a}{n}' for a in('stand','circuit') for n in range(1,40)}|{'bounty_'+b for b in D.BOUNTIES}
LAND={o['id'] for l in LV.values() for o in l.o if o['type']=='landmark'}; EVENTS=CODE_EVENTS|{'disc_'+l for l in LAND}; TAGS={t for l in LV.values() for o in l.o if o['type']=='enemy' for t in o['data'].split()}; INSP={o['id'] for l in LV.values() for o in l.o if o['type']=='inspect'}
ACTS=set(re.search(r'enum Act \{([^}]*)\}',open(ROOT+'/Scripts/Core/GameInput.cs').read()).group(1).replace(' ','').split(','))
def cond(c,w):
    for t in (c or '').split():
        t=t.lstrip('!'); m=re.match(r'(money|rep|honor|rating|level|kills)[<>]-?\d+$',t)
        if m or t in('night','day','wanted','horse'): continue
        p=t.split(':')
        if p[0]=='f' and len(p)==2: flags_read.add((p[1],w))
        elif p[0] in('m','md','ms') and len(p)==2 and p[1] in MI.MISSIONS: pass
        elif p[0] in('mo','mg') and len(p)==3 and p[1] in MI.MISSIONS:
            if int(p[2])>=len(MI.MISSIONS[p[1]]['objectives']): err(w,'stage out of range',t)
        elif p[0]=='item' and p[1] in D.ITEMS or p[0]=='weapon' and p[1] in D.WEAPONS or p[0]=='bounty' and p[1] in D.BOUNTIES or p[0]=='level' and p[1] in LV: pass
        else: err(w,'bad condition',t)
def cmds(s,w):
    for l in (s or '').split('\n'):
        l=l.strip()
        if not l: continue
        a=l.split(' '); c,r=a[0],a[1:]; R=' '.join(r); ok=True
        if c in('flag','unflag'): flags_set.add(r[0])
        elif c=='event': EVENTS.add(r[0])
        elif c in('start','fail'): ok=r[0] in MI.MISSIONS
        elif c in('give','take'): ok=r[0] in GOOD
        elif c=='deliver': ok=r[0] in D.ITEMS
        elif c=='duel': ok=r[0] in D.DUELISTS or r[0]=='roadside'
        elif c=='boss': ok=r[0] in D.ENEMIES
        elif c=='fight': ok=r[0] in TAGS
        elif c=='shop': ok=r[0] in D.SHOPS
        elif c=='dialogue': ok=r[0] in DLG
        elif c=='goto': ok=r[0] in LV
        elif c=='waves': ok=len(r)==6 and all(e in D.ENEMIES for e in r[4].split(','))
        elif c=='spawn': ok=r[0] in D.ENEMIES
        elif c=='tip': ok=all(x in ACTS for x in re.findall(r'\{(\w+)\}',R))
        elif c=='toast': ok=bool(R)
        elif c in('money','honor','rep','xp','heal','sleep','poker','target'): ok=all(re.match(r'-?\d+$',x) for x in r)
        elif c in('gunsmith','stable','bounty','race','payfine','end','save','turnin','arena','circuit'): ok=not r
        elif c=='crack': ok=len(r)==2 and all(q.split(':')[0] in GOOD for q in r[0].split(',')); flags_set.add(r[1])
        elif c=='map': ok=True
        else: ok=False
        if not ok: err(w,'bad command:',l)
def spr(n,w):
    if n and n not in ATL: err(w,'no sprite',n)
for k,t in DLG.items():
    L=[x.strip() for x in t.split('\n')]; lab={x[1:].strip() for x in L if x.startswith(':')}|{'end'}; used=set(); sp={c['displayName'] for c in D.CHARACTERS.values()}; names={'Rook'}|sp|{q for n in sp for q in(n.split(' ')[0],n.split(' ',1)[-1],n.split(' ')[-1])}
    for i,x in enumerate(L):
        w=f'dialogue {k}:'
        if x.startswith('?'): c,_,g=x[1:].rpartition('->'); cond(c,w); used.add(g.strip())
        elif x.startswith('->'): used.add(x[2:].strip())
        elif x.startswith('*'):
            b,_,g=x[1:].rpartition('->'); used.add(g.strip()); b,_,c=b.partition('|'); cond(c,w)
            if len(b.strip())>56: err(w,'choice too long',b)
        elif x.startswith('!'): cmds(x[1:],w)
        elif x and x[0]!=':' :
            who=x.split(':')[0]; 
            if who not in names: err(w,'unknown speaker',x[:40])
            if len(x)-len(who)>205: err(w,'line too long (%d)'%len(x),x[:50])
    for g in used-lab: err('dialogue',k,'missing label',g)
    for g in lab-used-{'end'}:
        i=[n for n,x in enumerate(L) if x==':'+g][0]
        if i and (L[i-1].startswith('->')): err('dialogue',k,'label never reached',g)
def has_match(t,S): return any(x==t or t.endswith('*') and x.startswith(t[:-1]) for x in S)
for lid,l in LV.items():
    sp={o['id'] for o in l.o if o['type']=='spawn'}; l.sp=sp
    for b in l.f['layers']:
        if b.split(':')[0] not in WHOLE: err(lid,'layer',b)
    for n in(l.f['music'],l.f['ambience']):
        if n and n not in SND: err(lid,'sound',n)
    if l.f['room'] and l.f['room'] not in WHOLE or not l.f['room'] and ('gr_'+l.f['ground'] not in WHOLE or 'ge_'+l.f['ground'] not in WHOLE): err(lid,'room/ground')
for lid,l in LV.items():
    for o in l.o:
        w=f"level {lid} {o['type']} {o['id']}@{o['x']}:"; cond(o['cond'],w); a=o['data'].split('|'); t=o['type']
        if not -5<=o['x']<=l.w+5: err(w,'outside level')
        if t in('prop','building','cover'): spr(o['id'],w)
        elif t in('solid','platform'): spr(o['id'],w)
        elif t=='npc':
            if o['id'] not in D.CHARACTERS: err(w,'unknown character')
            dl=o['data'] if o['data'] not in('','sit') else D.CHARACTERS.get(o['id'],{}).get('dialogue')
            if dl not in DLG: err(w,'no dialogue',dl)
        elif t=='enemy' and o['id'] not in D.ENEMIES: err(w,'unknown enemy')
        elif t in('door','exit'):
            to=a[0]; s=a[2] if t=='door' else a[1]
            if to not in LV: err(w,'no level',to)
            elif s not in LV[to].sp: err(w,'no spawn',s,'in',to)
        elif t=='trigger': [cmds(c,w) for c in a]
        elif t=='use': cmds(a[1].replace(';','\n'),w); spr(a[2] if len(a)>2 else '',w)
        elif t=='inspect': spr(a[2] if len(a)>2 else '',w); [err(w,'page too long') for p in a[1].split('~') if len(p)>330]
        elif t=='chest': [err(w,'loot',q) for q in o['data'].split(',') if q.split(':')[0] not in GOOD]
        elif t=='pickup' and o['id'] not in GOOD: err(w,'no item')
        if t in('npc','enemy','door','chest','inspect','use') and not l.f['room'] and o['y']<-60: err(w,'over a pit')
K=MI
for m,d in MI.MISSIONS.items():
    w='mission '+m; cond(d['requires'],w); cmds(d['onStart'],w); cmds(d['onComplete'],w)
    if d['giverLevel'] not in LV: err(w,'giverLevel')
    if d['rewardItem'] and d['rewardItem'] not in GOOD: err(w,'reward')
    for o in d['objectives']:
        k,t,lv=o['kind'],o['target'],o['level']; cmds(o['onBegin'],w)
        if lv and lv not in LV: err(w,'level',lv)
        S={K.TALK:set(D.CHARACTERS),K.REACH:set(LV),K.KILL:TAGS,K.COLLECT:GOOD,K.INSPECT:INSP,K.DUELO:set(D.DUELISTS),K.BOSS:set(D.ENEMIES),K.SURVIVE:{x.split()[1] for x in '\n'.join(DLG.values()).replace('!','').split('\n') if x.startswith('waves ')},K.EVENT:EVENTS,K.DELIVER:set(D.ITEMS),K.HUNTO:{'deer','wolf'}}[k]
        for q in t.split(','):
            if not has_match(q,S): err(w,'nothing satisfies objective',q)
        if k==K.KILL:
            n=sum(1 for l in LV.values() for e in l.o if e['type']=='enemy' and t in e['data'].split())
            if n<o['count']: err(w,'only',n,'of',o['count'],'targets exist for',t)
        if k==K.INSPECT and sum(has_match(t,{i}) for i in INSP)<o['count']: err(w,'too few things to inspect',t)
started={r for t in list(DLG.values())+[d['onComplete'] for d in MI.MISSIONS.values()] for r in re.findall(r'^!?start (\w+)',t,re.M)}|{'grave'}|{m for m,d in MI.MISSIONS.items() if d['hidden']}
for m in set(MI.MISSIONS)-started: err('mission',m,'is never started')
for k,b in D.BOUNTIES.items():
    cond(b['requires'],'bounty '+k); spr('face_'+b['sprite'],'bounty '+k)
    if b['enemy'] not in D.ENEMIES or b['level'] not in LV: err('bounty',k)
    if b['clue'] and b['clue'] not in EVENTS: err('bounty',k,'clue never raised')
for k,d in D.DUELISTS.items(): spr('eyes_'+d['sprite'],'duelist '+k); cmds(d['winCommands'],k); cmds(d['loseCommands'],k); d['weapon'] in D.WEAPONS or err('duelist',k,'weapon')
for k,d in D.ENEMIES.items(): d['sprite'] in LOOKS or err('enemy',k,'sprite'); d['weapon'] in D.WEAPONS or err('enemy',k,'weapon')
for k,d in D.ITEMS.items(): spr('ic_'+d['icon'],'item '+k)
for k,d in D.SHOPS.items(): [x in GOOD or err('shop',k,x) for x in d['items']+d['weapons']]
for k,d in D.WEAPONS.items(): [spr(f'w_{k}_{q}_{z}','weapon '+k) for q in('g','m0','m1','m2','e1','e2','e3','d') for z in('big','hand')]; 'sfx_'+d['sfx'] in SND or err('weapon',k,'sfx')
for k,d in D.CHARACTERS.items(): (d['look'] or k) in LOOKS or err('character',k,'sprite')
for f,w in flags_read:
    if f not in flags_set: err(w,'flag is read but never set:',f)
if E: print('\n'.join(E)); print(len(E),'problems, nothing written'); sys.exit(1)

def q(s): return json.dumps(s,ensure_ascii=False)
def num(v): return str(int(v)) if float(v)==int(v) else ('%.4f'%v).rstrip('0')
def emit(k,v,ind):
    p=' '*ind
    if isinstance(v,bool): return [f'{p}{k}: {int(v)}']
    if isinstance(v,str): return [f'{p}{k}: {q(v)}']
    if isinstance(v,(int,float)): return [f'{p}{k}: {num(v)}']
    if isinstance(v,tuple): return [p+k+': {'+', '.join(f'{c}: {num(x)}' for c,x in zip('rgba',v))+'}']
    if isinstance(v,list):
        if not v: return [f'{p}{k}: []']
        o=[f'{p}{k}:']
        for x in v:
            if isinstance(x,str): o.append(f'{p}- {q(x)}')
            elif isinstance(x,tuple): o.append(p+'- {x: %s, y: %s}'%(num(x[0]),num(x[1])))
            else: b=[r for kk,vv in x.items() for r in emit(kk,vv,ind+2)]; b[0]=p+'- '+b[0].lstrip(); o+=b
        return o
    raise TypeError(k)
def asset(cls,folder,id,d):
    f=dict(id=id); f.update(d); g=guid(f'Scripts/Data/{cls}.cs'); t=['%YAML 1.1','%TAG !u! tag:unity3d.com,2011:','--- !u!114 &11400000','MonoBehaviour:','  m_ObjectHideFlags: 0','  m_CorrespondingSourceObject: {fileID: 0}','  m_PrefabInstance: {fileID: 0}','  m_PrefabAsset: {fileID: 0}','  m_GameObject: {fileID: 0}','  m_Enabled: 1','  m_EditorHideFlags: 0',f'  m_Script: {{fileID: 11500000, guid: {g}, type: 3}}',f'  m_Name: {id}','  m_EditorClassIdentifier: ']
    for k,v in f.items(): t+=emit(k,v,2)
    os.makedirs(f'{OUT}/{folder}',exist_ok=True); open(f'{OUT}/{folder}/{id}.asset','w',encoding='utf8',newline='\n').write('\n'.join(t)+'\n')
for d in('Weapons','Parts','Items','Enemies','Characters','Dialogues','Missions','Levels','Duelists','Bounties','Shops'): shutil.rmtree(f'{OUT}/{d}',ignore_errors=True)
for k,d in D.WEAPONS.items(): asset('WeaponData','Weapons',k,d)
for k,d in D.PARTS.items(): asset('PartData','Parts',k,d)
for k,d in D.ITEMS.items(): asset('ItemData','Items',k,d)
for k,d in D.ENEMIES.items(): asset('EnemyData','Enemies',k,d)
for k,d in D.CHARACTERS.items(): asset('CharacterData','Characters',k,dict({a:b for a,b in d.items() if a!='look'},sprite=d['look'] or k))
for k,t in DLG.items(): asset('DialogueData','Dialogues',k,dict(script=t))
for k,d in MI.MISSIONS.items(): asset('MissionData','Missions',k,d)
for k,l in LV.items(): asset('LevelData','Levels',k,dict(l.f,terrain=[tuple(p) for p in l.terrain],objects=l.o))
for k,d in D.DUELISTS.items(): asset('DuelistData','Duelists',k,d)
for k,d in D.BOUNTIES.items(): asset('BountyData','Bounties',k,d)
for k,d in D.SHOPS.items(): asset('ShopData','Shops',k,d)
# scripts need fixed GUIDs, because every asset above names its class by GUID
for b,_,fs in os.walk(ROOT+'/Scripts'):
    for f in fs:
        if f.endswith('.cs'): p=os.path.join(b,f); open(p+'.meta','w',newline='\n').write(f"fileFormatVersion: 2\nguid: {guid(os.path.relpath(p,ROOT).replace(os.sep,'/'))}\nMonoImporter:\n  externalObjects: {{}}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {{instanceID: 0}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
print('ok:',len(LV),'levels',sum(len(l.o) for l in LV.values()),'placements',len(MI.MISSIONS),'missions',len(DLG),'dialogues',sum(len(t.split('\n')) for t in DLG.values()),'lines',len(D.WEAPONS),'weapons',len(D.ITEMS),'items')
