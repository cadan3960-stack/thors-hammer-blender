/* Every playable sound: 64 sampled instruments, 7 sampled kits, 12 synths, 5 synthesised drum kits. */
(function (root) {
  'use strict';
  const CATS = {
    Keys: [['piano', 'Grand piano'], ['honky', 'Honky-tonk piano'], ['rhodes', 'Electric piano'], ['fmep', 'FM keys'], ['organ', 'Drawbar organ'], ['church', 'Church organ'], ['clav', 'Clavinet'], ['harpsi', 'Harpsichord'], ['celesta', 'Celesta'], ['accordion', 'Accordion']],
    Guitar: [['nylon', 'Nylon guitar'], ['steel', 'Acoustic guitar'], ['clean', 'Clean electric guitar'], ['jazzgtr', 'Jazz guitar'], ['muted', 'Muted guitar'], ['overdrive', 'Overdrive guitar'], ['dist', 'Distortion guitar'], ['banjo', 'Banjo'], ['harp', 'Harp']],
    Bass: [['finger', 'Finger bass'], ['pick', 'Pick bass'], ['slap', 'Slap bass'], ['fretless', 'Fretless bass'], ['upright', 'Upright bass'], ['y_808', '808 bass'], ['y_sub', 'Sub bass'], ['y_reese', 'Reese bass'], ['y_acid', 'Acid bass']],
    Synth: [['y_lead', 'Saw lead'], ['y_square', 'Square lead'], ['y_super', 'Supersaw'], ['y_pluck', 'Pluck'], ['y_pad', 'Warm pad'], ['y_glass', 'Glass bell'], ['y_cow', 'Phonk cowbell'], ['y_wobble', 'Wobble']],
    Strings: [['violin', 'Violin'], ['viola', 'Viola'], ['cello', 'Cello'], ['strings', 'String section'], ['pizz', 'Pizzicato strings'], ['fiddle', 'Fiddle']],
    Brass: [['trumpet', 'Trumpet'], ['mutetpt', 'Muted trumpet'], ['trombone', 'Trombone'], ['horn', 'French horn'], ['tuba', 'Tuba'], ['brass', 'Brass section']],
    Winds: [['flute', 'Flute'], ['piccolo', 'Piccolo'], ['recorder', 'Recorder'], ['clarinet', 'Clarinet'], ['oboe', 'Oboe'], ['bassoon', 'Bassoon'], ['sopsax', 'Soprano sax'], ['alto', 'Alto sax'], ['tenor', 'Tenor sax'], ['harmonica', 'Harmonica'], ['panflute', 'Pan flute'], ['ocarina', 'Ocarina'], ['bagpipe', 'Bagpipes']],
    Mallets: [['bells', 'Tubular bells'], ['musicbox', 'Music box'], ['vibes', 'Vibraphone'], ['marimba', 'Marimba'], ['xylo', 'Xylophone'], ['kalimba', 'Kalimba'], ['steelpan', 'Steel drums'], ['timpani', 'Timpani'], ['dulcimer', 'Dulcimer']],
    World: [['sitar', 'Sitar'], ['koto', 'Koto'], ['shamisen', 'Shamisen'], ['shaku', 'Shakuhachi']],
    Voices: [['choir', 'Choir'], ['oohs', 'Vocal oohs']],
    Drums: [['s_808', '808 kit'], ['s_drill', 'Drill kit'], ['s_house', 'House kit'], ['s_dusty', 'Dusty kit'], ['s_phonk', 'Phonk kit'], ['k_studio', 'Studio drums'], ['k_room', 'Room drums'], ['k_power', 'Rock drums'], ['k_jazz', 'Jazz drums'], ['k_brush', 'Brush drums'], ['k_electro', 'Electronic drums'], ['k_orch', 'Orchestral percussion']]
  };
  const NAME = {}, CAT = {}; for (const c in CATS) for (const [id, n] of CATS[c]) { NAME[id] = n; CAT[id] = c; }
  const isDrum = id => CAT[id] === 'Drums';
  // measured by tests/loudness.js so every sound sits at the same level
  const GAIN = { piano: 0.42, honky: 0.99, rhodes: 0.26, fmep: 0.48, organ: 0.48, church: 0.63, clav: 0.75, harpsi: 0.49, celesta: 0.41, accordion: 0.58, nylon: 0.73, steel: 0.9, clean: 0.8, jazzgtr: 0.65, muted: 1.5, overdrive: 0.46, dist: 0.49, banjo: 0.65, harp: 0.61, finger: 1.04, pick: 1.19, slap: 1.53, fretless: 0.99, upright: 1.1, y_808: 0.37, y_sub: 0.54, y_reese: 0.97, y_acid: 2.6, y_lead: 1.36, y_square: 1.04, y_super: 1.46, y_pluck: 1.26, y_pad: 0.99, y_glass: 0.53, y_cow: 2.53, y_wobble: 0.44, violin: 0.46, viola: 0.48, cello: 0.51, strings: 0.51, pizz: 0.54, fiddle: 0.46, trumpet: 0.94, mutetpt: 0.51, trombone: 0.37, horn: 0.36, tuba: 1.5, brass: 0.59, flute: 0.46, piccolo: 0.29, recorder: 0.36, clarinet: 0.53, oboe: 0.48, bassoon: 0.39, sopsax: 0.49, alto: 0.51, tenor: 0.41, harmonica: 0.58, panflute: 0.32, ocarina: 0.27, bagpipe: 0.51, bells: 0.63, musicbox: 0.71, vibes: 0.97, marimba: 0.37, xylo: 1.43, kalimba: 0.58, steelpan: 0.65, timpani: 1.75, dulcimer: 1.09, sitar: 0.71, koto: 1.1, shamisen: 1.27, shaku: 0.32, choir: 0.51, oohs: 0.41, s_808: 0.58, s_drill: 0.65, s_house: 0.77, s_dusty: 0.87, s_phonk: 0.56, k_studio: 2.6, k_room: 2.6, k_power: 1.63, k_jazz: 2.21, k_brush: 2.28, k_electro: 1.99, k_orch: 1.8 };

  /* ---- synthesised drum hits, drawn straight into sample arrays ---- */
  const SR = 44100, hits = {};
  const KIT = {
    s_808: { k: [165, 48, .035, .62, 1.6], s: [185, .17, .55], c: 1, h: .045, o: .32, bright: 1 },
    s_drill: { k: [190, 52, .025, .4, 2.4], s: [215, .13, .5], c: .8, h: .03, o: .22, bright: 1.15 },
    s_house: { k: [210, 50, .03, .3, 2], s: [200, .15, .6], c: 1, h: .05, o: .26, bright: 1 },
    s_dusty: { k: [140, 58, .03, .2, 2.6], s: [190, .13, .75], c: .7, h: .04, o: .18, bright: .55, dust: 1 },
    s_phonk: { k: [200, 46, .04, .45, 5], s: [170, .2, .7], c: 1.2, h: .04, o: .25, bright: 1.1 }
  };
  function drumHit(kit, pad) {
    const K = KIT[kit], r = root.Music.rng(pad * 131 + kit.length), noise = () => r() * 2 - 1;
    const mk = (sec, f) => { const n = Math.floor(sec * SR), o = new Float32Array(n); for (let i = 0; i < n; i++) o[i] = f(i / SR, i); return o; };
    const hp = (a, fc) => { const k = Math.exp(-2 * Math.PI * fc / SR); let x = 0, y = 0; for (let i = 0; i < a.length; i++) { const v = a[i]; y = k * (y + v - x); x = v; a[i] = y; } return a; };
    const lp = (a, fc) => { const k = 1 - Math.exp(-2 * Math.PI * fc / SR); let y = 0; for (let i = 0; i < a.length; i++) a[i] = y += k * (a[i] - y); return a; };
    const bp = (a, f, q) => { const w = 2 * Math.PI * f / SR, al = Math.sin(w) / 2 / q, a0 = 1 + al, c = Math.cos(w); let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < a.length; i++) { const x = a[i], y = (al * x - al * x2 + 2 * c * y1 - (1 - al) * y2) / a0; x2 = x1; x1 = x; y2 = y1; y1 = y; a[i] = y; } return a; };
    const add = (a, b, g = 1) => { for (let i = 0; i < Math.min(a.length, b.length); i++) a[i] += b[i] * g; return a; };
    const tone = (sec, f0, f1, tau, dec, dr = 1) => { let ph = 0; return mk(sec, t => { ph += (f1 + (f0 - f1) * Math.exp(-t / tau)) / SR; return Math.tanh(Math.sin(2 * Math.PI * ph) * dr) * Math.exp(-t / dec) * Math.min(1, t / .0012); }); };
    const metal = (sec, dec, base = 1) => { const F = [205.3, 304.4, 369.6, 522.7, 540, 800].map(f => f * base * 1.9), a = mk(sec, t => { let s = 0; for (const f of F) s += (t * f) % 1 < .5 ? 1 : -1; return (s / 6 + noise() * .35) * Math.exp(-t / dec) * Math.min(1, t / .0008); }); return hp(hp(a, 6500), 6500); };
    let a, g = .8;
    switch (pad) {
      case 36: { const [f0, f1, tau, dec, dr] = K.k; a = tone(dec * 3.2, f0, f1, tau, dec, dr); add(a, lp(mk(.012, t => noise() * (1 - t / .012)), 5000), .35); g = .98; break; }
      case 38: { const [f, d, n] = K.s; a = mk(d * 4, () => 0); add(a, tone(d * 3, f * 1.7, f, .012, d * .55, 1.4), .7); add(a, hp(mk(d * 4, t => noise() * Math.exp(-t / d)), 1100), n); g = .85; break; }
      case 39: { a = mk(.42, t => { let e = 0; for (const z of [0, .011, .022]) if (t >= z) e = Math.exp(-(t - z) / .006); if (t > .031) e = Math.max(e, Math.exp(-(t - .031) / .085) * .85); return noise() * e; }); a = add(bp(a.slice(), 1250, 1.1), hp(a, 2500), .3); g = .82 * Math.min(1, K.c); break; }
      case 37: a = add(tone(.09, 1750, 1700, .01, .014, 2), bp(mk(.09, t => noise() * Math.exp(-t / .008)), 2500, 2), .8); g = .6; break;
      case 42: a = metal(K.h * 6, K.h); g = .5; break;
      case 46: a = metal(K.o * 4, K.o); g = .48; break;
      case 51: a = add(metal(1.2, .4, 1.25), tone(1.2, 3100, 3100, 1, .25), .12); g = .36; break;
      case 49: a = hp(mk(1.9, t => noise() * Math.exp(-t / .5)), 3800); add(a, metal(1.9, .6, 1.4), .7); g = .5; break;
      case 45: a = tone(.6, 150, 82, .05, .17, 1.3); g = .8; break;
      case 47: a = tone(.5, 210, 118, .05, .15, 1.3); g = .78; break;
      case 50: a = tone(.45, 290, 168, .045, .13, 1.3); g = .75; break;
      case 54: a = hp(mk(.25, t => noise() * (Math.exp(-t / .02) + .5 * Math.exp(-Math.abs(t - .045) / .02))), 7000); g = .45; break;
      case 70: a = hp(mk(.12, t => noise() * Math.sin(Math.PI * Math.min(1, t / .09)) ** 2), 5500); g = .4; break;
      case 56: a = bp(mk(.45, t => (((t * 562) % 1 < .5 ? 1 : -1) + ((t * 845) % 1 < .5 ? 1 : -1)) * (Math.exp(-t / .02) + .4 * Math.exp(-t / .12))), 1500, 1); g = .55; break;
      case 63: a = tone(.3, 390, 330, .015, .075, 1.2); g = .65; break;
      default: a = tone(.4, 260, 205, .02, .11, 1.2); g = .7;
    }
    if (K.bright < 1) { lp(a, 7500); lp(a, 9000); }
    if (K.dust) for (let i = 0; i < a.length; i++) a[i] = Math.round(a[i - i % 2] * 90) / 90;
    let pk = 1e-6; for (const v of a) pk = Math.max(pk, Math.abs(v)); const n = a.length, f = Math.min(400, n); for (let i = 0; i < n; i++) a[i] *= g / pk * (i > n - f ? (n - i) / f : 1);
    return a;
  }

  /* ---- loading ---- */
  const cache = {}, state = {};
  const toBuf = (a, sr) => { const b = new AudioBuffer({ length: Math.max(1, a.length), numberOfChannels: 1, sampleRate: sr }); b.copyToChannel(a, 0); return b; };
  /* a kit cut from a split song; make() returns {pad: AudioBuffer} */
  const OWN = {}, stock = CATS.Drums; function setKits(list) { for (const id in OWN) { delete OWN[id]; delete cache[id]; delete state[id]; delete NAME[id]; delete CAT[id]; } for (const [id, name, make] of list) { OWN[id] = make; NAME[id] = name; CAT[id] = 'Drums'; GAIN[id] = 1; } CATS.Drums = [...list.map(k => [k[0], k[1]]), ...stock]; }
  /* instruments made from the song's own recordings; make() returns { p, buf, ls, le } */
  const MINE = {}; function setOwn(list) { for (const id in MINE) { delete MINE[id]; delete cache[id]; delete state[id]; delete NAME[id]; delete CAT[id]; } for (const [id, name, make] of list) { MINE[id] = make; NAME[id] = name; CAT[id] = 'Mine'; GAIN[id] = .9; } delete CATS.Mine; if (list.length) CATS.Mine = list.map(k => [k[0], k[1]]); }
  function load(id, ctx) {
    if (cache[id]) return cache[id]; if (MINE[id]) { const z = MINE[id](); state[id] = { zones: [z], sus: !!z.le }; return cache[id] = Promise.resolve(state[id]); }
    if (OWN[id]) { state[id] = { drum: OWN[id]() }; return cache[id] = Promise.resolve(state[id]); }
    if (id.startsWith('y_')) { state[id] = { synth: true }; return cache[id] = Promise.resolve(state[id]); }
    if (id.startsWith('s_')) { const z = {}; for (const [p] of root.Music.DRUMS) z[p] = toBuf(drumHit(id, p), SR); state[id] = { drum: z }; return cache[id] = Promise.resolve(state[id]); }
    const map = SOUNDMAP[id];
    return cache[id] = fetch('sounds/' + id + '.mp3').then(r => { if (!r.ok) throw new Error('sound ' + r.status); return r.arrayBuffer(); }).then(b => ctx.decodeAudioData(b)).then(buf => {
      const x = buf.getChannelData(0), sr = buf.sampleRate, z = map.n.map(([p, at, len]) => {
        // decoders pad mp3 differently, so find the real onset near the expected spot
        let i0 = Math.max(0, Math.floor((at - .06) * sr)), i1 = Math.floor((at + .07) * sr), pk = 0; const end = Math.min(x.length, Math.floor((at + len) * sr));
        for (let i = i0; i < end; i++) pk = Math.max(pk, Math.abs(x[i])); let on = i0; while (on < i1 && Math.abs(x[on]) < pk * .012) on++; on = Math.max(i0, on - 60);
        const a = x.slice(on, end), o = { p }; for (let i = 0; i < 60 && i < a.length; i++) a[i] *= i / 60;
        if (map.sus) { const X = Math.floor(.28 * sr), e = a.length - Math.floor(.09 * sr), s = Math.floor(a.length * .42); for (let i = 0; i < X; i++) { const u = i / X * Math.PI / 2; a[e - X + i] = a[e - X + i] * Math.cos(u) + a[s - X + i] * Math.sin(u); } o.ls = s / sr; o.le = e / sr; }
        o.buf = toBuf(a, sr); return o;
      });
      if (isDrum(id)) { const d = {}; z.forEach(q => d[q.p] = q.buf); state[id] = { drum: d }; } else state[id] = { zones: z, sus: map.sus };
      return state[id];
    }).catch(e => { delete cache[id]; throw e; });
  }

  /* ---- playing one note ---- */
  const SY = { // osc list [type, detune cents, octave, gain], filter [base Hz, env Hz, decay, Q], amp [attack, decay, sustain, release]
    y_sub: { o: [['sine', 0, 0, .9], ['triangle', 0, 0, .25]], f: [600, 0, .1, 0], a: [.004, .2, .9, .06], g: .8 },
    y_reese: { o: [['sawtooth', -16, 0, .4], ['sawtooth', 15, 0, .4], ['sawtooth', 3, 1, .12], ['sine', 0, 0, .5]], f: [520, 500, .5, 1], a: [.01, .3, .9, .1], g: .55 },
    y_acid: { o: [['sawtooth', 0, 1, .6]], f: [260, 2600, .17, 13], a: [.003, .25, .6, .05], g: .4 },
    y_lead: { o: [['sawtooth', -7, 0, .4], ['sawtooth', 7, 0, .4], ['square', 0, 0, .15]], f: [3200, 2200, .3, 1], a: [.008, .3, .75, .15], g: .32, vib: 1 },
    y_square: { o: [['square', 0, 0, .5], ['square', 6, 0, .2]], f: [3600, 1500, .2, 1], a: [.004, .2, .7, .08], g: .3, vib: 1 },
    y_super: { o: [-24, -15, -7, 0, 8, 16, 25].map(d => ['sawtooth', d, 0, .2]).concat([['sawtooth', 5, -1, .16]]), f: [4200, 2500, .5, .5], a: [.02, .4, .85, .3], g: .3 },
    y_pluck: { o: [['sawtooth', -6, 0, .5], ['square', 6, 0, .3]], f: [420, 5200, .12, 3], a: [.002, .32, 0, .2], g: .5 },
    y_pad: { o: [['sawtooth', -11, 0, .25], ['sawtooth', 10, 0, .25], ['triangle', 0, 0, .3], ['sawtooth', 4, -1, .14]], f: [750, 700, 1.4, .7], a: [.32, .5, .85, .7], g: .42 },
    y_glass: { fm: [3.5, 2.2, .7], a: [.002, 1.5, 0, .6], g: .42 }, y_cow: { o: [['square', 0, 0, .5], ['square', 702, 0, .42]], f: [2600, 1800, .05, 3], bp: 1, a: [.001, .26, .0, .08], g: .85 },
    y_wobble: { o: [['sawtooth', -9, -1, .4], ['square', 8, -1, .3], ['sine', 0, -1, .4]], f: [350, 0, .1, 7], a: [.01, .2, .9, .08], g: .5, lfo: 1 }
  };
  const open = new WeakMap(); // open hats per channel, so a closed hat cuts them
  let shaped;
  function play(ctx, dest, id, p, v, when, dur, bpm = 120) {
    const st = state[id]; if (!st) return null; const t = Math.max(when, ctx.currentTime), g = ctx.createGain(), amp = Math.pow(v, 1.35) * (GAIN[id] || .7);
    g.connect(dest);
    if (st.drum) {
      const b = st.drum[p] || st.drum[36], s = ctx.createBufferSource(); s.buffer = b; g.gain.value = Math.pow(v, 1.2) * (GAIN[id] || .85); s.connect(g); s.start(t);
      if (p === 42 || p === 46) { const l = open.get(dest); if (l && l.t < t) { l.g.gain.setTargetAtTime(0, t, .012); } open.set(dest, p === 46 ? { g, t } : null); }
      s.onended = () => g.disconnect(); return { off() {}, kill() { try { s.stop(); } catch { } } };
    }
    if (st.zones) {
      let z = st.zones[0]; for (const q of st.zones) if (Math.abs(q.p - p) < Math.abs(z.p - p)) z = q;
      const s = ctx.createBufferSource(); s.buffer = z.buf; s.playbackRate.value = 2 ** ((p - z.p) / 12); if (z.le) { s.loop = true; s.loopStart = z.ls; s.loopEnd = z.le; }
      let out = s; if (v < .72) { const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = 0; f.frequency.value = 1400 + 14000 * v * v; s.connect(f); out = f; }
      out.connect(g); g.gain.setValueAtTime(amp, t); s.start(t); const rel = st.sus ? .09 : CAT[id] === 'Mallets' ? .5 : .13;
      const off = at => { const a = Math.max(at, t + .02); g.gain.setTargetAtTime(0, a, rel); s.stop(a + rel * 7); };
      s.onended = () => g.disconnect(); if (dur != null) off(t + dur); return { off: a => off(a ?? ctx.currentTime), kill() { try { s.stop(); } catch { } } };
    }
    const f0 = 440 * 2 ** ((p - 69) / 12), src = [];
    if (id === 'y_808') {
      if (!shaped) { shaped = new Float32Array(1025); for (let i = 0; i < 1025; i++) { const x = i / 512 - 1; shaped[i] = Math.tanh(x * 2.6) / Math.tanh(2.6); } }
      const o = ctx.createOscillator(), w = ctx.createWaveShaper(), e = ctx.createGain(); w.curve = shaped; o.frequency.setValueAtTime(f0 * 3.2, t); o.frequency.exponentialRampToValueAtTime(f0, t + .055);
      e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(1, t + .003); e.gain.setTargetAtTime(.0, t + .05, 1.05); o.connect(e); e.connect(w); w.connect(g); g.gain.setValueAtTime(amp, t); o.start(t); src.push(o);
      const off = a => { g.gain.setTargetAtTime(0, Math.max(a, t + .03), .035); o.stop(Math.max(a, t + .03) + .3); }; o.onended = () => g.disconnect(); if (dur != null) off(t + dur); return { off: a => off(a ?? ctx.currentTime), kill() { try { o.stop(); } catch { } } };
    }
    const S = SY[id] || SY.y_lead, [A, De, Su, Re] = S.a, pk = amp * S.g; let sum = g;
    if (S.fm) { const [ratio, idx, dec] = S.fm, c = ctx.createOscillator(), m = ctx.createOscillator(), mg = ctx.createGain(); c.frequency.value = f0; m.frequency.value = f0 * ratio; mg.gain.setValueAtTime(f0 * idx, t); mg.gain.setTargetAtTime(f0 * .05, t, dec); m.connect(mg); mg.connect(c.frequency); c.connect(g); src.push(c, m); }
    else {
      const f = ctx.createBiquadFilter(), [b, e, d, q] = S.f; f.type = S.bp ? 'bandpass' : 'lowpass'; f.Q.value = S.bp ? .8 : q; const kt = Math.min(2.2, Math.max(.7, f0 / 260)); f.frequency.setValueAtTime(Math.min(18000, (b + e * (.4 + .6 * v)) * kt), t); if (e) f.frequency.setTargetAtTime(b * kt, t + .005, d); f.connect(g); sum = f;
      if (S.lfo) { const l = ctx.createOscillator(), lg = ctx.createGain(); l.frequency.value = bpm / 60 * 2; lg.gain.value = 1100; f.frequency.value = 1300; f.frequency.setValueAtTime(1300, t); l.connect(lg); lg.connect(f.frequency); src.push(l); }
      let vg; if (S.vib) { const l = ctx.createOscillator(); vg = ctx.createGain(); l.frequency.value = 5.4; vg.gain.setValueAtTime(0, t); vg.gain.setTargetAtTime(9, t + .25, .2); l.connect(vg); src.push(l); }
      for (const [ty, dt, oc, gn] of S.o) { const o = ctx.createOscillator(), og = ctx.createGain(); o.type = ty; o.frequency.value = f0 * 2 ** oc; o.detune.value = dt; og.gain.value = gn; if (vg) vg.connect(o.detune); o.connect(og); og.connect(sum); src.push(o); }
    }
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(pk, t + A); g.gain.setTargetAtTime(pk * Su, t + A, De / 2.2); src.forEach(o => o.start(t));
    const off = a => { a = Math.max(a, t + A * .6 + .01); if (g.gain.cancelAndHoldAtTime) g.gain.cancelAndHoldAtTime(a); g.gain.setTargetAtTime(0, a, Re / 2.5); src.forEach(o => o.stop(a + Re * 2.5 + .05)); };
    src[0].onended = () => g.disconnect(); if (dur != null) off(t + dur); return { off: a => off(a ?? ctx.currentTime), kill() { src.forEach(o => { try { o.stop(); } catch { } }); } };
  }
  root.Inst = { setKits, setOwn, CATS, NAME, CAT, isDrum, load, play, ready: id => !!state[id], drumHit, toBuf, GAIN: id => GAIN[id] || (isDrum(id) ? .85 : .7) };
})(window);
