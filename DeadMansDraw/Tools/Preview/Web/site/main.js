// Page side of the browser build: loads pictures and sounds, draws the frames the game describes, and passes input in.
const $ = id => document.getElementById(id), canvas = $('game'), bar = $('fill'), note = $('note'), startBtn = $('start');
const W = 1280, H = 720, KEY = 'dmd:';
const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, preserveDrawingBuffer: location.hash === '#test' });
const fail = m => { note.textContent = m; note.classList.add('bad'); $('cover').hidden = false; startBtn.hidden = true; $('bar').hidden = true; };
window.addEventListener('unhandledrejection', e => fail('The game could not start: ' + (e.reason?.message || e.reason)));

// ---- drawing ----
const VS = `#version 300 es
in vec2 p; in vec2 uv; in vec4 c; out vec2 t; out vec4 k; void main(){ gl_Position=vec4(p,0.,1.); t=uv; k=c; }`;
const FS = body => `#version 300 es
precision highp float; uniform sampler2D tex,lit,glo; uniform vec4 g; uniform float time; in vec2 t; in vec4 k; out vec4 o; void main(){ ${body} }`;
const bodies = ['o=texture(tex,t)*k;', 'o=texture(tex,t)*k;', 'o=vec4(k.rgb,texture(tex,t).a*k.a);',
  'vec2 u=t; if(g.w>0.) u.x+=sin(floor(u.y*720.)*.175+time*4.)*g.w*clamp(.55-abs(u.y-.35),0.,1.)/640.; vec3 c=texture(tex,u).rgb*texture(lit,u).rgb*2.+texture(glo,u).rgb; float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,g.y); vec2 d=t-.5; c*=1.-g.x*smoothstep(.18,.62,dot(d,d)*1.7); o=vec4(c*g.z,1.);'];
let progs, vbuf, cap = 0; const tex = new Map(), images = new Map();
function initGl() {
  const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)); return s; };
  const vs = sh(gl.VERTEX_SHADER, VS);
  progs = bodies.map(b => { const p = gl.createProgram(); gl.attachShader(p, vs); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS(b))); ['p', 'uv', 'c'].forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p); gl.useProgram(p); ['tex', 'lit', 'glo'].forEach((n, i) => gl.uniform1i(gl.getUniformLocation(p, n), i)); p.g = gl.getUniformLocation(p, 'g'); p.time = gl.getUniformLocation(p, 'time'); return p; });
  vbuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vbuf);
  [[2, gl.FLOAT, false, 0], [2, gl.FLOAT, false, 8], [4, gl.UNSIGNED_BYTE, true, 16]].forEach(([n, t, norm, off], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, norm, 20, off); });
  gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
}
function texture(id, path, w, h, repeat) {
  const t = gl.createTexture(), r = { t, w, h, fb: null, ready: false }; tex.set(id, r); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t);
  const wrap = repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  if (!path) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); r.fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, r.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null); r.ready = true; return; }
  const im = images.get(path); if (!im) { console.warn('picture missing', path); return; }
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); im.close?.(); images.delete(path); r.ready = true;
}
let drawn = { verts: 0, calls: 0 };
function draw(vv, cc, gg) {
  const verts = vv.slice(), cmd = cc.slice(), g = gg.slice(); let first = 0, calls = 0;
  if (verts.byteLength > cap) { cap = Math.max(cap * 2, verts.byteLength, 1 << 20); gl.bufferData(gl.ARRAY_BUFFER, cap, gl.STREAM_DRAW); } else gl.bufferData(gl.ARRAY_BUFFER, cap, gl.STREAM_DRAW);
  gl.bufferSubData(gl.ARRAY_BUFFER, 0, verts);
  for (let i = 0; i < cmd.length; i += 4) {
    const [op, a, b, n] = [cmd[i], cmd[i + 1], cmd[i + 2], cmd[i + 3]];
    if (op === 0) { const r = a ? tex.get(a) : null; gl.bindFramebuffer(gl.FRAMEBUFFER, r ? r.fb : null); gl.viewport(0, 0, r ? r.w : W, r ? r.h : H); gl.clearColor((b & 255) / 255, (b >> 8 & 255) / 255, (b >> 16 & 255) / 255, 1); gl.clear(gl.COLOR_BUFFER_BIT); }
    else if (op === 2) { gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tex.get(a).t); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, tex.get(b).t); }
    else {
      const t = tex.get(b); if (t?.ready) { const p = progs[a]; gl.useProgram(p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.t); if (a === 3) { gl.disable(gl.BLEND); gl.uniform4f(p.g, g[0], g[1], g[2], g[3]); gl.uniform1f(p.time, g[4]); } else { gl.enable(gl.BLEND); if (a === 1) gl.blendFunc(gl.SRC_ALPHA, gl.ONE); else gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA); } gl.drawArrays(gl.TRIANGLES, first, n); calls++; }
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
    const { dotnet } = await import('./_framework/dotnet.js'); const rt = await dotnet.withConfig({ disableIntegrityCheck: true }).create(); rt.setModuleImports('dmd', { log: (l, m) => l === 'error' ? console.error(m) : console.log(m), play, stop, volume, store, texture, draw }); const cfg = rt.getConfig(); await rt.runMain(cfg.mainAssemblyName, []); step(wasmShare); return (await rt.getAssemblyExports(cfg.mainAssemblyName)).Program;
  })();
  const [g] = await Promise.all([code, ...Array.from({ length: 6 }, worker)]);
  try { for (const k of Object.keys(localStorage)) if (k.startsWith(KEY)) g.Restore(k.slice(KEY.length), localStorage.getItem(k)); } catch { }
  g.Boot(); G = g; window.dmd = { g, stats: () => ({ ...drawn, ms, fps }), step: (n, dt = 1 / 60) => { manual = true; for (let i = 0; i < n - 1; i++) g.Skip(dt); if (n > 0) g.Tick(dt); } };
  $('bar').hidden = true; note.textContent = 'Best with headphones. Progress saves in this browser.'; startBtn.hidden = false; startBtn.focus({ preventScroll: true }); requestAnimationFrame(loop);
}

// ---- frame loop ----
let G = null, last = 0, playing = false, manual = false, ms = 0, fps = 0, state = -1;
function loop(t) {
  requestAnimationFrame(loop); const dt = Math.min(.05, (t - last) / 1000 || 0); last = t; if (manual || document.hidden) return; if (!playing) { if (G && dt > 0) G.Tick(Math.min(dt, 1 / 60)); return; }
  pads(); const a = performance.now(); G.Tick(dt); ms += (performance.now() - a - ms) * .05; fps += (1 / Math.max(dt, .001) - fps) * .05; const s = G.State(); if (s !== state) { state = s; document.body.dataset.s = s; }
}

// ---- keyboard and mouse ----
const codes = { Space: 32, Enter: 13, NumpadEnter: 13, Escape: 27, Backspace: 8, Tab: 9, ArrowUp: 273, ArrowDown: 274, ArrowRight: 275, ArrowLeft: 276, ShiftLeft: 304, ShiftRight: 303, ControlLeft: 306, ControlRight: 305, AltLeft: 308, AltRight: 307, Minus: 45, Equal: 61, Comma: 44, Period: 46, Slash: 47, Semicolon: 59, Quote: 39, BracketLeft: 91, Backslash: 92, BracketRight: 93, Backquote: 96 };
const code = e => codes[e.code] ?? (/^Key[A-Z]$/.test(e.code) ? e.code.charCodeAt(3) + 32 : /^Digit\d$/.test(e.code) ? +e.code[5] + 48 : 0);
addEventListener('keydown', e => { if (!playing) return; const k = code(e); if (!k) return; if (!e.metaKey) e.preventDefault(); if (e.repeat) return; audioOn(); G.Key(k, true); });
addEventListener('keyup', e => { const k = code(e); if (k && playing) G.Key(k, false); });
const at = e => { const r = canvas.getBoundingClientRect(); G.Mouse((e.clientX - r.left) / r.width * W, (1 - (e.clientY - r.top) / r.height) * H); };
addEventListener('pointermove', e => { if (playing && e.pointerType !== 'touch') at(e); });
canvas.addEventListener('pointerdown', e => { if (!playing) return; audioOn(); at(e); if (e.pointerType === 'touch') { if (state > 0) { G.Key(323, true); } return; } e.preventDefault(); canvas.focus({ preventScroll: true }); if (e.button < 3) G.Key(323 + [0, 2, 1][e.button], true); });
addEventListener('pointerup', e => { if (!playing) return; if (e.pointerType === 'touch') { if (e.target === canvas) G.Key(323, false); } else if (e.button < 3) G.Key(323 + [0, 2, 1][e.button], false); });
canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('wheel', e => { if (playing && (document.fullscreenElement || state !== -1)) { e.preventDefault(); G.Wheel(-Math.sign(e.deltaY)); } }, { passive: false });
addEventListener('blur', () => playing && G.Blur());
document.addEventListener('visibilitychange', () => { if (!ac) return; document.hidden ? ac.suspend() : ac.resume(); if (G) G.Blur(); });

// ---- controllers ----
const padMap = [330, 331, 332, 333, 334, 335, 0, 0, 336, 337, 338, 339], padWas = []; let padLive = false; const touch = { x: 0, y: 0, rx: 0, ry: 0 };
function pads() {
  let p = null; try { p = [...navigator.getGamepads()].find(q => q && q.connected && q.mapping === 'standard'); } catch { }
  if (p) { padLive = true; padMap.forEach((k, i) => { const d = !!p.buttons[i]?.pressed; if (k && d !== !!padWas[i]) { padWas[i] = d; G.Key(k, d); } }); const b = i => +!!p.buttons[i]?.pressed, ax = p.axes; G.Axis('PadX', ax[0]); G.Axis('PadY', -ax[1]); G.Axis('PadRX', ax[2]); G.Axis('PadRY', -ax[3]); G.Axis('PadDX', b(15) - b(14)); G.Axis('PadDY', b(12) - b(13)); G.Axis('PadLT', p.buttons[6]?.value || 0); G.Axis('PadRT', p.buttons[7]?.value || 0); }
  else if (padLive || document.body.classList.contains('touch')) { G.Axis('PadX', touch.x); G.Axis('PadY', touch.y); G.Axis('PadRX', touch.rx); G.Axis('PadRY', touch.ry); }
}

// ---- touch controls ----
const acts = { Jump: 4, Dodge: 6, Fire: 7, Aim: 8, Reload: 9, Interact: 10, NextWeapon: 11, Throw: 13, Use: 14, Draw: 15, Horse: 16, Inventory: 17, Pause: 20 };
function stick(el, set) { let id = null, ox, oy; const knob = el.firstElementChild, move = e => { let x = (e.clientX - ox) / 44, y = (e.clientY - oy) / 44; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } knob.style.transform = `translate(${x * 30}px,${y * 30}px)`; set(x, -y); };
  el.addEventListener('pointerdown', e => { e.preventDefault(); audioOn(); id = e.pointerId; el.setPointerCapture(id); const r = el.getBoundingClientRect(); ox = r.left + r.width / 2; oy = r.top + r.height / 2; el.classList.add('on'); move(e); });
  el.addEventListener('pointermove', e => { if (e.pointerId === id) move(e); }); const end = e => { if (e.pointerId !== id) return; id = null; knob.style.transform = ''; el.classList.remove('on'); set(0, 0, true); }; el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end); }
stick($('move'), (x, y) => { touch.x = x; touch.y = y; });
// The gun: hold to fire ahead, drag to aim.
stick($('gun'), (x, y, up) => { const far = Math.hypot(x, y) > .35; touch.rx = far ? x : 0; touch.ry = far ? y : 0; if (playing) G.Act(acts.Fire, !up); });
document.querySelectorAll('[data-a]').forEach(b => { const a = acts[b.dataset.a], set = d => e => { e.preventDefault(); if (!playing) return; audioOn(); b.classList.toggle('on', d); G.Act(a, d); }; b.addEventListener('pointerdown', e => { b.setPointerCapture(e.pointerId); set(true)(e); }); b.addEventListener('pointerup', set(false)); b.addEventListener('pointercancel', set(false)); });
addEventListener('pointerdown', e => { const t = e.pointerType === 'touch'; if (t) document.body.classList.add('touch'); G?.Touch(t); }, true); addEventListener('keydown', () => G?.Touch(false), true); if (matchMedia('(pointer:coarse)').matches) document.body.classList.add('touch');

// ---- start and full screen ----
function start() { audioOn(); playing = true; document.body.classList.add('on'); G.Touch(document.body.classList.contains('touch')); $('cover').hidden = true; for (const v of voices.values()) if (!v.src) begin(v); canvas.focus({ preventScroll: true }); }
startBtn.addEventListener('click', start);
const stage = $('stage'), full = $('full'); full.addEventListener('click', async () => { try { if (document.fullscreenElement) await document.exitFullscreen(); else { await stage.requestFullscreen(); await screen.orientation?.lock?.('landscape'); } } catch { if (!document.fullscreenElement) document.body.classList.toggle('wide'); } canvas.focus({ preventScroll: true }); });
load();
