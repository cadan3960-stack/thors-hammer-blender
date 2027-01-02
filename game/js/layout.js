// Port Meridian: city plan, terrain heights, road graph, collision queries (no rendering here)
import {clamp,lerp,smooth,sat,hyp,fbm,rng,noise2} from './util.js';
export const XS=[-520,-430,-335,-240,-150,-55,40,130,225,320,410],ZS=[-330,-250,-165,-80,5,90,170,250];
export const AVX=new Set([3,7]),AVZ=new Set([3,7]);export const SEA=-1.7,WALK=.15,SW=3.6;
export const hwX=i=>AVX.has(i)?8:5.5,hwZ=j=>AVZ.has(j)?8:5.5;
export const CITY={x0:-530,x1:456,z0:-340,z1:268};
export const PIER={x0:-63,x1:-47,z0:262,z1:418};
export const r=rng(20260);
export const DIST={low:'The Lowlands',mid:'Midtown',down:'Meridian Heights',dock:'Tidewater Docks',salt:'The Saltwalk',hill:'Highcrest',beach:'Pelican Strand',park:'Founders Green',wild:'Reedmarsh'};
export function districtOf(x,z){if(z>258)return'beach';if(z<-340)return'hill';if(x<-528)return'wild';if(x>318)return'dock';if(z>90)return x<-240?'low':'salt';if(x<-240)return'low';if(x>-150&&x<40&&z>-80&&z<5)return'park';if(x>130)return'down';return'mid'}
// blocks
export const blocks=[];const bidx={};
for(let j=0;j<ZS.length-1;j++)for(let i=0;i<XS.length-1;i++){if(i==5&&j==3)continue;const wide=i==4&&j==3;const b={i,j,x0:XS[i]+hwX(i),x1:XS[wide?i+2:i+1]-hwX(wide?i+2:i+1),z0:ZS[j]+hwZ(j),z1:ZS[j+1]-hwZ(j+1)};b.cx=(b.x0+b.x1)/2;b.cz=(b.z0+b.z1)/2;b.d=districtOf(b.cx,b.cz);b.id=blocks.length;blocks.push(b);bidx[i+','+j]=b;if(wide)bidx[(i+1)+','+j]=b}
export const blockAt=(i,j)=>bidx[i+','+j];
// hill road
const HP=[[-150,-332],[-150,-372],[-172,-412],[-216,-450],[-232,-500],[-192,-542],[-132,-536],[-86,-496],[-40,-482],[10,-514],[60,-552],[116,-542],[142,-496],[116,-450],[104,-410],[128,-370],[130,-332]];
function crs(p,step){const o=[];for(let i=0;i<p.length-1;i++){const a=p[Math.max(0,i-1)],b=p[i],c=p[i+1],d=p[Math.min(p.length-1,i+2)];const n=Math.ceil(hyp(c[0]-b[0],c[1]-b[1])/step);for(let k=0;k<n;k++){const t=k/n,q=e=>.5*(2*b[e]+(c[e]-a[e])*t+(2*a[e]-5*b[e]+4*c[e]-d[e])*t*t+(3*b[e]-a[e]-3*c[e]+d[e])*t*t*t);o.push({x:q(0),z:q(1)})}}const l=p[p.length-1];o.push({x:l[0],z:l[1]});return o}
export const hillRoad=crs(HP,5);
const natural=(x,z)=>{let h=0;
  if(z<-340){const t=smooth(-345,-600,z);h=t*(44+46*fbm(x*.0042+3,z*.0042,4))+smooth(-640,-800,z)*70;h*=.55+.45*smooth(700,250,Math.abs(x+20))}
  if(x<CITY.x0&&z<290){const t=smooth(CITY.x0,-600,x);h=Math.max(h,t*(5*fbm(x*.02,z*.02,3)+.5)+smooth(-640,-760,x)*34)}
  if(z>CITY.z1)h=Math.min(h,lerp(0,-1,smooth(CITY.z1,312,z))-smooth(308,345,z)*1.7-smooth(340,430,z)*7+(z<330?.18*fbm(x*.07,z*.07,2)*smooth(270,280,z):0));
  if(x>CITY.x1)h=-8.5;return h};
// smoothed road heights
{const n=hillRoad.length;let H=hillRoad.map(p=>natural(p.x,p.z));for(let k=0;k<1400;k++){H=H.map((h,i)=>i<2||i>n-3?0:(H[Math.max(0,i-1)]+h+H[Math.min(n-1,i+1)])/3)}hillRoad.forEach((p,i)=>p.y=H[i])}
export const villas=[{x:-196,z:-478,r:.35},{x:-268,z:-470,r:1.9},{x:-160,z:-572,r:3.1},{x:-44,z:-448,r:0},{x:12,z:-548,r:3.3},{x:96,z:-500,r:-1.2},{x:180,z:-470,r:-1.75},{x:70,z:-425,r:1.5},{x:-112,z:-420,r:-1.4}];
for(const v of villas){let b=1e9;for(const p of hillRoad){const d=hyp(p.x-v.x,p.z-v.z);if(d<b){b=d;v.rp=p}}v.y=v.rp.y+.6;v.r=Math.atan2(v.rp.x-v.x,v.rp.z-v.z)}
// heightmap
export const HM={x0:-800,z0:-840,s:5,nx:0,nz:0};HM.nx=Math.round((700+800)/5)+1;HM.nz=Math.round((560+840)/5)+1;HM.h=new Float32Array(HM.nx*HM.nz);
for(let j=0;j<HM.nz;j++)for(let i=0;i<HM.nx;i++){const x=HM.x0+i*HM.s,z=HM.z0+j*HM.s;let h=natural(x,z);
  if(z<-335&&Math.abs(x)<330){let b=1e9,p=null;for(const q of hillRoad){const d=(q.x-x)**2+(q.z-z)**2;if(d<b){b=d;p=q}}b=Math.sqrt(b);h=lerp(p.y-.12,h,smooth(8,26,b));for(const v of villas){const d=hyp(v.x-x,v.z-z);if(d<46)h=lerp(v.y,h,smooth(24,46,d))}if(b<8)h=p.y-.12}
  if(x>CITY.x0+4&&x<CITY.x1&&z>CITY.z0+4&&z<CITY.z1-3)h=-.5;
  HM.h[j*HM.nx+i]=h}
export function terrainH(x,z){const fx=clamp((x-HM.x0)/HM.s,0,HM.nx-1.001),fz=clamp((z-HM.z0)/HM.s,0,HM.nz-1.001),i=fx|0,j=fz|0,u=fx-i,v=fz-j,H=HM.h,k=j*HM.nx+i;const a=H[k],b=H[k+1],c=H[k+HM.nx],d=H[k+HM.nx+1];return u+v<1?a+(b-a)*u+(c-a)*v:d+(c-d)*(1-u)+(b-d)*(1-v)}
export const inCity=(x,z)=>x>CITY.x0&&x<CITY.x1&&z>CITY.z0&&z<CITY.z1;
export function blockOf(x,z){for(let i=0;i<XS.length-1;i++)if(x>XS[i]&&x<XS[i+1]){for(let j=0;j<ZS.length-1;j++)if(z>ZS[j]&&z<ZS[j+1]){const b=bidx[i+','+j];return b&&x>b.x0&&x<b.x1&&z>b.z0&&z<b.z1?b:null}}return null}
export const hillDist=(x,z)=>{let b=1e9;for(let i=0;i<hillRoad.length;i+=1){const q=hillRoad[i],d=(q.x-x)**2+(q.z-z)**2;if(d<b)b=d}return Math.sqrt(b)};
export function surface(x,z){if(x>PIER.x0&&x<PIER.x1&&z>PIER.z0&&z<PIER.z1)return'wood';if(inCity(x,z)){if(z>258)return'wood';if(z<-337||x<-526||x>416)return'walk';const b=blockOf(x,z);if(!b)return'road';if(b.i==2&&b.j==3&&z>b.cz-16)return'walk';return b.d=='park'||b.d=='low'?(x-b.x0<SW||b.x1-x<SW||z-b.z0<SW||b.z1-z<SW?'walk':'grass'):'walk'}if(z>CITY.z1)return terrainH(x,z)<SEA?'water':'sand';if(x>CITY.x1)return'water';if(z<CITY.z0&&hillDist(x,z)<5.6)return'road';return'grass'}
export function baseH(x,z){if(x>PIER.x0&&x<PIER.x1&&z>PIER.z0&&z<PIER.z1)return WALK;if(inCity(x,z)){if(z>258||x<-526||x>416||z<-337)return z<-337&&(Math.abs(x+150)<7||Math.abs(x-130)<9)?0:WALK;return blockOf(x,z)?WALK:0}if(z<CITY.z0&&z>-620&&Math.abs(x)<260){const h=terrainH(x,z);return hillDist(x,z)<5.6?h+.13:h}return terrainH(x,z)}
// --- static colliders in a hash grid ---------------------------------------
const CS=16,grid=new Map();const gk=(i,j)=>(i+500)*1000+(j+500);export const solids=[];
export function addBox(x,z,hx,hz,rot,y0,y1,o={}){const c=Math.cos(rot),s=Math.sin(rot);const b={k:0,x,z,hx,hz,c,s,rot,y0,y1,...o};const ex=Math.abs(hx*c)+Math.abs(hz*s),ez=Math.abs(hx*s)+Math.abs(hz*c);b.ex=ex;b.ez=ez;ins(b,ex,ez);return b}
export function addCyl(x,z,rad,y0,y1,o={}){const b={k:1,x,z,r:rad,y0,y1,...o};ins(b,rad,rad);return b}
function ins(b,ex,ez){solids.push(b);for(let i=Math.floor((b.x-ex)/CS);i<=Math.floor((b.x+ex)/CS);i++)for(let j=Math.floor((b.z-ez)/CS);j<=Math.floor((b.z+ez)/CS);j++){const k=gk(i,j);let a=grid.get(k);if(!a)grid.set(k,a=[]);a.push(b)}}
let stamp=0;export function near(x,z,rad,out=[]){out.length=0;stamp++;for(let i=Math.floor((x-rad)/CS);i<=Math.floor((x+rad)/CS);i++)for(let j=Math.floor((z-rad)/CS);j<=Math.floor((z+rad)/CS);j++){const a=grid.get(gk(i,j));if(a)for(const b of a)if(b.st!==stamp&&!b.off){b.st=stamp;out.push(b)}}return out}
const tmp=[];
export function groundAt(x,z,y=1e3){let h=baseH(x,z);near(x,z,.1,tmp);for(const b of tmp){if(b.y1<=h||b.y1>y+.45||b.nt)continue;if(b.k){if(hyp(x-b.x,z-b.z)<b.r)h=b.y1}else{const dx=x-b.x,dz=z-b.z,lx=dx*b.c-dz*b.s,lz=dx*b.s+dz*b.c;if(Math.abs(lx)<b.hx&&Math.abs(lz)<b.hz){const t=b.ramp?lerp(b.y0,b.y1,(lz/b.hz+1)/2):b.y1;if(t>h&&t<=y+.45)h=t}}}return h}
// push a circle out of solids; returns true if touched
export function pushOut(p,rad,y0,y1){let hit=null;near(p.x,p.z,rad+.1,tmp);for(const b of tmp){if(b.y0>y1||b.y1<y0+.4||b.ramp)continue;if(b.k){const dx=p.x-b.x,dz=p.z-b.z,d=hyp(dx,dz),m=rad+b.r;if(d<m){const q=d||1;p.x=b.x+dx/q*m;p.z=b.z+dz/q*m;hit=b}}else{const dx=p.x-b.x,dz=p.z-b.z,lx=dx*b.c-dz*b.s,lz=dx*b.s+dz*b.c;const cx=clamp(lx,-b.hx,b.hx),cz=clamp(lz,-b.hz,b.hz);let nx=lx-cx,nz=lz-cz,d=hyp(nx,nz);if(d<rad){let ox=lx,oz=lz;if(d>1e-5){ox=cx+nx/d*rad;oz=cz+nz/d*rad}else{const px=b.hx-Math.abs(lx),pz=b.hz-Math.abs(lz);if(px<pz)ox=Math.sign(lx||1)*(b.hx+rad);else oz=Math.sign(lz||1)*(b.hz+rad)}p.x=b.x+ox*b.c+oz*b.s;p.z=b.z-ox*b.s+oz*b.c;hit=b}}}return hit}
// segment vs solids -> fraction or 1 (bullets, camera, line of sight)
export function ray(ax,ay,az,bx,by,bz,info){let best=1;const L=hyp(bx-ax,bz-az),n=Math.max(1,Math.ceil(L/CS));stamp++;const seen=stamp;for(let q=0;q<=n;q++){const px=ax+(bx-ax)*q/n,pz=az+(bz-az)*q/n,I=Math.floor(px/CS),J=Math.floor(pz/CS);for(let i=I-1;i<=I+1;i++)for(let j=J-1;j<=J+1;j++){const a=grid.get(gk(i,j));if(!a)continue;for(const b of a){if(b.st===seen||b.off||b.ramp||b.thin)continue;b.st=seen;let t0=0,t1=best,nn=null;const sl=(o,d,lo,hi,ax_)=>{if(Math.abs(d)<1e-8)return o>=lo&&o<=hi;let a0=(lo-o)/d,a1=(hi-o)/d;if(a0>a1)[a0,a1]=[a1,a0];if(a0>t0){t0=a0;nn=ax_}t1=Math.min(t1,a1);return t0<=t1};
    if(!sl(ay,by-ay,b.y0,b.y1,1))continue;if(b.k){if(!sl(ax,bx-ax,b.x-b.r,b.x+b.r,0)||!sl(az,bz-az,b.z-b.r,b.z+b.r,2))continue}else{const ox=ax-b.x,oz=az-b.z,dx=bx-ax,dz=bz-az;if(!sl(ox*b.c-oz*b.s,dx*b.c-dz*b.s,-b.hx,b.hx,0)||!sl(ox*b.s+oz*b.c,dx*b.s+dz*b.c,-b.hz,b.hz,2))continue}
    if(t0<best){best=t0;if(info){info.b=b;info.n=nn}}}}}
  const st=Math.ceil(L/3);for(let i=1;i<=st;i++){const t=i/st;if(t>=best)break;if(ay+(by-ay)*t<baseH(ax+(bx-ax)*t,az+(bz-az)*t)){best=t;if(info){info.b=null;info.n=1}break}}return best}
// --- road graph --------------------------------------------------------------
export const nodes=[],edges=[];const nid={};
ZS.forEach((z,j)=>XS.forEach((x,i)=>{nid[i+','+j]=nodes.length;nodes.push({id:nodes.length,x,z,i,j,e:[],hx:hwX(i),hz:hwZ(j)})}));
export const nodeAt=(i,j)=>nodes[nid[i+','+j]];
function addEdge(a,b,pts,hw,av,hill){let L=0;const acc=[0];for(let i=1;i<pts.length;i++){L+=hyp(pts[i].x-pts[i-1].x,pts[i].z-pts[i-1].z);acc.push(L)}const e={id:edges.length,a,b,pts,acc,len:L,hw,av,hill,lanes:av?2:1,sp:hill?12:av?15:11};edges.push(e);nodes[a].e.push(e);nodes[b].e.push(e)}
ZS.forEach((z,j)=>XS.forEach((x,i)=>{const a=nid[i+','+j];if(i<XS.length-1)addEdge(a,nid[(i+1)+','+j],[{x,z},{x:XS[i+1],z}],hwZ(j),AVZ.has(j));if(j<ZS.length-1&&!(i==5&&j==3))addEdge(a,nid[i+','+(j+1)],[{x,z},{x,z:ZS[j+1]}],hwX(i),AVX.has(i))}));
addEdge(nid['4,0'],nid['7,0'],[{x:-150,z:-330},...hillRoad,{x:130,z:-330}],5.5,false,true);
export const laneOff=(e,l)=>e.av?(l?5.6:2.2):1.9;
// point on edge travelling from node `from`, s metres along, lane l
export function lanePos(e,from,s,l,out={}){const f=e.a==from;const d=clamp(f?s:e.len-s,0,e.len);let i=1;while(i<e.acc.length-1&&e.acc[i]<d)i++;const p=e.pts[i-1],q=e.pts[i],t=(d-e.acc[i-1])/(e.acc[i]-e.acc[i-1]||1);let dx=q.x-p.x,dz=q.z-p.z;const L=hyp(dx,dz)||1;dx/=L;dz/=L;if(!f){dx=-dx;dz=-dz}const o=laneOff(e,l);out.x=lerp(p.x,q.x,t)-dz*o;out.z=lerp(p.z,q.z,t)+dx*o;out.dx=dx;out.dz=dz;return out}
export const other=(e,n)=>e.a==n?e.b:e.a;
export function nearestEdge(x,z){let b=1e9,r=null;for(const e of edges){for(let i=1;i<e.pts.length;i++){const p=e.pts[i-1],q=e.pts[i],dx=q.x-p.x,dz=q.z-p.z,l=dx*dx+dz*dz||1,t=sat(((x-p.x)*dx+(z-p.z)*dz)/l),d=hyp(x-p.x-dx*t,z-p.z-dz*t);if(d<b){b=d;r={e,s:e.acc[i-1]+Math.sqrt(l)*t,d,x:p.x+dx*t,z:p.z+dz*t}}}}return r}
export function route(x0,z0,x1,z1){ // A* over the graph, returns polyline
  const A=nearestEdge(x0,z0),B=nearestEdge(x1,z1);if(A.e==B.e){const o=[{x:A.x,z:A.z}];const s0=A.s,s1=B.s;const mid=A.e.pts.map((p,i)=>({p,s:A.e.acc[i]})).filter(q=>q.s>Math.min(s0,s1)&&q.s<Math.max(s0,s1)).map(q=>q.p);if(s1<s0)mid.reverse();return[...o,...mid,{x:B.x,z:B.z},{x:x1,z:z1}]}
  const g=new Map(),from=new Map(),open=new Set();const H=n=>hyp(nodes[n].x-B.x,nodes[n].z-B.z);g.set(A.e.a,A.s);g.set(A.e.b,A.e.len-A.s);open.add(A.e.a);open.add(A.e.b);const end={[B.e.a]:B.s,[B.e.b]:B.e.len-B.s};let best=1e9,bn=null;
  while(open.size){let c=null,f=1e9;for(const n of open){const v=g.get(n)+H(n);if(v<f){f=v;c=n}}open.delete(c);if(f>=best)break;if(end[c]!=null&&g.get(c)+end[c]<best){best=g.get(c)+end[c];bn=c}for(const e of nodes[c].e){const o=other(e,c),v=g.get(c)+e.len*(e.av?.85:1);if(v<(g.get(o)??1e9)){g.set(o,v);from.set(o,[c,e]);open.add(o)}}}
  const path=[];let c=bn;const seq=[];while(from.has(c)){const[p,e]=from.get(c);seq.unshift([p,e]);c=p}path.push({x:A.x,z:A.z});if(A.e.pts.length>2){const s=A.e.pts.map((p,i)=>({p,s:A.e.acc[i]}));path.push(...(c==A.e.a?s.filter(q=>q.s<A.s).reverse():s.filter(q=>q.s>A.s)).map(q=>q.p))}path.push({x:nodes[c].x,z:nodes[c].z});for(const[p,e]of seq){const P=e.a==p?e.pts:e.pts.slice().reverse();path.push(...P.slice(1))}
  if(B.e.pts.length>2){const s=B.e.pts.map((p,i)=>({p,s:B.e.acc[i]}));path.push(...(bn==B.e.a?s.filter(q=>q.s<B.s):s.filter(q=>q.s>B.s).reverse()).map(q=>q.p))}path.push({x:B.x,z:B.z},{x:x1,z:z1});return path}
// traffic signal phase: which axis may go at node n
export function signal(n,t){const c=(t+n.i*3.1+n.j*5.3)%26;return c<11?'x':c<13?'-x':c<24?'z':'-z'} // '-' = amber/all stop
