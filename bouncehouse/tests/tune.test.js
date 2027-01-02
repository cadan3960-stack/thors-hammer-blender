// node tests/tune.test.js : sings known wrong notes, checks the tuner lands them in key.
const T = require('../js/tune.js'), assert = require('assert'), sr = 44100;
let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
const pcs = [0, 2, 3, 5, 7, 8, 10], want = [60, 63, 65, 67, 70, 68, 67, 55, 72];
const notes = want.map((m, i) => ({ t: .1 + i * .62, d: .55, m, v: 'aoeiu'[i % 5], c: 1 }));
const x = T.demoVoice(sr, notes, rnd);
let t0 = Date.now(); const an = T.analyze(x, sr); const ta = Date.now() - t0;
const mid = (a, n) => { const o = []; for (let t = n.t + .2; t < n.t + n.d - .08; t += .01) { const f = a.f0[Math.round(t / .01)]; if (f) o.push(f); } o.sort((p, q) => p - q); return o; };
const cents = a => notes.map((n, i) => { const o = mid(a, n); return o.length ? Math.round(100 * (o[o.length >> 1] - want[i])) : NaN; });
const spread = a => notes.map(n => { const o = mid(a, n); return Math.round(100 * (o[Math.floor(o.length * .9)] - o[Math.floor(o.length * .1)])); });
console.log('before (cents off)', cents(an).join(' '), '| wobble', spread(an).join(' '), '| notes', an.notes.length);
t0 = Date.now(); const [y] = T.retune(x, sr, an, { amount: 1, speed: 0, pcs }); const tr = Date.now() - t0;
const a2 = T.analyze(y, sr); console.log('hard tune        ', cents(a2).join(' '), '| wobble', spread(a2).join(' '));
cents(a2).forEach(c => assert(Math.abs(c) < 12, 'hard tune off by ' + c)); spread(a2).forEach(c => assert(c < 25));
const [z] = T.retune(x, sr, an, { amount: .7, speed: 90, pcs }); const a3 = T.analyze(z, sr); console.log('natural          ', cents(a3).join(' '), '| wobble', spread(a3).join(' '));
const ix = an.notes.findIndex(n => n.a <= notes[2].t + .3 && n.b > notes[2].t + .3); const [e] = T.retune(x, sr, an, { amount: 1, speed: 0, pcs }, { [ix]: 68 }); const ec = cents(T.analyze(e, sr))[2]; console.log('edited note 65->68:', ec); assert(Math.abs(ec - 300) < 15);
const h = T.retune(x, sr, an, { amount: 1, speed: 0, pcs, harm: [2, 4] }); assert(h.length === 2 && h[0].every(Number.isFinite));
const [oct] = T.retune(x, sr, an, { amount: 1, speed: 0, pcs, shift: -5 }); const oc = cents(T.analyze(oct, sr)); console.log('shift -5         ', oc.join(' ')); 
const L = new T.LiveTuner(sr); L.set({ pcs, speed: 0, amount: 1 }); const lv = new Float32Array(x.length); for (let i = 0; i + 128 <= x.length; i += 128) L.process(x.subarray(i, i + 128), lv.subarray(i, i + 128));
const al = T.analyze(lv, sr), lc = cents(al); console.log('live             ', lc.join(' '), '| wobble', spread(al).join(' ')); lc.forEach(c => assert(Math.abs(c) < 25, 'live off by ' + c));
const rms = a => Math.sqrt(a.reduce((p, q) => p + q * q, 0) / a.length); console.log('level in/out/live', rms(x).toFixed(3), rms(y).toFixed(3), rms(lv).toFixed(3)); assert(rms(y) / rms(x) > .7 && rms(y) / rms(x) < 1.4);
let jump = 0, ij = 0; for (let i = 1; i < x.length; i++) { jump = Math.max(jump, Math.abs(y[i] - y[i - 1])); ij = Math.max(ij, Math.abs(x[i] - x[i - 1])); } console.log('largest sample step in/out', ij.toFixed(3), jump.toFixed(3));
console.log('key', T.findKey(a2), `| ${(x.length / sr).toFixed(1)}s audio: analyze ${ta}ms, retune ${tr}ms`);

// singers who are off the same way all along: the note they meant is found, in a recording and live
const P = [0, 2, 3, 5, 7, 8, 10], g = () => rnd() + rnd() + rnd() - 1.5; for (const [bias, need, lneed] of [[0, .99, .99], [-.35, .99, .97], [-.55, .9, .8], [.45, .95, .82]]) { let ok = 0, n = 0, lo = 0, ln = 0; for (let r = 0; r < 4; r++) { let d = 31, t = .1; const ns = []; for (let i = 0; i < 20; i++) { d = Math.max(25, Math.min(37, d + Math.round(g() * 2.2))); const w = 12 * Math.floor(d / 7) + P[d % 7], l = [.2, .3, .3, .45, .7][Math.floor(rnd() * 5)]; ns.push({ t, d: l, w, m: w + bias + .17 * g(), v: 'aoeiu'[i % 5] }); t += l + (rnd() < .35 ? .08 : 0); }
  const v = T.demoVoice(sr, ns, () => .5), q = T.analyze(v, sr), c = T.curve(q, { amount: 1, speed: 0, pcs: P }); for (const z of ns) for (let u = z.t + .06; u < z.t + z.d - .03; u += .01) { const i = Math.round(u / .01); if (q.f0[i]) { n++; if (Math.abs(q.f0[i] + c[i] - z.w) < .3) ok++; } }
  const E = new T.LiveTuner(sr), o = new Float32Array(128); E.set({ amount: 1, speed: 0, pcs: P }); for (let i = 0; i + 128 <= v.length; i += 128) { E.process(v.subarray(i, i + 128), o); const z = ns.find(z => i / sr > z.t + .07 && i / sr < z.t + z.d - .02); if (z && E.target) { ln++; if (E.target === z.w) lo++; } } }
  console.log(`singer ${bias * 100} cents off: right note ${(100 * ok / n).toFixed(1)}%, live ${(100 * lo / ln).toFixed(1)}%`); assert(ok / n >= need && lo / ln >= lneed); }
// own vibrato survives when asked for, and is ironed out when not
{ const v = T.demoVoice(sr, [{ t: .1, d: 1.6, m: 64.3, v: 'a' }], () => .5), q = T.analyze(v, sr), w = o => { const f = T.analyze(T.retune(v, sr, q, { amount: 1, pcs: P.concat(4), ...o })[0], sr).f0.slice(60, 155).sort(); return Math.round(100 * (f[90] - f[5])); }, a = w({ speed: 0 }), b = w({ speed: 45, keep: 1 }), c = w({ speed: 45 }); console.log('vibrato left', a, 'kept', b, 'without keep', c); assert(a < 6 && b > 28 && b > c); }
// noise goes down in the gaps and the voice is no worse for it
{ const v = new Float32Array(x.length + 2 * sr); v.set(x, sr); const nz = Float32Array.from(v, () => (rnd() - .5) * .03), y = T.clean(v.map((q, i) => q + nz[i]), sr, 1), e = (f, a, b) => { let t = 0; for (let i = a; i < b; i++) t += f(i) ** 2; return 10 * Math.log10(t + 1e-12); }; const gap = e(i => nz[i], 9000, 36000) - e(i => y[i], 9000, 36000), A = Math.round(1.1 * sr), B = Math.round(6.5 * sr), voice = e(i => nz[i], A, B) - e(i => y[i] - v[i], A, B); console.log('noise down by', gap.toFixed(1), 'dB in gaps, voice cleaner by', voice.toFixed(1), 'dB'); assert(gap > 18 && voice > 0); }
// any pitch track at all: it ends, and nothing comes out broken (real singing once sent this round in circles)
for (let k = 0; k < 60; k++) { const v = x.subarray(0, sr), f0 = new Float32Array(100); let i = 0; while (i < 100) { const l = 1 + Math.floor(rnd() * 12), m = rnd() < .4 ? 0 : 38 + rnd() * 44; for (let j = 0; j < l && i < 100; j++, i++) f0[i] = m && m + rnd() * .4; } const q = { hop: .01, f0, rms: new Float32Array(100).fill(.1), notes: T.segment(f0) }, y = T.retune(v, sr, q, { amount: 1, speed: 0, pcs: P, shift: [0, 5, 12, -12][k % 4], formant: k % 3 - 1, harm: k % 5 ? [] : [2] })[0]; assert(y.length === v.length && y.every(Number.isFinite)); }
// moves made on the old numbering find their note again
{ const k = an.notes.findIndex(n => n.a < notes[4].t + .3 && n.b > notes[4].t + .3), r = T.renumber(an, { [k]: 72 }); assert(r[k] === 72 && Object.keys(r).length === 1, JSON.stringify(r)); }
console.log('ok');
