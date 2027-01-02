// Page side of the browser build: loads pictures and sounds, draws the frames the game describes, and passes input in.
const $ = id => document.getElementById(id), canvas = $('game'), bar = $('fill'), note = $('note'), startBtn = $('start');
const KEY = 'dmd:', body = document.body; let W = 1280, H = 720;
const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, preserveDrawingBuffer: location.hash === '#test' });
const fail = m => { note.textContent = m; note.classList.add('bad'); $('cover').hidden = false; startBtn.hidden = true; $('bar').hidden = true; };
window.addEventListener('unhandledrejection', e => fail('The game could not start: ' + (e.reason?.message || e.reason)));

// ---- drawing ----
const VS = `#version 300 es
in vec2 p; in vec2 uv; in vec4 c; out vec2 t; out vec4 k; void main(){ gl_Position=vec4(p,0.,1.); t=uv; k=c; }`;
const FS = body => `#version 300 es
precision highp float; uniform sampler2D tex,lit,glo; uniform vec4 g,V,T,lo,hi,fx; uniform float time; in vec2 t; in vec4 k; out vec4 o; void main(){ ${body} }`;
const bodies = ['o=texture(tex,t)*k;', 'o=texture(tex,t)*k;', 'o=vec4(k.rgb,texture(tex,t).a*k.a);',
  `vec2 u=V.zw+t*V.xy; if(g.w>0.) u.x+=sin(floor(u.y*T.y)*.175+time*4.)*g.w*clamp(.55-abs(t.y-.35),0.,1.)/T.x;
   vec2 p=u*T.xy,r=fract(p)-.5; float q=.5-.5/T.z; vec2 s=(floor(p)+.5+(r-clamp(r,-q,q))*T.z)/T.xy; vec3 L=texture(lit,u).rgb*2.;
   vec3 c=textureLod(tex,s,0.).rgb*L+textureLod(glo,s,0.).rgb, b=vec3(0.); b=(textureLod(tex,u,2.5).rgb+textureLod(tex,u,4.5).rgb)*L+textureLod(glo,u,2.5).rgb+textureLod(glo,u,4.5).rgb; c+=max(b*.5-.42,0.)*T.w;
   if(fx.z>0.){ vec2 j=(V.zw+fx.xy*V.xy-u)/9.; vec3 a=vec3(0.); for(int n=1;n<9;n++) a+=max(textureLod(tex,u+j*float(n),3.).rgb*L-.8,0.)*(1.-float(n)*.06); c+=a*fx.z*.125*hi.rgb; }
   float l=dot(c,vec3(.3,.59,.11)); c=mix(c,c*hi.rgb,clamp(l*1.4,0.,1.))+lo.rgb*lo.a*(1.-smoothstep(0.,.5,l)); 
   c=clamp(c,0.,1.); c=mix(c,c*c*(3.-2.*c),.42); l=dot(c,vec3(.3,.59,.11)); float m=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b)); c=mix(vec3(l),c,g.y*(1.12-.24*m));
   vec2 d=t-.5; float e=dot(d,d)*1.7;
   if(fx.w>0.){ vec3 w=mix(vec3(.10,.02,.05),vec3(1.25,.72,.34),smoothstep(.02,.9,l)); float keep=clamp(c.r*1.6-c.g-c.b*.6,0.,1.)*.8; c=mix(c,mix(w,c*vec3(1.3,.9,.7),keep),fx.w*.82)*(1.-fx.w*smoothstep(.12,.6,e)*.75); }
   c*=1.-g.x*smoothstep(.16,.62,e); o=vec4(c*g.z,1.);`];
let progs, vbuf, cap = 0; const tex = new Map(), images = new Map();
function initGl() {
  const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)); return s; };
  const vs = sh(gl.VERTEX_SHADER, VS);
  progs = bodies.map(b => { const p = gl.createProgram(); gl.attachShader(p, vs); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS(b))); ['p', 'uv', 'c'].forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p); gl.useProgram(p); ['tex', 'lit', 'glo'].forEach((n, i) => gl.uniform1i(gl.getUniformLocation(p, n), i)); for (const n of ['g', 'V', 'T', 'lo', 'hi', 'fx']) p[n] = gl.getUniformLocation(p, n); p.time = gl.getUniformLocation(p, 'time'); return p; });
  vbuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vbuf);
  [[2, gl.FLOAT, false, 0], [2, gl.FLOAT, false, 8], [4, gl.UNSIGNED_BYTE, true, 16]].forEach(([n, t, norm, off], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, norm, 20, off); });
  gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
}
function texture(id, path, w, h, repeat) {
  const t = gl.createTexture(), r = { t, w, h, fb: null, ready: false }; tex.set(id, r); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t);
  const wrap = repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  if (!path) { gl.texStorage2D(gl.TEXTURE_2D, 1 + Math.floor(Math.log2(Math.max(w, h))), gl.RGBA8, w, h); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); r.target = true; r.fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, r.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null); r.ready = true; return; }
  const im = images.get(path); if (!im) { console.warn('picture missing', path); return; }
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); im.close?.(); images.delete(path); r.ready = true;
}
function free(id) { const r = tex.get(id); if (!r) return; tex.delete(id); gl.deleteFramebuffer(r.fb); gl.deleteTexture(r.t); }
const mips = t => { gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.generateMipmap(gl.TEXTURE_2D); };
let drawn = { verts: 0, calls: 0 };
function draw(vv, cc, gg) {
  const verts = vv.slice(), cmd = cc.slice(), g = gg.slice(); let first = 0, calls = 0;
  if (verts.byteLength > cap) { cap = Math.max(cap * 2, verts.byteLength, 1 << 20); gl.bufferData(gl.ARRAY_BUFFER, cap, gl.STREAM_DRAW); } else gl.bufferData(gl.ARRAY_BUFFER, cap, gl.STREAM_DRAW);
  gl.bufferSubData(gl.ARRAY_BUFFER, 0, verts);
  for (let i = 0; i < cmd.length; i += 4) {
    const [op, a, b, n] = [cmd[i], cmd[i + 1], cmd[i + 2], cmd[i + 3]];
    if (op === 0) { const r = a ? tex.get(a) : null; gl.bindFramebuffer(gl.FRAMEBUFFER, r ? r.fb : null); gl.viewport(0, 0, r ? r.w : W, r ? r.h : H); gl.clearColor((b & 255) / 255, (b >> 8 & 255) / 255, (b >> 16 & 255) / 255, 1); gl.clear(gl.COLOR_BUFFER_BIT); }
    else if (op === 2) { gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tex.get(a).t); gl.activeTexture(gl.TEXTURE2); mips(tex.get(b).t); }
    else {
      const t = tex.get(b); if (t?.ready) { const p = progs[a]; gl.useProgram(p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.t); if (a === 3) { mips(t.t); gl.disable(gl.BLEND); [['g', 0], ['V', 5], ['T', 9], ['lo', 13], ['hi', 17], ['fx', 21]].forEach(([n, k]) => gl.uniform4f(p[n], g[k], g[k + 1], g[k + 2], g[k + 3])); gl.uniform1f(p.time, g[4]); } else { gl.enable(gl.BLEND); if (a === 1) gl.blendFunc(gl.SRC_ALPHA, gl.ONE); else gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA); } gl.drawArrays(gl.TRIANGLES, first, n); calls++; }
      first += n;
    }
  }
  drawn = { verts: first, calls };
}

// ---- sound ----
let ac = null, master; const raw = new Map(), bufs = new Map(), voices = new Map();
function audioOn() { if (ac) { if (ac.state === 'suspended' && !document.hidden) ac.resume().catch(() => {}); return; } try { ac = new (window.AudioContext || window.webkitAudioContext)(); master = ac.createGain(); master.connect(ac.destination); ac.resume().catch(() => {}); } catch { ac = null; } }
const clip = path => { if (!bufs.has(path)) { const b = raw.get(path); bufs.set(path, b && ac ? ac.decodeAudioData(b.slice(0)).catch(() => null) : Promise.resolve(null)); } return bufs.get(path); };
const wants = new Map(); // what should be sounding, so music asked for before the first tap starts after it
function play(id, path, vol, pitch, pan, loop) {
  stop(id); const v = { path, vol, pitch, pan, loop, src: null, gain: null, dead: false }; voices.set(id, v); if (ac) begin(v); else if (!loop) voices.delete(id);
}
async function begin(v) {
  const b = await clip(v.path); if (!b || v.dead || v.src) return; const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; s.loop = v.loop; s.playbackRate.value = v.pitch; g.gain.value = v.vol; s.connect(g);
  if (v.pan && ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, v.pan)); g.connect(p).connect(master); } else g.connect(master); v.src = s; v.gain = g; s.start();
}
function stop(id) { const v = voices.get(id); if (!v) return; v.dead = true; try { v.src?.stop(); } catch { } voices.delete(id); }
function volume(id, x) { const v = voices.get(id); if (v) { v.vol = x; if (v.gain) v.gain.gain.setTargetAtTime(x, ac.currentTime, .015); } }

// ---- saves stay in this browser ----
const store = (name, text) => { try { localStorage.setItem(KEY + name, text); } catch { } };

// ---- loading ----
let have = 0, want = 1; const step = n => { have += n; bar.style.width = Math.min(100, have / want * 100) + '%'; };
async function grab(url) { for (let i = 0; ; i++) { try { const r = await fetch(url); if (!r.ok) throw Error(url + ' ' + r.status); return r; } catch (e) { if (i > 2) throw e; await new Promise(f => setTimeout(f, 400 << i)); } } }
async function load() {
  if (!gl) return fail('This browser has no WebGL 2, which the game needs to draw. A current Chrome, Edge, Firefox or Safari has it.');
  initGl(); const list = await (await grab('assets.json')).json(), wasmShare = 9e6; want = list.reduce((s, a) => s + a.n, 0) + wasmShare;
  const jobs = list.slice(), worker = async () => { for (let a; a = jobs.shift();) { const r = await grab(a.f); if (a.k === 'img') images.set(a.p, await createImageBitmap(await r.blob(), { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' })); else raw.set(a.p, await r.arrayBuffer()); step(a.n); } };
  const code = (async () => {
    const { dotnet } = await import('./engine/dotnet.js'); const rt = await dotnet.withConfig({ disableIntegrityCheck: true }).create(); rt.setModuleImports('dmd', { log: (l, m) => l === 'error' ? console.error(m) : console.log(m), play, stop, volume, store, texture, free, draw }); const cfg = rt.getConfig(); await rt.runMain(cfg.mainAssemblyName, []); step(wasmShare); return (await rt.getAssemblyExports(cfg.mainAssemblyName)).Program;
  })();
  const [g] = await Promise.all([code, ...Array.from({ length: 6 }, worker)]);
  try { for (const k of Object.keys(localStorage)) if (k.startsWith(KEY)) g.Restore(k.slice(KEY.length), localStorage.getItem(k)); } catch { }
  fit(); g.Size(W, H); g.Boot(); G = g; window.dmd = { g, stats: () => ({ ...drawn, ms, fps }), step: (n, dt = 1 / 60) => { manual = true; for (let i = 0; i < n - 1; i++) g.Skip(dt); if (n > 0) g.Tick(dt); } };
  $('bar').hidden = true; note.textContent = 'Best with headphones. Progress saves in this browser.'; startBtn.hidden = false; startBtn.focus({ preventScroll: true }); requestAnimationFrame(loop);
}

// ---- frame loop ----
let G = null, last = 0, playing = false, manual = false, ms = 0, fps = 0, state = -1, near = '', slow = 0, low = false; const eyeBtn = document.getElementById('eye'), useBtn = document.querySelector('[data-a=Interact]');
function loop(t) {
  requestAnimationFrame(loop); const raw = t - last; const dt = Math.min(.05, (t - last) / 1000 || 0); last = t; if (manual || document.hidden) return; if (!playing) { if (G && dt > 0) G.Tick(Math.min(dt, 1 / 60)); return; }
  pads(); const a = performance.now(); G.Tick(dt); ms += (performance.now() - a - ms) * .05; fps += (1 / Math.max(dt, .001) - fps) * .05; const s = G.State(); if (s !== state) { state = s; body.dataset.s = s; } if (body.classList.contains('touch')) { const n = G.Near(); if (n !== near) { near = n; useBtn.textContent = n ? n.split(' ')[0] : 'Use'; useBtn.classList.toggle('ready', !!n); } eyeBtn.classList.toggle('ready', G.Eye()); }
  if (raw < 200) { slow = raw > 27 ? slow + 1 : Math.max(0, slow - 2); if (slow > 90 && !low) { low = true; fit(); } } // a device that can not keep up gets a smaller canvas
}

// ---- keyboard and mouse ----
const codes = { Space: 32, Enter: 13, NumpadEnter: 13, Escape: 27, Backspace: 8, Tab: 9, ArrowUp: 273, ArrowDown: 274, ArrowRight: 275, ArrowLeft: 276, ShiftLeft: 304, ShiftRight: 303, ControlLeft: 306, ControlRight: 305, AltLeft: 308, AltRight: 307, Minus: 45, Equal: 61, Comma: 44, Period: 46, Slash: 47, Semicolon: 59, Quote: 39, BracketLeft: 91, Backslash: 92, BracketRight: 93, Backquote: 96 };
const code = e => codes[e.code] ?? (/^Key[A-Z]$/.test(e.code) ? e.code.charCodeAt(3) + 32 : /^Digit\d$/.test(e.code) ? +e.code[5] + 48 : 0);
addEventListener('keydown', e => { if (!playing) return; const k = code(e); if (!k) return; if (!e.metaKey) e.preventDefault(); if (e.repeat) return; audioOn(); G.Key(k, true); });
addEventListener('keyup', e => { const k = code(e); if (k && playing) G.Key(k, false); });
// The stage fills the window. On a phone held upright it is turned a quarter, so the game still gets the long side; positions are turned back here.
const stage = $('stage'), frame = $('frame'); let turned = false;
const spot = (x, y) => turned ? [y, innerWidth - x] : [x - stage.getBoundingClientRect().left, y - stage.getBoundingClientRect().top], local = e => spot(e.clientX, e.clientY);
const middle = el => { const r = el.getBoundingClientRect(); return spot(r.left + r.width / 2, r.top + r.height / 2); };
function fit() {
  const phone = body.classList.contains('touch'); turned = phone && innerHeight > innerWidth; body.classList.toggle('turned', turned); const w = turned ? innerHeight : stage.clientWidth, h = turned ? innerWidth : stage.clientHeight; if (!w || !h) return;
  const a = Math.min(860 / 360, Math.max(16 / 9, w / h)), ch = Math.min(h, w / a), cw = ch * a; frame.style.width = cw + 'px'; frame.style.height = ch + 'px';
  H = low || ch * devicePixelRatio <= 760 ? 720 : phone ? 1080 : 1440; W = Math.round(H * a / (H / 180)) * (H / 180); if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; } G?.Size(W, H);
}
addEventListener('resize', fit); document.addEventListener('fullscreenchange', () => { if (!body.classList.contains('touch')) body.classList.toggle('wide', !!document.fullscreenElement); fit(); }); new ResizeObserver(fit).observe(stage);
const at = e => { const [x, y] = local(e), cw = parseFloat(frame.style.width), ch = parseFloat(frame.style.height), sw = turned ? innerHeight : stage.clientWidth, sh = turned ? innerWidth : stage.clientHeight; G.Mouse((x - (sw - cw) / 2) / cw * W, (1 - (y - (sh - ch) / 2) / ch) * H); };
addEventListener('pointermove', e => { if (playing && e.pointerType !== 'touch') at(e); });
canvas.addEventListener('pointerdown', e => { if (!playing) return; audioOn(); at(e); if (e.pointerType === 'touch') { if (state > 0) { G.Key(323, true); } return; } e.preventDefault(); canvas.focus({ preventScroll: true }); if (e.button < 3) G.Key(323 + [0, 2, 1][e.button], true); });
addEventListener('pointerup', e => { if (!playing) return; if (e.pointerType === 'touch') { if (e.target === canvas) G.Key(323, false); } else if (e.button < 3) G.Key(323 + [0, 2, 1][e.button], false); });
canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('wheel', e => { if (playing && (document.fullscreenElement || state !== -1)) { e.preventDefault(); G.Wheel(-Math.sign(e.deltaY)); } }, { passive: false });
addEventListener('blur', () => playing && G.Blur());
document.addEventListener('visibilitychange', () => { if (!ac) return; document.hidden ? ac.suspend() : ac.resume(); if (G) G.Blur(); });

// ---- controllers ----
const padMap = [330, 331, 332, 333, 334, 335, 0, 0, 336, 337, 338, 339], padWas = []; let padLive = false; const touch = { x: 0, y: 0 };
function pads() {
  let p = null; try { p = [...navigator.getGamepads()].find(q => q && q.connected && q.mapping === 'standard'); } catch { }
  if (p) { padLive = true; padMap.forEach((k, i) => { const d = !!p.buttons[i]?.pressed; if (k && d !== !!padWas[i]) { padWas[i] = d; G.Key(k, d); } }); const b = i => +!!p.buttons[i]?.pressed, ax = p.axes; G.Axis('PadX', ax[0]); G.Axis('PadY', -ax[1]); G.Axis('PadRX', ax[2]); G.Axis('PadRY', -ax[3]); G.Axis('PadDX', b(15) - b(14)); G.Axis('PadDY', b(12) - b(13)); G.Axis('PadLT', p.buttons[6]?.value || 0); G.Axis('PadRT', p.buttons[7]?.value || 0); }
  else if (padLive || body.classList.contains('touch')) { G.Axis('PadX', touch.x); G.Axis('PadY', touch.y); }
}

// ---- touch controls ----
const acts = { Jump: 4, Dodge: 6, Fire: 7, Reload: 9, Interact: 10, NextWeapon: 11, Throw: 13, Use: 14, Horse: 16, Inventory: 17, Map: 18, Pause: 20, Sight: 26 };
{ // walking: put a thumb anywhere on the left side and push
  const zone = $('zone'), ring = $('move'), knob = ring.firstElementChild; let id = null, ox, oy; const R = 46;
  const move = e => { const [lx, ly] = local(e); let x = (lx - ox) / R, y = (ly - oy) / R; const l = Math.hypot(x, y); if (l > 1) { if (l > 1.5) { ox = lx - x / l * R * 1.5; oy = ly - y / l * R * 1.5; ring.style.left = ox + 'px'; ring.style.top = oy + 'px'; } x /= l; y /= l; } knob.style.transform = `translate(${x * 34}px,${y * 34}px)`; touch.x = Math.abs(x) > .22 ? Math.sign(x) * Math.max(.5, Math.min(1, Math.abs(x) * 1.25)) : 0; touch.y = Math.abs(y) > .62 && Math.abs(y) > Math.abs(x) * 1.1 ? -y : 0; };
  zone.addEventListener('pointerdown', e => { e.preventDefault(); if (id !== null) return; audioOn(); id = e.pointerId; zone.setPointerCapture(id); [ox, oy] = local(e); ring.style.left = ox + 'px'; ring.style.top = oy + 'px'; ring.classList.add('on'); move(e); });
  zone.addEventListener('pointermove', e => { if (e.pointerId === id) move(e); }); const end = e => { if (e.pointerId !== id) return; id = null; knob.style.transform = ''; ring.classList.remove('on'); ring.style.left = ring.style.top = ''; touch.x = touch.y = 0; }; zone.addEventListener('pointerup', end); zone.addEventListener('pointercancel', end);
}
document.querySelectorAll('[data-a]').forEach(b => { const a = acts[b.dataset.a], set = d => e => { e.preventDefault(); if (!playing) return; audioOn(); b.classList.toggle('on', d); G.Act(a, d); }; b.addEventListener('pointerdown', e => { b.setPointerCapture(e.pointerId); set(true)(e); }); b.addEventListener('pointerup', set(false)); b.addEventListener('pointercancel', set(false)); });
addEventListener('pointerdown', e => { const t = e.pointerType === 'touch'; if (t && !body.classList.contains('touch')) { body.classList.add('touch'); fit(); } G?.Touch(t); }, true); addEventListener('keydown', () => G?.Touch(false), true); if (matchMedia('(pointer:coarse)').matches) body.classList.add('touch');

// ---- start and full screen ----
async function fullScreen() { if (document.fullscreenElement || !document.documentElement.requestFullscreen) return; try { await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); await screen.orientation?.lock?.('landscape'); } catch { } }
function start() { audioOn(); playing = true; body.classList.add('on'); const t = body.classList.contains('touch'); G.Touch(t); if (t) fullScreen(); $('cover').hidden = true; for (const v of voices.values()) if (!v.src) begin(v); canvas.focus({ preventScroll: true }); }
startBtn.addEventListener('click', start);
$('full').addEventListener('click', async () => { if (document.fullscreenElement) await document.exitFullscreen(); else { await fullScreen(); if (!document.fullscreenElement) body.classList.toggle('wide'); } fit(); canvas.focus({ preventScroll: true }); });
load();
