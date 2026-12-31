/* Changes the speed or pitch of a recording without changing the other. Runs in js/split-worker.js; plain functions, so tests can call them.
   Drums, bass and voices are cut into short overlapping pieces that are laid further apart or closer together where the waves agree (WSOLA).
   Chords go through a phase vocoder. Both leave the first moment of every hit exactly as it was. */
(function (root) {
  'use strict';
  const { fft, hann, rows } = root.FFT || require('./fft.js'), SR = 44100;
  const mono = ch => { if (ch.length < 2) return ch[0]; const o = new Float32Array(ch[0].length); for (let i = 0; i < o.length; i++) o[i] = (ch[0][i] + ch[1][i]) / 2; return o; };

  /* moments where something is struck, in samples */
  function attacks(x) {
    const H = 256, S = rows(x, 1024, H), e = new Float32Array(S.F), lv = new Float32Array(S.F); let top = 0;
    for (let f = 2; f < S.F; f++) { let r = 0, l = 0; const p = S.row(f), q = S.row(f - 2); for (let k = 2; k < 400; k++) { const v = p[k], d = v - q[k]; l += v; if (d > 0) r += d; } e[f] = r; lv[f] = l; } const s = Float32Array.from(e).sort(); top = s[Math.floor(s.length * .99)] || 0; if (top < 1e-3) return [];
    const o = []; for (let f = 2; f < S.F - 1; f++) { if (e[f] < top * .16 || e[f] < lv[f] * .12 || e[f] < e[f - 1] || e[f] <= e[f + 1]) continue; let m = 0; for (let k = Math.max(0, f - 12); k < f - 3; k++) m = Math.max(m, e[k]); if (e[f] < m * 1.6) continue;
      let pk = 0, at = f * H; const a = Math.max(0, f * H - 900), W = 32, n = 44; const v = Array.from({ length: n }, (_, k) => { let q = 0; for (let i = a + k * W; i < a + k * W + W; i++) q = Math.max(q, Math.abs((x[i] || 0) - (x[i - 1] || 0))); pk = Math.max(pk, q); return q; }), lo = Math.max(...v.slice(0, 6)); for (let k = 0; k < n; k++) if (v[k] > lo + .25 * (pk - lo)) { at = a + k * W; break; }
      if (!o.length || at - o[o.length - 1] > 1800) o.push(at); } return o;
  }
  /* output sample -> input sample. Straight line, except that it runs at normal speed through the start of each hit */
  function clock(n, r, hits, pre, hold) {
    const A = [[0, 0]], add = (o, i) => { const l = A[A.length - 1]; if (o > l[0] && i >= l[1]) A.push([o, i]); }, runs = []; hits.forEach((h, k) => { const nx = hits[k + 1] ?? n, len = Math.min(hold, (nx - h - pre) * .5 * Math.min(1, r)), o = h * r; if (len < 200 || o - pre < A[A.length - 1][0] || h - pre < A[A.length - 1][1]) return; add(o - pre, h - pre); add(o + len, h + len); runs.push([o - pre, o + len]); }); A.push([Math.max(n * r, A[A.length - 1][0] + 1), n]);
    let j = 0, q = 0; return { at: t => { while (j < A.length - 2 && t >= A[j + 1][0]) j++; const [a, b] = A[j], [c, d] = A[j + 1]; return b + (t - a) * (d - b) / (c - a); }, held: t => { while (q < runs.length && t > runs[q][1]) q++; return q < runs.length && t >= runs[q][0]; } };
  }
  function pieces(ch, r, W, D, hits, hold) {
    const n = ch[0].length, m = Math.round(n * r), H = W >> 1, w = hann(W), x = mono(ch), out = ch.map(() => new Float32Array(m)), c = clock(n, r, hits, H, hold), g = i => i >= 0 && i < n ? x[i] : 0; let prev = 0;
    for (let k = 0; k * H < m + H; k++) {
      const mid = k * H, want = Math.round(c.at(mid)) - H; let p = want; if (k && !c.held(mid)) { const go = prev + H; if (Math.abs(go - want) > 1) {
        const cor = (d, st) => { let s = 0, e = 1e-9; for (let i = 0; i < W; i += st) { const a = g(want + d + i); s += a * g(go + i); e += a * a; } return s / Math.sqrt(e); }; let b = -1e9, bd = 0; for (let d = -D; d <= D; d += 10) { const v = cor(d, 5); if (v > b) { b = v; bd = d; } } b = -1e9; const c0 = bd; for (let d = c0 - 9; d <= c0 + 9; d++) { const v = cor(d, 3); if (v > b) { b = v; bd = d; } } p = want + bd; } else p = go; }
      for (let j = 0; j < ch.length; j++) { const s = ch[j], o = out[j]; for (let i = Math.max(0, H - mid, -p), e = Math.min(W, m - mid + H, n - p); i < e; i++) o[mid - H + i] += s[p + i] * w[i]; } prev = p;
    } return out;
  }
  function vocoder(ch, r, hits, hold) {
    const N = 4096, H = N / 4, B = N / 2, n = ch[0].length, m = Math.round(n * r), w = hann(N), L = ch[0], R = ch[1] || ch[0], out = ch.map(() => new Float32Array(m)), c = clock(n, r, hits, H, hold), re = new Float64Array(N), im = new Float64Array(N), qr = new Float64Array(N), qi = new Float64Array(N), mag = new Float64Array(B + 1), cr = new Float64Array(B + 1).fill(1), ci = new Float64Array(B + 1), nr = new Float64Array(B + 1), ni = new Float64Array(B + 1), pr = new Float64Array(B + 1), pi = new Float64Array(B + 1); let was = false, last = -1e9; const X = new Float64Array(B + 1), Y = new Float64Array(B + 1);
    const load = (a, x, y) => { for (let i = 0; i < N; i++) { const j = a + i; if (j >= 0 && j < n) { x[i] = L[j] * w[i]; y[i] = R[j] * w[i]; } else x[i] = y[i] = 0; } fft(x, y); }, mid = (x, y, k) => { const q = (N - k) & (N - 1); return [(x[k] + x[q] + y[k] + y[q]) / 4, (y[k] - y[q] - x[k] + x[q]) / 4]; }; // middle of left and right, packed as one complex signal
    for (let k = 0; k * H < m + B; k++) {
      const t = k * H, p = Math.round(c.at(t)) - B, held = c.held(t); load(p, re, im);
      if (!k) { cr.fill(1); ci.fill(0); }
      else if (p !== last + H || held && !was) { // same step as last time would need no change
        load(p - H, qr, qi); const pk = []; for (let b = 0; b <= B; b++) { const [a, d] = mid(re, im, b); X[b] = a; Y[b] = d; mag[b] = a * a + d * d; } for (let b = 1; b < B; b++) if (mag[b] > mag[b - 1] && mag[b] >= mag[b + 1] && mag[b] >= (mag[b - 2] || 0) && mag[b] > (mag[b + 2] || 0)) pk.push(b);
        for (let j = 0; j < pk.length; j++) { const b = pk[j], [a, d] = mid(qr, qi, b); // turn each partial so it carries on from where the last frame left it; one that jumps at a hit starts as recorded
          const ur = pr[b] * a + pi[b] * d, ui = pi[b] * a - pr[b] * d; const h = held && !was && mag[b] > 2 * (a * a + d * d) ? 0 : Math.hypot(ur, ui), vr = h > 1e-12 ? ur / h : 1, vi = h > 1e-12 ? ui / h : 0, lo = j ? pk[j - 1] + b + 1 >> 1 : 0, hi = j < pk.length - 1 ? b + pk[j + 1] >> 1 : B; for (let q = lo; q <= hi; q++) { nr[q] = vr; ni[q] = vi; } } if (pk.length) { cr.set(nr); ci.set(ni); }
      }
      for (let b = 0; b <= B; b++) { const [a, d] = mid(re, im, b); pr[b] = a * cr[b] - d * ci[b]; pi[b] = a * ci[b] + d * cr[b]; } was = held; last = p;
      for (let b = 1; b < B; b++) { const q = N - b, u = cr[b], v = ci[b]; let a = re[b], d = im[b]; re[b] = a * u - d * v; im[b] = a * v + d * u; a = re[q]; d = im[q]; re[q] = a * u + d * v; im[q] = -a * v + d * u; } // turning both sides alike keeps left and right in step
      fft(re, im, true); const g = 1 / (N * 1.5); for (let i = Math.max(0, B - t), e = Math.min(N, m - t + B); i < e; i++) { const z = w[i] * g; out[0][t - B + i] += re[i] * z; if (out[1]) out[1][t - B + i] += im[i] * z; }
    } return out;
  }
  /* read faster or slower, with a filter so nothing folds back */
  function resample(x, k, m) {
    const T = 16, cut = Math.min(1, 1 / k) * .97, Q = 256, tab = new Float32Array((T * Q) + 2); for (let i = 0; i <= T * Q; i++) { const t = i / Q, a = Math.PI * t * cut; tab[i] = (t ? Math.sin(a) / a : 1) * cut * (.5 + .5 * Math.cos(Math.PI * t / T)); }
    const o = new Float32Array(m); for (let i = 0; i < m; i++) { const t = i * k, a = Math.floor(t); let s = 0; for (let j = Math.max(0, a - T + 1), e = Math.min(x.length - 1, a + T); j <= e; j++) { const d = Math.abs(t - j) * Q, q = d | 0; s += x[j] * (tab[q] + (tab[q + 1] - tab[q]) * (d - q)); } o[i] = s; } return o;
  }
  /* ch: one or two channels. r: how much longer. semis: pitch. kind: drums, solo (one note at a time) or chords */
  function run(ch, r, semis, kind, own) { // own: the caller is done with ch, so it can go as soon as it has been read
    const n = ch[0].length, k = 2 ** ((semis || 0) / 12), s = r * k, m = Math.round(n * r); let o = ch;
    if (Math.abs(s - 1) > 1e-6) { const h = kind === 'solo' ? [] : attacks(mono(ch)); o = kind === 'drums' ? pieces(ch, s, 2048, 640, h, 2600) : kind === 'solo' ? pieces(ch, s, 2822, 700, h, 0) : vocoder(ch, s, h, 2400); if (own) ch.length = 0; }
    if (semis) for (let i = 0, a = o = [...o]; i < a.length; i++) a[i] = resample(a[i], k, m); return o.map(c => c.length === m ? c : (() => { const z = new Float32Array(m); z.set(c.subarray(0, m)); return z; })());
  }
  root.Warp = { run, attacks }; if (typeof module !== 'undefined') module.exports = root.Warp;
})(typeof globalThis !== 'undefined' ? globalThis : this);
