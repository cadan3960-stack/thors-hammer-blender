// Sun, moon, clouds, weather, ocean, environment light and the post chain
import * as T from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {Pass,FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
import {lerp,clamp,smooth,sat,damp,R,hyp} from './util.js';
import {U,W} from './world.js';
import {SEA,POND,pondList} from './layout.js';
const BASE=new URL('../assets/sky/',import.meta.url).href;
// hour, photograph, sky brightness, sun elevation (deg), sun colour, sun strength
const KEY=[[0,'night',.05,38,0x9fb6e8,.34],[4.9,'night',.05,30,0x9fb6e8,.3],[5.7,'dawn',.42,6,0xffb98a,.35],[6.5,'sunrise',.78,9,0xffa45e,2.1],[8.6,'morning',1.05,21,0xffd9ae,4.0],[10.6,'noon',1.25,46,0xfff1df,5.4],[14.6,'noon',1.25,48,0xfff1df,5.4],[16.6,'late',1.08,24,0xffd3a0,4.3],[18.5,'sunset',.80,7,0xff9450,2.3],[19.5,'dusk',.36,6,0xe59ab0,.28],[20.5,'night',.06,34,0x9fb6e8,.34],[24,'night',.05,38,0x9fb6e8,.34]].map(k=>[...k.slice(0,4),new T.Color(k[4]),k[5]]);
const SKYFN=`uniform sampler2D skA,skB,skO;uniform vec4 skU;uniform vec3 skM,sun,sc;uniform float night,fl;
vec3 pano(sampler2D t,float u,float v){return pow(textureLod(t,vec2(u,v),0.).rgb,vec3(2.2));}
vec3 skyCol(vec3 v){float an=(atan(v.x,v.z)-skU.w)/6.2831853;float y=1.-(1.5707963-asin(clamp(v.y,-.06,1.)))/3.1415927*1.88235;y=clamp(y,.004,.997);vec3 a=pano(skA,skU.x+an,y),b=pano(skB,skU.y+an,y);vec3 c=mix(a*skM.x,b*skM.y,skM.z);vec3 o=pano(skO,skU.z+an,y);float ob=mix(1.05,.055,night);c=mix(c,o*ob*.8,skO_mix);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(c,vec3(l)*vec3(.72,.88,1.25),night*.75);return c+fl*vec3(.5,.6,.9);}`.replace('uniform float night,fl;','uniform float night,fl,skO_mix;');
export async function loadSkies(){const meta=await(await fetch(BASE+'sky.json')).json();const o={};await Promise.all(Object.keys(meta).map(async k=>{const t=await new T.TextureLoader().loadAsync(BASE+k+'.webp');t.wrapS=T.RepeatWrapping;t.minFilter=t.magFilter=T.LinearFilter;t.generateMipmaps=false;t.colorSpace=T.NoColorSpace;o[k]={t,...meta[k]}}));return o}
export class Sky{
  constructor(scene,renderer,q,skies){this.scene=scene;this.r=renderer;this.S=skies;this.time=7;this.rain=0;this.cloud=.1;this.weather='clear';this.wt=200;this.flash=0;this.probe=q.probe;
    const u=this.u={zen:{value:new T.Color()},hor:{value:new T.Color()},sun:{value:new T.Vector3(0,1,0)},sc:{value:new T.Color()},night:{value:0},t:{value:0},fl:{value:0},skA:{value:skies.noon.t},skB:{value:skies.noon.t},skO:{value:skies.overcast.t},skU:{value:new T.Vector4()},skM:{value:new T.Vector3(1,1,0)},skO_mix:{value:0},gnd:{value:new T.Color()},wall:{value:new T.Color()}};
    const mk=(env)=>new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:u,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position.z=gl_Position.w*.99999;}',fragmentShader:'varying vec3 d;'+SKYFN+(env?'uniform vec3 gnd,wall;':'')+`
void main(){vec3 v=normalize(d);vec3 col=skyCol(v);float sd=max(dot(v,sun),0.);
${env?'float l=dot(col,vec3(.33));col*=1.+1.6*smoothstep(.5,1.1,l);col=mix(col,wall,(1.-smoothstep(.10,.34,v.y))*.55);if(v.y<0.)col=mix(wall,gnd,smoothstep(0.,-.18,v.y));':'col+=sc*(1.-skO_mix)*(pow(sd,2600.)*(night>.5?1.2:26.)+pow(sd,90.)*.12*(1.-night));'}
gl_FragColor=vec4(col,1.);${env?'':'\n#include <tonemapping_fragment>\n#include <colorspace_fragment>'}}`});
    this.dome=new T.Mesh(new T.SphereGeometry(1,48,32),mk(false));this.dome.frustumCulled=false;this.dome.renderOrder=-10;scene.add(this.dome);
    this.envScene=new T.Scene();this.envDome=new T.Mesh(new T.SphereGeometry(50,32,20),mk(true));this.envDome.material.depthTest=false;this.envScene.add(this.envDome);
    this.pm=new T.PMREMGenerator(renderer);this.envT=-99;this.cubeRT=new T.WebGLCubeRenderTarget(128,{type:T.HalfFloatType,generateMipmaps:false});this.cc=new T.CubeCamera(.3,700,this.cubeRT);this.cc.coordinateSystem=renderer.coordinateSystem;this.cc.updateCoordinateSystem();this.face=-1;this.pp=new T.Vector3(1e6,0,0);this.pt=0;
    const s=this.sun=new T.DirectionalLight(0xffffff,3);s.castShadow=true;this.setShadow(q.shadow);scene.add(s,s.target);this.hemi=new T.HemisphereLight(0xffffff,0x6b5c48,0);
    scene.fog=new T.FogExp2(0xffffff,.0011);this.makeSea(q);this.makeRain();this.lamps=Array.from({length:q.lamps},()=>{const l=new T.PointLight(0xffb870,0,24,1.7);scene.add(l);return l});
    this.beam=new T.SpotLight(0xfff0d8,0,70,.52,.75,1.3);scene.add(this.beam,this.beam.target)}
  // one face of the surroundings per call; when all six are in, they light the world
  capture(hide,focus,dt){if(!this.probe)return;this.pt-=dt;if(this.face<0){const m=this.pp.distanceTo(focus);if(this.pt>0&&m<5)return;if(m<5&&this.pt>-.01&&!this.stale)this.pt=0;this.face=0;this.pp.copy(focus);this.cc.position.set(focus.x,focus.y+1.9,focus.z);this.cc.updateMatrixWorld(true)}
    const r=this.r,rt=r.getRenderTarget(),f=r.getActiveCubeFace(),sh=r.shadowMap.autoUpdate;const v=hide.map(o=>{const q=o.visible;o.visible=false;return q});r.shadowMap.autoUpdate=false;r.setRenderTarget(this.cubeRT,this.face);r.clear();r.render(this.scene,this.cc.children[this.face]);r.setRenderTarget(rt,f);r.shadowMap.autoUpdate=sh;hide.forEach((o,i)=>o.visible=v[i]);
    if(++this.face>5){this.face=-1;this.pt=2.5;this.prt=this.pm.fromCubemap(this.cubeRT.texture,this.prt);this.scene.environment=this.prt.texture;this.probed=true}}
  setShadow(n){const s=this.sun;s.shadow.map?.dispose();s.shadow.map=null;s.shadow.mapSize.set(n,n);const e=this.ext=n>=4096?120:n>=2048?85:60;Object.assign(s.shadow.camera,{left:-e,right:e,top:e,bottom:-e,near:10,far:620});s.shadow.camera.updateProjectionMatrix();s.shadow.bias=-.0004;s.shadow.normalBias=.06;s.shadow.radius=3}
  makeSea(){const n=128,d=new Uint8Array(n*n);{const g=new T.PlaneGeometry(1,1);g.rotateX(-Math.PI/2);this.seaU={...Object.fromEntries(['skA','skB','skO','skU','skM','skO_mix','fl','sun','sc','night','hor','zen'].map(k=>[k,this.u[k]])),t:U.time,rain:{value:0},fogC:{value:new T.Color()},fogD:{value:.001}};
      const m=new T.ShaderMaterial({transparent:true,uniforms:this.seaU,vertexShader:`uniform float t;varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);p.y+=sin(p.x*.06+t*.9)*.10+sin(p.z*.09+t*1.2+p.x*.03)*.12;w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,fragmentShader:SKYFN+`uniform float t,rain,fogD;uniform vec3 hor,zen,fogC;varying vec3 w;
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}
float H(vec2 p){return n(p*.16+t*vec2(.25,.35))*.9+n(p*.42-t*vec2(.4,.2))*.42+n(p*1.3+t*vec2(.6,-.5))*.16+n(p*3.6-t*.9)*.05;}
float bed(vec2 p){return -9.;}
void main(){vec3 V=w-cameraPosition;float dist=length(V);V/=dist;float k=1./(1.+dist*.012);vec2 e=vec2(.12+dist*.002,0.);float a=H(w.xz);vec3 N=normalize(vec3((a-H(w.xz+e.xy))*1.0*k,e.x*1.6,(a-H(w.xz+e.yx))*1.0*k));float dep=max(0.,w.y-bed(w.xz));
float F=.02+.98*pow(1.-max(dot(-V,N),0.),5.);vec3 Rf=reflect(V,N);Rf.y=abs(Rf.y);vec3 sk=skyCol(Rf);float lum=dot(zen+hor,vec3(.33));vec3 deep=mix(vec3(.010,.075,.095),vec3(.05,.34,.36),exp(-dep*.30))*(.25+lum*1.6);vec3 col=mix(deep,sk,F);float sp=pow(max(dot(Rf,sun),0.),380.)*9.+pow(max(dot(Rf,sun),0.),40.)*.16;col+=sc*sp*(1.-night*.7)*(1.-skO_mix);
float shore=smoothstep(1.15,0.,dep);float fo=smoothstep(.45,.8,sin(dep*7.5-t*1.25+n(w.xz*.25)*5.)*.5+.5)*shore;fo*=.45+.55*n(w.xz*2.3+t*.4);fo=max(fo,smoothstep(.16,.0,dep)*.8);col=mix(col,vec3(.92,.96,.95)*(.22+lum*1.0),clamp(fo,0.,1.)*.85);float al=mix(.35,1.,smoothstep(0.,1.5,dep));al=max(al,max(F,fo));float fg=1.-exp(-fogD*fogD*dist*dist);col=mix(col,fogC,fg);gl_FragColor=vec4(col,al);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});this.seaM=m;const s=this.sea=new T.Mesh(new T.PlaneGeometry(26000,26000).rotateX(-Math.PI/2),m);s.position.set(0,SEA,0);s.renderOrder=1;s.frustumCulled=false;this.scene.add(s);for(const p of pondList()){const h=new T.Shape();for(let i=0;i<p.P.length;i+=2)i?h.lineTo(p.P[i],-p.P[i+1]):h.moveTo(p.P[i],-p.P[i+1]);const w=new T.Mesh(new T.ShapeGeometry(h).rotateX(-Math.PI/2),m);w.position.y=POND;w.renderOrder=1;this.scene.add(w)}this.poolM={}}}
  makeRain(){const n=1800,p=new Float32Array(n*6);for(let i=0;i<n;i++){const x=R.r(-22,22),y=R.r(-4,18),z=R.r(-22,22);p.set([x,y,z,x+.03,y+.62,z],i*6)}const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));const m=this.rainM=new T.LineBasicMaterial({color:0xbfd2de,transparent:true,opacity:0,depthWrite:false});m.onBeforeCompile=s=>{s.uniforms.uTime=U.time;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uTime;').replace('#include <begin_vertex>','vec3 transformed=position;float top=position.y-(mod(float(gl_VertexID),2.))*.62;transformed.y+=mod(top+4.-uTime*19.,22.)-4.-top;')};this.rainL=new T.LineSegments(g,m);this.rainL.frustumCulled=false;this.rainL.visible=false;this.scene.add(this.rainL)}
  setWeather(w){this.weather=w;this.wt=R.r(150,320)}
  update(dt,tReal,focus,cam,scale=1){this.time=(this.time+dt*scale*24/1440*1)%24;this.wt-=dt;if(this.wt<0)this.setWeather(R.pick(['clear','clear','clear','cloudy','cloudy','rain']));const tc={clear:.0,cloudy:.62,rain:1}[this.weather],tr=this.weather=='rain'?1:0;this.cloud=damp(this.cloud,tc,.06,dt);this.rain=damp(this.rain,tr,.08,dt);if(this.snap){this.cloud=tc;this.rain=tr;this.snap=0}
    U.wet.value=damp(U.wet.value,smooth(.25,.9,this.rain),this.rain>.3?.09:.02,dt);U.sun.value.copy(this.u.sun.value);U.wind.value=1+this.rain*2.2;this.flash=Math.max(0,this.flash-dt*3);if(this.rain>.8&&R()<dt*.05){this.flash=1;this.onThunder?.()}
    const h=this.time;let i=1;while(KEY[i][0]<h)i++;const a=KEY[i-1],b=KEY[i],t=smooth(.12,.88,(h-a[0])/(b[0]-a[0]||1)),u=this.u,A_=this.S[a[1]],B_=this.S[b[1]];const g=smooth(.3,.95,this.cloud);this.g=g;
    const day=h>5.3&&h<19.9;const az=day?lerp(-1.3,1.3,(h-5.3)/14.6):lerp(-.9,1.1,((h+24-19.9)%24)/9.4);const el=lerp(a[3],b[3],t)*Math.PI/180;const le=Math.max(el,.10);u.sun.value.set(-Math.sin(az)*Math.cos(le),Math.sin(le),Math.cos(az)*Math.cos(le)*(day?1:.8)+(0)).normalize();
    u.skA.value=A_.t;u.skB.value=B_.t;u.skM.value.set(a[2],b[2],t);u.skU.value.set(A_.u,B_.u,this.S.overcast.u,Math.atan2(u.sun.value.x,u.sun.value.z));u.skO_mix.value=g*.97;u.sc.value.lerpColors(a[4],b[4],t);let pw=lerp(a[5],b[5],t)*(1-.93*g);
    const night=this.night=Math.max(smooth(18.9,20.2,h),1-smooth(5.3,6.4,h));const ob=lerp(1.05,.055,night)*.8,O=this.S.overcast;const mixc=(k,c)=>{const q=j=>lerp(lerp(A_[k][j]*a[2],B_[k][j]*b[2],t),O[k][j]*ob,g);c.setRGB(q(0),q(1),q(2));if(night>0){const l=c.r*.21+c.g*.72+c.b*.07;c.lerp(new T.Color(l*.72,l*.88,l*1.25),night*.75)}};mixc('mean',u.zen.value);mixc('hor',u.hor.value);
    const E=pw*u.sun.value.y/Math.PI,Ew=pw*.5/Math.PI,sc=u.sc.value,zn=u.zen.value;u.gnd.value.setRGB(.24*(sc.r*E+zn.r),.225*(sc.g*E+zn.g),.20*(sc.b*E+zn.b));u.wall.value.setRGB(.40*(sc.r*Ew+zn.r*.7),.37*(sc.g*Ew+zn.g*.7),.33*(sc.b*Ew+zn.b*.7));
    const lights=Math.max(night,smooth(18.1,19.2,h)*.9,g*.5*smooth(.75,1,this.cloud));this.lights=lights;u.night.value=night;u.t.value=tReal;u.fl.value=this.flash*.7;
    const s=this.sun;s.color.copy(u.sc.value);s.intensity=pw+this.flash*2;const te=this.ext*2/s.shadow.mapSize.x*4;const fx=Math.round(focus.x/te)*te,fz=Math.round(focus.z/te)*te,fy=Math.round(focus.y/te)*te;s.target.position.set(fx,fy,fz);s.position.copy(u.sun.value).multiplyScalar(300).add(s.target.position);
    const f=this.scene.fog;f.color.copy(u.hor.value).lerp(u.zen.value,.22);f.density=lerp(.00072,.0030,this.rain)*(1+.35*smooth(7.5,5.6,h)*(h>4?1:0))*(cam.position.y>90?.55:1);this.seaU.fogC.value.copy(f.color);this.seaU.fogD.value=f.density;this.dome.position.copy(cam.position);
    this.rainL.visible=this.rain>.05;this.rainM.opacity=this.rain*.30;this.rainL.position.set(cam.position.x,cam.position.y-3,cam.position.z);this.poolM.emissiveIntensity=.05+night*.9;
    const k=h*1.0+this.cloud*4;if(Math.abs(k-this.envT)>.15){this.envT=k;this.pt=0;this.stale=1;if(!this.probed||!this.probe){const old=this.rt;this.rt=this.pm.fromScene(this.envScene,.02,.1,100);this.scene.environment=this.rt.texture;old?.dispose()}}this.scene.environmentIntensity=this.probe&&this.probed?1.15:1;
    // nearest street lamps get real lights
    this.lt=(this.lt||0)-dt;if(this.lt<0){this.lt=.25;const L=W.lampPos,near=[];if(lights>.15)for(const p of L){const d=(p[0]-focus.x)**2+(p[1]-focus.z)**2;if(d<2500)near.push([d,p])}near.sort((a,b)=>a[0]-b[0]);this.lamps.forEach((l,i)=>{const p=near[i]?.[1];l.visible=!!p;if(p){l.position.set(p[0],7.4,p[1]);l.intensity=lights*46}})}}
}

// ---- scene + ambient occlusion + reflections in wet ground -----------------------------
const VS='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const COMMON=`varying vec2 v;uniform sampler2D tD;uniform mat4 iP,P;uniform vec2 px;uniform float t;
vec3 vp(vec2 u){float d=texture2D(tD,u).r;vec4 q=iP*vec4(vec3(u,d)*2.-1.,1.);return q.xyz/q.w;}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
vec3 nrm(vec3 p,vec2 u){vec3 a=vp(u+vec2(px.x,0.))-p,b=p-vp(u-vec2(px.x,0.)),c=vp(u+vec2(0.,px.y))-p,d=p-vp(u-vec2(0.,px.y));return normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));}`;
class LightPass extends Pass{
  constructor(r,scene,cam,w,h,q){super();Object.assign(this,{scene,cam,q});const dt=new T.DepthTexture(w,h,T.UnsignedIntType);this.rt=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,samples:q.msaa,depthTexture:dt});const hw=w>>1,hh=h>>1;this.ao=new T.WebGLRenderTarget(hw,hh,{type:T.UnsignedByteType});this.ao2=this.ao.clone();
    const U0=this.U={tD:{value:dt},iP:{value:cam.projectionMatrixInverse},P:{value:cam.projectionMatrix},px:{value:new T.Vector2(1/w,1/h)},t:{value:0}};
    this.qa=new FullScreenQuad(new T.ShaderMaterial({uniforms:U0,vertexShader:VS,fragmentShader:COMMON+`void main(){vec3 p=vp(v);if(-p.z>220.){gl_FragColor=vec4(1.);return;}vec3 n=nrm(p,v);float R=min(1.15/-p.z*P[1][1]*.5,.16);float a0=ign(gl_FragCoord.xy)*3.14159,j=ign(gl_FragCoord.yx+17.);float oc=0.,w=0.;for(int i=0;i<3;i++){float a=a0+float(i)*1.0472;vec2 d=vec2(cos(a)*px.x/px.y,sin(a));for(int s=-1;s<2;s+=2){float h=0.;for(int k=0;k<4;k++){vec2 u=v+d*float(s)*R*(float(k)+j*.9+.12)/4.;vec3 q=vp(u)-p;float l=length(q);float c=dot(q/l,n)-.10;h=max(h,c*clamp(1.-l*l/5.,0.,1.));}oc+=h;w+=1.;}}float A=1.-clamp(oc/w*1.35,0.,1.);gl_FragColor=vec4(vec3(A),1.);}`}));
    const bl=d=>new FullScreenQuad(new T.ShaderMaterial({uniforms:{...U0,tA:{value:null},d:{value:new T.Vector2(...d)}},vertexShader:VS,fragmentShader:COMMON+`uniform sampler2D tA;uniform vec2 d;void main(){float z=vp(v).z,s=0.,w=0.;for(int i=-3;i<4;i++){vec2 u=v+d*px*2.*float(i);float q=exp(-abs(vp(u).z-z)*7./max(1.,-z*.08))*(1.-abs(float(i))*.18);s+=texture2D(tA,u).r*q;w+=q;}gl_FragColor=vec4(vec3(s/w),1.);}`}));this.bh=bl([1,0]);this.bv=bl([0,1]);
    this.qc=new FullScreenQuad(new T.ShaderMaterial({uniforms:{...U0,tC:{value:this.rt.texture},tA:{value:this.ao.texture},iV:{value:cam.matrixWorld},wet:U.wet,rain:{value:0},night:U.night},defines:{AO:q.ao?1:0,SSR:q.ssr||0},vertexShader:VS,fragmentShader:COMMON+`uniform sampler2D tC,tA;uniform mat4 iV;uniform float wet,rain,night;
float hh(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1.,0.)),f.x),mix(hh(i+vec2(0.,1.)),hh(i+vec2(1.,1.)),f.x),f.y);}
vec2 drops(vec2 p){vec2 o=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(2.6+float(k)*1.3)+float(k)*7.3;vec2 i=floor(q),f=fract(q)-.5;float r=hh(i+3.1);float a=fract(t*1.35+r);vec2 c=(vec2(hh(i),hh(i+9.))-.5)*.5;vec2 e=f-c;float l=length(e);o+=e/max(l,.01)*sin((l-a*.45)*48.)*smoothstep(.07,.0,abs(l-a*.45))*(1.-a);}return o;}
void main(){vec4 C=texture2D(tC,v);vec3 col=C.rgb;float d=texture2D(tD,v).r;
#if AO
 {float a=texture2D(tA,v).r;float l=dot(col,vec3(.33));vec3 al=clamp(col/(l+.15)*.55,0.,.8);vec3 m=max(vec3(a),((a*(2.04*al-.33)+(-4.79*al+.64))*a+(2.75*al+.69))*a);col*=mix(m,vec3(1.),smoothstep(1.2,3.,l));}
#endif
#if SSR
 if(d<1.){vec3 p=vp(v);vec3 wp=(iV*vec4(p,1.)).xyz;if(wp.y<.9&&wp.y>-.3&&-p.z<120.){vec3 n=nrm(p,v);vec3 wn=normalize(mat3(iV)*n);if(wn.y>.93){
   float pud=smoothstep(.50,.66,vn(wp.xz*.16+7.)*.65+vn(wp.xz*.7)*.35)*wet;float rough=mix(.055+.05*vn(wp.xz*3.),.004,pud);
   vec2 rip=drops(wp.xz)*rain*(.25+.75*pud)*.05*exp(p.z*.05);vec3 V=normalize(p);vec3 acc=vec3(0.);float hitW=0.;const int NR=SSR;for(int r=0;r<NR;r++){float j=ign(gl_FragCoord.xy+float(r)*37.7),j2=ign(gl_FragCoord.yx+float(r)*11.3+5.);vec3 N=normalize(vec3(rip.x+(j-.5)*rough*.55,1.,rip.y+(j2-.5)*rough*2.4));vec3 vn_=normalize(transpose(mat3(iV))*N);vec3 D=reflect(V,vn_);float s=.12+.1*j,pz=0.;vec3 q;bool h=false;vec2 uv_;float prev=0.;
     for(int i=0;i<22;i++){q=p+D*s;vec4 c=P*vec4(q,1.);uv_=c.xy/c.w*.5+.5;if(c.w<=0.||uv_.x<0.||uv_.x>1.||uv_.y<0.||uv_.y>1.)break;float z=vp(uv_).z;float df=z-q.z;if(df>.0&&df<.35+s*.22){h=true;break;}prev=s;s*=1.26;s+=.05;if(s>150.)break;}
     if(h){float a=prev,b=s;for(int i=0;i<5;i++){float m=(a+b)*.5;q=p+D*m;vec4 c=P*vec4(q,1.);vec2 u=c.xy/c.w*.5+.5;if(vp(u).z>q.z){b=m;uv_=u;}else a=m;}}
     vec2 e=smoothstep(vec2(0.),vec2(.07),uv_)*smoothstep(vec2(0.),vec2(.07),1.-uv_);if(h){float w=e.x*e.y;acc+=min(texture2D(tC,uv_).rgb,vec3(14.))*w;hitW+=w;}}
   acc/=max(hitW,.001);hitW/=float(NR);float F=.025+.975*pow(1.-clamp(dot(-V,normalize(transpose(mat3(iV))*vec3(0.,1.,0.))),0.,1.),5.);float k=mix(F*.16,mix(min(1.,F*1.05+.03),min(1.,F*1.5+.07),pud),smoothstep(0.,.5,wet));col=mix(col,acc,hitW*k);}}}
#endif
 gl_FragColor=vec4(col,1.);}`}));this.qc.material.glslVersion=null}
  setSize(w,h){this.rt.setSize(w,h);this.ao.setSize(w>>1,h>>1);this.ao2.setSize(w>>1,h>>1);this.U.px.value.set(1/w,1/h)}
  render(r,wb){r.setRenderTarget(this.rt);r.clear();r.render(this.scene,this.cam);if(this.q.ao){r.setRenderTarget(this.ao);this.qa.render(r);this.bh.material.uniforms.tA.value=this.ao.texture;r.setRenderTarget(this.ao2);this.bh.render(r);this.bv.material.uniforms.tA.value=this.ao2.texture;r.setRenderTarget(this.ao);this.bv.render(r)}r.setRenderTarget(this.renderToScreen?null:wb);this.qc.render(r)}
  dispose(){this.rt.depthTexture.dispose();this.rt.dispose();this.ao.dispose();this.ao2.dispose();for(const q of[this.qa,this.bh,this.bv,this.qc]){q.material.dispose();q.dispose()}}
}
export function makePost(renderer,scene,cam,q){const size=renderer.getDrawingBufferSize(new T.Vector2());const comp=new EffectComposer(renderer,new T.WebGLRenderTarget(size.x,size.y,{type:T.HalfFloatType}));const light=new LightPass(renderer,scene,cam,size.x,size.y,q);comp.addPass(light);
  if(q.bloom)comp.addPass(new UnrealBloomPass(new T.Vector2(size.x/2,size.y/2),.16,.7,1.15));comp.addPass(new OutputPass());
  const fx=new ShaderPass({uniforms:{tDiffuse:{value:null},t:{value:0},vig:{value:.2},hurt:{value:0},fade:{value:0},spd:{value:0},sat:{value:1.0},warm:{value:0},blurA:{value:0},asp:{value:1}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`uniform sampler2D tDiffuse;uniform float t,vig,hurt,fade,spd,sat,warm,blurA,asp;varying vec2 v;void main(){vec2 c=v-.5;float r=length(c*vec2(1.,.8));vec3 col=texture2D(tDiffuse,v).rgb;
#if 1
 {vec2 p=1./vec2(textureSize(tDiffuse,0));vec3 a=texture2D(tDiffuse,v+vec2(p.x,0.)).rgb+texture2D(tDiffuse,v-vec2(p.x,0.)).rgb+texture2D(tDiffuse,v+vec2(0.,p.y)).rgb+texture2D(tDiffuse,v-vec2(0.,p.y)).rgb;col=clamp(col+(col-a*.25)*.22,0.,1.);}
#endif
if(spd>.01||blurA>.01){vec3 s=col;float k=(spd*.055*smoothstep(.12,.6,r)+blurA*.05);for(int i=1;i<7;i++)s+=texture2D(tDiffuse,v-c*k*float(i)/6.).rgb;col=s/7.;}float l=dot(col,vec3(.299,.587,.114));col=mix(vec3(l),col,sat);col=mix(col,col*col*(3.-2.*col),.38);col*=mix(vec3(1.),vec3(1.03,1.,.95),warm);col*=1.-vig*smoothstep(.3,.95,r)*1.3;col=mix(col,vec3(l)*vec3(1.1,.28,.2),hurt*smoothstep(.12,.75,r));col+=(fract(sin(dot(v*911.+t,vec2(12.9898,78.233)))*43758.5453)-.5)*.02*(1.-l*.5);gl_FragColor=vec4(mix(col,vec3(.02,.035,.04),fade),1.);}`});comp.addPass(fx);
  return{comp,light,fx:fx.uniforms,setSize(w,h,pr){comp.setPixelRatio(pr);comp.setSize(w,h)}}}
