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

  const HOP = .01, mod12 = k => ((k % 12) + 12) % 12, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  /* Pitch track of a whole recording: f0 in midi (0 = no pitch), then notes. Every 10 ms frame offers a few possible periods and the
     smoothest path through all of them wins, so one odd frame cannot jump an octave. */
  function analyze(x, sr, onProgress) {
    const D = Math.max(1, Math.floor(sr / 11000)), ds = sr / D, b = decimate(x, D), W = Math.round(ds * .025), H = W >> 1, hi = Math.round(ds / 65), lo = Math.max(3, Math.floor(ds / 1100)), d = new Float32Array(hi + 2), C = 5;
    const n = Math.max(0, Math.floor(x.length / sr / HOP)), rms = new Float32Array(n), cl = new Float32Array(n * C), cc = new Float32Array(n * C).fill(9); let pk = 0;
    for (let i = 0; i < n; i++) { const c = Math.round(i * HOP * ds); let s = 0; for (let j = -H; j < H; j++) { const v = b[c + j] || 0; s += v * v; } rms[i] = Math.sqrt(s / W); pk = Math.max(pk, rms[i]); }
    const gate = Math.max(.0012, pk * .018);
    for (let i = 0; i < n; i++) {
      if (rms[i] < gate) continue; const c = Math.round(i * HOP * ds); if (c - H - hi < 0 || c + H + hi >= b.length) continue;
      let sum = 0; d[0] = 1; for (let t = 1; t <= hi + 1; t++) { let s = 0; const p = c - H - (t >> 1), q = p + t; for (let j = 0; j < W; j++) { const e = b[p + j] - b[q + j]; s += e * e; } sum += s; d[t] = sum > 0 ? s * t / sum : 1; } // both halves sit evenly around the frame, so the track is not late
      const l = []; for (let t = lo; t <= hi; t++) if (d[t] < .62 && d[t] <= d[t - 1] && d[t] < d[t + 1]) l.push([d[t] + .08 * Math.log2(t / lo), t]); l.sort((p, q) => p[0] - q[0]); for (let k = 0; k < C && k < l.length; k++) { cc[i * C + k] = l[k][0]; cl[i * C + k] = l[k][1]; }
      if (onProgress && i % 400 === 0) onProgress(i / n);
    }
    // best path: staying close is free, leaping costs, and so does going in and out of voice
    const S = C + 1, bk = new Int8Array(n * S), f = new Float32Array(n); let home = 0; for (let round = 0; round < 2; round++) { // the second time round it knows where this voice usually sits, and a far-off octave has to be worth it
    let cost = new Float64Array(S).fill(0), nx = new Float64Array(S); f.fill(0);
    for (let i = 0; i < n; i++) {
      const quiet = rms[i] < gate ? 0 : .6 - .15 * Math.max(0, 1 - rms[i] / (pk * .12));
      for (let a = 0; a < S; a++) { let best = 1e9, at = 0; const La = a < C ? cl[i * C + a] : 0; if (a < C && cc[i * C + a] > 8) { nx[a] = 1e9; continue; }
        for (let p = 0; p < S; p++) { let t = cost[p]; if (t > 1e8) continue; if (a < C && p < C) { const o = 12 * Math.abs(Math.log2(La / cl[(i - 1) * C + p])); t += o < .35 ? 0 : Math.min(.55, .09 * o); } else if (a !== p && (a < C || p < C)) t += .1; if (t < best) { best = t; at = p; } }
        nx[a] = best + (a < C ? cc[i * C + a] + (home ? .035 * Math.max(0, 12 * Math.abs(Math.log2(La / home)) - 9) : 0) : quiet); bk[i * S + a] = at; }
      [cost, nx] = [nx, cost];
    }
    let st = 0; for (let a = 1; a < S; a++) if (cost[a] < cost[st]) st = a;
    for (let i = n - 1; i >= 0; i--) { if (st < C) f[i] = cl[i * C + st]; st = bk[i * S + st]; }
    const v = f.filter(t => t).sort(); home = v[v.length >> 1] || 0; }
    for (let i = 0; i < n; i++) { if (!f[i]) continue; // the exact period, measured at full rate
      const t = f[i], c = Math.round(i * HOP * sr), w = W * D, e = [], L0 = t * D - D; let bi = 0; if (c - w < 0 || c + w / 2 + t * D + D >= x.length) { f[i] = hz2m(ds / t); continue; }
      for (let k = 0; k <= 2 * D; k++) { const L = L0 + k, p = c - (w >> 1) - (L >> 1), q = p + L; let s = 0; for (let j = 0; j < w; j += 2) { const v = x[p + j] - x[q + j]; s += v * v; } e.push(s); if (s < e[bi]) bi = k; }
      let lag = L0 + bi; if (bi > 0 && bi < 2 * D) lag += parab(e[bi - 1], e[bi], e[bi + 1]); f[i] = hz2m(sr / lag); }
    for (let i = 1; i < n; i++) if (!f[i] && f[i - 1]) { let j = i; while (j < n && !f[j]) j++; if (j < n && j - i <= 3 && Math.abs(f[j] - f[i - 1]) < 1.5) for (let k = i; k < j; k++) f[k] = f[i - 1] + (f[j] - f[i - 1]) * (k - i + 1) / (j - i + 1); i = j; }
    for (let i = 0; i < n; i++) if (f[i]) { let j = i; while (j < n && f[j]) j++; if (j - i < 4) f.fill(0, i, j); i = j; }
    const g = Float32Array.from(f); for (let i = 1; i < n - 1; i++) if (f[i - 1] && f[i] && f[i + 1]) g[i] = Math.max(Math.min(f[i - 1], f[i]), Math.min(Math.max(f[i - 1], f[i]), f[i + 1]));
    return { v: 2, hop: HOP, f0: g, rms, notes: segment(g, rms) };
  }
  /* Notes out of a pitch track. Each stretch of voice is explained by as few steady notes as will do: vibrato, slides and scoops cost less than a new note. */
  function segment(f, rms) {
    const out = [], n = f.length;
    for (let i = 0; i < n; i++) {
      if (!f[i]) continue; let e = i, lo = 999, hi = 0; while (e < n && f[e]) { lo = Math.min(lo, f[e]); hi = Math.max(hi, f[e]); e++; }
      const L = e - i, b0 = Math.floor(lo * 2) - 1, S = Math.ceil(hi * 2) - b0 + 2, bk = new Int16Array(L * S); let c = new Float64Array(S), q = new Float64Array(S);
      for (let t = 0; t < L; t++) {
        const v = f[i + t], sl = t && t < L - 1 ? Math.abs(f[i + t + 1] - f[i + t - 1]) / 2 : 0, w = sl > .2 ? .35 : 1; let g = 0; for (let k = 1; k < S; k++) if (c[k] < c[g]) g = k; const any = c[g] + (t ? 4.5 : 0);
        for (let k = 0; k < S; k++) { let b = c[k], a = k; if (t) { if (any < b && Math.abs(g - k) > 2) { b = any; a = g; } for (const [o, p] of [[1, 15], [2, 5.5]]) { if (k >= o && c[k - o] + p < b) { b = c[k - o] + p; a = k - o; } if (k + o < S && c[k + o] + p < b) { b = c[k + o] + p; a = k + o; } } } const r = v - (k + b0) / 2; q[k] = b + w * Math.min(r * r, 2.5); bk[t * S + k] = a; }
        [c, q] = [q, c];
      }
      let k = 0; for (let j = 1; j < S; j++) if (c[j] < c[k]) k = j; const cut = [e]; for (let t = L - 1; t > 0; t--) { const p = bk[t * S + k]; if (p !== k) cut.push(i + t); k = p; } cut.push(i); cut.reverse();
      const l = []; for (let j = 1; j < cut.length; j++) l.push({ a: cut[j - 1], b: cut[j] });
      for (const z of l) z.m = centre(f, z.a, z.b);
      for (let j = 0; l.length > 1 && j < l.length; j++) { const z = l[j], p = l[j - 1], x = l[j + 1], len = z.b - z.a; let to = null; // slivers and near-repeats go to the neighbour they sound like
        if (len < 7) to = !p ? x : !x ? p : x.b - x.a < 7 ? p : Math.abs(p.m - z.m) < Math.abs(x.m - z.m) - .8 ? p : x; else if (p && Math.abs(p.m - z.m) < .6) to = p; if (!to) continue; to.a = Math.min(to.a, z.a); to.b = Math.max(to.b, z.b); to.m = centre(f, to.a, to.b); l.splice(j, 1); j = Math.max(-1, j - 2); }
      for (const z of l) out.push({ a: z.a * HOP, b: z.b * HOP, m: z.m }); i = e;
    }
    return out;
  }
  /* the pitch a note is heard at: its steady part counts, the slide in and the slide out do not */
  function centre(f, a, b) {
    const L = b - a, s = a + (L > 16 ? Math.min(8, L >> 2) : 0), e = b - (L > 24 ? 4 : 0), v = [], w = []; for (let i = s; i < e; i++) { const d = i > a && i < b - 1 ? Math.abs(f[i + 1] - f[i - 1]) / 2 : .3; v.push(f[i]); w.push(1 / (1 + (d / .12) ** 2)); }
    const o = v.map((_, i) => i).sort((p, q) => v[p] - v[q]); let t = w.reduce((p, q) => p + q, 0) / 2, m = v[o[0]]; for (const i of o) { t -= w[i]; if (t <= 0) { m = v[i]; break; } }
    let p = 0, q = 1e-9; v.forEach((u, i) => { if (Math.abs(u - m) < .9) { p += u * w[i]; q += w[i]; } }); return p / q;
  }
  /* nearest note allowed by a pitch-class list */
  function snap(m, pcs) {
    if (!pcs || !pcs.length) return Math.round(m);
    let best = Math.round(m), bd = 99;
    for (let k = Math.floor(m) - 3; k <= Math.ceil(m) + 3; k++) if (pcs.includes(((k % 12) + 12) % 12)) { const d = Math.abs(k - m); if (d < bd) { bd = d; best = k; } }
    return best;
  }
  function step(m, n, pcs) { let k = snap(m, pcs), s = Math.sign(n); for (let i = Math.abs(n); i > 0;) { k += s; if (!pcs.length || pcs.includes(((k % 12) + 12) % 12)) i--; } return k; }


  /* Which note each sung note should become. Not simply the nearest one: somebody who is a bit flat is flat all along, so the choice that keeps
     the shape of the melody beats one that bends a single note the other way. */
  const seen = new WeakMap();
  function targets(an, pcs) {
    const key = (pcs || []).join(), hit = seen.get(an); if (hit && hit.key === key) return hit.r; const N = an.notes, ok = k => !pcs || !pcs.length || pcs.includes(mod12(k)), back = []; let prev = null;
    N.forEach((q, i) => {
      const c = []; for (let k = Math.ceil(q.m - 2.6); k <= q.m + 2.6; k++) if (ok(k)) c.push(k); if (!c.length) c.push(snap(q.m, pcs)); const w = .35 + Math.min(1, (q.b - q.a) / .35), gap = i ? q.a - N[i - 1].b : 9, tie = .55 * Math.exp(-Math.max(0, gap) / .8);
      const cur = c.map(k => { const e = k - q.m; let b = 0, a = 0; if (prev) { b = 1e9; prev.forEach((p, j) => { const t = p.c + tie * Math.min(1.5, Math.abs(e - p.e)); if (t < b) { b = t; a = j; } }); } return { k, e, a, c: b + w * Math.abs(e) ** 1.4 }; }); back.push(cur); prev = cur;
    });
    const r = new Array(N.length); if (N.length) { let j = 0; prev.forEach((p, i) => { if (p.c < prev[j].c) j = i; }); for (let i = N.length - 1; i >= 0; i--) { r[i] = back[i][j].k; j = back[i][j].a; } }
    seen.set(an, { key, r }); return r;
  }
  /* Analysis pitch marks: one per period where there is pitch, every 5 ms elsewhere. They follow the wave from the loudest point of each
     stretch outwards, and sit between samples: a mark that is half a sample off is heard as roughness. */
  function marks(x, sr, an) {
    const N = x.length, f = an.f0, n = f.length, M = [], P = [], V = [], U = Math.round(sr * .005); let end = 0;
    const per = t => { const u = t / sr / HOP, i = clamp(Math.floor(u), 0, n - 1), a = f[i], b = f[Math.min(n - 1, i + 1)], r = u - i; return sr / m2hz(a && b ? a + (b - a) * clamp(r, 0, 1) : a || b || 60); };
    const plain = to => { while (end < to) { M.push(end); P.push(U); V.push(0); end += U; } };
    const walk = (c, dir, lim, out) => { for (let g = 0; ; g++) {
      const p = per(c + dir * per(c) * .5), h = Math.round(p * .55), r = Math.max(2, Math.ceil(p * .14)), c0 = Math.round(c), g0 = Math.round(c + dir * p); if (dir > 0 ? g0 > lim : g0 < lim) return; if (g0 - r - h < 1 || g0 + r + h >= N - 1 || c0 - h < 0 || c0 + h >= N) return;
      const s = []; let bi = 0; for (let k = -r; k <= r; k++) { let z = 0, e = 1e-9; for (let j = -h; j <= h; j += 2) { const v = x[g0 + k + j]; z += x[c0 + j] * v; e += v * v; } s.push(z / Math.sqrt(e) * (1 - .02 * Math.abs(k) / r)); if (s[s.length - 1] > s[bi]) bi = s.length - 1; }
      let k = bi - r; if (bi > 0 && bi < 2 * r) { const o = parab(s[bi - 1], s[bi], s[bi + 1]); k += clamp(o, -.5, .5); } const nc = g0 + k + (c - c0); out.push(nc); if (dir > 0 ? nc <= c : nc >= c) return; c = nc; } };
    for (let i = 0; i < n; i++) {
      if (!f[i]) continue; let e = i; while (e < n && f[e]) e++; const a = Math.max(end, Math.round((i - .5) * HOP * sr)), b = Math.min(N, Math.round((e - .5) * HOP * sr)); let at = i; for (let k = i; k < e; k++) if (an.rms[k] > an.rms[at]) at = k;
      const t0 = clamp(Math.round(at * HOP * sr), a, b - 1), p0 = Math.round(per(t0)); let c = t0, bv = -1, E = 0; const q = Math.max(2, Math.round(sr * .0006)); for (let k = Math.max(q, t0 - (p0 >> 1)); k < Math.min(N - q, t0 + (p0 >> 1)); k++) { E = 0; for (let j = -q; j <= q; j++) E += x[k + j] * x[k + j]; if (E > bv) { bv = E; c = k; } }
      const L = [], R = []; walk(c, -1, a, L); walk(c, 1, b, R); const all = [...L.reverse(), c, ...R]; while (all.length && all[0] < end) all.shift(); if (all.length) { plain(Math.round(all[0] - per(all[0]) * .6)); for (const m of all) { M.push(m); P.push(per(m)); V.push(1); } end = Math.round(all[all.length - 1] + per(all[all.length - 1])); } i = e;
    }
    plain(N); return { M, P, V };
  }
  /* reading between samples: 8-point windowed sinc, 512 positions */
  const TAB = (() => { const t = new Float32Array(513 * 8); for (let p = 0; p <= 512; p++) { let s = 0; for (let k = 0; k < 8; k++) { const u = k - 3 - p / 512, v = (u ? Math.sin(Math.PI * u) / (Math.PI * u) : 1) * (Math.abs(u) < 4 ? .5 + .5 * Math.cos(Math.PI * u / 4) : 0); t[p * 8 + k] = v; s += v; } for (let k = 0; k < 8; k++) t[p * 8 + k] /= s; } return t; })();
  /* Time-domain pitch-synchronous overlap-add. ratioAt(seconds) gives the pitch ratio. */
  function psola(x, sr, mk, ratioAt, formant) {
    const N = x.length, o = new Float32Array(N), nm = new Float32Array(N), { M, P, V } = mk; let i = 0, t = M[0] || 0, was = -1;
    while (t < N && M.length) {
      while (i < M.length - 1 && Math.abs(M[i + 1] - t) <= Math.abs(M[i] - t)) i++;
      const p = P[i], a = M[i], r = V[i] ? ratioAt(a / sr) : 1; if (i !== was && Math.abs(a - t) < p * 1.5 && (!V[i] || r === 1 || i && !V[i - 1])) { t = a; was = i; } // in step with the recording whenever nothing has to move
      const fm = V[i] ? formant : 1, k1 = Math.min(N - 1, Math.floor(t + p)), cs = Math.PI / p;
      for (let k = Math.max(0, Math.ceil(t - p)); k <= k1; k++) {
        const u = k - t, w = .5 + .5 * Math.cos(cs * u), s = a + u * fm, si = Math.floor(s), q = Math.round((s - si) * 512) * 8; let v = 0;
        if (q === 0) v = x[si] || 0; else if (si > 2 && si < N - 5) v = x[si - 3] * TAB[q] + x[si - 2] * TAB[q + 1] + x[si - 1] * TAB[q + 2] + x[si] * TAB[q + 3] + x[si + 1] * TAB[q + 4] + x[si + 2] * TAB[q + 5] + x[si + 3] * TAB[q + 6] + x[si + 4] * TAB[q + 7];
        o[k] += w * v; nm[k] += w;
      }
      t += V[i] ? Math.max(4, p / r) : p;
    }
    for (let k = 0; k < N; k++) o[k] /= Math.max(nm[k], .55);
    return o;
  }
  /* How far to move the voice at every moment, in semitones.
     opts: amount 0-1, speed ms, keep 0-1 (own vibrato), pcs, shift, formant (semitones), harm [scale steps], vib 0-1. edits: {noteIndex: midi} */
  function curve(an, o, edits, harm) {
    const f = an.f0, n = f.length, c = new Float32Array(n), tau = (o.speed || 0) / 1000, k = tau > 0 ? 1 - Math.exp(-HOP / tau) : 1, A = harm ? 1 : o.amount ?? 1, keep = o.keep || 0, T = targets(an, o.pcs), cut = new Uint8Array(n); let cur = 0, last = -9;
    an.notes.forEach((nt, ix) => {
      const a = Math.round(nt.a / HOP), b = Math.min(n, Math.round(nt.b / HOP)), L = b - a, man = edits && edits[ix] != null, base = man ? edits[ix] : T[ix], D = (base - nt.m) * (man ? 1 : A), tg = harm ? step(base, harm, o.pcs) - base : 0;
      const r = new Float32Array(L); for (let i = 0; i < L; i++) r[i] = f[a + i] ? f[a + i] - nt.m : i ? r[i - 1] : 0;
      let slow = null; if (keep && L > 20) { slow = r; for (let z = 0; z < 2; z++) { const q = new Float32Array(L), S = new Float64Array(L + 1); for (let i = 0; i < L; i++) S[i + 1] = S[i] + slow[i]; for (let i = 0; i < L; i++) { const h = Math.min(9, i, L - 1 - i); q[i] = (S[i + h + 1] - S[i - h]) / (2 * h + 1); } slow = q; } } // what is left after this is the singer's own vibrato
      if (a - last > 6) cur = 0; cut[a] = 1;
      for (let i = 0; i < L; i++) {
        const t = i * HOP, own = slow ? keep * clamp(r[i] - slow[i], -1, 1) * clamp((t - .1) * 8, 0, 1) : 0, vib = o.vib ? o.vib * .45 * Math.sin(2 * Math.PI * 5.5 * t) * clamp((t - .18) * 4, 0, 1) : 0;
        cur += (own - r[i] - cur) * k; c[a + i] = D + A * cur + tg + (o.shift || 0) + vib;
      }
      last = b;
    });
    for (let i = 1; i < n; i++) if (!f[i] && !c[i]) c[i] = c[i - 1];
    const g = Math.min(4, Math.round(tau * 50)); if (g) { const q = Float32Array.from(c); for (let i = g; i < n - g; i++) { if (!f[i - g] || !f[i + g]) continue; let s = 0; for (let j = -g; j <= g; j++) s += q[i + j]; c[i] = s / (2 * g + 1); } } // softer settings glide from note to note
    c.cut = cut; return c;
  }
  /* Takes steady background noise (a fan, hiss, a room) out from around a voice. amt 0-1 */
  function clean(x, sr, amt) {
    const F = root.FFT || (typeof require === 'function' && require('./fft.js')); if (!F || !amt || x.length < 8192) return x; const n = 2048, h = 512, B = n / 2 + 1, w = new Float64Array(n), T = Math.ceil(x.length / h) + 3, lv = new Float32Array(T); for (let i = 0; i < n; i++) w[i] = Math.sin(Math.PI * (i + .5) / n);
    for (let t = 0; t < T; t++) { let s = 0; for (let i = 0; i < n; i += 4) { const v = x[(t - 3) * h + i] || 0; s += v * v; } lv[t] = Math.sqrt(s * 4 / n); }
    const re = new Float64Array(n), im = new Float64Array(n), go = t => { for (let i = 0; i < n; i++) { re[i] = (x[(t - 3) * h + i] || 0) * w[i]; im[i] = 0; } F.fft(re, im); };
    const qs = [...lv.keys()].filter(t => t > 3 && t < T - 4 && lv[t] > 1e-5).sort((a, b) => lv[a] - lv[b]).slice(0, Math.max(6, Math.min(120, Math.floor(T * .035)))); if (qs.length < 6) return x; const nz = new Float64Array(B); for (const t of qs) { go(t); for (let k = 0; k < B; k++) nz[k] += re[k] * re[k] + im[k] * im[k]; } for (let k = 0; k < B; k++) nz[k] /= qs.length;
    const loud = Float32Array.from(lv).sort()[Math.floor(T * .9)], q0 = lv[qs[qs.length >> 1]]; if (q0 > loud * .25) return x; // never quiet: nothing to learn the noise from
    const out = new Float32Array(x.length), fl = 10 ** (-26 * amt / 20), B2 = new Float64Array(B), q = new Float64Array(B), over = 1.2 + amt, old = new Float64Array(B), all = nz.reduce((a, b) => a + b, 0) + 1e-15; let door = fl; // B2: last frame's cleaned power, so a bin that was voice a moment ago is trusted to still be voice
    for (let t = 0; t < T; t++) {
      go(t); let sum = 0; for (let k = 0; k < B; k++) sum += re[k] * re[k] + im[k] * im[k]; const open = clamp((sum / all - 1.6) / 1.6, fl, 1); door += (open - door) * (open > door ? .9 : .25);
      for (let k = 0; k < B; k++) { const e = re[k] * re[k] + im[k] * im[k], z = over * nz[k] + 1e-15, snr = .9 * B2[k] / z + .1 * Math.max(0, e / z - 1) * 3, now = Math.max(0, e / z - 1), p = Math.max(snr, now > 4 ? now : 0); q[k] = p / (1 + p); B2[k] = q[k] * q[k] * e; }
      for (let k = 0; k < B; k++) { const s = Math.max(q[k], ((q[k - 1] || 0) + q[k] + (q[k + 1] || 0)) / 3, old[k] * .45); old[k] = s; const g = Math.max(fl, (fl + (1 - fl) * s) * door); re[k] *= g; im[k] *= g; if (k && k < n / 2) { re[n - k] = re[k]; im[n - k] = -im[k]; } }
      F.fft(re, im, true); for (let i = 0; i < n; i++) { const p = (t - 3) * h + i; if (p >= 0 && p < out.length) out[p] += re[i] / n * w[i] * .5; }
    }
    return out;
  }
  /* Note moves made before notes were found this way were numbered differently: find each one's note again by its time. */
  function renumber(an, edits) {
    const f = an.f0, L = [], n = f.length; let a = -1, away = 0, buf = []; const close = e => { if (a >= 0 && e - a >= 5) L.push({ a: a * HOP, b: e * HOP }); a = -1; buf = []; away = 0; };
    for (let i = 0; i < n; i++) { if (!f[i]) { if (a >= 0 && f[i + 1] && Math.abs(f[i + 1] - buf[buf.length - 1]) < 1) continue; close(i); continue; } if (a < 0) { a = i; buf = [f[i]]; continue; } const s = buf.slice(-40).sort((p, q) => p - q), m = s[s.length >> 1]; if (Math.abs(f[i] - m) > .65 && buf.length > 6) { if (++away >= 6) { const st = i - away + 1; close(st); a = st; buf = Array.from(f.subarray(st, i + 1)).filter(v => v); } } else { away = 0; buf.push(f[i]); } } close(n);
    for (let i = 0; i < L.length; i++) { const q = L[i], x = L[i + 1], p = L[i - 1]; if (q.b - q.a > .11) continue; if (x && x.a - q.b < .025 && x.b - x.a > q.b - q.a) { x.a = q.a; L.splice(i--, 1); } else if (p && q.a - p.b < .025) { p.b = q.b; L.splice(i--, 1); } }
    const out = {}; for (const k in edits) { const q = L[k]; if (!q) continue; let at = -1, bv = .03; an.notes.forEach((z, i) => { const v = Math.min(q.b, z.b) - Math.max(q.a, z.a); if (v > bv) { bv = v; at = i; } }); if (at >= 0) out[at] = edits[k]; } return out;
  }
  function retune(x, sr, an, o, edits) {
    if (o.clean) x = clean(x, sr, o.clean);
    const mk = marks(x, sr, an), run = (h, v = 0) => { const c = curve(an, o, edits, h), at = t => { const u = t / HOP, i = clamp(Math.floor(u), 0, c.length - 1), a = c[i] || 0, b = c[i + 1] ?? a, r = !c.cut[i + 1] ? u - i : u - i < .5 ? 0 : 1; const s = a + (b - a) * clamp(r, 0, 1) + (v ? .07 * Math.sin(t * (2.1 + v * .7) + v * 2) : 0); return s ? 2 ** (s / 12) : 1; }; return psola(x, sr, mk, at, 2 ** (((o.formant || 0) + (v ? (v % 2 ? -.5 : .4) : 0)) / 12)); }; // backing voices wander a little and sound like somebody else, or they melt into the lead
    const lead = run(0), H = (o.harm || []).slice(0, 4);
    if (!H.length) return [lead];
    const L = Float32Array.from(lead), R = Float32Array.from(lead), g = (o.harmVol ?? .5);
    H.forEach((h, i) => { const y = run(h, i + 1), pan = i % 2 ? .85 : .15, dl = Math.round(sr * (.011 + .007 * i)); for (let k = dl; k < x.length; k++) { L[k] += y[k - dl] * g * (1 - pan); R[k] += y[k - dl] * g * pan; } });
    return [L, R];
  }
  /* Which key do these sung notes fit best? (Krumhansl profiles) */
  function findKey(an) {
    const h = new Float32Array(12); let u0 = 0, v0 = 0; an.notes.forEach(n => { const w = n.b - n.a; u0 += w * Math.cos(2 * Math.PI * n.m); v0 += w * Math.sin(2 * Math.PI * n.m); }); const off = Math.atan2(v0, u0) / (2 * Math.PI); an.notes.forEach(n => { h[mod12(Math.round(n.m - off))] += n.b - n.a; }); // somebody a quarter tone flat is flat on every note
    const mj = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88], mn = [6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17];
    let best = null;
    for (const [scale, p] of [['major', mj], ['minor', mn]]) for (let k = 0; k < 12; k++) {
      const ma = h.reduce((a, b) => a + b) / 12, mb = p.reduce((a, b) => a + b) / 12; let s = 0, u = 1e-9, v = 1e-9;
      for (let i = 0; i < 12; i++) { const a = h[(i + k) % 12] - ma, b = p[i] - mb; s += a * b; u += a * a; v += b * b; }
      const r = s / Math.sqrt(u * v); if (!best || r > best.r) best = { key: k, scale, r };
    }
    return best;
  }

  /* Real-time version: pitch detector + delay line that skips or repeats whole cycles. About 10 ms behind the input. */
  class LiveTuner {
    constructor(sr) {
      this.sr = sr; this.D = Math.max(1, Math.floor(sr / 11000)); this.ds = sr / this.D;
      this.N = 16384; this.b = new Float32Array(this.N); this.w = 0;
      this.dN = 1024; this.db = new Float32Array(this.dN); this.dw = 0; this.acc = 0; this.ac = 0;
      this.W = Math.round(this.ds * .014); this.hi = Math.round(this.ds / 75); this.lo = Math.floor(this.ds / 1000); this.d = new Float32Array(this.hi + 2); this.tmp = new Float32Array(this.W + this.hi + 4);
      this.per = 0; this.midi = 0; this.target = 0; this.cur = 0; this.lean = 0; this.var = .01; this.slow = 0; this.held = 0; this.lost = 0; this.raw = 0; this.ratio = 1; this.goal = 1; this.delay = 512; this.old = 0; this.xf = 0; this.XF = 160; this.cnt = 0;
      this.o = { on: true, amount: 1, speed: 0, keep: 0, pcs: [], shift: 0 };
    }
    set(o) { Object.assign(this.o, o); }
    detect() {
      const n = this.W + this.hi + 2, d = this.d; let e = 0;
      for (let i = 0; i < n; i++) { const v = this.db[(this.dw - 1 - i + this.dN) % this.dN]; this.tmp[i] = v; e += v * v; } // newest first: the reading has to be about now, not about 20 ms ago
      let m = 0, lag = 0; if (Math.sqrt(e / n) >= .003) {
        yin(this.tmp, 0, this.W, this.hi, this.hi, d); let bv = .42, bt = 0; const pv = this.raw ? this.ds / m2hz(this.raw) : 0;
        for (let t = this.lo; t < this.hi; t++) if (d[t] < .42 && d[t] <= d[t - 1] && d[t] < d[t + 1]) { const v = d[t] + .07 * Math.log2(t / this.lo) + (pv ? .16 * Math.min(1, 2 * Math.abs(Math.log2(t / pv))) : 0); if (v < bv + .2 && (!bt || v < bv)) { bv = v; bt = t; } } // staying near the last pitch beats an octave leap
        if (bt) { lag = bt + parab(d[bt - 1], d[bt], d[bt + 1]); m = hz2m(this.ds / lag); } }
      if (!m) { if (++this.lost > 3) { this.raw = 0; this.per = 0; this.midi = 0; } return; } // a few missed looks in a row, not one, end a note
      if (this.raw && Math.abs(m - this.raw) > 5 && this.lost++ < 2) return; this.lost = 0; this.raw = m; this.per = lag * this.D; this.midi = m;
    }
    aim(H) {
      const o = this.o, tau = o.speed / 1000, ok = k => !o.pcs.length || o.pcs.includes(mod12(k)); if (!this.midi) { this.goal = 2 ** ((o.shift || 0) / 12); this.cur = 0; this.target = 0; this.held = 0; return; }
      const m = this.midi, lean = clamp(this.lean * this.lean * this.lean / (this.var + 1e-4), -.4, .4), near = snap(m + lean, o.pcs); // lean: how far this singer is off, as far as it is always the same way
      if (!this.target || !ok(this.target) || near !== this.target && Math.abs(m + lean - this.target) > .64) { this.target = near; this.held = 0; this.slow = m; }
      this.held += H; const a = H / this.sr; this.slow += (m - this.slow) * (1 - Math.exp(-a / .09)); if (this.held > this.sr * .12) { const q = this.target - this.slow, z = 1 - Math.exp(-a / .7); this.lean += (q - this.lean) * z; this.var += (q * q - this.var) * z; }
      const own = o.keep ? o.keep * clamp(m - this.slow, -1, 1) * clamp((this.held / this.sr - .12) * 8, 0, 1) : 0, e = this.target - m + own; this.cur += (e - this.cur) * (tau > 0 ? 1 - Math.exp(-a / tau) : 1); this.goal = 2 ** ((this.cur * o.amount + (o.shift || 0)) / 12);
    }
    rd(dl) { const p = this.w - dl, i = Math.floor(p), f = p - i, m = this.N - 1, b = this.b, a = b[i - 1 & m], c = b[i & m], d = b[i + 1 & m], e = b[i + 2 & m]; return c + .5 * f * (d - a + f * (2 * a - 5 * c + 4 * d - e + f * (3 * (c - d) + e - a))); }
    /* the jump that lines the wave up best with itself, close to `j` */
    fit(j) { const r = Math.max(2, Math.round(this.per * .1)), L = Math.round(clamp(this.per, 60, 400)), m = this.N - 1, b = this.b, p = Math.floor(this.w - this.delay), lo = Math.ceil(4 - this.delay); let bv = -1e9, at = j; for (let k = -r; k <= r; k++) { const q = Math.round(j) + k; if (q < lo) continue; let s = 0, e = 1e-9; for (let i = 0; i < L; i += 3) { const v = b[p - q - i & m]; s += v * b[p - i & m]; e += v * v; } s /= Math.sqrt(e); if (s > bv) { bv = s; at = q; } } return at; }
    process(inp, out) {
      const o = this.o, H = 192;
      for (let i = 0; i < inp.length; i++) {
        const s = inp[i]; this.b[this.w & (this.N - 1)] = s; this.w++;
        this.acc += s; if (++this.ac >= this.D) { this.db[this.dw] = this.acc / this.D; this.dw = (this.dw + 1) % this.dN; this.acc = 0; this.ac = 0; }
        if (++this.cnt >= H) { this.cnt = 0; this.detect(); this.aim(H); }
        if (!o.on) { out[i] = s; continue; }
        this.ratio += (this.goal - this.ratio) * .015; this.delay += 1 - this.ratio; let y; const p = this.per || 220;
        if (this.xf > 0) { this.old += 1 - this.ratio; const g = .5 - .5 * Math.cos(Math.PI * this.xf / this.XF); y = this.rd(Math.max(3, this.old)) * g + this.rd(this.delay) * (1 - g); this.xf--; }
        else {
          y = this.rd(this.delay); const mn = 264, mx = mn + Math.max(p * 1.25, 260); let j = 0;
          if (this.delay < mn) j = p; else if (this.delay > mx) j = -p * Math.max(1, Math.floor((this.delay - mn) / p));
          if (j) { if (this.per) j = this.fit(j); this.old = this.delay; this.delay = Math.max(3, this.delay + j); this.XF = clamp(Math.round(p * .6), 90, 170); this.xf = this.XF; }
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

  const Tune = { hz2m, m2hz, analyze, segment, snap, step, targets, renumber, retune, clean, curve, findKey, LiveTuner, demoVoice, HOP };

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
    try { importScripts('fft.js'); } catch { } // only for taking noise out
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
