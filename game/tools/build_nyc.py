# Overture Maps extracts -> compact true-scale Manhattan for the game. usage: build_nyc.py <extract dir> <out dir>
# world: metres, origin near Madison Sq, +x = toward the East River, +z = downtown (street grid is axis aligned)
import sys,json,gzip,time,collections
import numpy as np, shapely, shapely.affinity as sa, pyarrow.parquet as pq, mapbox_earcut as ec
import shapely.ops
from shapely.ops import unary_union
from shapely.geometry import Polygon,box,LineString
SRC,OUT=sys.argv[1:3]; LON,LAT=-73.9857,40.7420; A=np.radians(28.95); KX=111320*np.cos(np.radians(LAT)); KY=111132
t0=time.time(); log=lambda *a:print(round(time.time()-t0),'s',*a,flush=True)
def proj(c):
    e=(c[:,0]-LON)*KX; n=(c[:,1]-LAT)*KY; x=e*np.cos(A)-n*np.sin(A); u=e*np.sin(A)+n*np.cos(A); return np.stack([x,-u],1)
def load(n,cols): 
    t=pq.read_table(f'{SRC}/{n}.parquet',columns=cols+['geometry']); g=shapely.transform(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False)),proj); return t.drop(['geometry']).to_pylist(),g
nm=lambda r:(r.get('names') or {}).get('primary')
AREA=box(-3500,-16400,2600,5400); LIB=box(-6500,4200,-3000,8600)
# ---- shoreline: land = area minus water
wr,wg=load('water',['class','subtype','names']); big=[g for r,g in zip(wr,wg) if g.geom_type in('Polygon','MultiPolygon') and r['class'] not in('swimming_pool','wastewater','fountain')]
W=unary_union([shapely.make_valid(g) for g in big]); land=shapely.make_valid(AREA.difference(W)); isl=max(land.geoms,key=lambda g:g.area if g.contains(shapely.Point(0,0)) or g.distance(shapely.Point(0,0))<1 else 0); log('island km2',round(isl.area/1e6,2),'bounds',[int(v) for v in isl.bounds])
PX=np.cos(A); inv=lambda lon,lat: proj(np.array([[lon,lat]]))[0]
big_=shapely.make_valid(box(-7600,-16500,6500,9500).difference(W)); ISL=[]
for n,lo,la in(('Liberty Island',-74.0445,40.6900),('Ellis Island',-74.0396,40.6990),('Governors Island',-74.0168,40.6895),('Roosevelt Island',-73.9510,40.7615)):
    q=shapely.Point(*inv(lo,la)); g=min(big_.geoms,key=lambda g:g.distance(q)); ISL.append((n,g)); log(n,round(g.area/1e4,1),'ha',[int(v) for v in g.bounds])
main=isl; io,_g=load('infrastructure',['class','subtype']); piers=[shapely.make_valid(g) for r,g in zip(io,_g) if (r['class']=='pier' or r['subtype']=='pier') and g.geom_type in('Polygon','MultiPolygon') and g.area>150 and g.distance(isl)<60]; log('piers',len(piers))
isl=unary_union([isl]+[g.buffer(.4) for g in piers]+[g for _,g in ISL if g.area<3e6]); far=[g for g in big_.geoms if g.area>2e4 and not g.intersects(isl.buffer(-3))]
# ---- roads
rr,rg=load('segment',['class','subtype','names','road_flags','connectors','access_restrictions']); Wd=dict(motorway=10.5,trunk=11.5,primary=19,secondary=18.4,tertiary=12.8,residential=9.6,unclassified=9.6,living_street=8)
rd=[]; tree=None
def flag(r,k): return any(k in (f.get('values') or []) for f in (r['road_flags'] or []))
cand=[(r,g) for r,g in zip(rr,rg) if r['class'] in Wd and not flag(r,'is_tunnel') and g.intersects(isl)]
lines=[g for _,g in cand]; st=shapely.STRtree(lines)
for i,(r,g) in enumerate(cand):
    w=Wd[r['class']]; m=g.interpolate(.5,normalized=True); a=g.interpolate(max(0,g.length/2-2)); d=np.array([m.x-a.x,m.y-a.y]); d/=np.hypot(*d)+1e-9; n=np.array([-d[1],d[0]]); dual=0
    if r['class'] in('primary','secondary','trunk'):
        for s in(1,-1):
            p=LineString([(m.x+n[0]*s*5,m.y+n[1]*s*5),(m.x+n[0]*s*27,m.y+n[1]*s*27)])
            if any(j!=i and nm(cand[j][0])==nm(r) and nm(r) for j in st.query(p,predicate='intersects')): dual=1
    ow=0
    for q in r['access_restrictions'] or []:
        h=(q.get('when') or {}).get('heading'); md=(q.get('when') or {}).get('mode')
        if q['access_type']=='denied' and h and not md: ow=1 if h=='backward' else -1
    rd.append((g,w*(.62 if dual else 1),r['class'],nm(r),flag(r,'is_bridge'),dual,ow,r['connectors']))
ground=[x for x in rd if not(x[4] and x[2] in('motorway','trunk'))]; log('roads',len(rd),'dual',sum(x[5] for x in rd))
R=unary_union([g.buffer(w/2,cap_style='flat',join_style='round',quad_segs=3) for g,w,*_ in ground]+[shapely.Point(c).buffer(w/2,quad_segs=3) for g,w,*_ in ground for c in(g.coords[0],g.coords[-1])]); R=R.buffer(3.2,quad_segs=3).buffer(-3.2,quad_segs=3).intersection(isl).simplify(.12); log('road area km2',round(R.area/1e6,2))
# ---- parks
lr,lg=load('land_use',['class','subtype','names']); pk=unary_union([shapely.make_valid(g) for r,g in zip(lr,lg) if r['class'] in('park','grass','garden','flowerbed','dog_park') and g.geom_type!='Point' and g.area>120 and g.intersects(isl)]).intersection(isl).difference(R.buffer(3.4)); inw=W.intersection(isl.buffer(-5).convex_hull) if False else None
ponds=[shapely.make_valid(g) for r,g in zip(wr,wg) if r['class'] in('water','pond','basin','lake','reservoir') and g.geom_type in('Polygon','MultiPolygon') and g.area>150 and g.within(isl.convex_hull) and g.centroid.y<-800]; log('park km2',round(pk.area/1e6,2),'ponds',len(ponds))
# ---- buildings
cols=['id','names','height','num_floors','class','subtype','facade_material','facade_color','roof_shape','min_height']; b,bg=load('building',cols+['has_parts']); p,pg=load('building_part',[c for c in cols if c not in('class','subtype')]+['building_id','roof_height'])
byid={r['id']:i for i,r in enumerate(b)}; parts=collections.defaultdict(list)
for i,r in enumerate(p): parts[r['building_id']].append(i)
B=[]; names=[]; H=lambda r:r['height'] or ((r['num_floors'] or 0)*3.5) or None
MAT=dict(brick=1,glass=2,stone=3,concrete=4,plaster=5,metal=6)
def add(g,h,mh,r,own,rs=0):
    for q in(g.geoms if g.geom_type=='MultiPolygon' else [g]):
        if q.geom_type!='Polygon' or q.area<6: continue
        s=q.simplify(.35); s=s if s.is_valid and s.geom_type=='Polygon' and not s.is_empty else q; c=np.array(s.exterior.coords)[:-1]
        if shapely.is_ccw(s.exterior): c=c[::-1]
        if len(c)>=3: B.append((c,h,mh or 0,MAT.get(r['facade_material'] or own.get('facade_material'),0),{'pyramidal':1,'dome':2,'onion':2,'cone':1,'round':2}.get(r.get('roof_shape'),0),rs or 0,own))
full=isl.buffer(40); shapely.prepare(full); AW=big_.envelope
for i,(r,g) in enumerate(zip(b,bg)):
    L=False
    if not full.intersects(g):
        if (H(r) or 0)<34: continue
        L=True
    ps=parts.get(r['id'])
    if ps and sum(pg[k].area for k in ps)>.25*g.area:
        for k in ps: add(pg[k],H(p[k]) or H(r) or 12,p[k]['min_height'],p[k],r,p[k]['roof_height'])
    else: add(g,H(r) or 11,r['min_height'],r,r)
    if nm(r) and H(r) and (H(r)>60 or r['class'] in('museum','train_station','library','stadium','theatre')): L or names.append((nm(r),int(g.centroid.x),int(g.centroid.y),round(H(r))))
log('building solids',len(B),'named',len(names))
# ---- furniture from surveyed points
ir,ig=load('infrastructure',['class']); KI=dict(street_lamp=0,fire_hydrant=1,bench=2,waste_basket=3,traffic_signals=4,bus_stop=5,bicycle_parking=6); F=[(KI[r['class']],g.centroid.x,g.centroid.y) for r,g in zip(ir,ig) if r['class'] in KI and full.contains(g.centroid)]
xr,xg=load('land',['class','subtype']); T=[(7,g.x,g.y) for r,g in zip(xr,xg) if r['class']=='tree' and g.geom_type=='Point' and full.contains(g)]; F+=T; log('furniture',collections.Counter(f[0] for f in F))
# ---- write
def tri(poly,acc):
    for g in(poly.geoms if hasattr(poly,'geoms') else [poly]):
        if g.geom_type!='Polygon' or g.area<.5: continue
        rs=[np.array(g.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in g.interiors]; v=np.concatenate(rs).astype(np.float64); e=np.cumsum([len(x) for x in rs]).astype(np.uint32); ix=ec.triangulate_float64(v,e); acc[1].append(ix+acc[2]); acc[0].append(v); acc[2]+=len(v)
TS=300; tiles={}; x0,z0,x1,z1=[int(np.floor(v/TS)) for v in isl.bounds]; pond_=unary_union(ponds).buffer(0); R=R.difference(pond_); side=isl.difference(R).difference(pond_); pk=pk.difference(pond_); SH=unary_union([isl.simplify(.4).boundary,pond_.simplify(.4).boundary])
def cells():
    for i in range(x0,x1+1):
        for j in range(z0,z1+1): yield i,j,box(i*TS,j*TS,(i+1)*TS,(j+1)*TS)
buf=bytearray(); idx={}
def put(a,ty): 
    a=np.asarray(a,dtype=ty).tobytes(); o=len(buf); buf.extend(a); buf.extend(b'\0'*(-len(buf)%4)); return [o,len(a)]
bt=collections.defaultdict(list)
for q in B: c=q[0].mean(0); bt[(int(np.floor(c[0]/TS)),int(np.floor(c[1]/TS)))].append(q)
ft=collections.defaultdict(list)
for k,x,z in F: ft[(int(np.floor(x/TS)),int(np.floor(z/TS)))].append((k,x,z))
for g in(R,side,pk,isl): shapely.prepare(g)
def tile(a_):
    i,j,bx,loc=a_; e={}; out=bytearray()
    def put(a,ty):
        a=np.asarray(a,dtype=ty).tobytes(); o=len(out); out.extend(a); out.extend(b'\0'*(-len(out)%4)); return [o,len(a)]
    for n in 'rsp':
        c=loc.get(n); 
        if c is None: continue
        c=c.intersection(bx)
        if c.is_empty: continue
        a=[[],[],0]; tri(c,a)
        if a[2]: v=np.concatenate(a[0]); e[n]=put(np.round((v-[i*TS,j*TS])*50),np.int16)+put(np.concatenate(a[1]),np.uint16 if a[2]<65536 else np.uint32)
    for src,dst in(('k','c'),('w','w')):
        if loc.get(src) is None: continue
        cb=[]; l=loc[src].intersection(bx)
        for g in(l.geoms if hasattr(l,'geoms') else [l]):
            if g.geom_type=='LineString' and len(g.coords)>1: c=np.array(g.coords); cb.append([len(c)]); cb.append(np.round((c-[i*TS,j*TS])*50).ravel())
        if cb: e[dst]=put(np.concatenate(cb),np.int16)
    q=bt.get((i,j))
    if q:
        o=[]
        for c,h,mh,m,rs,rh,own in q: o+=[len(c),round(h*10),round(mh*10),m+rs*16,round(rh*10)]; o+=list(np.round((c-[i*TS,j*TS])*40).astype(int).ravel())
        e['b']=put(np.clip(o,-32768,32767),np.int16)
    if ft.get((i,j)): e['f']=put([v for k,x,z in ft[(i,j)] for v in(k,round((x-i*TS)*50),round((z-j*TS)*50))],np.int16)
    return i,j,e,bytes(out)
import multiprocessing as mp
jobs=[]; Kb=R.boundary; G4=dict(r=R,s=side,p=pk,k=Kb,w=SH)
for j in range(z0,z1+1):
    row=box(x0*TS,j*TS,(x1+1)*TS,(j+1)*TS); rl={n:g.intersection(row) for n,g in G4.items()}
    for i in range(x0,x1+1):
        bx=box(i*TS,j*TS,(i+1)*TS,(j+1)*TS); loc={n:g for n,g in rl.items() if not g.is_empty and g.intersects(bx)}
        if loc or (i,j) in bt: jobs.append((i,j,bx,loc))
seen={(a[0],a[1]) for a in jobs}; jobs+=[(i,j,box(0,0,1,1),{}) for i,j in bt if (i,j) not in seen]; log('tile jobs',len(jobs))
with mp.get_context('fork').Pool(4) as P:
    for i,j,e,o in P.imap(tile,jobs,chunksize=8):
        if e:
            for k,v in e.items():
                v[0]+=len(buf)
                if len(v)>2: v[2]+=len(buf)
            buf.extend(o); idx[f'{i},{j}']=e
# ---- drivable graph with true one-way directions
use=collections.Counter(c['connector_id'] for x in ground for c in x[7]); E=[]; pos={}
for g,w,c,n,br,du,ow,cn in ground:
    k=[(q['at'],q['connector_id']) for q in cn if use[q['connector_id']]>1 or q['at'] in(0,1)]; k.sort()
    for (a0,i0),(a1,i1) in zip(k,k[1:]):
        if a1-a0<1e-6: continue
        q=shapely.ops.substring(g,a0,a1,normalized=True); pos.setdefault(i0,q.coords[0]); pos.setdefault(i1,q.coords[-1]); E.append([i0,i1,np.array(q.coords),w,c,n,ow,du])
par={k:k for k in pos}
def fd(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
ln=lambda p:float(np.hypot(*np.diff(p,axis=0).T).sum())
for e in sorted(E,key=lambda e:ln(e[2])):
    if ln(e[2])<17: par[fd(e[0])]=fd(e[1])
E=[[fd(e[0]),fd(e[1])]+e[2:] for e in E if fd(e[0])!=fd(e[1]) or ln(e[2])>90]
while 1: # join pieces of the same street across nodes that are not junctions
    inc=collections.defaultdict(list); [ (inc[e[0]].append(e),inc[e[1]].append(e)) for e in E ]; gone=set(); ch=0
    for n_,l in inc.items():
        if len(l)!=2 or l[0] is l[1] or id(l[0]) in gone or id(l[1]) in gone: continue
        p,q=l
        def orient(e,end): return e if e[1]==end else [e[1],e[0],e[2][::-1],e[3],e[4],e[5],-e[6],e[7]]
        p=orient(p,n_); q2=orient(q,n_); q2=[q2[1],q2[0],q2[2][::-1],q2[3],q2[4],q2[5],-q2[6],q2[7]]
        if p[6]!=q2[6] or p[0]==q2[1]: continue
        gone|={id(l[0]),id(l[1])}; E.append([p[0],q2[1],np.concatenate([p[2],q2[2]]),max(p[3],q2[3]),p[4],p[5] or q2[5],p[6],p[7]]); ch=1
    E=[e for e in E if id(e) not in gone]
    if not ch: break
fw=collections.defaultdict(set); bw=collections.defaultdict(set)
for e in E:
    if e[6]>=0: fw[e[0]].add(e[1]); bw[e[1]].add(e[0])
    if e[6]<=0: fw[e[1]].add(e[0]); bw[e[0]].add(e[1])
def reach(s0,G):
    S={s0}; st_=[s0]
    while st_:
        for y in G[st_.pop()]:
            if y not in S: S.add(y); st_.append(y)
    return S
mid=min((k for k in fw),key=lambda k:abs(pos[k][0])+abs(pos[k][1])); ok=reach(mid,fw)&reach(mid,bw); E=[e for e in E if e[0] in ok and e[1] in ok]
sg=shapely.STRtree([shapely.Point(x,z) for k,x,z in F if k==4]); ids={}; nodes=[]; cl=collections.defaultdict(list)
for e in E: cl[e[0]].append(e[2][0]); cl[e[1]].append(e[2][-1])
for k,v in cl.items():
    c=np.mean(v,0); ids[k]=len(nodes); nodes.append([int(round(c[0]*10)),int(round(c[1]*10)),int(len(v)>2 and len(sg.query(shapely.Point(*c),predicate='dwithin',distance=24))>0)])
nt=[]; ni={}; graph=[]; CL=list(Wd)
for e in E:
    nme=e[5] or ''; 
    if nme not in ni: ni[nme]=len(nt); nt.append(nme)
    s_=np.array(LineString(e[2]).simplify(.5).coords) if len(e[2])>2 else e[2]; graph.append([ids[e[0]],ids[e[1]],CL.index(e[4]),round(e[3]*10),e[6],e[7],ni[nme]]+[int(round(v*10)) for v in s_.ravel()])
log('graph nodes',len(nodes),'signals',sum(n[2] for n in nodes),'edges',len(graph),'one-way',sum(g[4]!=0 for g in graph),'km',round(sum(ln(e[2]) for e in E)/1000))
walk=[]
for g in(side.geoms):
    if g.geom_type!='Polygon' or g.area<500: continue
    q=g.buffer(-1.5,join_style='mitre').simplify(.35)
    for h in(q.geoms if q.geom_type=='MultiPolygon' else [q]):
        if h.geom_type=='Polygon' and h.length>60: walk.append([int(round(v*10)) for v in np.array(h.exterior.coords)[:-1].ravel()])
dv,dg=load('division',['subtype','names']); ban=('Community Board','Plaza of','Urban Plaza','Beastie','Duffy','Greeley','University Village','Lower Manhattan','Foley')
places=[[nm(r),int(g.x),int(g.y)] for r,g in zip(dv,dg) if r['subtype'] in('neighborhood','microhood') and nm(r) and not any(b in nm(r) for b in ban) and main.contains(g)]+[[n,int(g.centroid.x),int(g.centroid.y)] for n,g in ISL]
log('walk loops',len(walk),'places',len(places))
ring=lambda g:[[round(v) for v in np.array(s.exterior.coords).ravel()] for s in(g.geoms if hasattr(g,'geoms') else [g]) if s.geom_type=='Polygon']
meta=dict(ts=TS,tiles=idx,shore=ring(isl.simplify(1.5)),far=[r for g in far for r in ring(g.simplify(12))],ponds=[r for g in ponds for r in ring(g.simplify(.8))],names=names,nodes=nodes,edges=graph,streets=nt,walk=walk,places=places,islands=[[n,ring(g.simplify(1))] for n,g in ISL])
j=gzip.compress(json.dumps(meta,separators=(',',':')).encode(),9); d=gzip.compress(bytes(buf),9); open(OUT+'/nyc.json.gz','wb').write(j); open(OUT+'/nyc.bin.gz','wb').write(d); log('tiles',len(idx),'json',len(j)//1000,'KB data',len(d)//1000,'KB')
