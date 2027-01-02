/* Mixer, transport, tuning service, microphone, and offline rendering. */
(function (root) {
  'use strict';
  const M = root.Music, I = root.Inst, spb = p => 60 / p.bpm;
  const FX0 = { low: 0, mid: 0, high: 0, comp: 0, drive: 0, chorus: 0, delay: 0, reverb: 0, duck: 0, filter: 0, crush: 0, wide: 0, sway: 0, chop: 0 };
  /* ---- moves: a knob that changes over the song. t.auto = { vol|filter|pan|reverb|delay: [[beat, value], ...] } ---- */
  const AUTO = { vol: [0, 1, 1], filter: [-1, 1, 0], pan: [-1, 1, 0], reverb: [0, 1, 0], delay: [0, 1, 0] };
  const autoAt = (l, b) => { let i = 0; while (i < l.length && l[i][0] <= b) i++; if (!i) return l[0][1]; if (i === l.length) return l[i - 1][1]; const [a, v] = l[i - 1], [c, w] = l[i]; return c - a < 1e-6 ? w : v + (w - v) * (b - a) / (c - a); };
  const LPF = v => v < 0 ? 20000 * 2 ** (v * 7.4) : 20000, HPF = v => v > 0 ? 12 * 2 ** (v * 9.3) : 12, REV = v => v * v * .9 + v * .1;
  const crushed = {}; function crushCurve(a) { const k = Math.round(a * 20); if (!crushed[k]) { const n = 2 ** (7.5 - 5.3 * k / 20), c = new Float32Array(4097); for (let i = 0; i < 4097; i++) c[i] = Math.round((i / 2048 - 1) * n) / n; crushed[k] = c; } return crushed[k]; }
  const MASTERS = { clean: { name: 'Clean', l: 0, m: 0, h: 0, d: 0, g: .55 }, loud: { name: 'Loud', l: 1.5, m: 0, h: 1.5, d: .15, g: .8 }, warm: { name: 'Warm tape', l: 2.5, m: .5, h: -2, d: .4, g: 1 }, bright: { name: 'Bright', l: 0, m: -1, h: 4, d: .1, g: .75 }, bass: { name: 'Big bass', l: 5, m: -1.5, h: 1, d: .15, g: .75 }, flat: { name: 'Untouched', l: 0, m: 0, h: 0, d: 0, g: 1 / 1.305, flat: 1 } };
  const curves = {};
  function driveCurve(a) { const k = Math.round(a * 40); if (!curves[k]) { const c = new Float32Array(2049), d = 1 + k * .45; for (let i = 0; i < 2049; i++) { const x = i / 1024 - 1; c[i] = Math.tanh(x * d) / Math.tanh(d) * (1 / Math.pow(d, .75)); } curves[k] = c; } return curves[k]; }
  const swung = (s, sw) => { const q = s * 4, r = Math.round(q); return r % 2 && Math.abs(q - r) < .12 ? s + sw * .11 : s; };

  class Mixer {
    constructor(ctx, project, meters) {
      this.ctx = ctx; this.meters = meters; this.strips = {};
      const G = (v = 1) => { const g = ctx.createGain(); g.gain.value = v; return g; }, F = (type, f, q) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; if (q) b.Q.value = q; return b; }; this.G = G; this.F = F;
      this.sum = G(); this.rev = G(); this.dly = G();
      const conv = ctx.createConvolver(), n = Math.floor(ctx.sampleRate * 2.4), ir = ctx.createBuffer(2, n, ctx.sampleRate), r = M.rng(9);
      for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let y = 0; for (let i = 0; i < n; i++) { const t = i / ctx.sampleRate, k = .75 * Math.exp(-t * 1.1) + .05; y += k * ((r() * 2 - 1) - y); d[i] = y * Math.exp(-t * 2.6) * Math.min(1, t / .008); } }
      conv.buffer = ir; const rh = F('highpass', 220); this.rev.connect(rh); rh.connect(conv); const rg = G(1.1); conv.connect(rg); rg.connect(this.sum);
      const dl = this.dl = ctx.createDelay(2), dr = this.dr = ctx.createDelay(2), fb = G(.42), lp = F('lowpass', 3800), hp = F('highpass', 250), mg = ctx.createChannelMerger(2);
      this.dly.connect(hp); hp.connect(dl); dl.connect(mg, 0, 0); dl.connect(dr); dr.connect(mg, 0, 1); dr.connect(lp); lp.connect(fb); fb.connect(dl); mg.connect(this.sum);
      this.ml = F('lowshelf', 110); this.mm = F('peaking', 1300, .7); this.mh = F('highshelf', 7000); this.md = ctx.createWaveShaper(); this.mg = G(); this.vol = G();
      const glue = ctx.createDynamicsCompressor(); glue.threshold.value = -14; glue.ratio.value = 2; glue.attack.value = .02; glue.release.value = .18; glue.knee.value = 12;
      const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -5; lim.ratio.value = 20; lim.knee.value = 0; lim.attack.value = .002; lim.release.value = .09;
      const clip = ctx.createWaveShaper(), cc = new Float32Array(4097); for (let i = 0; i < 4097; i++) { const x = (i / 2048 - 1) * 2, a = Math.abs(x); cc[i] = Math.sign(x) * (a < .8 ? a : .8 + .18 * Math.tanh((a - .8) / .18)); } clip.curve = cc; const open = cc.map((_, i) => { const x = (i / 2048 - 1) * 2, a = Math.abs(x); return Math.sign(x) * (a < .96 ? a : .96 + .04 * Math.tanh((a - .96) / .04)); }); this.glue = glue; this.lim = lim; this.cl = { clip, cc, open }; const half = G(.5);
      let l = this.sum; for (const q of [this.ml, this.mm, this.mh, this.mg, this.md, glue, lim, this.vol, half, clip]) { l.connect(q); l = q; } this.out = clip;
      if (meters) { this.an = ctx.createAnalyser(); this.an.fftSize = 1024; clip.connect(this.an); }
      this.update(project);
    }
    strip(t) {
      const { ctx, G, F } = this, s = { in: G(), n: G(), duck: G(), l: F('lowshelf', 180), m: F('peaking', 1400, .8), h: F('highshelf', 5200), d: ctx.createWaveShaper(), c: ctx.createDynamicsCompressor(), mk: G(), cd: G(0), pan: ctx.createStereoPanner(), av: G(), vol: G(), rs: G(0), ds: G(0) };
      s.n.connect(s.in); let l = s.in; for (const q of [s.duck, s.l, s.m, s.h, s.d, s.c, s.mk, s.pan, s.av, s.vol]) { l.connect(q); l = q; }
      const dl = ctx.createDelay(.1), lfo = ctx.createOscillator(), lg = G(.0035); dl.delayTime.value = .016; lfo.frequency.value = .7; lfo.connect(lg); lg.connect(dl.delayTime); lfo.start(); s.mk.connect(dl); dl.connect(s.cd); s.cd.connect(s.pan); s.lfo = lfo;
      s.vol.connect(this.sum); s.vol.connect(s.rs); s.rs.connect(this.rev); s.vol.connect(s.ds); s.ds.connect(this.dly);
      if (this.meters) { s.an = ctx.createAnalyser(); s.an.fftSize = 512; s.vol.connect(s.an); }
      return this.strips[t.id] = s;
    }
    /* the less common effects cost a few nodes each, so a track only gets them once it uses one */
    extras(s) {
      if (s.x) return s.x; const { ctx, G, F } = this, x = s.x = { lp: F('lowpass', 20000, .9), hp: F('highpass', 12, .9), cr: ctx.createWaveShaper(), gate: G(), sw: ctx.createStereoPanner(), so: ctx.createOscillator(), sg: G(0), wg: G(0) };
      s.d.disconnect(); let l = s.d; for (const q of [x.cr, x.lp, x.hp, x.gate, x.sw, s.c]) { l.connect(q); l = q; } x.so.frequency.value = .3; x.so.connect(x.sg); x.sg.connect(x.sw.pan); x.so.start();
      for (const [t, p, r] of [[.013, -1, .61], [.021, 1, .47]]) { const d = ctx.createDelay(.1), o = ctx.createOscillator(), g = G(.0016), q = ctx.createStereoPanner(); d.delayTime.value = t; q.pan.value = p; o.frequency.value = r; o.connect(g); g.connect(d.delayTime); o.start(); s.mk.connect(d); d.connect(q); q.connect(x.wg); (x.os || (x.os = [x.so])).push(o); } x.wg.connect(s.pan); return x;
    }
    /* each knob a move can drive: where it lives and how a value becomes a setting */
    knob(t, k) { const s = this.strips[t.id]; return !s ? [] : k === 'vol' ? [[s.av.gain, v => v * v]] : k === 'pan' ? [[s.pan.pan, v => v]] : k === 'reverb' ? [[s.rs.gain, REV]] : k === 'delay' ? [[s.ds.gain, v => v * .7]] : [[this.extras(s).lp.frequency, LPF], [s.x.hp.frequency, HPF]]; }
    /* lay down the moves between two beats; at() turns beats into seconds */
    moves(p, a, b, at) { for (const t of p.tracks) for (const k in t.auto || {}) { const l = t.auto[k]; if (!l || !l.length || !AUTO[k]) continue; for (const [pr, f] of this.knob(t, k)) { pr.setValueAtTime(f(autoAt(l, a)), at(a)); for (let q = Math.floor(a * 4 + 1e-6) + 1; q / 4 < b - 1e-6; q++) pr.linearRampToValueAtTime(f(autoAt(l, q / 4)), at(q / 4)); pr.linearRampToValueAtTime(f(autoAt(l, b - 1e-7)), at(b)); } } }
    rest(p, b) { const now = this.ctx.currentTime; for (const t of p.tracks) for (const k in t.auto || {}) if (t.auto[k]?.length && AUTO[k]) for (const [pr, f] of this.knob(t, k)) { pr.cancelScheduledValues(now); pr.setTargetAtTime(f(autoAt(t.auto[k], b)), now, .02); } }
    /* the chop effect: the track opens and shuts on every half beat */
    gate(at, len) { for (const id in this.strips) { const s = this.strips[id]; if (s.ck > .01) { const g = s.x.gate.gain; g.setTargetAtTime(1, at, .003); g.setTargetAtTime(1 - s.ck, at + len * .55, .006); } } }
    chops() { for (const id in this.strips) if (this.strips[id].ck > .01) return true; return false; }
    hush() { const now = this.ctx.currentTime; for (const id in this.strips) { const s = this.strips[id]; for (const g of [s.duck.gain, s.x && s.x.gate.gain]) if (g) { g.cancelScheduledValues(now); g.setValueAtTime(1, now); } } }
    update(p, only) {
      const now = this.ctx.currentTime, set = (a, v) => this.meters ? a.setTargetAtTime(v, now, .015) : (a.value = v), solo = !only && p.tracks.some(t => t.solo);
      for (const id in this.strips) if (!p.tracks.find(t => t.id === id)) { const s = this.strips[id]; try { s.lfo.stop(); s.x && s.x.os.forEach(o => o.stop()); } catch { } s.vol.disconnect(); s.in.disconnect(); delete this.strips[id]; }
      for (const t of p.tracks) {
        const s = this.strips[t.id] || this.strip(t), f = { ...FX0, ...t.fx }, au = t.auto || {}, has = k => !!(au[k] && au[k].length), on = only ? only === t.id : !t.mute && (!solo || t.solo);
        set(s.vol.gain, on ? t.vol * t.vol * 1.2 : 0); for (const k in AUTO) { if (s['a_' + k] && !has(k)) { for (const [pr, f2] of this.knob(t, k)) { if (this.meters) pr.cancelScheduledValues(now); if (k === 'vol') set(pr, f2(1)); } } s['a_' + k] = has(k); } if (!has('pan')) set(s.pan.pan, t.pan || 0);
        if (s.x || f.filter || f.crush || f.wide || f.sway || f.chop || has('filter')) { const x = this.extras(s); if (!has('filter')) { set(x.lp.frequency, LPF(f.filter)); set(x.hp.frequency, HPF(f.filter)); } x.cr.curve = f.crush > .01 ? crushCurve(f.crush) : null; set(x.sg.gain, f.sway); set(x.wg.gain, f.wide * .75); if (s.ck > .01 && !(f.chop > .01)) { if (this.meters) x.gate.gain.cancelScheduledValues(now); set(x.gate.gain, 1); } } s.ck = f.chop; set(s.n.gain, t.trim || 1); set(s.l.gain, f.low); set(s.m.gain, f.mid); set(s.h.gain, f.high); s.d.curve = f.drive > .01 ? driveCurve(f.drive) : null;
        set(s.c.threshold, f.comp ? -8 - 26 * f.comp : 0); const cr = f.comp ? 2 + 5 * f.comp : 1; set(s.c.ratio, cr); set(s.mk.gain, f.comp ? 10 ** (-(8 + 26 * f.comp) * (1 - 1 / cr) * .6 * .75 / 20) : 1); // browsers add make-up gain to compressors; take most of it back
        s.c.attack.value = .006; s.c.release.value = .14; set(s.cd.gain, f.chorus * .8); if (!has('reverb')) set(s.rs.gain, REV(f.reverb)); if (!has('delay')) set(s.ds.gain, f.delay * .7); s.dk = f.duck;
      }
      const m = MASTERS[p.master.preset] || MASTERS.clean; set(this.ml.gain, m.l); set(this.mm.gain, m.m); set(this.mh.gain, m.h); this.md.curve = m.d ? driveCurve(m.d) : null; set(this.mg.gain, m.g); set(this.vol.gain, p.master.vol * 1.45);
      this.glue.threshold.value = m.flat ? 0 : -14; this.glue.ratio.value = m.flat ? 1 : 2; this.lim.threshold.value = m.flat ? 0 : -5; this.lim.ratio.value = m.flat ? 1 : 20; const cv = m.flat ? this.cl.open : this.cl.cc; if (this.cl.on !== cv) this.cl.clip.curve = this.cl.on = cv;
      const b = spb(p); set(this.dl.delayTime, Math.min(1.9, b * .75)); set(this.dr.delayTime, Math.min(1.9, b * .75));
    }
    kick(t) { for (const id in this.strips) { const s = this.strips[id]; if (s.dk > .01) { const g = s.duck.gain; g.setTargetAtTime(1 - s.dk, t, .006); g.setTargetAtTime(1, t + .07, .07); } } }
  }

  /* visit every note whose (swung) start falls in [a,b) */
  function eachNote(p, a, b, cb) {
    for (const t of p.tracks) { if (t.kind === 'audio') continue; for (const c of t.clips) {
      if (c.start >= b || c.start + c.len <= a - .2) continue; const reps = Math.ceil(c.len / c.src - 1e-6);
      for (let k = Math.max(0, Math.floor((a - c.start - .2) / c.src)); k < reps; k++) { const o = k * c.src; if (c.start + o >= b) break; for (const n of c.notes) { if (n.s >= c.src || o + n.s >= c.len - 1e-6) continue; const s = c.start + swung(o + n.s, p.swing || 0); if (s >= a && s < b) cb(t, n, s, Math.min(n.l, c.len - o - n.s), c); } }
    } }
  }
  const songEnd = p => Math.max(4, ...p.tracks.flatMap(t => t.clips.map(c => c.start + clipLen(p, c))));
  const clipLen = (p, c) => c.dur != null ? c.dur / spb(p) : c.len;

  /* ---- recordings and tuning ---- */
  const audio = new Map(); // id -> {ch:[Float32Array], sr, buf, an}
  /* ch: float or 16-bit channels, or an AudioBuffer to take over as it is. Channels are read back from the buffer, so only one copy stays in memory. */
  const addAudio = (id, ch, sr) => { let buf = ch; if (!(ch instanceof AudioBuffer)) { buf = new AudioBuffer({ length: Math.max(1, ch[0].length), numberOfChannels: ch.length, sampleRate: sr }); ch.forEach((c, i) => { if (!(c instanceof Int16Array)) return buf.copyToChannel(c, i); const o = buf.getChannelData(i); for (let k = 0; k < c.length; k++) o[k] = c[k] / 32767; }); }
    const a = { ch: Array.from({ length: Math.min(2, buf.numberOfChannels) }, (_, i) => buf.getChannelData(i)), sr: buf.sampleRate, buf }; audio.set(id, a);
    return a; };
  const Svc = {
    n: 0, wait: new Map(), w: undefined,
    worker() { if (this.w === undefined) { try { this.w = new Worker('js/tune.js'); this.w.onmessage = e => { const q = this.wait.get(e.data.id); this.wait.delete(e.data.id); if (q) e.data.err ? q[1](new Error(e.data.err)) : q[0](e.data.r); }; this.w.onerror = () => { this.w = null; for (const [, q] of this.wait) q[2](); this.wait.clear(); }; } catch { this.w = null; } } return this.w; },
    call(op, d) { const main = () => new Promise(r => setTimeout(() => r(op === 'analyze' ? Tune.analyze(d.x, d.sr) : Tune.retune(d.x, d.sr, d.an, d.opts, d.edits)), 20)), w = this.worker(); if (!w) return main(); const big = d.x.length > 60 * d.sr; return new Promise((ok, no) => { const id = ++this.n; this.wait.set(id, [ok, no, () => big ? no(new Error('too long for this device')) : main().then(ok, no)]); w.postMessage({ id, op, ...d }); if (big) d.x = null; }).finally(() => { if (big && !this.wait.size && this.w === w) { w.terminate(); this.w = undefined; } }); } // a long job leaves a lot behind: start over with a fresh worker
  };
  const mono = a => { if (a.ch.length < 2) return a.ch[0]; if (a.mono) return a.mono; const o = new Float32Array(a.ch[0].length); for (let i = 0; i < o.length; i++) o[i] = (a.ch[0][i] + a.ch[1][i]) / 2; if (o.length < 60 * a.sr) a.mono = o; return o; }; // a long one is not worth keeping in memory
  const analysis = id => { const a = audio.get(id); if (!a) return Promise.reject(new Error('missing audio')); return a.anP || (a.anP = Svc.call('analyze', { x: mono(a), sr: a.sr }).then(r => a.an = r)); };
  const fitEdits = (c, an) => { if (c.ev === 2 || !Object.keys(c.edits || {}).length) return; c.edits = Tune.renumber(an, c.edits); c.ev = 2; }; // only clips with moved notes: just listening must not change the project
  const tuned = new Map();
  /* c.move: semitones a clip was moved with its song's key. It was sung in the old key, so that is the key it is tuned in, then it is shifted */
  const tuneOpts = (p, t, c) => { const u = t.tune, mv = c && c.move || 0, k = u.key ?? ((p.key - mv) % 12 + 12) % 12, pcs = u.notes?.length ? u.notes.map(n => ((n - mv) % 12 + 12) % 12) : M.pcs(k, u.scale || p.scale); return u.on ? { amount: u.amount, speed: u.speed, ...(u.keep && { keep: u.keep }), ...(u.clean && { clean: u.clean }), shift: u.shift + mv, formant: u.formant, vib: u.vib, harm: u.harm, harmVol: u.harmVol, pcs } : { amount: 0, speed: 0, ...(u.clean && { clean: u.clean }), shift: mv, formant: 0, vib: 0, harm: [], harmVol: 0, pcs }; };
  function clipBuffer(p, t, c, cb) {
    const a = audio.get(c.audio); if (!a) return null; if (!t.tune || !t.tune.on && !c.move && !t.tune.clean) return a.buf;
    const o = tuneOpts(p, t, c), key = c.audio + JSON.stringify(o) + JSON.stringify(t.tune.on && c.edits || {}), hit = tuned.get(key); if (hit && hit.buf) return hit.buf;
    if (!hit) { const h = {}; tuned.set(key, h); if (tuned.size > 24) for (const k of tuned.keys()) { if (tuned.size <= 16) break; if (k !== key && tuned.get(k).buf) tuned.delete(k); }
      h.p = analysis(c.audio).then(an => { fitEdits(c, an); return Svc.call('retune', { x: mono(a), sr: a.sr, an, opts: o, edits: t.tune.on && c.edits || {} }); }).then(ch => { const b = new AudioBuffer({ length: ch[0].length, numberOfChannels: ch.length, sampleRate: a.sr }); ch.forEach((d, i) => b.copyToChannel(d, i)); return h.buf = b; }).catch(e => { tuned.delete(key); throw e; }); }
    if (cb) (tuned.get(key).p).then(cb, () => { }); return null;
  }
  const tuneReady = (p, t, c) => new Promise(r => { const b = clipBuffer(p, t, c, r); if (b) r(b); });

  /* ---- clips made by splitting a song ----
     A note clip can carry `song`: the separated recording its notes were read from. It plays that recording until its notes, instrument or
     the tempo change (compared through `h`), then the notes play instead. Undoing the change brings the recording back. */
  const sig = c => { let h = Math.round(c.src * 480); for (const n of c.notes) h = Math.imul(h, 33) + n.p * 7919 + Math.round(n.s * 480) * 31 + Math.round(n.l * 480) * 17 + Math.round(n.v * 100) | 0; return h; };
  const realSet = (p, away) => { const o = new Set(); for (const t of p.tracks) if (t.kind !== 'audio') for (const c of t.clips) if (c.song && c.song.on && c.song.bpm === p.bpm && c.song.inst === t.inst && (away || audio.has(c.song.a)) && c.song.h === sig(c)) o.add(c); return o; };
  /* every stretch of recorded sound in the project: start in beats, dur and off in seconds. pre/post: it runs straight on from, or into, a neighbour */
  function spans(p, real) {
    const s = spb(p), all = []; for (const t of p.tracks) {
      const l = []; for (const c of t.clips) {
        if (t.kind === 'audio') l.push({ t, c, id: c.audio, start: c.start, dur: c.dur, off: c.off || 0, v: c.gain ?? 1, fi: c.fi || 0, fo: c.fo || 0, tune: true });
        else if (real.has(c)) for (let k = 0; k * c.src < c.len - 1e-6; k++) { const q = { t, c, id: c.song.a, start: c.start + k * c.src, dur: Math.min(c.src, c.len - k * c.src) * s, off: c.song.off, v: 1, fi: 0, fo: 0 }; if (q.off < 0) { q.start -= q.off / s; q.dur += q.off; q.off = 0; } if (q.dur > .005) l.push(q); }
      }
      for (const a of l) { a.end = a.start + a.dur / s; for (const b of l) if (a !== b && a.id === b.id && a.v === b.v && !a.fo && !b.fi && Math.abs(a.start + a.dur / s - b.start) * s < .002 && Math.abs(a.off + a.dur - b.off) < .002) { a.post = true; b.pre = true; } } all.push(...l);
    } return all;
  }
  function startAudio(ctx, mix, p, q, when, beatIn) {
    const raw = audio.get(q.id), buf = q.tune ? clipBuffer(p, q.t, q.c) || (raw || {}).buf : raw && raw.buf; if (!buf) return null; const skip = beatIn * spb(p), left = q.dur - skip; if (left <= .005) return null;
    const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = buf; s.connect(g); g.connect(mix.strips[q.t.id].in); const v = q.v, fi = Math.max(.004, skip ? 0 : q.fi), fo = Math.max(.006, q.fo);
    if (q.pre && !skip) g.gain.setValueAtTime(v, when); else { g.gain.setValueAtTime(0, when); g.gain.linearRampToValueAtTime(v, when + fi); } if (!q.post) { g.gain.setValueAtTime(v, Math.max(when + fi, when + left - fo)); g.gain.linearRampToValueAtTime(0, when + left); }
    s.start(when, q.off + skip, left); return { s, g };
  }

  class Engine {
    constructor() { this.playing = false; this.recording = false; this.cur = 0; this.metro = false; this.voices = new Set(); this.aud = []; this.on = {}; this.real = new Set(); this.sp = []; }
    get p() { return this.getProject(); }
    ensure() { if (!this.ctx) { this.ctx = new (root.AudioContext || root.webkitAudioContext)({ latencyHint: 'interactive' }); this.mix = new Mixer(this.ctx, this.p, true); this.mix.out.connect(this.ctx.destination); this.click = this.ctx.createGain(); this.click.gain.value = .5; this.click.connect(this.ctx.destination); this.pre = null; } if (this.ctx.state !== 'running') this.ctx.resume(); return this.ctx; }
    update() { if (this.mix) this.mix.update(this.p); this.flags(); }
    /* works out which clips play their recording; returns true when that changed */
    flags() { const p = this.p, r = realSet(p), k = [...r].map(c => c.id).join(); this.real = r; this.sp = spans(p, r); const ch = k !== this.realKey; this.realKey = k; return ch; }
    loadAll() { const c = this.ensure(); return Promise.all(this.p.tracks.filter(t => t.kind !== 'audio').map(t => I.load(t.inst, c).catch(() => null))); }
    timeOf(b) { const s = this.seg[this.seg.length - 1]; return s.t + (b - s.b) * spb(this.p); }
    pos() { if (!this.playing) return this.cur; const now = this.ctx.currentTime - (this.ctx.outputLatency || 0); let s = this.seg[0]; for (const q of this.seg) if (q.t <= now) s = q; return Math.max(s.b, s.b + (now - s.t) / spb(this.p)); }
    async play(from, o = {}) {
      this.ensure(); if (this.playing) this.stop(true); if (from != null) this.cur = from; await Promise.race([this.loadAll(), new Promise(r => setTimeout(r, 6000))]); this.update();
      const c = o.countIn ? 4 : 0, t0 = this.ctx.currentTime + .08 + c * spb(this.p); for (let i = 0; i < c; i++) this.tickSound(t0 - (c - i) * spb(this.p), i === 0);
      this.seg = [{ t: t0, b: this.cur }]; this.next = this.cur; this.playing = true; this.quiet = !!o.quiet; this.recording = !!o.record; this.startAt = this.cur; this.enter(this.cur, t0);
      this.timer = setInterval(() => this.tick(), 25); this.tick(); this.on.state && this.on.state();
    }
    enter(b, t) { if (!this.quiet) for (const q of this.sp) if (q.start < b - 1e-6 && q.end > b) { const a = startAudio(this.ctx, this.mix, this.p, q, t, b - q.start); if (a) this.aud.push(a); } }
    hushAudio(at) { for (const a of this.aud) { try { a.g.gain.cancelScheduledValues(at); a.g.gain.setTargetAtTime(0, at, .006); a.s.stop(at + .05); } catch { } } this.aud = []; }
    resync() { this.flags(); if (!this.playing) return; const now = this.ctx.currentTime + .03; this.hushAudio(now); const b = this.pos() + .03 / spb(this.p); this.enter(b, now); for (const q of this.sp) if (q.start >= b && q.start < this.next) { const a = startAudio(this.ctx, this.mix, this.p, q, this.timeOf(q.start), 0); if (a) this.aud.push(a); } }
    retime(fn) { if (!this.playing) return fn(); const b = this.pos(), now = this.ctx.currentTime; fn(); this.seg = [{ t: now, b }]; this.next = Math.max(b, Math.min(this.next, b + .2 / spb(this.p))); this.resync(); }
    tick() {
      const p = this.p, L = p.loop && p.loop.on && !this.recording && !this.whole && p.loop.b > p.loop.a + .1 ? p.loop : null, end = songEnd(p); let guard = 0;
      const hz = this.ctx.currentTime + (document.hidden ? 1.4 : .16);
      while (this.timeOf(this.next) < hz && guard++ < 64) {
        const a = this.next, last = this.seg[this.seg.length - 1]; let b = last.b + (hz - last.t) / spb(p), wrap = false; if (L && a < L.b && b >= L.b) { b = L.b; wrap = true; }
        this.mix.moves(p, a, b, q => this.timeOf(q)); if (this.mix.chops()) for (let q = Math.ceil(a * 2 - 1e-6); q / 2 < b - 1e-6; q++) this.mix.gate(this.timeOf(q / 2), spb(p) / 2);
        if (!this.quiet) eachNote(p, a, b, (t, n, s, l, c) => { const s0 = this.mix.strips[t.id], at = this.timeOf(s); if (!s0 || t.id === this.recTrack && this.recNotes) return; const v = this.real.has(c) ? null : I.play(this.ctx, s0.n, c.inst || t.inst, n.p, n.v, at, l * spb(p), p.bpm); if (v) { v.end = at + l * spb(p) + 1; this.voices.add(v); } if (t.kind === 'drum' && n.p === 36 && !t.mute) this.mix.kick(at); });
        if (!this.quiet) for (const c of this.sp) if (c.start >= a && c.start < b) { const q = startAudio(this.ctx, this.mix, p, c, this.timeOf(c.start), 0); if (q) this.aud.push(q); }
        if (this.metro || this.recording) for (let q = Math.ceil(a - 1e-6); q < b; q++) if (this.metro) this.tickSound(this.timeOf(q), q % 4 === 0);
        if (wrap) { const t = this.timeOf(L.b); this.hushAudio(t); this.seg.push({ t, b: L.a }); if (this.seg.length > 6) this.seg.shift(); this.next = L.a; this.enter(L.a, t); } else this.next = b;
      }
      const now = this.ctx.currentTime; for (const v of this.voices) if (v.end < now) this.voices.delete(v);
      if (!L && !this.recording && this.pos() > end + .5) this.stop();
    }
    tickSound(t, hi) { const o = this.ctx.createOscillator(), g = this.ctx.createGain(); o.frequency.value = hi ? 1760 : 1175; g.gain.setValueAtTime(.5, t); g.gain.exponentialRampToValueAtTime(.001, t + .05); o.connect(g); g.connect(this.click); o.start(t); o.stop(t + .06); }
    stop(quiet) {
      if (!this.playing) return; const at = this.pos(); clearInterval(this.timer); this.playing = false; const now = this.ctx.currentTime; this.hushAudio(now); for (const v of this.voices) v.kill(); this.voices.clear();
      this.mix.hush();
      const e = songEnd(this.p); this.cur = at > e ? 0 : at; this.mix.rest(this.p, this.cur); if (!quiet) this.on.state && this.on.state();
    }
    seek(b) { b = Math.max(0, b); if (this.playing) { this.stop(true); this.cur = b; this.play(b); } else this.cur = b; }
    /* live notes from the keyboard, pads and fretboard */
    noteOn(t, p, v = .85) { this.ensure(); this.update(); const s = this.mix.strips[t.id]; if (!s) return null; if (!I.ready(t.inst)) { I.load(t.inst, this.ctx).catch(() => { }); return null; } if (t.kind === 'drum' && p === 36) this.mix.kick(this.ctx.currentTime); return I.play(this.ctx, s.n, t.inst, p, v, this.ctx.currentTime, null, this.p.bpm); }
    async preview(inst, notes, beats, bpm) { this.ensure(); this.unpreview(); const tok = this.tok = {}; await I.load(inst, this.ctx); if (this.tok !== tok) return; const g = this.ctx.createGain(); g.gain.value = .6; g.connect(this.ctx.destination); const t = this.ctx.currentTime + .05, s = 60 / bpm, vs = notes.map(n => I.play(this.ctx, g, inst, n.p, n.v, t + n.s * s, n.l * s, bpm)); this.pv = { g, vs, tm: setTimeout(() => this.unpreview(), beats * s * 1000 + 300) }; this.on.preview && this.on.preview(true); }
    unpreview() { this.tok = null; if (!this.pv) return; clearTimeout(this.pv.tm); this.pv.vs.forEach(v => v && v.kill()); this.pv.g.disconnect(); this.pv = null; this.on.preview && this.on.preview(false); }
    level(an) { const b = this.lb || (this.lb = new Float32Array(1024)); an.getFloatTimeDomainData(b); let m = 0; for (let i = 0; i < an.fftSize; i++) m = Math.max(m, Math.abs(b[i])); return m; }

    /* ---- microphone ---- */
    async openMic(track) {
      this.ensure(); if (!this.mic) {
        const st = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } }), src = this.ctx.createMediaStreamSource(st); let node, port; const recv = d => { if (d.pcm && this.cap) this.cap.push(d); if ('midi' in d) this.heard = d; };
        try { if (!this.wk) { await this.ctx.audioWorklet.addModule('js/tune.js'); this.wk = true; } node = new AudioWorkletNode(this.ctx, 'voice-tuner', { channelCount: 1, channelCountMode: 'explicit', outputChannelCount: [2] }); node.port.onmessage = e => recv(e.data); port = m => node.port.postMessage(m); }
        catch { node = this.ctx.createScriptProcessor(1024, 1, 1); const tn = new Tune.LiveTuner(this.ctx.sampleRate); let rec = false; node.onaudioprocess = e => { const x = e.inputBuffer.getChannelData(0); tn.process(x, e.outputBuffer.getChannelData(0)); if (rec) recv({ pcm: x.slice(), at: e.playbackTime - 1024 / this.ctx.sampleRate }); let pk = 0; for (const v of x) pk = Math.max(pk, Math.abs(v)); recv({ midi: tn.midi, target: tn.target, pk }); }; port = m => { if (m.set) tn.set(m.set); if ('rec' in m) rec = m.rec; }; }
        const mon = this.ctx.createGain(), sink = this.ctx.createGain(); mon.gain.value = 0; sink.gain.value = 0; src.connect(node); node.connect(mon); node.connect(sink); sink.connect(this.ctx.destination); this.mic = { st, src, node, port, mon, sink };
      }
      this.route(track); return this.mic;
    }
    route(t) { const m = this.mic; if (!m) return; this.update(); try { m.mon.disconnect(); } catch { } const s = this.mix.strips[t.id]; if (s) m.mon.connect(s.in); m.mon.gain.value = this.monitor ? 1 : 0; const o = tuneOpts(this.p, t); m.port({ set: { on: t.tune.on, amount: o.amount, speed: o.speed, keep: o.keep || 0, pcs: o.pcs, shift: o.shift || 0 } }); }
    closeMic() { if (!this.mic) return; this.mic.st.getTracks().forEach(t => t.stop()); this.mic.src.disconnect(); this.mic.node.disconnect(); this.mic.mon.disconnect(); this.mic.sink.disconnect(); this.mic = null; this.heard = null; }
    async recordVoice(track, countIn) { await this.openMic(track); this.cap = []; this.mic.port({ rec: true }); await this.play(null, { countIn, record: true }); this.recT = this.seg[0].t; }
    /* returns mono samples aligned so sample 0 is the beat where recording began */
    finishVoice() {
      const cap = this.cap || [], sr = this.ctx.sampleRate, lat = (this.ctx.outputLatency || 0) + (this.ctx.baseLatency || 0) + .006; if (this.mic) this.mic.port({ rec: false }); this.cap = null; if (!cap.length) return null;
      const T0 = this.recT + lat, end = cap[cap.length - 1].at + cap[cap.length - 1].pcm.length / sr, n = Math.floor((end - T0) * sr); if (n < sr * .15) return null; const o = new Float32Array(n);
      let k = Math.round((cap[0].at - T0) * sr); for (const { pcm } of cap) { for (let i = 0; i < pcm.length; i++, k++) if (k >= 0 && k < n) o[k] = pcm[i]; } return { x: o, sr };
    }

    /* ---- offline ---- */
    async render(o = {}) {
      const p = o.project || this.p, sr = 44100, a = o.from || 0, b = o.to || songEnd(p), s = spb(p), tail = o.tail ?? 2.5; const tmp = this.ensure();
      await Promise.all(p.tracks.filter(t => t.kind !== 'audio' && t.clips.length).map(t => I.load(t.inst, tmp))); await Promise.all(p.tracks.filter(t => t.kind === 'audio').flatMap(t => t.clips.map(c => audio.has(c.audio) ? tuneReady(p, t, c) : 0)));
      const ctx = new OfflineAudioContext(2, Math.ceil(((b - a) * s + tail) * sr), sr), mix = new Mixer(ctx, p, false); mix.update(p, o.only); mix.out.connect(ctx.destination); mix.moves(p, a, b, q => (q - a) * s + .01); if (mix.chops()) for (let q = Math.ceil(a * 2); q / 2 < b; q++) mix.gate((q / 2 - a) * s + .01, s / 2);
      const real = realSet(p); eachNote(p, a, b, (t, n, st, l, c) => { if (o.only ? o.only !== t.id && !(t.kind === 'drum' && n.p === 36) : t.mute) return; const at = (st - a) * s + .01; if (!real.has(c) && (!o.only || o.only === t.id)) I.play(ctx, mix.strips[t.id].n, t.inst, n.p, n.v, at, l * s, p.bpm); if (t.kind === 'drum' && n.p === 36 && !t.mute) mix.kick(at); });
      for (const q of spans(p, real)) if ((!o.only || o.only === q.t.id) && q.end > a && q.start < b) startAudio(ctx, mix, p, q, Math.max(0, (q.start - a) * s) + .01, Math.max(0, a - q.start));
      return ctx.startRendering();
    }
  }

  /* ---- file writers ---- */
  function wav(buf, bits = 16) {
    const C = buf.numberOfChannels, n = buf.length, B = bits / 8, d = new DataView(new ArrayBuffer(44 + n * C * B)), w = (o, s) => [...s].forEach((c, i) => d.setUint8(o + i, c.charCodeAt(0))); w(0, 'RIFF'); d.setUint32(4, 36 + n * C * B, true); w(8, 'WAVEfmt '); d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, C, true); d.setUint32(24, buf.sampleRate, true); d.setUint32(28, buf.sampleRate * C * B, true); d.setUint16(32, C * B, true); d.setUint16(34, bits, true); w(36, 'data'); d.setUint32(40, n * C * B, true);
    const ch = [...Array(C)].map((_, i) => buf.getChannelData(i)); let o = 44; for (let i = 0; i < n; i++) for (let c = 0; c < C; c++, o += B) { const v = Math.max(-1, Math.min(1, ch[c][i])); if (B === 2) d.setInt16(o, v * 32767, true); else { const k = Math.round(v * 8388607); d.setUint8(o, k & 255); d.setUint8(o + 1, k >> 8 & 255); d.setUint8(o + 2, k >> 16 & 255); } } return new Uint8Array(d.buffer);
  }
  async function mp3(buf, kbps, onP) { const e = new lamejs.Mp3Encoder(2, buf.sampleRate, kbps), L = buf.getChannelData(0), R = buf.getChannelData(1), out = [], i16 = f => { const o = new Int16Array(f.length); for (let i = 0; i < f.length; i++) o[i] = Math.max(-1, Math.min(1, f[i])) * 32767; return o; }; for (let i = 0, k = 0; i < L.length; i += 1152, k++) { const m = e.encodeBuffer(i16(L.subarray(i, i + 1152)), i16(R.subarray(i, i + 1152))); if (m.length) out.push(new Uint8Array(m)); if (k % 200 === 0) { onP && onP(i / L.length); await new Promise(r => setTimeout(r)); } } const f = e.flush(); if (f.length) out.push(new Uint8Array(f)); return new Blob(out, { type: 'audio/mpeg' }); }
  function midi(p) {
    const vq = n => { const b = [n & 127]; while (n >>= 7) b.unshift(n & 127 | 128); return b; }, str = s => [...s].map(c => c.charCodeAt(0) & 127), T = 480, trk = ev => { ev.sort((a, b) => a[0] - b[0]); let l = 0, o = []; for (const [t, b] of ev) { o.push(...vq(t - l), ...b); l = t; } o.push(0, 255, 47, 0); return [77, 84, 114, 107, o.length >>> 24 & 255, o.length >>> 16 & 255, o.length >>> 8 & 255, o.length & 255].concat(o); };
    const us = Math.round(6e7 / p.bpm), ts = p.tracks.filter(t => t.kind !== 'audio'), out = [trk([[0, [255, 81, 3, us >> 16, us >> 8 & 255, us & 255]]])]; let ch = 0;
    for (const t of ts) { const c = t.kind === 'drum' ? 9 : (ch = ch === 9 ? 10 : ch, ch++ % 16), nm = str(t.name).slice(0, 100), ev = [[0, [255, 3, nm.length, ...nm]]]; eachNote({ ...p, tracks: [t] }, 0, 1e6, (_, n, s, l) => { const a = Math.round(s * T); ev.push([a, [144 | c, n.p, Math.max(1, Math.round(n.v * 127))]], [Math.max(a + 1, Math.round((s + l) * T) - 1), [128 | c, n.p, 0]]); }); out.push(trk(ev)); }
    return new Uint8Array([77, 84, 104, 100, 0, 0, 0, 6, 0, 1, 0, out.length, T >> 8, T & 255].concat(...out));
  }
  function zip(files) {
    const tb = zip.t || (zip.t = Uint32Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ n >>> 1 : n >>> 1; return n >>> 0; })), parts = [], cen = []; let off = 0;
    for (const { name, data } of files) { let c = -1; for (let i = 0; i < data.length; i++) c = tb[(c ^ data[i]) & 255] ^ c >>> 8; c = (c ^ -1) >>> 0; const nm = new TextEncoder().encode(name), h = new DataView(new ArrayBuffer(30)); h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(6, 2048, true); h.setUint16(12, 33, true); h.setUint32(14, c, true); h.setUint32(18, data.length, true); h.setUint32(22, data.length, true); h.setUint16(26, nm.length, true); parts.push(h.buffer, nm, data); const e = new DataView(new ArrayBuffer(46)); e.setUint32(0, 0x02014b50, true); e.setUint16(4, 20, true); e.setUint16(6, 20, true); e.setUint16(8, 2048, true); e.setUint16(14, 33, true); e.setUint32(16, c, true); e.setUint32(20, data.length, true); e.setUint32(24, data.length, true); e.setUint16(28, nm.length, true); e.setUint32(42, off, true); cen.push(e.buffer, nm); off += 30 + nm.length + data.length; }
    const cl = cen.reduce((a, b) => a + b.byteLength, 0), z = new DataView(new ArrayBuffer(22)); z.setUint32(0, 0x06054b50, true); z.setUint16(8, files.length, true); z.setUint16(10, files.length, true); z.setUint32(12, cl, true); z.setUint32(16, off, true); return new Blob([...parts, ...cen, z.buffer], { type: 'application/zip' });
  }
  root.Eng = { Engine, Mixer, FX0, AUTO, autoAt, MASTERS, audio, addAudio, analysis, mono, clipBuffer, tuneReady, fitEdits, tuneOpts, clipLen, sig, realSet, songEnd, eachNote, spb, wav, mp3, midi, zip };
})(window);
