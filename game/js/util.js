// Shared math, random numbers, input (keyboard, mouse, gamepad, touch)
export const TAU=Math.PI*2;
export const clamp=(x,a,b)=>x<a?a:x>b?b:x, lerp=(a,b,t)=>a+(b-a)*t, sat=x=>clamp(x,0,1);
export const smooth=(a,b,x)=>{const t=sat((x-a)/(b-a));return t*t*(3-2*t)};
export const damp=(a,b,k,dt)=>lerp(a,b,1-Math.exp(-k*dt));
export const wrap=a=>{a=(a+Math.PI)%TAU;return a<0?a+Math.PI:a-Math.PI};
export const dampAng=(a,b,k,dt)=>a+wrap(b-a)*(1-Math.exp(-k*dt));
export const hyp=Math.hypot;
export const dist2=(a,b)=>hyp(a.x-b.x,a.z-b.z);
export function rng(seed){let s=seed>>>0;const f=()=>{s=(s+0x6D2B79F5)|0;let t=Math.imul(s^(s>>>15),1|s);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296};f.r=(a,b)=>a+(b-a)*f();f.i=(a,b)=>Math.floor(f.r(a,b+1));f.pick=a=>a[Math.floor(f()*a.length)];f.chance=p=>f()<p;return f}
export const R=rng((Date.now()^(performance.now()*1000))>>>0);
export const pick=a=>R.pick(a);
export const shuffle=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=R.i(0,i);[a[i],a[j]]=[a[j],a[i]]}return a};
export function noise2(x,y){const h=(i,j)=>{let n=Math.imul(i,374761393)+Math.imul(j,668265263)|0;n=Math.imul(n^(n>>>13),1274126177);return((n^(n>>>16))>>>0)/4294967296};const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,a=u*u*(3-2*u),b=v*v*(3-2*v);return lerp(lerp(h(i,j),h(i+1,j),a),lerp(h(i,j+1),h(i+1,j+1),a),b)}
export const fbm=(x,y,o=4)=>{let s=0,a=.5;for(let i=0;i<o;i++){s+=a*noise2(x,y);x=x*2.03+17;y=y*2.03+31;a*=.5}return s};

// --- input -----------------------------------------------------------------
export const input={keys:new Set(),hit:new Set(),mx:0,my:0,wheel:0,fire:false,aim:false,locked:false,pad:null,touch:false,stick:{x:0,y:0},look:{x:0,y:0},tb:{},sens:1,enabled:true,lastPad:{},usingPad:false};
const pressed=new Set();
export function initInput(canvas){
  addEventListener('keydown',e=>{if(e.target.tagName=='INPUT')return;if(['Space','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Tab','AltLeft'].includes(e.code))e.preventDefault();if(!e.repeat)pressed.add(e.code);input.keys.add(e.code);input.usingPad=false});
  addEventListener('keyup',e=>input.keys.delete(e.code));
  addEventListener('blur',()=>{input.keys.clear();input.fire=input.aim=false});
  const dragLook={on:false,x:0,y:0};
  canvas.addEventListener('mousedown',e=>{if(!input.enabled)return;if(!input.locked&&!input.touch){try{const p=canvas.requestPointerLock?.();p?.catch?.(()=>{})}catch{} dragLook.on=true;dragLook.x=e.clientX;dragLook.y=e.clientY}
    if(e.button==0){input.fire=true;pressed.add('Fire')}if(e.button==2){input.aim=true;pressed.add('Aim')}});
  addEventListener('mouseup',e=>{dragLook.on=false;if(e.button==0)input.fire=false;if(e.button==2)input.aim=false});
  addEventListener('mousemove',e=>{if(input.locked){input.mx+=e.movementX;input.my+=e.movementY}else if(dragLook.on){input.mx+=e.clientX-dragLook.x;input.my+=e.clientY-dragLook.y;dragLook.x=e.clientX;dragLook.y=e.clientY}});
  addEventListener('contextmenu',e=>e.preventDefault());
  canvas.addEventListener('wheel',e=>{input.wheel+=Math.sign(e.deltaY);e.preventDefault()},{passive:false});
  document.addEventListener('pointerlockchange',()=>{input.locked=document.pointerLockElement==canvas});
}
export function bindTouch(root){ // on-screen controls for phones
  const st=root.querySelector('#stick'),nub=st.firstElementChild,lk=root.querySelector('#lookpad');let sid=null,lid=null,lx=0,ly=0;
  const rel=()=>{sid=null;input.stick.x=input.stick.y=0;nub.style.transform=''};
  st.addEventListener('pointerdown',e=>{sid=e.pointerId;st.setPointerCapture(sid)});
  st.addEventListener('pointermove',e=>{if(e.pointerId!=sid)return;const b=st.getBoundingClientRect();let x=(e.clientX-b.x-b.width/2)/(b.width/2),y=(e.clientY-b.y-b.height/2)/(b.height/2);const l=hyp(x,y);if(l>1){x/=l;y/=l}input.stick.x=x;input.stick.y=-y;nub.style.transform=`translate(${x*34}px,${y*34}px)`});
  st.addEventListener('pointerup',rel);st.addEventListener('pointercancel',rel);
  lk.addEventListener('pointerdown',e=>{lid=e.pointerId;lx=e.clientX;ly=e.clientY;lk.setPointerCapture(lid)});
  lk.addEventListener('pointermove',e=>{if(e.pointerId!=lid)return;input.mx+=(e.clientX-lx)*2.2;input.my+=(e.clientY-ly)*2.2;lx=e.clientX;ly=e.clientY});
  for(const b of root.querySelectorAll('[data-k]')){const k=b.dataset.k;b.addEventListener('pointerdown',e=>{e.preventDefault();b.setPointerCapture(e.pointerId);if(k=='Fire'){input.fire=true}else if(k=='Aim'){input.aim=!input.aim;b.classList.toggle('on',input.aim)}else input.keys.add(k);pressed.add(k)});const up=()=>{if(k=='Fire')input.fire=false;else input.keys.delete(k)};b.addEventListener('pointerup',up);b.addEventListener('pointercancel',up)}
}
const PADMAP={0:'KeyPadA',1:'KeyPadB',2:'KeyPadX',3:'KeyPadY',4:'PadLB',5:'PadRB',8:'PadSelect',9:'PadStart',10:'PadL3',11:'PadR3',12:'PadUp',13:'PadDown',14:'PadLeft',15:'PadRight'};
export function pollInput(){ // once per rendered frame
  input.hit=new Set(pressed);pressed.clear();
  const p=[...(navigator.getGamepads?.()||[])].find(Boolean);input.pad=p||null;
  if(p){for(const i in PADMAP){const d=p.buttons[i]?.pressed;if(d&&!input.lastPad[i]){input.hit.add(PADMAP[i]);input.usingPad=true}input.lastPad[i]=d}
    for(const[i,n]of[[6,'PadLT'],[7,'PadRT']]){const d=p.buttons[i]?.value>.4;if(d&&!input.lastPad[i])input.hit.add(n);input.lastPad[i]=d}
    const dz=v=>Math.abs(v)<.14?0:(v-Math.sign(v)*.14)/.86;input.mx+=dz(p.axes[2]||0)*16;input.my+=dz(p.axes[3]||0)*11;input.pl=[dz(p.axes[0]||0),-dz(p.axes[1]||0)];if(input.pl[0]||input.pl[1])input.usingPad=true}
  else input.pl=null;
}
export const key=(...c)=>c.some(k=>input.keys.has(k));
export const hit=(...c)=>c.some(k=>input.hit.has(k));
export const padBtn=i=>input.pad?.buttons[i]?.value||0;
export function axes(){let x=(key('KeyD','ArrowRight')?1:0)-(key('KeyA','ArrowLeft')?1:0),y=(key('KeyW','ArrowUp')?1:0)-(key('KeyS','ArrowDown')?1:0);if(input.pl){x+=input.pl[0];y+=input.pl[1]}x+=input.stick.x;y+=input.stick.y;const l=hyp(x,y);return l>1?{x:x/l,y:y/l,l:1}:{x,y,l}}
export function endInput(){input.mx=input.my=input.wheel=0}
