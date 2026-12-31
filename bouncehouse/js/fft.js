/* Small complex FFT and helpers, shared by the page, the workers and the tests. */
(function (root) {
  'use strict';
  const plans = {};
  function plan(n) {
    if (plans[n]) return plans[n]; const rev = new Uint32Array(n), c = new Float64Array(n / 2), s = new Float64Array(n / 2), b = Math.log2(n);
    for (let i = 0; i < n; i++) { let r = 0; for (let k = 0; k < b; k++) r |= (i >> k & 1) << (b - 1 - k); rev[i] = r; }
    for (let i = 0; i < n / 2; i++) { c[i] = Math.cos(2 * Math.PI * i / n); s[i] = Math.sin(2 * Math.PI * i / n); } return plans[n] = { rev, c, s };
  }
  /* in place; inv = true gives the unscaled inverse */
  function fft(re, im, inv) {
    const n = re.length, { rev, c, s } = plan(n);
    for (let i = 0; i < n; i++) { const j = rev[i]; if (j > i) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
    for (let h = 1; h < n; h <<= 1) { const st = n / (2 * h); for (let k = 0; k < h; k++) { const wr = c[k * st], wi = inv ? s[k * st] : -s[k * st]; for (let i = k; i < n; i += 2 * h) { const j = i + h, xr = re[j] * wr - im[j] * wi, xi = re[j] * wi + im[j] * wr; re[j] = re[i] - xr; im[j] = im[i] - xi; re[i] += xr; im[i] += xi; } } }
  }
  const hann = n => Float64Array.from({ length: n }, (_, i) => .5 - .5 * Math.cos(2 * Math.PI * i / n));
  /* magnitude spectrogram, frames x (n/2) bins, frame k centred on k*hop. Two frames per FFT. */
  function mags(x, n, hop) {
    const F = Math.floor(x.length / hop) + 1, B = n / 2, w = hann(n), out = new Float32Array(F * B), re = new Float64Array(n), im = new Float64Array(n);
    for (let f = 0; f < F; f += 2) {
      const a = f * hop - B, b = a + hop; for (let i = 0; i < n; i++) { re[i] = (x[a + i] || 0) * w[i]; im[i] = (x[b + i] || 0) * w[i]; } fft(re, im);
      for (let k = 0; k < B; k++) { const m = (n - k) & (n - 1), ar = (re[k] + re[m]) / 2, ai = (im[k] - im[m]) / 2, br = (im[k] + im[m]) / 2, bi = (re[m] - re[k]) / 2; out[f * B + k] = Math.hypot(ar, ai); if (f + 1 < F) out[(f + 1) * B + k] = Math.hypot(br, bi); }
    } return { F, B, m: out };
  }
  /* the same numbers as mags, but only a few rows are kept at a time: a whole song held at once takes hundreds of megabytes */
  function rows(x, n, hop, keep = 64) { // x may be 16-bit
    const F = Math.floor(x.length / hop) + 1, B = n / 2, w = x instanceof Int16Array ? hann(n).map(v => v / 32767) : hann(n), re = new Float64Array(n), im = new Float64Array(n), has = new Int32Array(keep).fill(-1), mem = Array.from({ length: keep }, () => [new Float32Array(B), new Float32Array(B)]);
    return { F, B, row(f) {
      const q = f >> 1, s = q % keep, o = mem[s]; if (has[s] !== q) {
        const a = 2 * q * hop - B, b = a + hop; for (let i = 0; i < n; i++) { re[i] = (x[a + i] || 0) * w[i]; im[i] = (x[b + i] || 0) * w[i]; } fft(re, im);
        for (let k = 0; k < B; k++) { const m = (n - k) & (n - 1), ar = (re[k] + re[m]) / 2, ai = (im[k] - im[m]) / 2, br = (im[k] + im[m]) / 2, bi = (re[m] - re[k]) / 2; o[0][k] = Math.hypot(ar, ai); o[1][k] = Math.hypot(br, bi); } has[s] = q;
      } return o[f & 1];
    } };
  }
  root.FFT = { fft, hann, mags, rows }; if (typeof module !== 'undefined') module.exports = root.FFT;
})(typeof globalThis !== 'undefined' ? globalThis : this);
