// node tests/warp.test.js : speed and pitch changes on sounds whose answer is known
const assert = require('assert'); require('../js/fft.js'); const W = require('../js/warp.js'), SR = 44100, db = v => 20 * Math.log10(v);
const tone = (x, a, d, f, v = .2) => { for (let i = 0; i < d * SR; i++) { const j = Math.round(a * SR) + i; if (j < x.length) x[j] += v * Math.sin(2 * Math.PI * f * i / SR) * Math.min(1, i / 200, (d * SR - i) / 400); } };
const power = (x, f, a = 0, b = x.length) => { let r = 0, i = 0; for (let k = a; k < b; k++) { r += x[k] * Math.cos(2 * Math.PI * f * k / SR); i += x[k] * Math.sin(2 * Math.PI * f * k / SR); } return 2 * Math.hypot(r, i) / (b - a); };
const rmsIn = (x, a, b) => { let s = 0; for (let i = a; i < b; i++) s += x[i] * x[i]; return Math.sqrt(s / (b - a)); };
for (const [kind, notes] of [['chords', [220, 277.18, 329.63]], ['solo', [196]]]) for (const [r, s] of [[1.25, 0], [.8, 0], [1, 3], [1.15, -4]]) {
  const L = new Float32Array(SR * 4), R = new Float32Array(SR * 4); notes.forEach((f, i) => { tone(L, 0, 4, f, .2); tone(R, 0, 4, f, i ? .1 : .2); }); const o = W.run([L, R], r, s, kind), k = 2 ** (s / 12), n = o[0].length, a = Math.round(n * .2), b = Math.round(n * .8);
  assert.strictEqual(n, Math.round(SR * 4 * r)); let lo = 1e9, hi = 0; for (let i = a; i < b; i += 4410) { const v = rmsIn(o[0], i, i + 8820); lo = Math.min(lo, v); hi = Math.max(hi, v); } const step = db(hi / lo), lv = db(rmsIn(o[0], a, b) / rmsIn(L, SR, 3 * SR)), bal = db(rmsIn(o[1], a, b) / rmsIn(R, SR, 3 * SR));
  const best = notes.map(f => { let m = 0, at = 0; for (let c = -30; c <= 30; c += 2) { const p = power(o[0], f * k * 2 ** (c / 1200), a, a + SR); if (p > m) { m = p; at = c; } } return at; });
  console.log(kind, 'x' + r, s, 'level', lv.toFixed(2), 'right', bal.toFixed(2), 'wobble', step.toFixed(2), 'dB, cents off', best.join(' ')); assert(Math.abs(lv) < .6 && Math.abs(bal) < .8 && step < 1.6); assert(best.every(c => Math.abs(c) <= 6));
}
for (const kind of ['drums', 'chords']) for (const r of [1.3, .75]) { // every hit has to land where the new tempo puts it, once
  const x = new Float32Array(SR * 6), at = []; let q = 7; const rnd = () => (q = q * 16807 % 2147483647) / 2147483647 - .5; for (let t = .3; t < 5.6; t += .24) { at.push(t); for (let i = 0; i < 6000; i++) x[Math.round(t * SR) + i] += (.7 * Math.sin(2 * Math.PI * 70 * i / SR) + rnd() * Math.exp(-i / 300)) * Math.exp(-i / 1500); }
  const [o] = W.run([x], r, 0, kind), found = W.attacks(o), off = at.map(t => Math.min(...found.map(f => Math.abs(f / SR - t * r)))), bad = Math.max(...off) * 1000; const pk = at.map(t => { let m = 0; for (let i = Math.round(t * r * SR) - 50; i < Math.round(t * r * SR) + 900; i++) m = Math.max(m, Math.abs(o[i] || 0)); return m; }), pk0 = at.map(t => { let m = 0; for (let i = Math.round(t * SR); i < Math.round(t * SR) + 900; i++) m = Math.max(m, Math.abs(x[i])); return m; }), dv = Math.max(...pk.map((p, i) => Math.abs(db(p / pk0[i]))));
  console.log(kind, 'hits x' + r, 'heard', found.length, 'of', at.length, 'latest', bad.toFixed(1), 'ms, punch within', dv.toFixed(1), 'dB'); assert(found.length === at.length && bad < 4 && dv < (kind === 'drums' ? 1.5 : 3));
}
{ const x = new Float32Array(SR * 30); for (let i = 0; i < 60; i++) tone(x, i / 2, .45, 110 * 2 ** ((i * 7 % 12) / 12)); const t = performance.now(); W.run([x, x], 1.1, 0, 'chords'); const a = performance.now(); W.run([x, x], 1.1, 0, 'solo'); console.log('30 s of stereo: chords', Math.round(a - t), 'ms, solo', Math.round(performance.now() - a), 'ms'); }
console.log('all good');
