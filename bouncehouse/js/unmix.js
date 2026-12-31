/* Turns separated parts of a song into something editable: tempo and bar lines, drum hits, notes, key, sections, and the closest instruments.
   No page or audio-context code in here, so it runs in a worker (js/split-worker.js) and in tests (tests/split.test.js). */
(function (root) {
  'use strict';
  const { rows } = root.FFT || require('./fft.js'), SR = 44100, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const STEMS = ['drums', 'bass', 'other', 'vocals', 'guitar', 'piano'];
  const pct = (a, q) => { const b = Float32Array.from(a).sort(); return b.length ? b[clamp(Math.floor(q * (b.length - 1)), 0, b.length - 1)] : 0; }, med = a => pct(a, .5), sum = a => { let s = 0; for (const v of a) s += v; return s; };
  const unit = x => x instanceof Int16Array ? 1 / 32767 : 1; // parts may come as 16-bit samples, to save memory
  const rms = (x, a = 0, b = x.length) => { let s = 0; a = Math.max(0, a | 0); b = Math.min(x.length, b | 0); for (let i = a; i < b; i++) s += x[i] * x[i]; return Math.sqrt(s / Math.max(1, b - a)) * unit(x); };

  /* rise in level inside each frequency band, one value per frame */
  function flux(S, bands, sr, n) {
    const o = bands.map(([lo, hi]) => { const a = Math.max(1, Math.round(lo * n / sr)); return { a, b: Math.min(S.B, Math.max(a + 1, Math.round(hi * n / sr))), r: new Float32Array(S.F), l: new Float32Array(S.F) }; });
    for (let f = 0; f < S.F; f++) { const x = S.row(f), y = f > 1 ? S.row(f - 2) : null; for (const q of o) { let r = 0, l = 0; for (let k = q.a; k < q.b; k++) { const v = x[k], p = y ? y[k] : 0; l += v * v; if (v > p) r += v - p; } q.r[f] = r / Math.sqrt(q.b - q.a); q.l[f] = Math.sqrt(l / (q.b - q.a)); } } return o;
  }
  const peaksOf = (x, thr, gap) => { const o = []; for (let i = 1; i < x.length - 1; i++) if (x[i] >= thr && x[i] >= x[i - 1] && x[i] > x[i + 1]) { const l = o[o.length - 1]; if (l != null && i - l < gap) { if (x[i] > x[l]) o[o.length - 1] = i; } else o.push(i); } return o; };

  /* move a rough onset time onto the moment the sound really starts */
  const attack = (x, t, back = .03, crisp) => { // crisp: listen to the clicky part only
    const W = 44, n = Math.round((back + .032) * 1000), a = Math.floor((t - back) * SR), e = new Float32Array(n + 3), u = unit(x); for (let k = 0; k < n + 3; k++) for (let i = Math.max(0, a + k * W); i < a + (k + 1) * W; i++) e[k] = Math.max(e[k], Math.abs(crisp ? i > 1 && i < x.length ? Math.fround(x[i] - 2 * x[i - 1] + x[i - 2]) : 0 : x[i] || 0) * u);
    let pk = 0, pj = 0; for (let k = 0; k < n; k++) if (e[k] > pk * 1.15) { pk = e[k]; pj = k; } if (pk < 1e-3) return t; let lo = 1e9, lj = 0; for (let k = 0; k <= pj; k++) { const v = Math.max(e[k], e[k + 1], e[k + 2]); if (v <= lo * 1.05) { lo = Math.min(lo, v); lj = k; } } if (lo > pk * .7) return t;
    for (let k = lj; k <= pj; k++) if (e[k] > lo + .22 * (pk - lo)) return Math.max(0, (a + k * W) / SR); return t;
  };

  /* ---- drums: which piece was hit, when and how hard ----
     Each hit is described by how much 13 frequency bands jump. Kicks live under 200 Hz, snares add a body near 200-300 Hz plus noise,
     claps are noise around 1-2 kHz with no body, rims are one narrow band there, and hats only exist high up. */
  const HOP = 256, FT = HOP / SR, EDGE = [40, 80, 120, 200, 320, 500, 800, 1300, 2000, 3200, 5000, 8000, 11000, 16000];
  function drumHits(x) {
    if (rms(x) < 1e-3) return []; const S2 = rows(x, 2048, HOP), hits = [], BN = EDGE.slice(0, 13).map((e, j) => { const p = Math.max(1, Math.round(e * 2048 / SR)); return [p, Math.max(p + 1, Math.round(EDGE[j + 1] * 2048 / SR))]; });
    const bands = flux(rows(x, 1024, HOP), [[40, 160], [180, 500], [900, 5000], [8000, 16000]], SR, 1024), top = f => { const p = peaksOf(f.r, 0, 9).map(i => f.r[i]).sort((a, b) => b - a); return p[Math.min(p.length - 1, Math.max(3, Math.floor(x.length / SR * .5)))] || 1; };
    const c = []; bands.forEach((f, j) => { const t = top(f); for (const i of peaksOf(f.r, t * [.22, .3, .22, .12][j], j === 3 ? 7 : 11)) { let l = 0; for (let k = i - 5; k < i - 2; k++) l = Math.max(l, f.l[k] || 0); if (f.r[i] > l * [.45, .6, .5, .5][j]) c.push([i, f.r[i] / t, j]); } }); c.sort((a, b) => a[0] - b[0]);
    const ev = []; for (const q of c) { const l = ev[ev.length - 1]; if (l && q[0] - l.f <= 5) { l.b[q[2]] = Math.max(l.b[q[2]], q[1]); if (q[1] > l.s) { l.s = q[1]; l.f = Math.round((l.f + q[0]) / 2); } } else { const b = [0, 0, 0, 0]; b[q[2]] = q[1]; ev.push({ f: q[0], s: q[1], b }); } }
    for (const e of ev) { const hi = S2.row(Math.min(S2.F - 1, e.f + 3)), lo = S2.row(Math.max(0, e.f - 6)); e.v = BN.map(([a, b]) => { let s = 0; for (let k = a; k < b; k++) s += hi[k] ** 2 - lo[k] ** 2; return Math.sqrt(Math.max(0, s)); }); const v = e.v; e.lo = Math.max(v[0], v[1], v[2]); e.body = Math.max(0, Math.max(v[3], v[4] * .9) - .19 * e.lo); e.mid = (v[6] + v[7] + v[8]) / 3; e.hi = (v[11] + v[12]) / 2; }
    const T = k => { const a = ev.map(e => e[k]).sort((p, q) => q - p); return a[Math.min(a.length - 1, Math.max(2, Math.floor(x.length / SR * .4)))] || 1e-9; }, tl = T('lo'), tb = T('body'), tm = T('mid'), th = T('hi'), add = (e, p, v) => { const t0 = e.f * FT, low = p === 36 || p >= 45 && p !== 46 && p !== 49, t1 = attack(x, t0, .03, true), t2 = low && t1 === t0 ? attack(x, t0, .055, true) : t1, h = { t: low && t2 === t0 ? attack(x, t0) : t2, p, v: clamp(v, .15, 1) }; hits.push(h); return h; };
    const later = (e, s) => { let a = 0, b = 0; const g = S2.row(Math.min(S2.F - 1, e.f + Math.round(s / FT))), h = S2.row(Math.min(S2.F - 1, e.f + 3)); for (let k = 370; k < 743; k++) { a += h[k]; b += g[k]; } return a ? b / a : 0; };
    const snares = tb > tl * .06, hats = [];
    for (const e of ev) {
      const v = e.v, kick = e.b[0] > .2 && e.lo > tl * .25 && e.lo > Math.max(v[3], v[4]) * 1.25, body = snares && e.body > tb * .35, noisy = e.mid > tm * .3 && e.mid > e.hi * .3; if (kick) add(e, 36, .35 + .55 * Math.min(1.1, e.lo / tl));
      let back = false; const lean = Math.max(v[6], v[7]) > e.hi * .75 && e.mid > tm * .22, rim = v[7] > 2.6 * Math.max(v[6], v[8]) && v[7] > e.hi * .5;
      if (rim) add(e, 37, .3 + .5 * Math.min(1, v[7] / tm)); else if (body && e.hi > th * .12 && (noisy || e.mid > tm * .12)) { back = true; add(e, 38, .35 + .55 * Math.min(1.1, Math.max(e.body / tb, e.mid / tm))); } else if (noisy && lean && !(kick && e.mid < tm * .4)) { back = true; add(e, 39, .35 + .55 * Math.min(1.1, e.mid / tm)); }
      else if (body && !kick && e.hi < Math.max(v[3], v[4]) * .12 && e.mid < Math.max(v[3], v[4]) * .3) add(e, v[4] > v[3] ? 63 : v[3] > v[2] ? 50 : 47, .3 + .5 * Math.min(1, e.body / tb));
      if (e.b[3] > .1 && e.hi > th * .1 && !(rim && e.hi < th * .3)) hats.push([e, back]);
    }
    const plain = hats.filter(h => !h[1]).map(h => h[0].hi), usual = plain.length > 8 ? med(plain) : 1e9;
    for (const [e, back] of hats) { // under a snare, only add the hat when the hats around it keep going
      if (back) { const n = d => hats.some(h => !h[1] && Math.abs((h[0].f - e.f) * FT - d) < .03), g = [.1, .125, .15, .2, .25, .3, .35, .4].some(d => n(d) && n(-d)); if (!g || e.hi < usual * .7) continue; }
      const long = later(e, .11), ring = later(e, .45); add(e, ring > .3 && e.hi > th * .7 ? 49 : long > .42 ? 46 : 42, .25 + .55 * Math.min(1.1, back ? usual / th : e.hi / th));
    }
    return hits.sort((a, b) => a.t - b.t);
  }

  /* ---- tempo: one steady grid that fits the whole song ---- */
  function onsetEnv(parts) { // [ [samples, weight] ]
    let o; for (const [x, w] of parts) { const S = rows(x, 2048, 512), f = new Float32Array(S.F), B4 = [[30, 150], [150, 600], [600, 3000], [3000, 14000]], fl = flux(S, B4, SR, 2048); for (const [n, [a]] of B4.entries()) { const q = fl[n].r, m = pct(q, .97) || 1; for (let i = 0; i < f.length; i++) f[i] += Math.min(2, q[i] / m) * (a < 100 ? 1.4 : 1); } if (!o) o = new Float32Array(S.F); for (let i = 0; i < o.length; i++) o[i] += f[i] * w; }
    const m = new Float32Array(o.length); let s = 0; const W = 43; for (let i = 0; i < o.length; i++) { s += o[i]; if (i >= W) s -= o[i - W]; m[i] = Math.max(0, o[i] - s / Math.min(i + 1, W) * .9); } return { e: m, ft: 512 / SR };
  }
  function tempo(env) {
    const { e, ft } = env, n = e.length, at = (f, a = 0, b = n) => { let r = 0, i = 0; const w = 2 * Math.PI * f * ft; for (let k = a; k < b; k++) if (e[k]) { r += e[k] * Math.cos(w * k); i += e[k] * Math.sin(w * k); } return [r, i]; }, tot = sum(e) || 1;
    // how strongly the onsets line up with a pulse at this rate, over 12 second stretches so a drifting band still scores
    const seg = Math.min(n, Math.round(12 / ft)), score = f => { let s = 0; for (let a = 0; a + seg / 2 < n; a += seg) s += Math.hypot(...at(f, a, Math.min(n, a + seg))); return s / tot; };
    let best = 0, b0 = 120; const cur = {}; for (let bpm = 60; bpm < 200; bpm += .5) { const f = bpm / 60, s = score(f) + .8 * score(2 * f) + .5 * score(4 * f) + .25 * score(f / 2), q = s * Math.exp(-.5 * (Math.log2(bpm / 112) / .75) ** 2); cur[bpm] = q; if (q > best) { best = q; b0 = bpm; } }
    let f1 = b0, m1 = 0; const full = bpm => { let s = 0; for (const h of [1, 2, 4]) s += Math.hypot(...at(bpm / 60 * h)) / h ** .3; return s; }; for (let st = .1, lo = b0 - 1.2, hi = b0 + 1.2; st > .002; st /= 5) { for (let b = lo; b <= hi; b += st) { const s = full(b); if (s > m1) { m1 = s; f1 = b; } } lo = f1 - 1.5 * st; hi = f1 + 1.5 * st; }
    const dur = n * ft, r = Math.round(f1 * 2) / 2; if (Math.abs(r - f1) / f1 * dur < .03) f1 = Math.abs(Math.round(f1) - r) < .01 ? Math.round(f1) : r; f1 = Math.round(f1 * 100) / 100;
    // does the grid stay put from start to end?
    const f = f1 / 60, ph = []; for (let a = 0; a + seg / 2 < n; a += seg) { const b = Math.min(n, a + seg), h = [2, 1].map(k => { const [x, y] = at(f * k, a, b); return [Math.hypot(x, y), Math.atan2(y, x) / (2 * Math.PI * k * f), k]; }).sort((p, q) => q[0] - p[0])[0], w = sum(e.subarray(a, b)); if (w > tot * .02) ph.push([h[1], h[0] / w, 1 / (f * 2)]); }
    let dev = 0; if (ph.length > 1) { const [x, y] = at(2 * f), g = Math.atan2(y, x) / (4 * Math.PI * f); dev = med(ph.map(([p, , per]) => { const d = (p - g) / per; return Math.abs(d - Math.round(d)) * per; })); }
    const [x, y] = at(f), [x2, y2] = at(2 * f); let off = Math.atan2(y, x) / (2 * Math.PI * f), per = 1 / f; if (Math.hypot(x2, y2) > .6 * Math.hypot(x, y)) { const o2 = Math.atan2(y2, x2) / (4 * Math.PI * f), d = (off - o2) / (per / 2); off = o2 + Math.round(d) * per / 2; } off = ((off % per) + per) % per;
    return { bpm: f1, off, steady: dev < .028, dev };
  }

  /* ---- notes from the pitch model's note and onset maps (88 keys from A0) ---- */
  function decode(note, onset, F, ft, o = {}) {
    const K = 88, on = Float32Array.from(onset), fr = Float32Array.from(note), lo = (o.lo ?? 21) - 21, hi = (o.hi ?? 108) - 21, OT = o.on ?? .6, FT = o.fr ?? .3, MIN = Math.round((o.min ?? .11) / ft), out = [];
    let mo = 0, md = 0; const df = new Float32Array(F * K); for (let f = 2; f < F; f++) for (let k = 0; k < K; k++) { const i = f * K + k, d = Math.min(note[i] - note[i - K], note[i] - note[i - 2 * K]); df[i] = d > 0 ? d : 0; mo = Math.max(mo, onset[i]); md = Math.max(md, df[i]); } if (md && o.infer) for (let i = 0; i < on.length; i++) on[i] = Math.max(on[i], df[i] * mo / md * o.infer);
    const c = []; for (let f = 1; f < F - 1; f++) for (let k = lo; k <= hi; k++) { const i = f * K + k; if (on[i] >= OT && on[i] >= on[i - K] && on[i] > on[i + K]) c.push([f, k]); } c.reverse();
    const take = (f0, k, f1) => { let s = 0; for (let f = f0; f < f1; f++) { const i = f * K + k; s += note[i]; fr[i] = 0; if (k) fr[i - 1] = 0; if (k < 87) fr[i + 1] = 0; } out.push({ p: k + 21, t: f0 * ft, d: (f1 - f0) * ft, a: s / (f1 - f0) }); }, run = (f, k, dir) => { let g = 0; while (f > 0 && f < F - 1 && g < 11) { f += dir; g = fr[f * K + k] < FT ? g + 1 : 0; } return f - dir * g; };
    for (const [f0, k] of c) { const f1 = run(f0, k, 1); if (f1 - f0 > MIN) take(f0, k, f1); }
    if (o.fill !== false) { const l = []; for (let f = 1; f < F; f++) for (let k = lo; k <= hi; k++) if (fr[f * K + k] > Math.max(FT, .4)) l.push([fr[f * K + k], f, k]); l.sort((a, b) => b[0] - a[0]); for (const [, f, k] of l) { if (fr[f * K + k] <= FT) continue; const a = run(f, k, -1), b = run(f, k, 1); if (b - a > MIN * 1.3) take(Math.max(0, a), k, b); else fr[f * K + k] = 0; } }
    return out.sort((a, b) => a.t - b.t || a.p - b.p);
  }
  /* listens to one pitch (with its overtones) inside a part: hit() is how much it jumps at a moment, cuts() finds every moment the part is struck */
  function ear(x) {
    const H = 512, S = rows(x, 2048, H), F = S.F, B = S.B, on = flux(S, [[60, 5000]], SR, 2048)[0], pk = pct(on.r, .97) || 1, P = peaksOf(on.r, pk * .3, 6).filter(i => on.r[i] > (on.l[Math.max(0, i - 4)] || 0) * .18).map(i => i * H / SR);
    const level = (p, f, a, b) => { let s = 0; const hz = 440 * 2 ** ((p - 69) / 12); for (let h = 1; h < 7; h++) { const k = Math.round(hz * h * 2048 / SR); if (k + 1 >= B) break; for (let g = f + a; g <= f + b; g++) { const r = S.row(Math.max(0, Math.min(F - 1, g))); s += Math.max(r[k], r[k + 1], r[k - 1] || 0) * (h > 2 ? 1.5 : 1); } } return s / (b - a + 1); };
    return { cuts: P, hit: (p, t) => { const f = Math.round(t * SR / H); let m = 0; for (const d of [-1, 0, 1]) m = Math.max(m, level(p, f + d, 1, 4) / (level(p, f + d, -6, -3) + 1e-6)); return m; } };
  }
  /* the pitch map often chops a held note in pieces, or runs repeated notes together: put the joins where the string was really struck */
  function glue(ns, e, o1 = {}) { // settings chosen by measuring against songs whose true notes are known
    const last = {}, o = []; for (const n of ns) { const l = last[n.p], gap = l ? n.t - l.t - l.d : 9; if (l && gap < .05 && (n.t - l.t < .07 || e.hit(n.p, n.t) < (o1.join ?? 0))) { l.d = Math.max(l.d, n.t + n.d - l.t); l.a = Math.max(l.a, n.a); continue; } if (l && gap < 0) l.d = n.t - l.t; const q = { ...n }; last[n.p] = q; o.push(q); }
    if (!o1.cut) return o; const r = []; for (const n of o) { let c = n; for (const t of e.cuts) if (t > c.t + .1 && t < n.t + n.d - .06 && e.hit(n.p, t) > o1.cut) { const end = c.t + c.d; r.push({ ...c, d: t - c.t }); c = { ...c, t, d: end - t }; } r.push(c); } return r.sort((p, q) => p.t - q.t || p.p - q.p);
  }
  /* bass plays one note at a time; an overtone that starts while the note rings is the same string struck again */
  function single(ns, e, o1) {
    const o = []; for (let n of glue(ns, e, o1)) {
      const l = o[o.length - 1]; if (l && n.t < l.t + l.d - .03) {
        const over = [12, 19, 24].includes(n.p - l.p); if (n.t - l.t < .06) { if ([12, 19, 24].includes(l.p - n.p) ? n.a > l.a * .5 : !over && n.a > l.a) { n.t = l.t; o[o.length - 1] = { ...n }; } continue; }
        const hit = e.hit(l.p, n.t) > 1.25; if (over && n.a < l.a * .8) { if (!hit) continue; n = { ...n, p: l.p, d: Math.max(n.d, l.t + l.d - n.t), a: l.a }; } else if (n.a < l.a * .5) continue; l.d = n.t - l.t;
      } o.push(n);
    } return o.filter(n => n.d > .05);
  }
  /* drop ghost notes: very quiet in the part itself, or a weak overtone of a stronger note */
  function tidy(ns, x) {
    if (!ns.length) return ns; const lv = ns.map(n => rms(x, n.t * SR, (n.t + Math.min(n.d, .25)) * SR)), top = pct(lv, .9); ns.forEach((n, i) => n.lv = lv[i]);
    return ns.filter(n => n.lv > top * .07 && !ns.some(m => m !== n && m.t < n.t + .04 && m.t + m.d > n.t + n.d * .6 && [12, 19, 24, 28].includes(n.p - m.p) && n.a < m.a * .62)).map(n => ({ p: n.p, t: n.t, d: n.d, a: n.a, lv: n.lv, v: clamp(.45 + .45 * Math.sqrt(n.lv / (top || 1)), .3, 1) }));
  }

  /* ---- key ---- */
  const MAJ = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88], MIN = [6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17];
  function key(notes) { const h = new Float64Array(12); for (const n of notes) h[n.p % 12] += Math.min(n.d, 1.5) * (n.w || 1); const cor = (P, k) => { const m = sum(h) / 12, q = sum(P) / 12; let a = 0, b = 0, c = 0; for (let i = 0; i < 12; i++) { const x = h[(i + k) % 12] - m, y = P[i] - q; a += x * y; b += x * x; c += y * y; } return a / Math.sqrt(b * c || 1); }; let r = { key: 0, scale: 'minor', r: -1 }; for (let k = 0; k < 12; k++) for (const [s, P] of [['major', MAJ], ['minor', MIN]]) { const c = cor(P, k); if (c > r.r) r = { key: k, scale: s, r: c }; } return r; }

  /* ---- which beat is "one" ---- */
  function downbeat(g, hits, bass, chords, dur) {
    const b = 60 / g.bpm, s = [0, 0, 0, 0], at = (t, w) => { const q = (t - g.off) / b, r = Math.round(q); if (Math.abs(q - r) < .14) s[((r % 4) + 4) % 4] += w; }, half = w => { s[0] += w[0]; s[1] += w[1]; s[2] += w[2]; s[3] += w[3]; }, norm = () => { const m = sum(s) || 1; const o = s.map(v => v / m); s.fill(0); return o; };
    for (const h of hits) if (h.p === 36) at(h.t, h.v); const k = norm(); for (const h of hits) if (h.p === 38 || h.p === 39) at(h.t, h.v); const n = norm(); for (const h of hits) if (h.p === 49) at(h.t, 1); const c = norm();
    let lp = -1; for (const q of bass) { if (q.p % 12 !== lp) at(q.t, Math.min(1, q.d)); lp = q.p % 12; } const ba = norm(); // bass moving to a new note
    const N = Math.floor((dur - g.off) / b), ch = Array.from({ length: N }, () => new Float64Array(12)); for (const q of chords) for (let i = Math.max(0, Math.floor((q.t - g.off) / b + .1)); i < Math.min(N, (q.t + q.d - g.off) / b - .1); i++) ch[i][q.p % 12] += 1; // chords changing
    for (let i = 1; i < N; i++) { let d = 0, m = 0; for (let j = 0; j < 12; j++) { d += Math.abs(ch[i][j] - ch[i - 1][j]); m += ch[i][j] + ch[i - 1][j]; } if (m) s[i % 4] += d / m; } const cc = norm();
    const tot = [0, 1, 2, 3].map(i => k[i] * 1 + 1.2 * (n[(i + 1) % 4] + n[(i + 3) % 4] - n[i] - .4 * n[(i + 2) % 4]) + .8 * c[i] + 1.6 * ba[i] + 3 * cc[i]); let r = 0; for (let i = 1; i < 4; i++) if (tot[i] > tot[r]) r = i; return { beat: r, tot };
  }

  /* ---- sections, by how the bars sound ---- */
  function sections(parts, notes, g, bars, t0) {
    const bl = 240 / g.bpm, ft = []; for (let i = 0; i < bars; i++) { const v = parts.map(x => x ? rms(x, (t0 + i * bl) * SR, (t0 + (i + 1) * bl) * SR) : 0); ft.push(v); } const mx = parts.map((_, j) => pct(ft.map(f => f[j]), .95) || 1), E = ft.map(f => f.map((v, j) => Math.min(1.2, v / mx[j]))), C = Array.from({ length: bars }, () => new Float64Array(12)); for (const n of notes) { const i = Math.floor((n.t - t0) / bl + .02); if (C[i]) C[i][n.p % 12] += Math.min(n.d, bl); } C.forEach(c => { const m = Math.hypot(...c) || 1; for (let i = 0; i < 12; i++) c[i] /= m; });
    const dist = (a, b) => { let d = 0; parts.forEach((x, j) => { if (x) d += (E[a][j] - E[b][j]) ** 2; }); let c = 0; for (let i = 0; i < 12; i++) c += C[a][i] * C[b][i]; return Math.sqrt(d) + .35 * (1 - c); }, avg = (a, b) => { let s = 0, n = 0; for (const i of a) for (const j of b) { s += dist(i, j); n++; } return n ? s / n : 0; }, rg = (a, b) => Array.from({ length: Math.max(0, b - a) }, (_, i) => a + i), nov = rg(0, bars).map(i => i < 1 ? 0 : avg(rg(Math.max(0, i - 4), i), rg(i, Math.min(bars, i + 4))) - .5 * avg(rg(Math.max(0, i - 4), i), rg(Math.max(0, i - 4), i)) - .5 * avg(rg(i, Math.min(bars, i + 4)), rg(i, Math.min(bars, i + 4))));
    const cut = [0], th = Math.max(.12, pct(nov, .8) * .7); for (let i = 2; i < bars - 1; i++) { const l = i - cut[cut.length - 1], w = nov[i] * (l % 8 === 0 ? 1.4 : l % 4 === 0 ? 1.2 : l % 2 ? .6 : .85); if ((w > th && l >= 4 && w >= Math.max(...[1, 2, 3].map(k => (nov[i + k] || 0) * ((l + k) % 4 === 0 ? 1.2 : .7)))) || l >= 16) cut.push(i); }
    const seg = cut.map((a, i) => ({ a, b: cut[i + 1] ?? bars })), lv = seg.map(s => avg0(rg(s.a, s.b).map(i => sum(E[i])))), vo = seg.map(s => parts[3] ? avg0(rg(s.a, s.b).map(i => E[i][3])) : 0), hot = Math.max(...lv); function avg0(a) { return a.length ? sum(a) / a.length : 0; } const voc = Math.max(...vo) > .3 && parts[3];
    while (seg.length > 1 && lv[seg.length - 1] < hot * .3 && seg[seg.length - 1].b - seg[seg.length - 1].a < 4) { seg[seg.length - 2].b = seg.pop().b; lv.pop(); vo.pop(); } // a dying tail belongs to the section before
    let nV = 0; return seg.map((s, i) => { const loud = lv[i] > hot * .86, sing = !voc || vo[i] > .3; let n = i === 0 && (!sing || lv[i] < hot * .72) ? 'Intro' : i === seg.length - 1 && seg.length > 2 && (lv[i] < hot * .72 || !sing) ? 'Outro' : loud && sing ? 'Chorus' : !sing ? (lv[i] < hot * .5 ? 'Break' : 'Instrumental') : 'Verse'; if (n === 'Verse' && nV++ && i > seg.length * .6 && lv[i] < hot * .6) n = 'Bridge'; return { name: n, a: s.a, len: s.b - s.a }; });
  }

  /* ---- the closest instrument we have, from how the part sounds ---- */
  function sound(x, ns, stem) {
    const S = rows(x.length > SR * 60 ? x.subarray(Math.floor(x.length / 2 - SR * 30), Math.floor(x.length / 2 + SR * 30)) : x, 2048, 1024); let c = 0, w = 0, hf = 0; for (let f = 0; f < S.F; f++) for (let k = 2, r = S.row(f); k < S.B; k++) { const m = r[k] ** 2; c += m * k; w += m; if (k > 93) hf += m; } const bright = w ? c / w * SR / 2048 : 0, air = w ? hf / w : 0;
    const long = ns.filter(n => n.d > .3), hold = long.length ? med(long.map(n => rms(x, (n.t + n.d * .6) * SR, (n.t + n.d * .85) * SR) / (rms(x, (n.t + .01) * SR, (n.t + .1) * SR) + 1e-6))) : 0, len = ns.length ? med(ns.map(n => n.d)) : 0, hi = ns.length ? med(ns.map(n => n.p)) : 60; let mono = 0; for (let i = 1; i < ns.length; i++) if (ns[i].t > ns[i - 1].t + ns[i - 1].d - .06) mono++; mono = ns.length > 1 ? mono / (ns.length - 1) : 0; const m = { bright: Math.round(bright), air, hold, len, hi, mono };
    const inst = stem === 'bass' ? (bright < 95 && len > .35 && hold > .5 ? 'y_808' : bright < 120 ? 'y_sub' : bright > 420 ? 'pick' : 'finger') : stem === 'piano' ? (bright < 420 ? 'rhodes' : 'piano') : stem === 'guitar' ? (hold > .75 && bright > 900 ? (bright > 1500 ? 'dist' : 'overdrive') : bright > 1300 ? 'steel' : bright < 500 ? 'nylon' : 'clean') : mono > .7 ? (hold > .6 ? (bright > 1200 ? 'y_lead' : hi > 70 ? 'flute' : 'y_square') : hi > 72 ? 'y_glass' : 'y_pluck') : hold > .6 ? (bright > 1300 ? 'y_super' : bright > 600 ? 'strings' : 'y_pad') : len < .25 ? 'y_pluck' : bright < 700 ? 'rhodes' : 'piano';
    return { inst, m };
  }
  function kitFor(hits, x) { const k = hits.filter(h => h.p === 36), tail = k.length ? med(k.map(h => rms(x, (h.t + .16) * SR, (h.t + .2) * SR) / (rms(x, h.t * SR, (h.t + .05) * SR) + 1e-6))) : 0; const S = rows(x.length > SR * 30 ? x.subarray(0, SR * 30) : x, 2048, 1024); let hf = 0, w = 0; for (let f = 0; f < S.F; f++) for (let j = 2, r = S.row(f); j < S.B; j++) { const m = r[j]; w += m; if (j > 370) hf += m; } hf /= w || 1; return tail > .45 ? 's_808' : hf < .16 ? 's_dusty' : hf > .4 ? 's_house' : 'k_studio'; }
  /* the cleanest single hit of each drum, so an edited beat still sounds like this song */
  function oneShots(hits, max = 1.2) {
    const o = {}, T = hits.map(h => h.t); for (const p of new Set(hits.map(h => h.p))) { const c = hits.filter(h => h.p === p); if (c.length < 2 && p !== 49) continue; const vm = pct(c.map(h => h.v), .75); let b, bs = -1; for (const h of c) { let nx = 1e9, near = 0; for (const t of T) { if (t > h.t + .03) nx = Math.min(nx, t - h.t); if (Math.abs(t - h.t) <= .03) near++; } const s = Math.min(nx, p === 42 ? .15 : p === 36 || p === 38 ? .5 : .8) * (near === 1 ? 1 : .3) * (1 - Math.min(.7, Math.abs(h.v - vm))); if (s > bs) { bs = s; b = { t: Math.max(0, h.t - .012), d: Math.min(max, nx - .012, p === 42 ? .2 : 9), v: h.v }; } } if (b.d > .05) o[p] = b; } return o;
  }

  /* ---- put it together. x: six mono parts at 44.1 kHz; maps: pitch notes per part. Times come back in beats. ---- */
  function build(x, notes, dur) {
    const lv = x.map(p => p ? rms(p) : 0), all = Math.hypot(...lv) || 1, live = lv.map(v => v > all * .035 && v > 8e-4), hits = live[0] ? drumHits(x[0]) : [];
    const env = onsetEnv(live[0] && hits.length > dur * .5 ? [[x[0], 1], ...(live[1] ? [[x[1], .35]] : [])] : x.map((p, i) => live[i] && i !== 3 ? [p, 1] : null).filter(Boolean).concat(live[3] && !live.some((l, i) => l && i !== 3) ? [[x[3], 1]] : [])), g = tempo(env);
    const near = (ts, w) => { const d = ts.map(t => { const q = (t - g.off) / (30 / g.bpm); return (q - Math.round(q)) * 30 / g.bpm; }).filter(v => Math.abs(v) < w); if (d.length > 12) g.off += med(d); }; if (hits.length > 20) { near(hits.map(h => h.t), .06); near(hits.map(h => h.t), .03); } else g.off -= .018; // slide the grid onto the real attacks
    const nt = {}; for (const i of [1, 2, 4, 5]) if (live[i] && notes[i]) { const e = ear(x[i]); nt[i] = tidy(i === 1 ? single(notes[i], e, { cut: 1.6 }) : glue(notes[i], e), x[i]).filter(n => n.a > (i === 1 ? .42 : .38)); }
    for (const i of [2, 4, 5]) if (nt[i]) nt[i] = nt[i].filter(n => ![2, 4, 5].some(j => j !== i && nt[j] && nt[j].some(m => m.p === n.p && Math.abs(m.t - n.t) < .06 && (m.a * m.lv > n.a * n.lv || m.a * m.lv === n.a * n.lv && j < i)))); // the same note heard in two parts belongs to the louder one
    if (nt[1]) { const ks = hits.filter(h => h.p === 36).map(h => h.t); for (const n of nt[1]) { const k = ks.find(t => Math.abs(t - n.t + .02) < .045); if (k != null) { n.d += n.t - k; n.t = k; } else n.t -= .012; } } // low notes are heard late: lock them to the kick
    const chords = [2, 4, 5].flatMap(i => nt[i] || []), bass = nt[1] || [], k = key([...chords, ...bass.map(n => ({ ...n, w: 1.6 }))]);
    if (g.bpm > 125 && hits.length > 20) { // slow songs read at double speed: the snare only lands on every other pair of beats and the hats are sparse
      const b = 60 / g.bpm, bin = [0, 0, 0, 0]; let hats = 0, n = 0; for (const h of hits) { if (h.p >= 37 && h.p < 40) { const q = (h.t - g.off) / b, r = Math.round(q); if (Math.abs(q - r) < .15) { bin[((r % 4) + 4) % 4] += h.v; n += h.v; } } if (h.p === 42 || h.p === 46) hats++; } if (n && Math.max(...bin) > .72 * n && hats / (dur / b) < 1.35) g.bpm = Math.round(g.bpm * 50) / 100;
    }
    if (k.r > .6) { const sc = [0, 2, 4, 5, 7, 9, 11].map(v => (v + k.key + (k.scale === 'minor' ? 3 : 0)) % 12); for (const i of [2, 4, 5]) if (nt[i]) nt[i] = nt[i].filter(n => sc.includes(n.p % 12) || n.a > .47); } // faint notes outside the key are nearly always mistakes
    { const b = 60 / g.bpm, w = [0, 0]; for (const h of hits) if (h.p === 36 || h.p === 38 || h.p === 39) { const q = (h.t - g.off) / b * 2, r = Math.round(q); if (Math.abs(q - r) < .2) w[r & 1] += h.v * (h.p === 36 ? 1 : 2); } if (w[1] > w[0] * 1.3 && hits.length > 20) g.off = (g.off + b / 2) % b; } // beats fall on snares and kicks, not halfway between
    const db = downbeat(g, hits, bass, chords, dur), b = 60 / g.bpm; let one = g.off + db.beat * b; while (one > b * 4 - .06) one -= b * 4; const pad = one < .06 && one > -.06 ? -one : b * 4 - one, bars = Math.ceil((dur + pad) / (4 * b) - .05), t0 = -pad; // pad: silence before the song so a bar line lands on "one"
    const q = (t, w = .034) => { const s = (t + pad) / b; if (!g.steady) return Math.max(0, s); const r = Math.round(s * 4) / 4, u = Math.round(s * 6) / 6; return Math.max(0, Math.abs(r - s) * b < w ? r : Math.abs(u - s) * b < .014 ? u : Math.round(s * 48) / 48); };
    const drums = []; for (const h of hits) { const s = q(h.t); if (!drums.some(d => d.p === h.p && Math.abs(d.s - s) < .06)) drums.push({ p: h.p, s, l: .25, v: +h.v.toFixed(2) }); } const parts = [];
    if (drums.length > 3 || live[0]) parts.push({ stem: 0, kind: 'drum', inst: kitFor(hits, x[0]), notes: drums, shots: oneShots(hits) });
    for (const i of [1, 5, 4, 2]) if (nt[i]) { const seen = {}, o = []; for (const n of nt[i]) { const s = q(n.t, .055), e = q(n.t + n.d); if (seen[n.p] != null && s < seen[n.p] + .02) continue; const l = Math.max(.12, e - s); seen[n.p] = s; o.push({ p: n.p, s, l, v: +n.v.toFixed(2) }); } const f = sound(x[i], nt[i], STEMS[i]); parts.push({ stem: i, kind: 'inst', inst: f.inst, m: f.m, notes: o }); }
    if (live[3]) parts.push({ stem: 3, kind: 'audio' });
    return { bpm: g.bpm, steady: g.steady, dev: g.dev, pad, key: k.key, scale: k.scale, keyR: k.r, down: db.tot, bars, sections: sections(x.map((p, i) => live[i] ? p : null), [...chords, ...bass], g, bars, t0).map(s => ({ name: s.name, start: s.a * 4, len: s.len * 4 })), parts, lv };
  }
  root.Unmix = { STEMS, SR, attack, ear, glue, drumHits, tempo, onsetEnv, decode, single, tidy, key, downbeat, sections, sound, oneShots, build, rms }; if (typeof module !== 'undefined') module.exports = root.Unmix;
})(typeof globalThis !== 'undefined' ? globalThis : this);
