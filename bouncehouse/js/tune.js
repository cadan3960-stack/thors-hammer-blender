/* Pitch correction. This one file runs in three places:
   - the page (window.Tune), - a Web Worker (offline retune of recordings), - an AudioWorklet (live monitoring + capture). */
(function (root) {
  'use strict';
  const hz2m = f => 69 + 12 * Math.log2(f / 440), m2hz = m => 440 * 2 ** ((m - 69) / 12);

  /* YIN on a decimated signal. Returns [lag, aperiodicity]. */
  function yin(b, at, W, lo, hi, d) {
    let sum = 0, best = -1, bv = 9;
    d[0] = 1;
    for (let t = 1; t <= hi; t++) {
      let s = 0;
      for (let i = 0; i < W; i++) { const e = b[at + i] - b[at + i + t]; s += e * e; }
      sum += s; d[t] = sum > 0 ? s * t / sum : 1;
    }
    for (let t = lo; t < hi; t++) {
      if (d[t] < .14 && d[t] <= d[t - 1] && d[t] <= d[t + 1]) { best = t; bv = d[t]; break; }
      if (d[t] < bv && d[t] <= d[t - 1] && d[t] <= d[t + 1]) { best = t; bv = d[t]; }
    }
    return [best, bv];
  }
  function parab(a, b, c) { const q = a - 2 * b + c; return q ? .5 * (a - c) / q : 0; }
  function decimate(x, D) {
    const n = Math.floor(x.length / D), o = new Float32Array(n);
    for (let i = 0; i < n; i++) { let s = 0, w = 0; for (let j = -D + 1; j < D; j++) { const k = i * D + j; if (k >= 0 && k < x.length) { const g = D - Math.abs(j); s += x[k] * g; w += g; } } o[i] = s / w; }
    return o;
  }

  const HOP = .01;
  /* Pitch track of a whole recording: f0 in midi (0 = no pitch), then notes. */
  function analyze(x, sr, onProgress) {
    const D = Math.max(1, Math.floor(sr / 11000)), ds = sr / D, b = decimate(x, D);
    const W = Math.round(ds * .024), hi = Math.round(ds / 70), lo = Math.max(3, Math.floor(ds / 1000)), d = new Float32Array(hi + 2);
    const n = Math.max(0, Math.floor(x.length / sr / HOP)), f = new Float32Array(n), rms = new Float32Array(n);
    let pk = 0;
    for (let i = 0; i < n; i++) { const c = Math.round(i * HOP * ds); let s = 0; for (let j = 0; j < W; j++) { const v = b[c + j] || 0; s += v * v; } rms[i] = Math.sqrt(s / W); pk = Math.max(pk, rms[i]); }
    const gate = Math.max(.0015, pk * .025);
    for (let i = 0; i < n; i++) {
      if (rms[i] < gate) continue;
      const at = Math.round(i * HOP * ds) - ((W + hi) >> 2);
      if (at < 0 || at + W + hi + 2 >= b.length) continue;
      const [t, v] = yin(b, at, W, lo, hi, d);
      if (t < 0 || v > .32) continue;
      // refine the lag at full rate
      const c0 = at * D, w = W * D, e = []; let bi = 0, L0 = t * D - D;
      if (c0 + w + t * D + D + 1 >= x.length) continue;
      for (let k = 0; k <= 2 * D; k++) { let s = 0; for (let j = 0; j < w; j += 2) { const q = x[c0 + j] - x[c0 + j + L0 + k]; s += q * q; } e.push(s); if (s < e[bi]) bi = k; }
      let lag = L0 + bi; if (bi > 0 && bi < 2 * D) lag += parab(e[bi - 1], e[bi], e[bi + 1]);
      f[i] = hz2m(sr / lag);
      if (onProgress && i % 400 === 0) onProgress(i / n);
    }
    // octave repair, then a small median
    const g = Float32Array.from(f), med = (i, r) => { const a = []; for (let k = i - r; k <= i + r; k++) if (f[k] > 0) a.push(f[k]); a.sort((p, q) => p - q); return a.length ? a[a.length >> 1] : 0; };
    for (let i = 0; i < n; i++) if (f[i]) { const m = med(i, 12); let v = f[i]; while (v - m > 9) v -= 12; while (m - v > 9) v += 12; g[i] = v; }
    for (let i = 0; i < n; i++) f[i] = g[i];
    for (let i = 0; i < n; i++) if (f[i]) g[i] = med(i, 2);
    return { hop: HOP, f0: g, rms, notes: segment(g) };
  }
  function segment(f) {
    const out = [], n = f.length; let a = -1, away = 0, buf = [];
    const close = e => {
      if (a >= 0 && e - a >= 5) { const s = Array.from(f.subarray(a, e)).filter(v => v).sort((p, q) => p - q); if (s.length) out.push({ a: a * HOP, b: e * HOP, m: s[s.length >> 1] }); }
      a = -1; buf = []; away = 0;
    };
    for (let i = 0; i < n; i++) {
      if (!f[i]) { if (a >= 0 && f[i + 1] && Math.abs(f[i + 1] - buf[buf.length - 1]) < 1) continue; close(i); continue; }
      if (a < 0) { a = i; buf = [f[i]]; continue; }
      const s = buf.slice(-40).sort((p, q) => p - q), m = s[s.length >> 1];
      if (Math.abs(f[i] - m) > .65 && buf.length > 6) { if (++away >= 6) { const st = i - away + 1; close(st); a = st; buf = Array.from(f.subarray(st, i + 1)).filter(v => v); } }
      else { away = 0; buf.push(f[i]); }
    }
    close(n);
    // a short slide belongs to the note it leads into (or trails from)
    for (let i = 0; i < out.length; i++) { const q = out[i], nx = out[i + 1], pv = out[i - 1]; if (q.b - q.a > .11) continue; if (nx && nx.a - q.b < .025 && nx.b - nx.a > q.b - q.a) { nx.a = q.a; out.splice(i--, 1); } else if (pv && q.a - pv.b < .025) { pv.b = q.b; out.splice(i--, 1); } }
    return out;
  }
  /* nearest note allowed by a pitch-class list */
  function snap(m, pcs) {
    if (!pcs || !pcs.length) return Math.round(m);
    let best = Math.round(m), bd = 99;
    for (let k = Math.floor(m) - 3; k <= Math.ceil(m) + 3; k++) if (pcs.includes(((k % 12) + 12) % 12)) { const d = Math.abs(k - m); if (d < bd) { bd = d; best = k; } }
    return best;
  }
  function step(m, n, pcs) { let k = snap(m, pcs), s = Math.sign(n); for (let i = Math.abs(n); i > 0;) { k += s; if (!pcs.length || pcs.includes(((k % 12) + 12) % 12)) i--; } return k; }

  /* Analysis pitch marks: one per period where there is pitch, every 5 ms elsewhere. */
  function marks(x, sr, an) {
    const N = x.length, f = an.f0, M = [], P = [], V = [];
    const per = t => { const i = Math.min(f.length - 1, Math.round(t / sr / HOP)); return f[i] > 0 ? sr / m2hz(f[i]) : 0; };
    const U = Math.round(sr * .005); let t = 0;
    while (t < N) {
      const p = per(t);
      if (!p) { M.push(t); P.push(U); V.push(0); t += U; continue; }
      let c = t;
      if (!V[V.length - 1]) { let bv = -1; for (let k = t; k < Math.min(N, t + p); k++) if (Math.abs(x[k]) > bv) { bv = Math.abs(x[k]); c = k; } }
      else {
        const prev = M[M.length - 1], r = Math.max(2, Math.round(p * .16)), h = Math.round(p * .5), g = prev + Math.round(p); let bv = -1e9; c = g;
        if (g + r + h < N && prev - h >= 0) for (let k = g - r; k <= g + r; k++) { let s = 0, e = 1e-9; for (let j = -h; j < h; j += 2) { const v = x[k + j]; s += x[prev + j] * v; e += v * v; } s /= Math.sqrt(e); if (s > bv) { bv = s; c = k; } }
      }
      M.push(c); P.push(p); V.push(1); t = c + Math.max(8, Math.round(p));
      // t is where the next mark is expected; keep its pitch lookup there
    }
    return { M, P, V };
  }
  /* Time-domain pitch-synchronous overlap-add. ratioAt(seconds) gives the pitch ratio. */
  function psola(x, sr, mk, ratioAt, formant) {
    const N = x.length, o = new Float32Array(N), nm = new Float32Array(N), { M, P, V } = mk; let i = 0, t = M[0] || 0;
    while (t < N && M.length) {
      while (i < M.length - 1 && Math.abs(M[i + 1] - t) <= Math.abs(M[i] - t)) i++;
      const p = P[i], a = M[i], q = Math.max(2, Math.round(p));
      if (!V[i] && Math.abs(a - t) < p) t = a;
      const c = Math.round(t), fm = V[i] ? formant : 1;
      for (let j = -q; j <= q; j++) {
        const k = c + j; if (k < 0 || k >= N) continue;
        const w = .5 + .5 * Math.cos(Math.PI * j / q), s = a + j * fm, si = Math.floor(s), fr = s - si;
        o[k] += w * ((x[si] || 0) * (1 - fr) + (x[si + 1] || 0) * fr); nm[k] += w;
      }
      t += V[i] ? Math.max(4, p / ratioAt(a / sr)) : p;
    }
    for (let k = 0; k < N; k++) o[k] /= Math.max(nm[k], .6);
    return o;
  }
  /* opts: amount 0-1, speed ms, pcs, shift, formant (semitones), harm [scale steps], vib 0-1. edits: {noteIndex: midi} */
  function curve(an, o, edits, harm) {
    const f = an.f0, n = f.length, c = new Float32Array(n), tau = (o.speed || 0) / 1000, k = tau > 0 ? 1 - Math.exp(-HOP / tau) : 1;
    let cur = 0, last = -9;
    an.notes.forEach((nt, ix) => {
      const a = Math.round(nt.a / HOP), b = Math.min(n, Math.round(nt.b / HOP)), man = edits && edits[ix] != null, base = man ? edits[ix] : snap(nt.m, o.pcs), mv = man ? base - nt.m : 0;
      const tg = harm ? step(base, harm, o.pcs) - base : 0;
      if (a - last > 6) cur = tau > .001 ? 0 : cur;
      for (let i = a; i < b; i++) {
        const src = f[i] || nt.m, vib = o.vib ? o.vib * .45 * Math.sin(2 * Math.PI * 5.6 * (i - a) * HOP) * Math.min(1, Math.max(0, (i - a) * HOP - .18) * 4) : 0;
        const e = base - (src + mv); cur += (e - cur) * k;
        c[i] = mv + (harm ? 1 : (o.amount ?? 1)) * cur + tg + (o.shift || 0) + vib;
      }
      last = b;
    });
    for (let i = 1; i < n; i++) if (!f[i] && !c[i]) c[i] = c[i - 1];
    return c;
  }
  function retune(x, sr, an, o, edits) {
    const mk = marks(x, sr, an), fm = 2 ** ((o.formant || 0) / 12);
    const run = h => { const c = curve(an, o, edits, h); return psola(x, sr, mk, t => 2 ** ((c[Math.min(c.length - 1, Math.round(t / HOP))] || 0) / 12), fm); };
    const lead = run(0), H = (o.harm || []).slice(0, 4);
    if (!H.length) return [lead];
    const L = Float32Array.from(lead), R = Float32Array.from(lead), g = (o.harmVol ?? .5);
    H.forEach((h, i) => { const y = run(h), pan = i % 2 ? .85 : .15, dl = Math.round(sr * (.011 + .007 * i)); for (let k = dl; k < x.length; k++) { L[k] += y[k - dl] * g * (1 - pan); R[k] += y[k - dl] * g * pan; } });
    return [L, R];
  }
  /* Which key do these sung notes fit best? (Krumhansl profiles) */
  function findKey(an) {
    const h = new Float32Array(12); an.notes.forEach(n => { h[((Math.round(n.m) % 12) + 12) % 12] += n.b - n.a; });
    const mj = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88], mn = [6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17];
    let best = null;
    for (const [scale, p] of [['major', mj], ['minor', mn]]) for (let k = 0; k < 12; k++) {
      const ma = h.reduce((a, b) => a + b) / 12, mb = p.reduce((a, b) => a + b) / 12; let s = 0, u = 1e-9, v = 1e-9;
      for (let i = 0; i < 12; i++) { const a = h[(i + k) % 12] - ma, b = p[i] - mb; s += a * b; u += a * a; v += b * b; }
      const r = s / Math.sqrt(u * v); if (!best || r > best.r) best = { key: k, scale, r };
    }
    return best;
  }

  /* Real-time version: pitch detector + one-cycle-jump delay line. About 10 ms behind the input. */
  class LiveTuner {
    constructor(sr) {
      this.sr = sr; this.D = Math.max(1, Math.floor(sr / 11000)); this.ds = sr / this.D;
      this.N = 16384; this.b = new Float32Array(this.N); this.w = 0;
      this.dN = 1024; this.db = new Float32Array(this.dN); this.dw = 0; this.acc = 0; this.ac = 0;
      this.W = Math.round(this.ds * .02); this.hi = Math.round(this.ds / 75); this.lo = Math.floor(this.ds / 900); this.d = new Float32Array(this.hi + 2); this.tmp = new Float32Array(this.W + this.hi + 4);
      this.per = 0; this.midi = 0; this.out = 0; this.cur = 0; this.target = 0; this.ratio = 1; this.delay = 512; this.old = 0; this.xf = 0; this.XF = 160; this.cnt = 0;
      this.o = { on: true, amount: 1, speed: 0, pcs: [], shift: 0 };
    }
    set(o) { Object.assign(this.o, o); }
    detect() {
      const n = this.W + this.hi + 2; let e = 0;
      for (let i = 0; i < n; i++) { const v = this.db[(this.dw - n + i + this.dN) % this.dN]; this.tmp[i] = v; e += v * v; }
      if (Math.sqrt(e / n) < .004) { this.per = 0; this.midi = 0; return; }
      const [t, v] = yin(this.tmp, 0, this.W, this.lo, this.hi, this.d);
      if (t < 0 || v > .3) { this.per = 0; this.midi = 0; return; }
      const lag = t + parab(this.d[t - 1], this.d[t], this.d[t + 1]); this.per = lag * this.D; this.midi = hz2m(this.ds / lag);
    }
    rd(dl) { const p = this.w - dl, i = Math.floor(p), f = p - i, m = this.N - 1; return this.b[i & m] * (1 - f) + this.b[(i + 1) & m] * f; }
    process(inp, out) {
      const o = this.o, tau = o.speed / 1000;
      for (let i = 0; i < inp.length; i++) {
        const s = inp[i]; this.b[this.w & (this.N - 1)] = s; this.w++;
        this.acc += s; if (++this.ac >= this.D) { this.db[this.dw] = this.acc / this.D; this.dw = (this.dw + 1) % this.dN; this.acc = 0; this.ac = 0; }
        if (++this.cnt >= 384) {
          this.cnt = 0; this.detect();
          if (this.midi) {
            let tg = snap(this.midi, o.pcs); if (this.target && Math.abs(this.midi - this.target) < .62 && (!o.pcs.length || o.pcs.includes(this.target % 12))) tg = this.target; this.target = tg;
            const e = tg - this.midi, k = tau > 0 ? 1 - Math.exp(-384 / this.sr / tau) : 1; this.cur += (e - this.cur) * k; this.ratio = 2 ** ((this.cur * o.amount + (o.shift || 0)) / 12);
          } else { this.ratio = 2 ** ((o.shift || 0) / 12); this.cur = 0; this.target = 0; }
        }
        if (!o.on) { out[i] = s; continue; }
        this.delay += 1 - this.ratio; let y;
        const p = this.per || 220;
        if (this.xf > 0) { this.old += 1 - this.ratio; const g = this.xf / this.XF; y = this.rd(Math.max(1, this.old)) * g + this.rd(this.delay) * (1 - g); this.xf--; }
        else {
          y = this.rd(this.delay);
          const mn = this.XF * 1.1 + 4, mx = mn + Math.max(p * 1.25, 260); let j = 0;
          if (this.delay < mn) j = p; else if (this.delay > mx) j = -p * Math.max(1, Math.floor((this.delay - mn) / p));
          if (j && this.delay + j > 2) { this.old = this.delay; this.delay += j; this.xf = this.XF; }
        }
        out[i] = y;
      }
    }
  }

  /* A little synthetic singer, deliberately out of tune, so the tuner has something to chew on. */
  function demoVoice(sr, notes, rnd) {
    const len = Math.max(...notes.map(n => n.t + n.d)) + .4, N = Math.floor(len * sr), x = new Float32Array(N), src = new Float32Array(N);
    const F = { a: [[800, 1], [1150, .55], [2900, .16], [3900, .07]], o: [[450, 1], [800, .4], [2830, .08], [3800, .05]], e: [[400, 1], [1900, .35], [2650, .2], [3700, .06]], i: [[320, 1], [2200, .28], [2950, .2], [3700, .08]], u: [[325, 1], [700, .28], [2700, .05], [3800, .03]] };
    let ph = 0, last = 0;
    for (const n of notes) {
      const a = Math.floor(n.t * sr), m = Math.floor(n.d * sr), off = (rnd() - .5) * 1.0, drift = (rnd() - .5) * .5, from = last || n.m - 1.5;
      for (let i = 0; i < m && a + i < N; i++) {
        const t = i / sr, u = i / m, p = n.m + off + drift * u + (from - n.m) * Math.exp(-t * 28) * .8 + .22 * Math.sin(2 * Math.PI * 5.4 * t) * Math.min(1, Math.max(0, t - .2) * 3);
        ph += m2hz(p) / sr; ph -= Math.floor(ph);
        const g = ph < .6 ? .5 - .5 * Math.cos(Math.PI * ph / .6) : Math.max(0, 1 - (ph - .6) / .08);
        const env = Math.min(1, t / .035) * Math.min(1, (m - i) / sr / .06) * (.75 + .25 * Math.sin(Math.PI * u));
        src[a + i] = (g + (rnd() - .5) * .05) * env;
      }
      last = n.m + off;
    }
    for (let i = N - 1; i > 0; i--) src[i] -= src[i - 1];
    for (const n of notes) {
      const a = Math.floor(n.t * sr), b = Math.min(N, a + Math.floor((n.d + .05) * sr));
      for (const [f, g] of F[n.v || 'a']) { const w = 2 * Math.PI * f / sr, r = Math.exp(-Math.PI * (60 + f * .045) / sr), a1 = 2 * r * Math.cos(w), a2 = -r * r, k = (1 - r) * g; let y1 = 0, y2 = 0; for (let i = a; i < b; i++) { const y = src[i] * k + a1 * y1 + a2 * y2; y2 = y1; y1 = y; x[i] += y; } }
      { const e = Math.min(N, a + Math.floor((n.d + .02) * sr)); let q = 0; for (let i = a; i < e; i++) q = Math.max(q, Math.abs(x[i])); if (q) for (let i = a; i < e; i++) x[i] *= .7 / q; }
      if (n.c) { const c = Math.floor(.05 * sr); let l = 0; for (let i = 0; i < c; i++) { const w = rnd() - .5, h = w - l; l = w; if (a - c + i > 0) x[a - c + i] += h * .16 * Math.sin(Math.PI * i / c); } }
    }
    let pk = 0; for (let i = 0; i < N; i++) pk = Math.max(pk, Math.abs(x[i])); for (let i = 0; i < N; i++) x[i] *= .7 / pk;
    return x;
  }

  const Tune = { hz2m, m2hz, analyze, segment, snap, step, retune, curve, findKey, LiveTuner, demoVoice, HOP };

  if (typeof registerProcessor === 'function') {
    registerProcessor('voice-tuner', class extends AudioWorkletProcessor {
      constructor() {
        super(); this.t = new LiveTuner(sampleRate); this.rec = false; this.n = 0;
        this.port.onmessage = e => { if (e.data.set) this.t.set(e.data.set); if ('rec' in e.data) this.rec = e.data.rec; };
      }
      process(I, O) {
        const i = I[0][0], o = O[0][0]; if (!i) return true;
        this.t.process(i, o); for (let c = 1; c < O[0].length; c++) O[0][c].set(o);
        let pk = 0; for (let k = 0; k < i.length; k++) pk = Math.max(pk, Math.abs(i[k]));
        this.pk = Math.max(this.pk || 0, pk);
        if (this.rec) this.port.postMessage({ pcm: i.slice(), at: currentTime });
        if (++this.n % 16 === 0) { this.port.postMessage({ midi: this.t.midi, target: this.t.target, pk: this.pk }); this.pk = 0; }
        return true;
      }
    });
  } else if (typeof document === 'undefined' && typeof importScripts === 'function') {
    self.onmessage = e => {
      const { id, op, x, sr, an, opts, edits } = e.data;
      try {
        if (op === 'analyze') { const r = analyze(x, sr); self.postMessage({ id, r }); }
        else { const r = retune(x, sr, an, opts, edits); self.postMessage({ id, r }, r.map(c => c.buffer)); }
      } catch (err) { self.postMessage({ id, err: String(err && err.message || err) }); }
    };
  } else root.Tune = Tune;
  if (typeof module !== 'undefined') module.exports = Tune;
})(typeof globalThis !== 'undefined' ? globalThis : this);
