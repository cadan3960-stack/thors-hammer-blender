// People: body + locomotion + IK + ragdoll-ish reactions. Used by heroes, pedestrians and police.
import * as T from 'three';
import * as L from './layout.js';
import {A,Body,prop} from './assets.js';
import {clamp,lerp,damp,dampAng,wrap,hyp,R,pick,sat,smooth} from './util.js';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),t1=V(),t2=V(),t3=V(),q1=new T.Quaternion(),q2=new T.Quaternion(),q3=new T.Quaternion();
// rotate bone (and its subtree) in world space so that child points along dir
function aimBone(b,child,target){b.getWorldPosition(t1);child.getWorldPosition(t2);t2.sub(t1).normalize();t3.copy(target).sub(t1).normalize();q1.setFromUnitVectors(t2,t3);b.getWorldQuaternion(q2);q2.premultiply(q1);b.parent.getWorldQuaternion(q3).invert();b.quaternion.copy(q3.multiply(q2));b.updateWorldMatrix(false,true)}
const sh=V(),el=V(),d1=V(),pl=V(),e2=V(),tg=V();
export function ik(up,lo,end,target,pole,w=1){if(w<=0)return;up.getWorldPosition(sh);lo.getWorldPosition(el);end.getWorldPosition(e2);const a=sh.distanceTo(el),b=el.distanceTo(e2);tg.copy(target);if(w<1)tg.lerpVectors(e2,target,w);d1.copy(tg).sub(sh);let d=clamp(d1.length(),Math.abs(a-b)+.01,a+b-.004);d1.normalize();const ca=clamp((a*a+d*d-b*b)/(2*a*d),-1,1),sa=Math.sqrt(1-ca*ca);pl.copy(pole).addScaledVector(d1,-pole.dot(d1)).normalize();const ep=V().copy(sh).addScaledVector(d1,ca*a).addScaledVector(pl,sa*a),tp=V().copy(sh).addScaledVector(d1,d);aimBone(up,lo,ep);aimBone(lo,end,tp)}
export const actors=new Set();
export class Actor{
  constructor(id,o={}){this.id=id;this.body=new Body(id);this.g=new T.Group();this.g.add(this.body.root);this.pos=this.g.position;this.yaw=0;this.vel=V();this.vy=0;this.hp=o.hp??100;this.max=this.hp;this.armor=0;this.state='free';this.speed=0;this.want=0;this.walkClip=o.walk||'walk';this.idleClip=o.idle||'idle';this.ground=true;this.air=0;this.aimW=0;this.aimP=V();this.recoil=0;this.weapon='fist';this.gun=null;this.held=null;this.lean=0;this.rad=.34;this.flinch=0;this.fx=0;this.fz=0;this.kind=o.kind||'ped';this.name=o.name||'';this.lod=0;this.acc=0;this.scale=o.scale||1;this.g.scale.setScalar(this.scale);this.look=null;this.lookW=0;this.dead=false;actors.add(this)}
  add(scene){this.scene=scene;scene.add(this.g);return this}
  setPos(x,z,y){this.pos.set(x,y??L.groundAt(x,z,this.pos.y+3),z);return this}
  get fwd(){return{x:Math.sin(this.yaw),z:Math.cos(this.yaw)}}
  hold(n){if(this.held){this.held.removeFromParent();this.held=null}if(!n)return;const p=prop(n);this.held=p;this.holdN=n;const h=this.body.b.R_Hand;p.scale.setScalar(100);h.add(p);if(n=='phone'){p.position.set(7,1,3);p.rotation.set(Math.PI/2,0,Math.PI/2)}else if(n=='bottle'){p.position.set(8,2,4);p.rotation.set(Math.PI/2,0,0)}else if(n=='ball'){p.position.set(12,10,0)}else if(n=='broom'){p.position.set(8,2,0);p.rotation.set(Math.PI*.9,0,.2)}else if(n=='briefcase'){p.position.set(9,0,0);p.rotation.set(0,Math.PI/2,-Math.PI/2)}else p.position.set(8,2,0)}
  setWeapon(w){if(this.weapon==w)return;this.weapon=w;this.gun?.removeFromParent();this.gun=null;if(w&&w!='fist'){this.gun=prop(w);this.gun.scale.setScalar(1);this.gun.traverse(m=>{m.castShadow=true});this.scene?.add(this.gun)}}
  // one-shot or looping full-body action
  act(n,o={}){this.state='act';this.actO=o;const a=this.body.play(n,{fade:o.fade??.18,rate:o.rate||1,force:true,from:o.from});this.actT=0;this.onEnd=o.end;this.hit_=false;return a}
  free(){this.state='free';this.onEnd=null;this.actO=null}
  get busy(){return this.state!='free'}
  move(dir,speed,dt,turn=10){ // dir = desired heading (radians) or null
    const tgt=dir==null?0:speed;this.speed=damp(this.speed,tgt,tgt>this.speed?7:9,dt);if(dir!=null&&!this.strafe)this.yaw=dampAng(this.yaw,dir,turn*(this.speed>4?.75:1),dt);this.moveDir=dir??this.moveDir??this.yaw}
  physics(dt){const mv=this.strafe?this.moveDir:this.yaw;let vx=Math.sin(mv)*this.speed+this.fx,vz=Math.cos(mv)*this.speed+this.fz;this.fx*=Math.exp(-5*dt);this.fz*=Math.exp(-5*dt);const p=this.pos;p.x+=vx*dt;p.z+=vz*dt;this.touch=L.pushOut(p,this.rad,p.y,p.y+1.7);const h=L.groundAt(p.x,p.z,p.y);this.swim=h<L.SEA-1.05&&p.y<L.SEA+.1;
    if(this.swim){this.vy=0;p.y=damp(p.y,L.SEA-1.28,5,dt);this.ground=true}else if(p.y>h+.06&&(this.vy>0||p.y>h+.5||!this.ground)){this.vy-=17*dt;p.y+=this.vy*dt;this.ground=false;this.air+=dt;if(p.y<=h){p.y=h;const imp=-this.vy;this.vy=0;this.ground=true;this.landed=imp;this.air=0}}else{p.y=h>p.y?Math.min(h,p.y+Math.max(3*dt,(h-p.y)*14*dt)):damp(p.y,h,16,dt);this.vy=0;this.ground=true;this.air=0}}
  jump(){if(!this.ground||this.busy||this.swim)return false;this.vy=this.speed>3?5.6:5.2;this.ground=false;this.pos.y+=.08;this.body.play(this.speed>2.6?'jumpRun':'jump',{fade:.09,force:true,from:this.speed>2.6?.12:.14,rate:this.speed>2.6?1.05:1.2});return true}
  locomote(){const b=this.body,s=this.speed;if(this.swim){b.play('swim',{fade:.35,rate:s>.5?1.5:.8});return}if(!this.ground&&this.air>.12)return;
    if(s<.25){if(!this.fidget)b.play(this.aimW>.4?'guard':this.fight>0?'guard':this.idleClip,{fade:.28});return}this.fidget=null;
    let c,rate;const M=A.meta,k=this.scale*(this.body.av.ratio);if(this.crouch){c='sneak';rate=s/(M.sneak.speed*k)}else if(s<2.15){c=this.walkClip;rate=s/(M[c].speed*k)}else if(s<3.6){c='jog';rate=s/(M.jog.speed*k)}else{c='run';rate=s/(M.run.speed*k*1.22)}rate=clamp(rate,.5,1.9);if(this.strafe&&Math.abs(wrap(this.moveDir-this.yaw))>1.75)rate=-rate;const was=b.name;const loco=n=>['walk','jog','run','sneak','walkCool','walkConf','walkF','walkOld','walkDrunk'].includes(n);const ph=loco(was)&&was!=c?b.progress:null;const a=b.play(c,{fade:.22,rate,from:ph});a.timeScale=rate}
  update(dt,camD=0){if(this.noUpdate)return;
    if(this.state=='act'){this.actT+=dt;const o=this.actO||{};if(o.move)this.speed=damp(this.speed,o.move,8,dt);else if(!o.keep)this.speed=damp(this.speed,0,10,dt);if(o.at&&!this.hit_&&this.body.progress>=o.at){this.hit_=true;o.fn?.()}if(!o.fixed)this.physics(dt);if((this.body.done()||(o.dur&&this.actT>o.dur)||(o.cut&&this.body.progress>o.cut))&&!o.stay){const e=this.onEnd;this.free();e?.()}}
    else if(this.state=='free'){this.physics(dt);if(this.fidget&&this.body.done())this.fidget=null;this.locomote()}
    this.g.rotation.y=this.yaw;const far=camD>70;this.acc+=dt;if(far&&this.acc<.066){return}if(camD>160&&this.acc<.2)return;this.body.update(this.acc);this.acc=0;
    if(camD<60)this.post(dt)}
  post(dt){const b=this.body.b;this.recoil=Math.max(0,this.recoil-dt*7);this.flinch=Math.max(0,this.flinch-dt*3.2);
    if(this.flinch>0&&!this.dead){const k=Math.sin(this.flinch*Math.PI)*.35;b.Spine1.rotateZ(k*(this.flinchS||1));b.Spine.rotateX(k*.5*(this.flinchS||1));b.Head?.rotateZ(k*.6)}
    const a=this.aimW;if(this.gun){this.gun.visible=this.g.visible&&!this.inCar||a>.1}
    if(a>.01||this.gun){this.g.updateMatrixWorld(true)}
    if(a>.01){b.Spine2.getWorldPosition(t1);const pitch=clamp(Math.atan2(this.aimP.y-t1.y,hyp(this.aimP.x-t1.x,this.aimP.z-t1.z)),-1,1);const ax=V(Math.cos(this.yaw),0,-Math.sin(this.yaw));for(const s of[b.Spine1,b.Spine2]){s.getWorldQuaternion(q2);q1.setFromAxisAngle(ax,-pitch*.42*a);q2.premultiply(q1);s.parent.getWorldQuaternion(q3).invert();s.quaternion.copy(q3.multiply(q2));s.updateWorldMatrix(false,true)}
      const long=this.weapon=='smg'||this.weapon=='shotgun';b.Neck.getWorldPosition(t1);const o=V().copy(t1);const d=V().copy(this.aimP).sub(o).normalize();const rt=V(-d.z,0,d.x).normalize();const up=V(0,1,0);
      const grip=V().copy(o).addScaledVector(d,(long?.30:.50)-this.recoil*.07).addScaledVector(rt,long?.13:.045).addScaledVector(up,(long?-.10:-.03)+this.recoil*.025);const gp=grip.clone();
      const wr=grip.clone().addScaledVector(d,-.055).addScaledVector(up,-.035).addScaledVector(rt,.015);ik(b.R_UpperArm,b.R_Forearm,b.R_Hand,wr,V(rt.x*.8,-1,rt.z*.8),a);const lh=(long?gp.clone().addScaledVector(d,.27):gp.clone().addScaledVector(d,-.02).addScaledVector(rt,-.045)).addScaledVector(up,-.055);ik(b.L_UpperArm,b.L_Forearm,b.L_Hand,lh,V(-rt.x*.8,-1,-rt.z*.8),a*(this.oneHand?0:1));
      const fd=V().copy(gp).addScaledVector(d,.3);const fr=V().copy(lh).addScaledVector(d,.1).addScaledVector(rt,.1);aimHand(b.R_Hand,fd,a*.9);if(!this.oneHand)aimHand(b.L_Hand,fr.lerp(fd,.5),a*.8);
      if(this.gun){const m=t2.copy(gp);this.gun.position.copy(m);this.gun.up.set(0,1,0);this.gun.lookAt(t3.copy(gp).add(d));this.gun.rotateX(-this.recoil*.16);this.muzzle=gp.clone().addScaledVector(d,this.weapon=='shotgun'?.66:this.weapon=='smg'?.38:.18).addScaledVector(up,.055)}}
    else if(this.gun){b.R_Hand.getWorldPosition(this.gun.position);b.R_Hand.getWorldQuaternion(this.gun.quaternion);const long=this.weapon!='pistol';this.gun.rotateZ(Math.PI/2);this.gun.rotateY(Math.PI/2);this.gun.translateZ(long?.0:.0);this.gun.translateY(-.02);this.gun.translateX(0);this.muzzle=null}
    if(this.look&&!this.dead&&a<.05){b.Head.getWorldPosition(t1);const y=wrap(Math.atan2(this.look.x-t1.x,this.look.z-t1.z)-this.yaw);this.lookW=damp(this.lookW,Math.abs(y)<1.5?1:0,4,dt);if(this.lookW>.02){q1.setFromAxisAngle(t2.set(0,1,0),clamp(y,-1.1,1.1)*.55*this.lookW);for(const h of[b.Head]){h.getWorldQuaternion(q2);q2.premultiply(q1);h.parent.getWorldQuaternion(q3).invert();h.quaternion.copy(q3.multiply(q2))}}}
    if(this.talking&&b.MJaw){b.MJaw.rotateZ(-.08*Math.abs(Math.sin(performance.now()*.011)+Math.sin(performance.now()*.017)))}
    this.poseFn?.(b,dt)}
  sit(dt){} // replaced by vehicle
  hurt(d,from,o={}){if(this.dead||this.god)return false;if(this.armor>0){const a=Math.min(this.armor,d*.7);this.armor-=a;d-=a}this.hp-=d;this.flinch=1;this.flinchS=R()<.5?-1:1;this.lastHit=performance.now();this.onHurt?.(d,from,o);if(this.hp<=0){this.die(from,o);return true}return false}
  die(from,o={}){this.dead=true;this.hp=0;this.aimW=0;this.setWeapon('fist');this.hold(null);const k=from?{x:this.pos.x-from.x,z:this.pos.z-from.z}:{x:0,z:0},l=hyp(k.x,k.z)||1;const f=o.force||2.2;this.fx=k.x/l*f;this.fz=k.z/l*f;if(o.up){this.vy=o.up;this.ground=false;this.pos.y+=.15}const front=from&&Math.abs(wrap(Math.atan2(-k.x,-k.z)-this.yaw))<1.6;this.act(front||!from?'fallBack':'fallFwd',{stay:true,fade:.1,rate:front||!from?1.25:2.3});this.onDie?.(from,o)}
  knock(from,f,up=2.5,dmg=0){if(this.dead)return;if(dmg&&this.hurt(dmg,from,{force:f,up,car:true}))return;const x=this.pos.x-from.x,z=this.pos.z-from.z,l=hyp(x,z)||1;this.fx=x/l*f;this.fz=z/l*f;this.vy=up;this.ground=false;this.pos.y+=.12;this.yaw=Math.atan2(-x,-z);this.act('fallBack',{fade:.08,rate:1.3,end:()=>{this.act('getup',{rate:1.35,fade:.35,end:()=>this.onUp?.()})}});this.down=true}
  dispose(){actors.delete(this);this.gun?.removeFromParent();this.body.dispose();this.g.removeFromParent()}
}
function aimHand(h,p,w){const c=h.children.find(x=>/Finger2$/.test(x.name));h.getWorldPosition(t1);h.getWorldQuaternion(q2);t2.set(1,0,0).applyQuaternion(q2);t3.copy(p).sub(t1).normalize();q1.setFromUnitVectors(t2,t3);q3.identity().slerp(q1,w);q2.premultiply(q3);h.parent.getWorldQuaternion(q3).invert();h.quaternion.copy(q3.multiply(q2));h.updateWorldMatrix(false,true)}
