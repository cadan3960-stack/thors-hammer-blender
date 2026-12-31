/* Two jobs, each in its own worker.
   init + run: the Demucs 6-part model on one 7.8 second window at a time. The page feeds it windows and overlaps the answers.
   song: reads notes from the finished parts with Spotify's Basic Pitch, then js/unmix.js works out hits, tempo, key and sections.
   The model wants a spectrogram as well as the waveform, and answers in both, so the STFT and its inverse happen here. */
'use strict';
importScripts('fft.js');
const N = 343980, W = 4096, H = 1024, T = 336, B = 2048, P = 6, L0 = 1536 + 2048; let ses;
const win = FFT.hann(W), re = new Float64Array(W), im = new Float64Array(W);
const at = (x, i) => { i -= 1536; if (i < 0) i = -i; if (i >= N) i = 2 * N - 2 - i; return x[i]; }; // reflected edges
function spec(L, R) {
  const o = new Float32Array(4 * B * T);
  for (let t = 0; t < T; t++) {
    const s = t * H; for (let i = 0; i < W; i++) { const k = s + i; re[i] = at(L, k) * win[i]; im[i] = at(R, k) * win[i]; } FFT.fft(re, im);
    for (let k = 0; k < B; k++) { const m = (W - k) & (W - 1), z = k * T + t, g = 1 / 128; o[z] = (re[k] + re[m]) * g; o[B * T + z] = (im[k] - im[m]) * g; o[2 * B * T + z] = (im[k] + im[m]) * g; o[3 * B * T + z] = (re[m] - re[k]) * g; }
  } return o;
}
function unspec(f, p, L, R) { // adds part p of the spectrogram answer onto L and R
  const Z = B * T, q = p * 4 * Z, n = (T + 8) * H, a = new Float64Array(n), b = new Float64Array(n), w = new Float64Array(n);
  for (let t = 0; t < T; t++) {
    re[B] = im[B] = 0; for (let k = 0; k < B; k++) { const z = q + k * T + t, lr = f[z], li = k ? f[Z + z] : 0, rr = f[2 * Z + z], ri = k ? f[3 * Z + z] : 0; re[k] = lr - ri; im[k] = li + rr; if (k) { re[W - k] = lr + ri; im[W - k] = rr - li; } }
    FFT.fft(re, im, true); const s = (t + 2) * H; for (let i = 0; i < W; i++) { a[s + i] += re[i] * win[i]; b[s + i] += im[i] * win[i]; }
  }
  for (let t = 0; t < T + 4; t++) for (let i = 0; i < W; i++) w[t * H + i] += win[i] * win[i];
  for (let i = 0; i < N; i++) { const g = 64 / W / Math.max(w[L0 + i], 1e-8); L[i] += a[L0 + i] * g; R[i] += b[L0 + i] * g; }
}
async function runtime(gpu, threads) {
  importScripts(gpu ? 'vendor/ort/ort.webgpu.min.js' : 'vendor/ort/ort.wasm.min.js'); const base = new URL('vendor/ort/', self.location.href).href;
  ort.env.logLevel = 'error'; ort.env.wasm.numThreads = self.crossOriginIsolated && !gpu ? threads || 1 : 1; ort.env.wasm.wasmPaths = { mjs: base + (gpu ? 'gpu.js' : 'cpu.js'), wasm: base + (gpu ? 'gpu.wasm' : 'cpu.wasm') };
}
/* pitch maps for one part, on an even grid of 256 / 22050 seconds */
async function pitches(s, y, tick) {
  const n = y.length >> 1, x = new Float32Array(n + 3840 + 2 * 43844), S = 36164, F = Math.floor(n / 256) + 1, K = 88, note = new Float32Array(F * K), on = new Float32Array(F * K); for (let i = 0; i < n; i++) x[3840 + i] = .25 * (y[2 * i - 1] || 0) + .5 * y[2 * i] + .25 * (y[2 * i + 1] || 0);
  const wins = Math.ceil((n + 3840) / S); for (let w = 0, f = 0; w < wins; w++) {
    const r = await s.run({ [s.inputNames[0]]: new ort.Tensor('float32', x.slice(w * S, w * S + 43844), [1, 43844, 1]) }), a = r['StatefulPartitionedCall:1'].data, b = r['StatefulPartitionedCall:2'].data;
    for (; f < F; f++) { const p = f * 256 + 3840, k = Math.floor((p - 3840) / S); if (Math.max(0, Math.min(wins - 1, k)) !== w) break; const j = Math.min(171, Math.round((p - w * S) / 256)) * K; note.set(a.subarray(j, j + K), f * K); on.set(b.subarray(j, j + K), f * K); } tick(w / wins);
  } return { note, on, F };
}
async function song(d) {
  importScripts('unmix.js'); await runtime(false); const s = await ort.InferenceSession.create(new Uint8Array(d.model), { executionProviders: ['wasm'] }), say = (step, v) => self.postMessage({ step, v }), lv = d.parts.map(p => Unmix.rms(p)), all = Math.hypot(...lv), notes = {}; let k = 0;
  for (const i of [1, 5, 4, 2]) { if (lv[i] > all * .035 && lv[i] > 8e-4) { const m = await pitches(s, d.parts[i], v => say(i, (k + v) / 4)); notes[i] = Unmix.decode(m.note, m.on, m.F, 256 / 22050, i === 1 ? { lo: 23, hi: 67, min: .06 } : {}); } k++; }
  say('beat', 1); return Unmix.build(d.parts, notes, d.parts[0].length / 44100);
}
self.onmessage = async e => {
  const d = e.data;
  try {
    if (d.op === 'init') {
      await runtime(d.gpu, d.threads);
      ses = await ort.InferenceSession.create(new Uint8Array(d.model), { executionProviders: [d.gpu ? 'webgpu' : 'wasm'], graphOptimizationLevel: 'all', enableCpuMemArena: false }); d.model = null; self.postMessage({ ready: true });
    } else if (d.op === 'warp') { if (!self.Warp) importScripts('warp.js'); const o = Warp.run(d.ch, d.r, d.semis, d.kind); self.postMessage({ ch: o }, o.map(c => c.buffer)); }
    else if (d.op === 'song') self.postMessage({ id: d.id, song: await song(d) });
    else {
      const { L, R } = d, mix = new Float32Array(2 * N); mix.set(L); mix.set(R, N);
      const r = await ses.run({ mix: new ort.Tensor('float32', mix, [1, 2, N]), spec: new ort.Tensor('float32', spec(L, R), [1, 4, B, T]) }), fq = r.freq.data, tm = r.time.data, out = [];
      for (let p = 0; p < P; p++) { const l = tm.slice(p * 2 * N, (p * 2 + 1) * N), q = tm.slice((p * 2 + 1) * N, (p * 2 + 2) * N); unspec(fq, p, l, q); out.push(l, q); } r.freq.dispose?.(); r.time.dispose?.();
      if (!Number.isFinite(out[0][1000] + out[6][N >> 1])) throw new Error('bad output'); self.postMessage({ id: d.id, out }, out.map(a => a.buffer));
    }
  } catch (err) { self.postMessage({ id: d.id, err: String(err && err.message || err) }); }
};
