// Retarget Rocketbox + CMU clips onto the Bip01 skeleton and pack them: anims.bin + anims.json
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptDecoder} from 'meshoptimizer';
import * as T from 'three';import fs from 'fs';
await MeshoptDecoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const OUT=process.argv[2];
function toRig(doc){ // build Object3D tree + sampler
  const r=doc.getRoot(),map=new Map(),root=new T.Object3D();
  const w=(n,p)=>{const o=new T.Object3D();o.name=n.getName().replace(/^Bip01\.001$/,'Bip01');o.position.fromArray(n.getTranslation());o.quaternion.fromArray(n.getRotation());o.scale.fromArray(n.getScale());p.add(o);map.set(n,o);n.listChildren().forEach(c=>w(c,o))};
  r.listScenes()[0].listChildren().forEach(c=>w(c,root));
  const by={};root.traverse(o=>by[o.name]=o);root.updateMatrixWorld(true);
  const a=r.listAnimations()[0];let chans=[],dur=0;
  if(a)for(const c of a.listChannels()){const s=c.getSampler(),o=map.get(c.getTargetNode());if(!o)continue;const p=c.getTargetPath();const t=Float32Array.from(s.getInput().getArray());
    const out=s.getOutput(),sz=p=='rotation'?4:3,v=new Float32Array(out.getCount()*sz),e=[];for(let i=0;i<out.getCount();i++){out.getElement(i,e);for(let k=0;k<sz;k++)v[i*sz+k]=e[k]}
    dur=Math.max(dur,t[t.length-1]);const I=p=='rotation'?new T.QuaternionLinearInterpolant(t,v,4):new T.LinearInterpolant(t,v,3);chans.push([o,p=='rotation'?'quaternion':p=='translation'?'position':'scale',I]);}
  return {root,by,dur,sample(t){for(const[o,p,I]of chans)o[p].fromArray(I.evaluate(t));root.updateMatrixWorld(true)}};
}
const tgt=toRig(await io.read('../dl/av/male-adult-12.glb'));
const B='Bip01 ';const hip0=tgt.by[B+'Pelvis'].getWorldPosition(new T.Vector3()).y;
const q=()=>new T.Quaternion(),V=()=>new T.Vector3();const wq=o=>o.getWorldQuaternion(q()),wp=o=>o.getWorldPosition(V());
console.log('hip',hip0,'facing',wp(tgt.by[B+'L Toe0']).sub(wp(tgt.by[B+'L Foot'])).toArray());
const body=['Pelvis','Spine','Spine1','Spine2','Neck','Head','L Clavicle','L UpperArm','L Forearm','L Hand','R Clavicle','R UpperArm','R Forearm','R Hand','L Thigh','L Calf','L Foot','L Toe0','R Thigh','R Calf','R Foot','R Toe0'];
const fing=[];for(const s of 'LR')for(const f of ['0','01','02','1','11','12','2','21','22','3','31','32','4','41','42'])fing.push(`${s} Finger${f}`);
const BONES=[...body,...fing,'MJaw'];
const cm={Pelvis:'pelvis',Spine:'spine_01',Spine1:'spine_02',Spine2:'spine_03',Neck:'neck_01',Head:'Head'};
for(const[s,l]of[['L','l'],['R','r']])Object.assign(cm,{[s+' Clavicle']:'clavicle_'+l,[s+' UpperArm']:'upperarm_'+l,[s+' Forearm']:'lowerarm_'+l,[s+' Hand']:'hand_'+l,[s+' Thigh']:'thigh_'+l,[s+' Calf']:'calf_'+l,[s+' Foot']:'foot_'+l,[s+' Toe0']:'ball_'+l});
const nextT={UpperArm:'Forearm',Forearm:'Hand',Hand:'Finger2',Thigh:'Calf',Calf:'Foot'},nextC={UpperArm:'lowerarm',Forearm:'hand',Hand:'middle_01',Thigh:'calf',Calf:'foot'};
const rest={};for(const b of BONES)rest[b]={q:wq(tgt.by[B+b]),p:wp(tgt.by[B+b])};
function mapper(src,cmu){const m={};for(const b of BONES){const n=cmu?cm[b]:B+b;const s=src.by[n];if(!s)continue;const s0=wq(s);let C=q();
    if(cmu){const k=b.split(' ')[1];if(nextT[k]){const l=b[0]=='L'?'_l':'_r';const a=wp(tgt.by[B+b[0]+' '+nextT[k]]).sub(rest[b].p).normalize(),d=wp(src.by[nextC[k]+l]).sub(wp(s)).normalize();C.setFromUnitVectors(a,d)}}
    m[b]={s,K:s0.clone().invert().multiply(C).multiply(rest[b].q)}}
  m.scale=hip0/(cmu?wp(src.by.pelvis).y:hip0);return m}
// world pose frame list
function bake(src,cmu,t0,t1,fps){const m=mapper(src,cmu);const fr=[];const n=Math.max(2,Math.round((t1-t0)*fps)+1);
  for(let i=0;i<n;i++){src.sample(Math.min(t0+i/fps,src.dur));const f={p:wp(m.Pelvis.s).multiplyScalar(m.scale),w:{}};for(const b of BONES)if(m[b])f.w[b]=wq(m[b].s).multiply(m[b].K);fr.push(f)}
  return fr}
const Y=new T.Vector3(0,1,0);
const heading=f=>{const v=new T.Vector3(0,0,1).applyQuaternion(f.w.Pelvis.clone().multiply(rest.Pelvis.q.clone().invert()));return Math.atan2(v.x,v.z)};
function rotY(fr,a,o){const r=q().setFromAxisAngle(Y,a);for(const f of fr){f.p.sub(o).applyQuaternion(r);for(const b in f.w)f.w[b].premultiply(r)}}
const pd=(a,b)=>{let d=0;for(const k of body)d+=1-Math.abs(a.w[k].dot(b.w[k]));return d+Math.abs(a.p.y-b.p.y)*1.5};
function loopBlend(fr,n){ // crossfade tail into head: needs n extra frames after end
  const L=fr.length-n;for(let i=0;i<n;i++){const k=1-(i+1)/(n+1);const a=fr[i],b=fr[L+i];a.p.lerp(b.p,k);for(const x in a.w)a.w[x].slerp(b.w[x],k)}fr.length=L;fr.push({p:fr[0].p.clone(),w:Object.fromEntries(Object.entries(fr[0].w).map(([k,v])=>[k,v.clone()]))});return fr}
function loco(src,min,max,o={},skip=.2){ // find best straight cycle
  const fps=30,all=bake(src,true,0,src.dur,fps);let best=[1e9];const N=all.length,x=5;
  for(let i=Math.round(skip*fps);i<N-min*fps-x;i+=1)for(let n=Math.round(min*fps);n<=max*fps&&i+n+x<N;n++){let d=pd(all[i],all[i+n])+pd(all[i+2],all[i+n+2]);const dh=Math.abs(Math.atan2(Math.sin(heading(all[i])-heading(all[i+n])),Math.cos(heading(all[i])-heading(all[i+n]))));d+=dh*3;
    const mid=all[i+(n>>1)],D=all[i+n].p.clone().sub(all[i].p).setY(0);const M=mid.p.clone().sub(all[i].p).setY(0);const len=D.length()||1;if(len/(n/fps)<(o.min??.75))continue;const off=M.sub(D.clone().multiplyScalar(M.dot(D)/len/len)).length();d+=off*4;if(d<best[0])best=[d,i,n]}
  let[d,i,n]=best;let fr=all.slice(i,i+n+x+1).map(f=>({p:f.p.clone(),w:Object.fromEntries(Object.entries(f.w).map(([k,v])=>[k,v.clone()]))}));
  const D=fr[n].p.clone().sub(fr[0].p).setY(0);const sp=D.length()/(n/fps);return {fr,n,fps,sp,ang:Math.atan2(D.x,D.z),x:x+1,score:d}}
const clips=[];
if(process.argv[3]=='sheet'){const o={};for(const f of process.argv.slice(4)){const src=toRig(await io.read(`../dl/cmu/${f}.glb`));const nm=Object.values(cm).concat('hand_l');const J=Object.keys(src.by);const fr=[];const N=40;for(let i=0;i<N;i++){src.sample(src.dur*i/(N-1));fr.push(Object.fromEntries(Object.values(cm).map(b=>[b,wp(src.by[b]).toArray().map(x=>+x.toFixed(2))])))}o[f]={dur:src.dur,fr}}fs.writeFileSync('sheet.json',JSON.stringify(o));process.exit()}
function emit(name,fr,fps,loop,extra={}){clips.push({name,fr,fps,loop,...extra});console.log(name,fr.length,(fr.length/fps).toFixed(2)+'s',Object.entries(extra).map(([k,v])=>k+'='+(+v).toFixed(2)).join(' '))}
async function L(name,file,min,max,o={}){const src=toRig(await io.read(`../dl/cmu/${file}.glb`));const r=loco(src,min,max,o);const{fr,n,fps}=r;let a=o.back?r.ang+Math.PI:r.ang;if(o.side){a=heading(fr[0]);}
  const o0=fr[0].p.clone().setY(0);rotY(fr,-a,o0);const v=fr[n].p.clone().setY(0).divideScalar(n);fr.forEach((f,i)=>f.p.addScaledVector(v,-i));
  const mx=fr.reduce((s,f)=>s+f.p.x,0)/fr.length,mz=fr.reduce((s,f)=>s+f.p.z,0)/fr.length;fr.forEach(f=>{f.p.x-=mx;f.p.z-=mz});
  loopBlend(fr,r.x);emit(name,fr,fps,1,{speed:r.sp,q:r.score})}
async function O(name,file,t0,t1,o={}){const c=!file.startsWith('m-')&&!file.startsWith('f-');const src=toRig(await io.read(`../dl/${c?'cmu':'mo'}/${file}.glb`));t1=Math.min(t1||src.dur,src.dur);const fps=o.fps||20;let fr=bake(src,c,t0,t1,fps);
  if(o.rev)fr.reverse();const ref=o.refEnd?fr[fr.length-1]:fr[0];const h=c||o.turn?heading(ref):0;if(o.h!==undefined)rotY(fr,-o.h,ref.p.clone().setY(0));else if(c)rotY(fr,-h,ref.p.clone().setY(0));
  if(o.cap)fr.forEach(f=>f.p.y=Math.min(f.p.y,hip0*1.01));if(o.np){const z=fr[0].p.clone();fr.forEach(f=>{f.p.x=z.x;f.p.z=z.z})}
  if(o.pin)fr.forEach(f=>{f.p.x*=o.pin-1;f.p.z*=o.pin-1});
  if(o.loop){const x=Math.min(8,fr.length>>2);loopBlend(fr,x)}emit(name,fr,fps,o.loop?1:0)}
// locomotion
await L('walk','walk',.85,1.3);await L('walkCool','cool',.9,1.5);await L('walkConf','conf',.85,1.3);await L('walkF','lady',.8,1.4);await L('walkOld','limp',1,1.8);await L('walkDrunk','drunkw',1,2.6);
await L('jog','jog',.6,.85);await L('run','run',.5,.8);await L('sneak','sneak',.9,2,{min:.4});await L('back','back',.9,1.5,{back:1,min:.5});

// rocketbox idles / activity
const mo={idle:['m-idle-neutral-01',8],idle2:['m-idle-breathe-01',8],look:['m-idle-look-around-01',0],look2:['m-idle-look-around-02',0],stretch:['m-idle-stretch-arms-01',0],yawn:['m-idle-yawn-01',0],dust:['m-idle-dust-01',0],scratch:['m-idle-scratch-head-01',0],neck:['m-idle-roll-head-01',0],nervous:['m-idle-nervous-01',0],angry:['m-idle-angry-01',0],drunk:['m-idle-drunk-01',0],wait:['m-idle-waiting-01',0],
 phoneTalk:['m-cell-phone-talk-01',10],phoneText:['m-cell-phone-textmessage',10],dance:['m-dancing-cool',14],dance2:['m-dancing-neutral',12],dance3:['m-dancing-silly',12],danceF:['f-dancing-cool',12],cheer:['m-cheer-01',0],clap:['m-claphands-01',6],drink:['m-drink-drinking',0],laugh:['m-gestic-laugh-loud',0],listen:['m-gestic-listen-neutral-01',8],talk:['m-gestic-talk-neutral-01',9],talk2:['m-gestic-talk-relaxed-01',9],talk3:['m-gestic-talk-cool',9],talk4:['m-gestic-talk-excited-01',9],shrug:['m-gestic-shrug-01',0],music:['m-headphones-idle',9],photo:['m-take-picture',0],wave:['m-wave-01',0],sit:['m-sit-chair-idle-relaxed-01',9],sit2:['m-sit-chair-idle-look-around',0],crouch:['m-crouch-idle',6],idleF:['f-idle-neutral-01',8],waitF:['f-idle-waiting-01',0]};
for(const[k,[f,d]]of Object.entries(mo))await O(k,f,0,d,{loop:1,fps:15});
fs.writeFileSync(OUT+'/_raw.json','');
// one-shots from CMU: listed in cuts.json (name,file,t0,t1,opts)
for(const[n,f,a,b,o]of JSON.parse(fs.readFileSync('cuts.json')))await O(n,f,a,b,o);
// pack
const chunks=[];let off=0;const idx=[];const inv=q(),pw={};const parent={};for(const b of BONES)parent[b]=tgt.by[B+b].parent;
const rootQ=wq(tgt.by.Bip01).invert(),rootP=wp(tgt.by.Bip01),rs=tgt.by.Bip01.getWorldScale(V()).x;
for(const c of clips){const N=c.fr.length;const used=[];const data={};
  for(const b of BONES){if(!c.fr[0].w[b])continue;const pn=parent[b].name.replace(B,'');const arr=new Int16Array(N*4);let moving=false,first=null,prev=null;
    for(let i=0;i<N;i++){const w=c.fr[i].w;const P=pn=='Bip01'?rootQ:(w[pn]?w[pn].clone().invert():null);if(!P)throw b+pn;const l=P.clone().multiply(w[b]).normalize();if(prev&&prev.dot(l)<0)l.set(-l.x,-l.y,-l.z,-l.w);prev=l;if(!first)first=l;else if(1-Math.abs(first.dot(l))>1e-5)moving=true;arr.set([l.x,l.y,l.z,l.w].map(x=>Math.round(x*32767)),i*4)}
    used.push([b,moving?N:1]);data[b]=moving?arr:arr.slice(0,4)}
  const pos=new Float32Array(N*3);c.fr.forEach((f,i)=>{const p=f.p.clone().sub(rootP).applyQuaternion(rootQ).divideScalar(rs);pos.set([p.x,p.y,p.z],i*3)});
  const e={name:c.name,fps:c.fps,n:N,loop:c.loop,speed:c.speed&&+c.speed.toFixed(3),off,tr:used};
  const push=a=>{const b=Buffer.from(a.buffer,a.byteOffset,a.byteLength);chunks.push(b);off+=b.length};push(pos);for(const[b]of used)push(data[b]);if(off%4)throw'al';idx.push(e)}
fs.writeFileSync(OUT+'/anims.bin',Buffer.concat(chunks));fs.writeFileSync(OUT+'/anims.json',JSON.stringify({hip:hip0,clips:idx}));fs.unlinkSync(OUT+'/_raw.json');console.log('bytes',off)
