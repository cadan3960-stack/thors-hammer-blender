// Loading, the shared animation library, avatar / vehicle / prop factories
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {clone as skClone} from 'three/addons/utils/SkeletonUtils.js';
import {mergeGeometries,mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js';
import {R,pick} from './util.js';
const base=new URL('../assets/',import.meta.url).href;
const gl=new GLTFLoader();
export const A={clips:{},meta:{},av:{},cars:{},props:{},tex:{},hip:.895};
const loadG=u=>new Promise((ok,no)=>gl.load(base+u,ok,undefined,no));
export async function tex(name,{srgb=true,rep=1,aniso=8}={}){const im=await new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=base+'tex/'+name+'.webp'});const t=new T.Texture(im);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.setScalar(rep);if(srgb)t.colorSpace=T.SRGBColorSpace;t.anisotropy=aniso;t.needsUpdate=true;return A.tex[name]=t}
export async function texArray(names,size,srgb,raw){const c=document.createElement('canvas');c.width=c.height=size;const g=c.getContext('2d',{willReadFrequently:true});const d=new Uint8Array(size*size*4*names.length);
  await Promise.all(names.map(async(n,i)=>{const im=await new Promise((ok,no)=>{const m=new Image();m.onload=()=>ok(m);m.onerror=no;m.src=base+'tex/'+n+'.webp'});g.drawImage(im,0,0,size,size);const px=g.getImageData(0,0,size,size).data;if(srgb&&!raw){/* even out exposure so building tints read true */let m=0;for(let k=0;k<px.length;k+=64)m+=px[k]*.3+px[k+1]*.59+px[k+2]*.11;m/=px.length/64;const hue=/brick|clay/.test(n)?1:.25,t=(/brick|clay/.test(n)?128:/roof/.test(n)?120:188)/m;for(let k=0;k<px.length;k+=4){const l=px[k]*.3+px[k+1]*.59+px[k+2]*.11;for(let q=0;q<3;q++)px[k+q]=Math.min(255,(l+(px[k+q]-l)*hue)*t)}}d.set(px,i*size*size*4)}));
  const t=new T.DataArrayTexture(d,size,size,names.length);t.format=T.RGBAFormat;t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.generateMipmaps=true;t.anisotropy=8;if(srgb)t.colorSpace=T.SRGBColorSpace;t.needsUpdate=true;return t}

// ---- animation library: anims.bin -> AnimationClips ------------------------
async function loadAnims(){
  const[j,b]=await Promise.all([fetch(base+'anims.json').then(r=>r.json()),fetch(base+'anims.bin').then(r=>r.arrayBuffer())]);A.hip=j.hip;
  for(const c of j.clips){let o=c.off;const pos=new Float32Array(b,o,c.n*3);o+=c.n*12;const times=new Float32Array(c.n);for(let i=0;i<c.n;i++)times[i]=i/c.fps;const tr=[new T.VectorKeyframeTrack('Bip01_Pelvis.position',times,pos)];
    for(const[bn,n]of c.tr){const q=new Int16Array(b,o,n*4);o+=n*8;const f=new Float32Array(n*4);for(let i=0;i<f.length;i++)f[i]=q[i]/32767;tr.push(new T.QuaternionKeyframeTrack('Bip01_'+bn.replace(/ /g,'_')+'.quaternion',n==1?[0]:times,f))}
    const cl=new T.AnimationClip(c.name,(c.n-1)/c.fps,tr);A.clips[c.name]=cl;A.meta[c.name]={loop:!!c.loop,speed:c.speed,dur:cl.duration}}
}
const clipCache=new Map(); // pelvis height differs per body: clone just the position track
function clipFor(name,av){const k=name+av.id;let c=clipCache.get(k);if(c)return c;const s=A.clips[name];const tr=s.tracks.filter(t=>av.bones.has(t.name.split('.')[0])).map(t=>{if(!t.name.endsWith('.position'))return t;const v=t.values.slice();for(let i=0;i<v.length;i+=3){v[i]*=av.ratio;v[i+1]=(v[i+1]+A.hip*100)*av.ratio-av.hip*100;v[i+2]*=av.ratio}return new T.VectorKeyframeTrack(t.name,t.times,v)});c=new T.AnimationClip(name,s.duration,tr);clipCache.set(k,c);return c}
export const PEDS_M=['male-adult-01','male-adult-04','male-adult-06','male-adult-10','male-adult-13','male-adult-16','male-adult-17','male-adult-18','male-adult-20','delivery-male-01','construction-male-03','sports-male-04','business-male-03','business-male-05'];
export const PEDS_F=['female-adult-01','female-adult-03','female-adult-07','female-adult-08','female-adult-12','female-adult-13','female-adult-17','female-party-02','business-female-01','sports-female-02'];
export const COPS=['police-male-07','police-male-03'],SWAT='police-male-02';
async function loadAvatar(id){const g=await loadG('av/'+id+'.glb');const s=g.scene;const bones=new Set();let bip,pel;s.traverse(o=>{if(o.isBone||/^Bip01/.test(o.name)){bones.add(o.name);if(o.name=='Bip01')bip=o;if(o.name=='Bip01_Pelvis')pel=o}
    if(o.isMesh){o.castShadow=o.receiveShadow=true;o.frustumCulled=true;const m=o.material;m.metalness=0;m.roughness=/head/.test(m.name)?.62:.82;if(m.alphaTest||m.transparent||/opacity/.test(m.name)){m.transparent=false;m.alphaTest=.45;m.side=T.DoubleSide}m.envMapIntensity=.55;
      o.geometry.boundingSphere=new T.Sphere(new T.Vector3(0,0,0),1e3)}});
  s.updateMatrixWorld(true);const hip=bip.getWorldPosition(new T.Vector3()).y;A.av[id]={id,scene:s,bones,hip,ratio:hip/A.hip,female:/female/.test(id)};return A.av[id]}
export const loadedPeds=()=>({m:PEDS_M.filter(i=>A.av[i]),f:PEDS_F.filter(i=>A.av[i])});
// ---- animated body ---------------------------------------------------------
export class Body{
  constructor(id){const av=A.av[id]||A.av[PEDS_M.find(i=>A.av[i])];this.av=av;this.root=skClone(av.scene);this.mixer=new T.AnimationMixer(this.root);this.acts={};this.b={};this.root.traverse(o=>{if(/^Bip01/.test(o.name))this.b[o.name.replace(/^Bip01_?/,'')||'root']=o;if(o.isSkinnedMesh){o.frustumCulled=false}});this.cur=null;this.name='';this.once=null;this.meshes=[];this.root.traverse(o=>o.isMesh&&this.meshes.push(o))}
  act(n){let a=this.acts[n];if(!a){a=this.acts[n]=this.mixer.clipAction(clipFor(n,this.av));if(!A.meta[n].loop){a.setLoop(T.LoopOnce);a.clampWhenFinished=true}}return a}
  play(n,{fade=.22,rate=1,from=null,force=false}={}){if(!A.clips[n])n='idle';const a=this.act(n);a.timeScale=rate;if(this.name==n&&!force)return a;const p=this.cur;a.reset();a.timeScale=rate;if(from!=null)a.time=from*a.getClip().duration;else if(A.meta[n].loop&&A.meta[n].speed==null)a.time=R()*a.getClip().duration;a.enabled=true;a.setEffectiveWeight(1);a.play();if(p&&p!==a){if(fade>0)a.crossFadeFrom(p,fade,false);else p.stop()}this.cur=a;this.name=n;return a}
  done(){const a=this.cur;return !a||(!A.meta[this.name].loop&&a.time>=a.getClip().duration-.04)}
  get progress(){return this.cur?this.cur.time/this.cur.getClip().duration:1}
  update(dt){this.mixer.update(dt)}
  dispose(){this.mixer.stopAllAction();this.root.removeFromParent();this.root.traverse(o=>o.skeleton?.dispose?.())}
}
// ---- vehicles --------------------------------------------------------------
export const CARS={sedan:{n:'Halden Verity',m:1550,p:1,grip:1,top:52,val:9000},sport:{n:'Vireo Sting',m:1320,p:1.75,grip:1.28,top:78,val:48000},muscle:{n:'Calder Brawler',m:1620,p:1.5,grip:1.02,top:68,val:26000},suv:{n:'Halden Bastion',m:2150,p:1.05,grip:.95,top:50,val:18000},pickup:{n:'Drover 1500',m:2200,p:1.1,grip:.9,top:47,val:14000},compact:{n:'Pico Dash',m:1050,p:.82,grip:1.05,top:43,val:4500},van:{n:'Mulehouse Van',m:2400,p:.8,grip:.82,top:39,val:8000},police:{n:'Halden Interceptor',m:1650,p:1.4,grip:1.15,top:64,val:12000},taxi:{n:'Gulf Cab',m:1560,p:1,grip:1,top:52,val:7000}};
export const PAINTS=[0x8c1414,0x12284f,0xd8d8d4,0x17181a,0x6c7278,0x2b4a3c,0xb35a14,0x3a1d4a,0xc9b27c,0x0d5560,0x9aa4ad,0x4a0e18,0xe6e2d6,0x2f3338];
export const mats={};
function makeMats(){
  mats.glass=new T.MeshPhysicalMaterial({color:0x0a1012,roughness:.04,metalness:0,transparent:true,opacity:.52,envMapIntensity:1.6,side:T.DoubleSide,depthWrite:false});
  mats.black=new T.MeshStandardMaterial({color:0x0b0b0c,roughness:.62});mats.chrome=new T.MeshStandardMaterial({color:0xc4c6c9,roughness:.16,metalness:1});
  mats.tire=new T.MeshStandardMaterial({color:0x101011,roughness:.92});mats.rim=new T.MeshStandardMaterial({color:0x9a9da2,roughness:.28,metalness:.95});
  mats.inner=new T.MeshStandardMaterial({color:0x1d1a18,roughness:.85});mats.plate=new T.MeshStandardMaterial({color:0xd8d6cc,roughness:.5});mats.amber=new T.MeshStandardMaterial({color:0xc86a10});
  for(const[k,c]of[['head',0xe8f2ff],['tail',0x7a0606],['red',0xb01010],['blue',0x1030c0]])mats[k]=new T.MeshStandardMaterial({color:c,roughness:.18,emissive:k=='head'?0xfff0d0:k=='blue'?0x2050ff:0xff1808,emissiveIntensity:0});
  mats.burnt=new T.MeshStandardMaterial({color:0x0c0a09,roughness:1});
}
const paintCache=new Map();
export const paint=c=>{let m=paintCache.get(c);if(!m){m=new T.MeshPhysicalMaterial({color:c,roughness:.42,metalness:.35,clearcoat:1,clearcoatRoughness:.05,envMapIntensity:1.15});paintCache.set(c,m)}return m};
export const headOn=()=>mats.headOn||(mats.headOn=Object.assign(mats.head.clone(),{emissiveIntensity:5})),tailOn=()=>mats.tailOn||(mats.tailOn=Object.assign(mats.tail.clone(),{emissiveIntensity:1.1})),brakeOn=()=>mats.brakeOn||(mats.brakeOn=Object.assign(mats.tail.clone(),{emissiveIntensity:6}));
export function makeCar(type,color){const src=A.cars[type];const o=src.clone(true);const parts={};const pm=paint(type=='police'?0x101418:type=='taxi'?0xe0a010:color),pm2=type=='police'?paint(0xeeeeea):paint(0xf2efe6);
  o.traverse(m=>{parts[m.name]=m;if(!m.isMesh)return;const n=m.material.name.split('.')[0];m.userData.mn=n;m.material=n=='paint'?(type=='police'&&/door/.test(m.parent?.name+m.name+(m.parent?.parent?.name||''))?pm2:pm):n=='paint2'?pm2:mats[n]||mats.black;m.castShadow=n!='glass';m.receiveShadow=true;if(n=='glass')m.renderOrder=2});
  const lod=parts.lod;o.userData={parts,lod,wheels:['FL','FR','RL','RR'].map(k=>parts['w'+k]),doors:[parts.doorL,parts.doorR],steer:parts.steer,type};lod.visible=false;return o}
async function loadCar(t){const g=await loadG('cars/'+t+'.glb');const s=g.scene.getObjectByName(t)||g.scene.children[0];s.removeFromParent();s.position.set(0,0,0);const b=new T.Box3();s.updateMatrixWorld(true);s.traverse(m=>{if(m.isMesh){m.geometry.computeBoundingBox();b.union(m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld))}});
  const w=s.getObjectByName('wFL').position,r=s.getObjectByName('wRL').position;s.userData={};A.cars[t]=s;Object.assign(CARS[t],{type:t,L:b.max.z-b.min.z,W:Math.min(2.1,(b.max.x-b.min.x)-.3),H:b.max.y,fa:w.z,ra:r.z,R:w.y,tx:w.x,seat:[.42*(Math.min(2.1,(b.max.x-b.min.x)-.3))/2*.98,0,0],door:s.getObjectByName('doorL').position.clone(),steer:s.getObjectByName('steer').position.clone()})}
// ---- props -----------------------------------------------------------------
async function loadProps(){const g=await loadG('props.glb');mats.prop=new T.MeshStandardMaterial({vertexColors:true,roughness:.72,metalness:.05});mats.plant=new T.MeshStandardMaterial({vertexColors:true,roughness:.8,side:T.DoubleSide});mats.glow=new T.MeshStandardMaterial({vertexColors:true,emissive:0xffffff,emissiveIntensity:0,roughness:.4});
  for(const o of g.scene.children.slice()){const main=[],glow=[];o.updateMatrixWorld(true);o.traverse(m=>{if(!m.isMesh)return;let q=m.geometry.clone();for(const k of Object.keys(q.attributes)){const a=q.attributes[k];if(k!='position'&&k!='normal'){q.deleteAttribute(k);continue}const f=new Float32Array(a.count*3);for(let i=0;i<a.count;i++){f[i*3]=a.getX(i);f[i*3+1]=a.getY(i);f[i*3+2]=a.getZ(i)}q.setAttribute(k,new T.BufferAttribute(f,3))}q.applyMatrix4(m.matrixWorld);
      const c=m.material.color,n=q.attributes.position.count,a=new Float32Array(n*3);const leaf=/frond|leaf/.test(m.material.name);for(let i=0;i<n;i++){const v=leaf?.75+.5*Math.abs(Math.sin(i*12.9898)):1;a[i*3]=c.r*v;a[i*3+1]=c.g*v;a[i*3+2]=c.b*v}q.setAttribute('color',new T.BufferAttribute(a,3));(/lamp|screen/.test(m.material.name)?glow:main).push(q)});
    A.props[o.name]={main:main.length?mergeGeometries(main):null,glow:glow.length?mergeGeometries(glow):null}}}
export function prop(n){const p=A.props[n],g=new T.Group();if(p.main){const m=new T.Mesh(p.main,/palm|tree|bush/.test(n)?mats.plant:mats.prop);m.castShadow=m.receiveShadow=true;g.add(m)}if(p.glow)g.add(new T.Mesh(p.glow,mats.glow));g.name=n;return g}
// ---- boot ------------------------------------------------------------------
export const HERO={deion:'male-adult-12',preston:'business-male-02'};
export async function loadAll(progress){makeMats();
  const first=[HERO.deion,HERO.preston,...COPS,SWAT,...PEDS_M.slice(0,6),...PEDS_F.slice(0,5)],rest=[...PEDS_M.slice(6),...PEDS_F.slice(5),'medical-male-02','security-male-01'];
  const jobs=[loadAnims,loadProps,...Object.keys(CARS).map(t=>()=>loadCar(t)),...first.map(i=>()=>loadAvatar(i))];let d=0;const q=jobs.slice();
  await Promise.all(Array.from({length:6},async()=>{while(q.length){await q.shift()();progress(++d/jobs.length)}}));
  A.later=async()=>{for(const i of rest){try{await loadAvatar(i)}catch(e){console.warn('avatar',i,e)}await new Promise(r=>setTimeout(r,120))}}}
export {mergeGeometries,mergeVertices};
