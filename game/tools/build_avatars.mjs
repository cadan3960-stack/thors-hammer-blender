// Strip blendshapes, fold face/finger bones, shrink textures -> assets/av/*.glb
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS,KHRMeshQuantization} from '@gltf-transform/extensions';import {prune,quantize,dedup} from '@gltf-transform/functions';import {MeshoptDecoder} from 'meshoptimizer';import sharp from 'sharp';import fs from 'fs';import path from 'path';
await MeshoptDecoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const OUT=process.argv[2]+'/av';fs.mkdirSync(OUT,{recursive:true});const heroes=['male-adult-12','business-male-02'];
for(const f of fs.readdirSync('../dl/av')){const id=path.basename(f,'.glb'),hero=heroes.includes(id);const d=await io.read('../dl/av/'+f),r=d.getRoot();
 for(const x of r.listExtensionsUsed())if(/meshopt/i.test(x.extensionName))x.dispose();
 const keep=n=>{const s=n.getName();if(!s.startsWith('Bip01'))return true;const k=s.slice(6);if(/^(L|R) Finger/.test(k))return hero;if(/^(Pelvis|Spine\d?|Neck|Head|MJaw|)$/.test(k))return k!='MJaw'||hero;return /^(L|R) (Thigh|Calf|Foot|Toe0|Clavicle|UpperArm|Forearm|Hand)$/.test(k)};
 const skins=r.listSkins();const remaps=new Map();
 for(const sk of skins){const js=sk.listJoints();const ibm=sk.getInverseBindMatrices();const kept=[],rm=[];js.forEach(j=>{if(keep(j)){kept.push(j)}});js.forEach((j,i)=>{let k=j;while(!keep(k))k=k.getParentNode();rm[i]=kept.indexOf(k)});
  const a=new Float32Array(kept.length*16),e=[];kept.forEach((j,i)=>{ibm.getElement(js.indexOf(j),e);a.set(e,i*16)});js.forEach(j=>sk.removeJoint(j));kept.forEach(j=>sk.addJoint(j));sk.setInverseBindMatrices(d.createAccessor().setType('MAT4').setArray(a).setBuffer(r.listBuffers()[0]));remaps.set(sk,rm)}
 const seen=new Set();for(const n of r.listNodes()){const m=n.getMesh(),sk=n.getSkin();if(!m||!sk)continue;const rm=remaps.get(sk);for(const p of m.listPrimitives()){p.listTargets().forEach(t=>p.removeTarget(t));const J=p.getAttribute('JOINTS_0');if(seen.has(J))continue;seen.add(J);const a=new Uint8Array(J.getCount()*4),e=[];for(let i=0;i<J.getCount();i++){J.getElement(i,e);for(let k=0;k<4;k++)a[i*4+k]=rm[e[k]]}J.setArray(a)}m.setWeights([]);n.setWeights([]);m.setExtras({})}
 for(const n of r.listNodes())if(!keep(n)&&!n.getMesh()){n.listChildren().forEach(c=>{});}
 const drop=r.listNodes().filter(n=>!keep(n));drop.forEach(n=>n.dispose());
 for(const a of r.listAnimations())a.dispose();
 for(const t of r.listTextures()){const nm=t.getName()||'',nor=/normal/i.test(nm),head=/head/i.test(nm);if(nor&&!hero){t.dispose();continue}const sz=hero?(nor?1024:head?1024:2048):(/body/i.test(nm)?1024:512);
  const im=sharp(Buffer.from(t.getImage())).resize(sz,sz,{fit:'inside',withoutEnlargement:true});t.setImage(new Uint8Array(await im.webp({quality:hero?86:nor?72:78}).toBuffer())).setMimeType('image/webp')}
 await d.transform(prune({keepLeaves:true}),dedup(),quantize({quantizePosition:14,quantizeNormal:10,quantizeTexcoord:12,quantizeWeight:8}));
 await io.write(OUT+'/'+id+'.glb',d);console.log(id,(fs.statSync(OUT+'/'+id+'.glb').size/1e3|0)+'KB',r.listSkins()[0].listJoints().length,r.listMaterials().map(m=>m.getName()+':'+m.getAlphaMode()).join(' '))}
