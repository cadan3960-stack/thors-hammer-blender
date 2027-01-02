/* Song state, undo, saving, transport controls and the arrangement timeline. */
(function (root) {
  'use strict';
  const M = Music, E = Eng, $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const uid = () => Math.random().toString(36).slice(2, 9), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), copy = o => JSON.parse(JSON.stringify(o));
  const COLORS = ['#ffd34d', '#ff7a59', '#ff9ecb', '#8fd6ff', '#c3b0ff', '#7fe3b2', '#ffb066', '#f0ee9a', '#ff7f9d', '#9fe8e8'];
  const IC = {
    clip: '<path d="M5 12h.01M12 12h.01M19 12h.01" stroke-width="3.4"/>',
    undo: '<path d="M8 5L4 9l4 4M4 9h10a5 5 0 0 1 0 10h-3"/>', redo: '<path d="M16 5l4 4-4 4M20 9H10a5 5 0 0 0 0 10h3"/>', home: '<path d="M6 5v14M19 5l-9 7 9 7z"/>', loop: '<path d="M4 11V9a3 3 0 0 1 3-3h12M16 3l3 3-3 3M20 13v2a3 3 0 0 1-3 3H5M8 21l-3-3 3-3"/>', metro: '<path d="M8 3h8l4 18H4zM12 16l6-10M6 16h12"/>',
    split: '<path d="M12 3v18M4 8h4v8H4zM16 8h4v8h-4z"/>', dup: '<path d="M8 8h12v12H8zM4 16V4h12"/>', del: '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>', zoomIn: '<path d="M12 5v14M5 12h14"/>', zoomOut: '<path d="M5 12h14"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>', dots: '<path d="M5 12h.01M12 12h.01M19 12h.01" stroke-width="3"/>',
    house: '<path d="M4 20v-9a3 3 0 0 1 3-3V6a2 2 0 0 1 4 0v2h2V6a2 2 0 0 1 4 0v2a3 3 0 0 1 3 3v9zM9 20v-4a3 3 0 0 1 6 0v4"/>', more: '<path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM16.5 13v7M13 16.5h7"/>', jam: '<path d="M4 4h5v5H4zM10.5 4h3v5h-3zM15 4h5v5h-5zM4 10.5h5v3H4zM10.5 10.5h3v3h-3zM15 10.5h5v3h-5zM4 15h5v5H4zM10.5 15h3v5h-3zM15 15h5v5h-5z"/>', hum: '<path d="M4 14c2-6 4-6 6 0s4 6 6 0 3-5 4-4M17 4v5M20 3v4"/>', wand: '<path d="M4 20L15 9M13 7l4 4M18 3v4M16 5h4M20 12v3M6 5v3M4.500 6.500h3"/>', chop: '<path d="M3 12h2M7 7v10M11 4v16M15 8v8M19 10v4"/>', chords: '<path d="M4 18V6M9 18V9M14 18V4M19 18v-7"/>', moves: '<path d="M3 17c4 0 4-10 9-10s5 7 9 7M3 17h.01M12 7h.01M21 14h.01" />', tuner: '<path d="M4 18a8 8 0 0 1 16 0M12 18l4-7M12 5V3M5 8L4 7M19 8l1-1"/>', film: '<path d="M3 5h18v14H3zM10 9l5 3-5 3z"/>', clock: '<path d="M12 4a8 8 0 1 1-8 8M4 5v5h5M12 8v4l3 2"/>', up: '<path d="M12 16V4M7 9l5-5 5 5M4 16v4h16v-4"/>', gal: '<path d="M4 5h16v14H4zM4 16l5-5 4 4 2-2 5 4M15 9h.01"/>', pen: '<path d="M4 20l1-5L16 4l4 4L9 19z"/>', sets: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9M15 5v4M9 15v4"/>', back: '<path d="M15 5l-7 7 7 7"/>',
    ask: '<path d="M10 4l1.8 5.2L17 11l-5.2 1.8L10 18l-1.8-5.2L3 11l5.2-1.8zM18 3l.8 2.2L21 6l-2.2.8L18 9l-.8-2.2L15 6l2.2-.8zM18 15l.8 2.2L21 18l-2.2.8L18 21l-.8-2.2L15 18l2.2-.8z"/>', parts: '<path d="M3 12h3l2-5 3 10 2-5h2M15 12c3 0 2-7 6-7M15 12h6M15 12c3 0 2 7 6 7"/>', beat: '<path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/>', loops: '<path d="M3 12h2l2-7 4 14 3-10 2 5h5"/>', sounds: '<path d="M3 5h18v14H3zM8 5v8M13 5v8M17 5v8M8 13v6M13 13v6"/>', vocals: '<path d="M12 3a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zM5 11a7 7 0 0 0 14 0M12 18v3"/>', lyrics: '<path d="M5 4h14v16H5zM8 9h8M8 13h8M8 17h4"/>', songs: '<path d="M3 6h6l2 3h10v11H3z"/>', dice: '<path d="M4 4h16v16H4zM8.5 8.5h.01M15.5 15.5h.01M12 12h.01M15.5 8.5h.01M8.5 15.5h.01" stroke-width="2"/>', pl: '<path d="M7 4l13 8-13 8z" fill="currentColor"/>', st: '<path d="M6 6h12v12H6z" fill="currentColor"/>', add: '<path d="M12 5v14M5 12h14"/>', down: '<path d="M6 9l6 6 6-6"/>'
  };
  const icon = k => `<svg viewBox="0 0 24 24" aria-hidden="true">${IC[k]}</svg>`;
  const TUNE = () => ({ on: true, preset: 'studio', amount: .95, speed: 45, keep: .7, clean: 0, notes: null, shift: 0, formant: 0, vib: 0, harm: [], harmVol: .5, key: null, scale: null });
  const PFX = { drums: { comp: .3, reverb: .04 }, bass: { drive: .15, comp: .2 }, chords: { reverb: .28, chorus: .15 }, melody: { reverb: .3, delay: .25 }, pad: { reverb: .45, high: -2 }, vocal: { comp: .55, low: -4, high: 3, reverb: .22, delay: .1 } };
  const PNAME = { drums: 'Drums', bass: 'Bass', chords: 'Chords', melody: 'Melody', pad: 'Pad' }, PVOL = { drums: .8, bass: .72, chords: .8, melody: .85, pad: .6 };

  const App = root.App = { $, $$, esc, uid, clamp, copy, COLORS, icon, TUNE, PFX, PNAME, sel: { t: null, c: null }, ppb: 12, snap: 1, dock: 'edit', panel: 'beat', fns: {} };
  const eng = App.eng = new E.Engine();
  eng.getProject = () => App.p;
  const blank = () => ({ v: 1, id: uid(), name: 'New song', bpm: 120, key: 0, scale: 'minor', swing: 0, loop: { on: false, a: 0, b: 16 }, master: { vol: .9, preset: 'loud' }, lyrics: '', sections: [], tracks: [], gen: null });
  App.blank = blank;
  App.newTrack = (kind, inst, o = {}) => { const used = App.p.tracks.map(t => t.color), color = o.color || COLORS.find(c => !used.includes(c)) || COLORS[App.p.tracks.length % COLORS.length]; const t = { id: uid(), name: kind === 'audio' ? 'Vocals' : Inst.NAME[inst], kind, inst, vol: .75, pan: 0, mute: false, solo: false, fx: { ...E.FX0, ...(kind === 'audio' ? PFX.vocal : { reverb: .15 }) }, clips: [], ...o, color }; if (kind === 'audio') t.tune = o.tune || TUNE(); return t; };
  App.track = id => App.p.tracks.find(t => t.id === (id || App.sel.t)); App.clip = () => { const t = App.track(); return t && t.clips.find(c => c.id === App.sel.c); };
  const sorted = p => p.tracks.sort((a, b) => 0);

  /* ---- generated songs ---- */
  App.applySong = (g, o = {}) => {
    const p = App.p, keep = o.fresh ? [] : p.tracks.filter(t => !t.part), old = Object.fromEntries(p.tracks.filter(t => t.part).map(t => [t.part, t]));
    const mk = t => ({ id: old[t.part]?.id || uid(), name: PNAME[t.part], part: t.part, kind: t.kind, inst: t.inst, color: COLORS[M.COL[t.part]], vol: PVOL[t.part], pan: { melody: .12, chords: -.1 }[t.part] || 0, mute: false, solo: false, fx: { ...E.FX0, ...PFX[t.part], duck: t.part !== 'drums' ? (g.duck || (t.part === 'bass' ? .35 : 0)) : 0, ...(o.only ? old[t.part]?.fx : {}) }, clips: t.clips.map(c => ({ id: uid(), start: c.start, len: c.len, src: c.src, notes: c.notes })) });
    if (o.only) { const n = g.tracks.find(t => t.part === o.only); if (!n) return; const q = mk(n), i = p.tracks.findIndex(t => t.part === o.only); if (i >= 0) p.tracks[i] = { ...p.tracks[i], inst: q.inst, clips: q.clips }; else p.tracks.push(q); }
    else { Object.assign(p, { bpm: g.bpm, key: g.key, scale: g.scale, swing: g.swing, sections: g.sections }); p.loop = { on: g.sections.length === 1, a: 0, b: g.sections.length === 1 ? g.beats : g.sections[0].len }; p.tracks = g.tracks.map(mk).concat(keep.length ? keep : [App.newTrack('audio', null, { name: 'Vocals', color: COLORS[5] })]); }
    if (!App.track()) App.sel = { t: p.tracks[0].id, c: null }; if (!App.clip()) App.sel.c = App.track().clips[0]?.id || null;
  };

  /* ---- undo and saving ---- */
  const U = { past: [], future: [], last: '' }; App.U = U;
  App.commit = (o = {}) => {
    const was = eng.real.size; const s = JSON.stringify(App.p); if (s !== U.last) { if (U.last) { U.past.push(U.last); if (U.past.length > 120) U.past.shift(); } U.last = s; U.future = []; save(); }
    const k = eng.realKey; eng.update(); if (o.audio || k !== eng.realKey) eng.resync(); if (was > eng.real.size && !o.swap && !App.told) { App.told = true; App.toast('What you changed now plays Bouncehouse sounds. Undo brings the song’s own sound back.', 6000); } if (!o.quiet) App.render(); else hist();
  };
  const restore = s => { const stop = App.p.bpm; App.p = JSON.parse(s); U.last = s; if (App.p.bpm !== stop) eng.retime(() => { }); if (!App.track()) App.sel = { t: App.p.tracks[0]?.id || null, c: null }; eng.update(); eng.resync(); save(); App.render(); App.fillTop(); App.renderPanel(); if (App.audioIds(App.p).some(i => !E.audio.has(i))) App.loadAudio(App.p).then(() => { eng.update(); eng.resync(); App.render(); App.renderPanel(); }); };
  App.undo = () => { if (U.past.length) { U.future.push(U.last); restore(U.past.pop()); } }; App.redo = () => { if (U.future.length) { U.past.push(U.last); restore(U.future.pop()); } };
  const hist = () => { $('[data-a=undo]').disabled = !U.past.length; $('[data-a=redo]').disabled = !U.future.length; };
  let dbp; const db = () => dbp || (dbp = new Promise((ok, no) => { try { const r = indexedDB.open('bouncehouse', 2); r.onupgradeneeded = () => { for (const n of ['songs', 'audio', 'versions']) if (!r.result.objectStoreNames.contains(n)) r.result.createObjectStore(n, { keyPath: 'id' }); }; r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); } catch (e) { no(e); } }));
  const tx = async (st, mode, f) => { const d = await db(); return new Promise((ok, no) => { const t = d.transaction(st, mode), q = f(t.objectStore(st)); t.oncomplete = () => ok(q && q.result); t.onerror = t.onabort = () => no(t.error); }); }; App.tx = tx;
  let sT; const say = s => $('#saved').textContent = s;
  const save = App.save = () => { say('Saving'); clearTimeout(sT); sT = setTimeout(App.saveNow, 600); };
  App.saveNow = async () => { clearTimeout(sT); try { await tx('songs', 'readwrite', s => s.put({ id: App.p.id, name: App.p.name, at: Date.now(), bpm: App.p.bpm, json: JSON.stringify(App.p) })); try { localStorage.bouncehouse = App.p.id; } catch { } say('Saved'); App.fns.keepVersion?.(); } catch { say('Not saved: use Songs, Save file'); } };
  App.kept = new Set(); App.putAudio = (ch, sr, small) => { const id = uid() + uid(), a = E.addAudio(id, ch, sr), to16 = c => { if (c instanceof Int16Array) return c; const o = new Int16Array(c.length); for (let i = 0; i < c.length; i++) o[i] = clamp(c[i], -1, 1) * 32767; return o; }; tx('audio', 'readwrite', s => s.put(small ? { id, sr: a.sr, i16: (ch instanceof AudioBuffer ? a.ch : ch).map(to16) } : { id, sr, ch })).then(() => App.kept.add(id), () => App.toast('This browser could not store the recording. Save a project file to keep it.')); return id; };
  App.audioIds = p => [...new Set([...p.tracks.flatMap(t => t.clips.map(c => c.audio || c.song?.a)), ...Object.values(p.kits || {}).map(k => k.a), ...Object.values(p.insts || {}).map(k => k.a)].filter(Boolean))];
  /* only the open song's recordings stay in memory */
  /* the same for a long 16-bit recording, one step at a time so it never sits in memory twice */
  App.keepAudio = async (i16, sr, later) => { const id = uid() + uid(); try { await tx('audio', 'readwrite', s => s.put({ id, sr, i16 })); App.kept.add(id); } catch (e) { if (later) throw e; App.toast('This browser could not store the recording. Save a project file to keep it.'); } if (!later) E.addAudio(id, i16, sr); return id; }; // later: only stored, to be loaded when there is room
  App.loadAudio = async p => { const all = App.audioIds(p), ids = all.filter(i => !E.audio.has(i)); for (const k of [...E.audio.keys()]) if (!all.includes(k) && (p.id !== App.p?.id || App.kept.has(k))) E.audio.delete(k); for (const id of ids) try { const a = await tx('audio', 'readonly', s => s.get(id)); if (a) { E.addAudio(id, a.ch || a.i16, a.sr); App.kept.add(id); } } catch { } App.useKits(p); };
  /* a made instrument: one recording, played higher and lower */
  const instBuf = k => { const a = E.audio.get(k.a), o = new Float32Array(a.ch[0].length), n = o.length; for (const c of a.ch) for (let i = 0; i < n; i++) o[i] += c[i] / a.ch.length; const z = { p: k.root }; if (k.loop) { const X = Math.floor(Math.min(.15 * a.sr, n * .2)), e = n - 1, s = Math.floor(n * .35); for (let i = 0; i < X; i++) { const u = i / X * Math.PI / 2; o[e - X + i] = o[e - X + i] * Math.cos(u) + o[s - X + i] * Math.sin(u); } z.ls = s / a.sr; z.le = e / a.sr; } else for (let i = 0, f = Math.min(n, 600); i < f; i++) o[n - 1 - i] *= i / f; z.buf = Inst.toBuf(o, a.sr); return z; };
  App.padName = (t, p) => { const k = App.p.kits?.[t.inst], i = M.DRUMS.findIndex(d => d[0] === p); return k?.chop ? 'Chop ' + (i + 1) : M.DRUMS[i][1]; };
  App.useKits = p => { Inst.setOwn(Object.entries(p.insts || {}).filter(([, k]) => E.audio.has(k.a)).map(([id, k]) => [id, k.name, () => instBuf(k)])); stockKits(p); };
  const stockKits = p => Inst.setKits(Object.entries(p.kits || {}).filter(([, k]) => E.audio.has(k.a)).map(([id, k]) => [id, k.name, () => kitBufs(k)]));
  function kitBufs(k) { const a = E.audio.get(k.a), z = {}, g0 = k.level * Inst.GAIN(k.base); for (const [p] of M.DRUMS) { const h = k.hits[p]; if (h) { const i0 = Math.floor(h.t * a.sr), i1 = Math.floor((h.t + h.d) * a.sr), o = a.ch[0].slice(i0, i1), n = o.length, f = Math.min(n >> 1, Math.floor(.015 * a.sr)), g = 1 / Math.max(.2, h.v) ** 1.2; if (a.ch[1]) for (let i = 0; i < n; i++) o[i] = (o[i] + a.ch[1][i0 + i]) / 2; for (let i = 0; i < n; i++) o[i] *= g * Math.min(1, i / 60) * Math.min(1, (n - i) / f); z[p] = Inst.toBuf(o, a.sr); } else { const o = Inst.drumHit(k.base, p); for (let i = 0; i < o.length; i++) o[i] *= g0; z[p] = Inst.toBuf(o, 44100); } } return z; }
  App.openSong = async p => { eng.stop(); eng.closeMic(); await App.loadAudio(p); App.p = { ...blank(), ...p }; U.past = []; U.future = []; U.last = JSON.stringify(App.p); App.sel = { t: App.p.tracks[0]?.id || null, c: App.p.tracks[0]?.clips[0]?.id || null }; eng.cur = 0; eng.update(); App.fit(); App.fillTop(); App.render(); App.renderPanel(); save(); for (const t of App.p.tracks) if (t.kind === 'audio' && t.clips.length && (t.tune?.on || t.clips.some(c => c.move))) App.tuneSoon(t); };

  let tT; const TO = $('#toast'); App.toast = (m, ms = 3600) => { const t = TO, d = $('#dlg'); (d.open ? d : document.body).append(t); t.textContent = m; t.classList.add('on'); clearTimeout(tT); tT = setTimeout(() => t.classList.remove('on'), ms); };
  App.dialog = html => { const d = $('#dlg'); document.body.append(TO); d.innerHTML = html; d.onclick = d.oninput = d.onchange = d.onpointerdown = d.onkeydown = null; if (!d.open) d.showModal(); return d; };
  $('#dlg').addEventListener('close', () => document.body.append(TO));
  $('#dlg').addEventListener('click', e => { if (e.target === e.currentTarget && !e.currentTarget.dataset.busy) e.currentTarget.close(); });
  /* fills the coloured part of a slider */
  const paint = App.paint = (el = document) => { for (const r of el.matches?.('input[type=range]') ? [el] : $$('input[type=range]', el)) r.style.setProperty('--v', 100 * (r.value - r.min) / (r.max - r.min) + '%'); };
  document.addEventListener('input', e => { if (e.target.type === 'range') paint(e.target); });

  /* ---- top bar ---- */
  $('#key').innerHTML = M.NAMES.map((n, i) => `<option value="${i}">${n}</option>`).join(''); $('#scale').innerHTML = Object.entries(M.SCALE_NAMES).map(([k, n]) => `<option value="${k}">${n}</option>`).join('');
  $$('[data-a]').forEach(b => { if (IC[b.dataset.a] && b.classList.contains('ic')) b.innerHTML = icon(b.dataset.a); }); $('#rec').innerHTML = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/></svg>';
  App.fillTop = () => { const p = App.p; $('#setb').innerHTML = `<b>${Math.round(p.bpm * 10) / 10}</b><span>${M.NAMES[p.key]} ${M.SCALE_NAMES[p.scale]}</span>`; $('#songName').value = p.name; $('#bpm').value = p.bpm; $('#key').value = p.key; $('#scale').value = p.scale; $('#swing').value = p.swing; paint($('#swing')); state(); hist(); };
  const state = eng.on.state = () => { $('#play').innerHTML = `<svg viewBox="0 0 24 24"><path d="${eng.playing ? 'M6 5h4v14H6zM14 5h4v14h-4z' : 'M7 4l13 8-13 8z'}"/></svg>`; $('#play').setAttribute('aria-label', eng.playing ? 'Pause' : 'Play'); $('#rec').classList.toggle('on', eng.recording && eng.playing); $('[data-a=loop]').setAttribute('aria-pressed', !!App.p.loop.on); $$('[data-a=metro]').forEach(b => b.setAttribute('aria-pressed', eng.metro)); if (!eng.playing && App.recOn) App.finishRec(); App.fns.recUI && App.fns.recUI(); };
  $('#songName').onchange = e => { App.p.name = e.target.value.trim() || 'Untitled'; e.target.value = App.p.name; App.commit({ quiet: 1 }); };
  $('#bpm').onchange = e => { const v = clamp(Math.round(+e.target.value * 100) / 100 || App.p.bpm, 40, 240); e.target.value = v; if (App.fns.follows()) return App.fns.retone({ bpm: v }); eng.retime(() => App.p.bpm = v); App.commit(); };
  $('#key').onchange = e => shiftKey(+e.target.value); $('#scale').onchange = e => { App.p.scale = e.target.value; App.commit({ audio: 1 }); App.renderPanel(); };
  /* changing key moves the music with it */
  const steps = k => { const d = k - App.p.key; return d > 6 ? d - 12 : d < -6 ? d + 12 : d; };
  App.moveKey = (k, d = steps(k)) => { App.p.key = k; for (const t of App.p.tracks) if (t.kind === 'inst') for (const c of t.clips) for (const n of c.notes) n.p = clamp(n.p + d, 21, 108); if (App.p.gen) App.p.gen.key = k; };
  function shiftKey(k) { if (App.fns.follows()) return App.fns.retone({ key: k, by: steps(k) }); App.moveKey(k); App.commit({ audio: 1 }); App.renderPanel(); }
  $('#swing').oninput = e => App.p.swing = +e.target.value; $('#swing').onchange = () => App.commit({ quiet: 1 }); $('#snap').onchange = e => App.snap = +e.target.value;
  const taps = []; let tapT;

  /* ---- recording ---- */
  App.finishRec = () => {
    const r = App.recOn; App.recOn = null; if (!r) return; if (r.done) return r.done(eng.finishVoice(), r); const t = App.track(r.t); if (!t) return;
    if (r.kind === 'voice') { const v = eng.finishVoice(); if (!v) return App.toast('Nothing was recorded.'); let pk = 0; for (const s of v.x) pk = Math.max(pk, Math.abs(s)); if (pk < .003) App.toast('That take was silent. Check which microphone your browser is using.'); addClip(t, App.putAudio([v.x], v.sr), v.x.length / v.sr, r.start, 'Take ' + (t.takes = (t.takes || 0) + 1), pk > .01 ? clamp(.7 / pk, 1, 4) : 1); App.commit({ audio: 1 }); App.dock = 'edit'; App.render(); return; }
    r.held.forEach(n => n.l = Math.max(.1, r.end() - r.start - n.s)); if (!r.notes.length) return; const q = App.recQ ?? .25; for (const n of r.notes) { if (q) n.s = Math.max(0, Math.round(n.s / q) * q); n.l = Math.max(.08, n.l); }
    const on = t.clips.find(c => c.start <= r.start && c.start + c.len > r.start + .5); if (on) for (const n of r.notes) { const s = (r.start - on.start + n.s) % on.src; on.notes.push({ ...n, s, l: Math.min(n.l, on.src - s) }); }
    else { const a = Math.floor(r.start / 4) * 4, o = r.start - a, len = Math.max(4, Math.ceil((o + Math.max(...r.notes.map(n => n.s + .1))) / 4) * 4); const c = { id: uid(), start: a, len, src: len, notes: r.notes.map(n => ({ ...n, s: n.s + o, l: Math.min(n.l, len - n.s - o) })) }; t.clips.push(c); App.sel = { t: t.id, c: c.id }; }
    App.commit();
  };
  function addClip(t, audio, dur, start, name, gain = 1) { const e = start + dur / E.spb(App.p); carve(t, start, e); const c = { id: uid(), start, dur, off: 0, audio, name, gain, fi: 0, fo: 0, edits: {} }; t.clips.push(c); App.sel = { t: t.id, c: c.id }; return c; } App.addAudioClip = addClip;
  /* a new take cuts a hole in whatever was underneath; drag the edges back to undo it */
  function carve(t, a, b) { const s = E.spb(App.p); for (const c of [...t.clips]) { const e = c.start + c.dur / s; if (e <= a + .01 || c.start >= b - .01) continue; if (e > b + .05) t.clips.push({ ...copy(c), id: uid(), start: b, off: c.off + (b - c.start) * s, dur: (e - b) * s }); if (c.start < a - .05) c.dur = (a - c.start) * s; else t.clips.splice(t.clips.indexOf(c), 1); } }
  App.record = async (t = App.track()) => {
    if (eng.playing && eng.recording) return eng.stop(); if (!t) return App.toast('Add a track to record on first.'); const start = eng.pos(); eng.stop(true); eng.cur = Math.round(start * 4) / 4;
    if (t.kind === 'audio') { try { await App.saveNow(); await eng.recordVoice(t, true); App.recOn = { kind: 'voice', t: t.id, start: eng.startAt }; } catch (e) { eng.stop(true); micFail(e); } state(); return; }
    App.dock = 'play'; App.render(); await eng.play(null, { countIn: true, record: true }); App.recOn = { kind: 'notes', t: t.id, start: eng.startAt, notes: [], held: new Set(), end: () => eng.pos() }; App.toast('Recording. Play the keys, pads or strings below.'); state();
  };
  const micFail = App.micFail = e => App.toast(e && e.name === 'NotFoundError' ? 'No microphone found. You can still import a vocal file.' : 'The microphone is not available here. Allow it and try again, or import a vocal file.', 6000);
  /* one live note, from any on-screen or typed instrument */
  App.hit = (p, v = .85) => { const t = App.track(); if (!t || t.kind === 'audio') return () => { }; const voice = eng.noteOn(t, p, v), r = App.recOn; let n; if (r && r.kind === 'notes' && r.t === t.id && eng.pos() >= r.start - .12) { n = { p, s: Math.max(0, eng.pos() - r.start), l: .25, v }; r.notes.push(n); r.held.add(n); } return () => { voice && voice.off(); if (n) { n.l = Math.max(.08, eng.pos() - r.start - n.s); r.held.delete(n); } }; };

  /* ---- actions ---- */
  /* cut a clip in two at a beat; gives back the second half */
  App.cut = (t, c, at) => { const n = copy(c), d = at - c.start; n.id = uid(); n.start = at; const real = eng.real.has(c); if (c.dur != null) { const s = E.spb(App.p); n.off = c.off + d * s; n.dur = c.dur - d * s; c.dur = d * s; } else { const k = d % c.src; n.len = c.len - d; c.len = d; if (k > .001) { n.notes = c.notes.map(x => ({ ...x, s: (x.s - k + c.src) % c.src })); n.notes.forEach(x => x.l = Math.min(x.l, c.src - x.s)); } if (real && c.len + n.len <= c.src + .001) { n.src = n.len; n.notes = n.notes.filter(x => x.s < n.src); c.src = c.len; c.notes = c.notes.filter(x => x.s < c.src); n.song.off += d * E.spb(App.p); n.song.h = E.sig(n); c.song.h = E.sig(c); } } t.clips.push(n); return n; };
  const A = App.act = {
    undo: App.undo, redo: App.redo, home: () => eng.seek(App.p.loop.on ? App.p.loop.a : 0), play: () => { if (eng.playing) eng.stop(); else { if (!App.p.tracks.every(t => t.kind === 'audio' || Inst.ready(t.inst))) App.toast('Loading sounds', 1500); eng.unpreview(); const L = App.p.loop; eng.play(L.on && (eng.cur < L.a || eng.cur >= L.b) ? L.a : null); } }, rec: () => App.record(),
    loop: () => { App.p.loop.on = !App.p.loop.on; App.commit(); state(); }, metro: () => { eng.metro = !eng.metro; state(); }, export: () => App.fns.exportDlg(),
    tap: () => { const n = performance.now(); if (taps.length && n - taps[taps.length - 1] > 2200) taps.length = 0; taps.push(n); if (taps.length > 6) taps.shift(); if (taps.length > 2) { const v = clamp(Math.round(6e4 * (taps.length - 1) / (n - taps[0])), 40, 240); $('#bpm').value = v; if (App.fns.follows()) { clearTimeout(tapT); tapT = setTimeout(() => { taps.length = 0; App.fns.retone({ bpm: v }); }, 1300); } else { eng.retime(() => App.p.bpm = v); App.commit(); } } },
    ask: () => { App.panel = App.panel === 'ask' ? null : 'ask'; App.renderPanel(); App.renderTL(); App.renderDock(); if (App.panel) $('#askt')?.focus({ preventScroll: true }); },
    addTrack: () => { const d = App.dialog(`<div class="b"><h2>Add a track</h2><div class="opt"><button data-k="inst"><b>Instrument</b><small>Piano, guitar, strings, synths and more</small></button><button data-k="drum"><b>Drums</b><small>Step grid and 16 pads, 12 kits</small></button><button data-k="voice"><b>Vocals</b><small>Record or import a voice, with Auto-Tune</small></button><button data-k="song"><b>Split a song</b><small>Turn a finished song into tracks you can edit</small></button><button data-k="file"><b>Audio file</b><small>Bring in a sample, loop or backing track</small></button><button data-k="gallery"><b>From your gallery</b><small>Use the sound of a video on this device</small></button></div></div>`); d.onclick = e => { const k = e.target.closest('[data-k]')?.dataset.k; if (!k) return; d.close(); if (k === 'song') { App.panel = 'parts'; App.renderPanel(); App.fns.pickSong(); return; } if (k === 'file') { App.importTo = 'new'; $('#file').click(); return; } if (k === 'gallery') return App.pickGallery(null); const t = k === 'voice' ? App.newTrack('audio') : k === 'drum' ? App.newTrack('drum', 's_808') : App.newTrack('inst', 'piano'); App.p.tracks.push(t); App.sel = { t: t.id, c: null }; if (k !== 'voice') { const c = { id: uid(), start: Math.floor(eng.pos() / 4) * 4, len: 16, src: 16, notes: [] }; t.clips.push(c); App.sel.c = c.id; } App.panel = k === 'voice' ? 'vocals' : 'sounds'; App.dock = 'edit'; App.commit(); App.renderPanel(); $('.row.sel')?.scrollIntoView({ block: 'nearest' }); }; },
    split: () => { const t = App.track(), c = App.clip(); if (!c) return App.toast('Select a clip first.'); const at = App.snap ? Math.round(eng.pos() / Math.min(App.snap, 1)) * Math.min(App.snap, 1) : eng.pos(), e = c.start + E.clipLen(App.p, c); if (at <= c.start + .05 || at >= e - .05) return App.toast('Move the playhead over the clip to split it there.'); App.sel.c = App.cut(t, c, at).id; App.commit({ audio: 1 }); },
    dup: () => { const t = App.track(), c = App.clip(); if (!c) return App.toast('Select a clip first.'); const n = copy(c); n.id = uid(); n.start = c.start + E.clipLen(App.p, c); if (c.dur != null) n.start = Math.ceil(n.start - .01); t.clips.push(n); App.sel.c = n.id; App.commit({ audio: 1 }); },
    del: () => { const t = App.track(), c = App.clip(); if (!c) return App.toast('Select a clip first.'); t.clips.splice(t.clips.indexOf(c), 1); App.sel.c = null; App.commit({ audio: 1 }); },
    clip: () => App.fns.clipMenu?.(),
    zoomIn: () => zoom(1.35), zoomOut: () => zoom(1 / 1.35), fit: () => { App.fit(); App.renderTL(); }
  };
  document.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (b && A[b.dataset.a]) A[b.dataset.a](); });
  const zoom = f => { const tl = $('#tl'), mid = (tl.scrollLeft + tl.clientWidth / 2) / App.ppb; App.ppb = clamp(App.ppb * f, 2, 90); App.renderTL(); tl.scrollLeft = mid * App.ppb - tl.clientWidth / 2; };
  App.fit = () => { const w = $('#tl').clientWidth - hw() - 24; App.ppb = clamp(w / Math.max(32, E.songEnd(App.p)), innerWidth < 600 ? 5 : 2, 60); $('#tl').scrollLeft = 0; };
  const hw = () => parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hw'));

  /* ---- timeline ---- */
  App.render = () => { App.fillTop(); App.renderTL(); App.renderDock(); hist(); };
  App.renderTL = () => {
    const p = App.p, z = App.ppb, W = Math.max(E.songEnd(p) + 32, ($('#tl').clientWidth - hw()) / z), every = z * 4 > 34 ? 1 : z * 4 > 17 ? 2 : z * 4 > 9 ? 4 : 8; let bars = ''; for (let b = 0; b < W / 4; b += every) bars += `<span class="bn" style="left:${b * 4 * z}px">${b + 1}</span>`;
    $('#ruler').innerHTML = `<div class="cn">${p.tracks.length} tracks</div><div id="rl" style="width:${W * z}px">${p.sections.map((s, i) => `<button class="sec" data-s="${i}" style="left:${s.start * z + 1}px;width:${s.len * z - 3}px" title="Loop ${esc(s.name)}. Double-click to rename.">${esc(s.name)}</button>`).join('')}<div class="lp ${p.loop.on ? 'on' : ''}" style="left:${p.loop.a * z}px;width:${(p.loop.b - p.loop.a) * z}px"></div>${bars}</div>`;
    $('#rows').innerHTML = p.tracks.map(t => {
      const clips = t.clips.map(c => { const L = E.clipLen(p, c), reps = c.dur == null ? Math.ceil(L / c.src - 1e-6) : 1; return `<div class="clip ${c.id === App.sel.c ? 'sel' : ''}" data-c="${c.id}" style="left:${c.start * z}px;width:${Math.max(6, L * z - 1)}px">${L * z > 60 ? `<span>${esc(c.name || t.name)}</span>` : ''}<canvas></canvas>${Array.from({ length: Math.min(reps - 1, 64) }, (_, i) => `<i class="rp" style="left:${(i + 1) * c.src * z}px"></i>`).join('')}${c.dur != null ? '<div class="e l"></div>' : ''}<div class="e r"></div></div>`; }).join('');
      return `<div class="row ${t.id === App.sel.t ? 'sel' : ''} ${t.mute ? 'mut' : ''}" data-t="${t.id}" style="--c:${t.color}"><div class="head"><i><b></b></i><button class="nm" data-h="menu" title="Rename, copy, move or delete">${esc(t.name)}</button><div class="ms"><button data-h="mute" aria-pressed="${t.mute}" aria-label="Mute ${esc(t.name)}">M</button><button data-h="solo" aria-pressed="${t.solo}" aria-label="Solo ${esc(t.name)}">S</button></div><div class="vl" style="--c0:${t.color}"><input type="range" data-h="vol" min="0" max="1.1" step=".01" value="${t.vol}" aria-label="${esc(t.name)} volume"></div></div><div class="lane" style="width:${W * z}px;--ppb:${z}">${clips}${!t.clips.length ? `<div class="hint">${t.kind === 'audio' ? 'Record, or drop a vocal file here' : 'Double-click to add a clip'}</div>` : ''}</div></div>`;
    }).join(''); paint($('#rows')); $('#ph').style.height = 26 + p.tracks.length * parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--rh')) + 'px';
    for (const t of p.tracks) for (const c of t.clips) { const el = $(`[data-c="${c.id}"] canvas`); if (el) drawClip(el, t, c); } preload();
  };
  const preload = () => { for (const t of App.p.tracks) if (t.kind !== 'audio' && !Inst.ready(t.inst)) Inst.load(t.inst, App.off || (App.off = new OfflineAudioContext(1, 1, 44100))).catch(() => App.toast(`Could not load ${Inst.NAME[t.inst]}. Check your connection, then pick it again.`)); };
  function drawClip(cv, t, c) {
    const L = E.clipLen(App.p, c), w = Math.min(4000, Math.max(6, L * App.ppb)), h = cv.clientHeight || 40, d = Math.min(2, devicePixelRatio || 1); cv.width = w * d; cv.height = h * d; const g = cv.getContext('2d'); g.scale(d, d); g.fillStyle = '#2a0d1b'; const z = w / L;
    if (c.dur != null) { const a = E.audio.get(c.audio); if (!a) { if (App.away) return; g.font = '13px sans-serif'; g.fillText('Audio not on this device', 8, 14); return; } const pk = peaks(a), sp = c.dur / w; for (let x = 0; x < w; x++) { let m = 0; const i0 = Math.floor((c.off + x * sp) * a.sr / 256), i1 = Math.max(i0 + 1, Math.floor((c.off + (x + 1) * sp) * a.sr / 256)); for (let i = i0; i < i1; i++) m = Math.max(m, pk[i] || 0); m = Math.min(1, m * (c.gain ?? 1)) * h; g.fillRect(x, (h - m) / 2, 1, Math.max(1, m)); } return; }
    if (!c.notes.length) { const a = c.song && E.audio.get(c.song.a); if (!a) return; const pk = peaks(a), sp = c.len * E.spb(App.p) / w; for (let x = 0; x < w; x++) { const m = Math.min(1, (pk[Math.floor((c.song.off + x * sp) * a.sr / 256)] || 0) * 1.6) * h; g.globalAlpha = .55; g.fillRect(x, (h - m) / 2, 1, Math.max(1, m)); } return; } let lo = 127, hi = 0; for (const n of c.notes) { lo = Math.min(lo, n.p); hi = Math.max(hi, n.p); } const drum = t.kind === 'drum', span = Math.max(drum ? 4 : 8, hi - lo + 1), nh = clamp(h / span, 2, 7), lanes = drum ? [...new Set(c.notes.map(n => n.p))].sort((a, b) => a - b) : null;
    for (let k = 0; k * c.src < c.len - .01; k++) for (const n of c.notes) { const s = k * c.src + n.s; if (n.s >= c.src || s >= c.len) continue; const y = drum ? h - (lanes.indexOf(n.p) + 1) * h / lanes.length : h - (n.p - lo + .5) / span * h - nh / 2; g.globalAlpha = .45 + .55 * n.v; g.fillRect(s * z, clamp(y, 0, h - 2), Math.max(1.5, (drum ? .16 : Math.min(n.l, c.len - s)) * z - .6), drum ? Math.max(2, h / lanes.length - 1.5) : nh); }
  }
  App.drawClip = drawClip;
  const peaks = App.peaks = a => { if (!a.pk) { const x = a.ch[0], n = Math.ceil(x.length / 256); a.pk = new Float32Array(n); for (let i = 0; i < n; i++) { let m = 0; for (let j = i * 256; j < Math.min(x.length, i * 256 + 256); j++) m = Math.max(m, Math.abs(x[j])); a.pk[i] = m; } } return a.pk; };
  const snapB = (b, fine) => fine || !App.snap ? b : Math.round(b / App.snap) * App.snap;

  /* pointer work on the timeline */
  $('#tl').addEventListener('pointerdown', e => {
    if (e.button) return; const z = App.ppb, sec = e.target.closest('.sec'), rl = e.target.closest('#rl'), ce = e.target.closest('.clip'), row = e.target.closest('.row');
    if (sec) return; const move = (mv, up) => { const f = ev => mv(ev), u = ev => { removeEventListener('pointermove', f); removeEventListener('pointerup', u); removeEventListener('pointercancel', u); up && up(ev); }; addEventListener('pointermove', f); addEventListener('pointerup', u); addEventListener('pointercancel', u); };
    if (rl) { const x0 = e.clientX, bx = x => (x - rl.getBoundingClientRect().left) / z, a = bx(x0); let drag = false; move(ev => { if (!drag && Math.abs(ev.clientX - x0) < 6) return; drag = true; const b = bx(ev.clientX), q = Math.max(App.snap, 1), lo = Math.max(0, Math.floor(Math.min(a, b) / q) * q), hi = Math.ceil(Math.max(a, b) / q) * q; App.p.loop = { on: true, a: lo, b: Math.max(lo + q, hi) }; const l = $('#rl .lp'); l.className = 'lp on'; l.style.left = lo * z + 'px'; l.style.width = (App.p.loop.b - lo) * z + 'px'; }, () => { if (drag) { App.commit(); state(); } else eng.seek(Math.max(0, snapB(a, e.shiftKey))); }); return; }
    if (!row || e.target.closest('.head')) return; const t = App.track(row.dataset.t);
    if (!ce) { const x0 = e.clientX, y0 = e.clientY; move(() => { }, ev => { if (App.pinch || ev.type === 'pointercancel' || Math.hypot(ev.clientX - x0, ev.clientY - y0) > 8) return; App.select(t.id, null); eng.seek(Math.max(0, snapB((x0 - $('.lane', row).getBoundingClientRect().left) / z))); }); return; }
    const c = t.clips.find(q => q.id === ce.dataset.c), was = App.sel.c === c.id, touch = e.pointerType === 'touch';
    if (touch && !was) { const x0 = e.clientX, y0 = e.clientY; move(() => { }, ev => { if (ev.type !== 'pointercancel' && Math.hypot(ev.clientX - x0, ev.clientY - y0) < 8) App.select(t.id, c.id); }); return; }
    if (!was) App.select(t.id, c.id); const el = $(`[data-c="${c.id}"]`), edge = e.target.closest('.e'), side = edge ? (edge.classList.contains('l') ? 'l' : 'r') : null, x0 = e.clientX, o = copy(c), s = E.spb(App.p), OL = E.clipLen(App.p, o); let moved = false, over = t;
    move(ev => {
      if (App.pinch) return; const d = (ev.clientX - x0) / z; if (!moved && Math.abs(ev.clientX - x0) < 4) return; moved = true; const fine = ev.shiftKey;
      if (side === 'r') { const L = Math.max(.25, snapB(o.start + OL + d, fine) - o.start); if (c.dur != null) { const a = E.audio.get(c.audio); c.dur = Math.min(L * s, (a ? a.ch[0].length / a.sr : 1e9) - c.off); } else c.len = L; }
      else if (side === 'l') { let ns = snapB(o.start + d, fine), dd = clamp((ns - o.start) * s, -o.off, o.dur - .1); c.start = o.start + dd / s; c.off = o.off + dd; c.dur = o.dur - dd; }
      else { c.start = Math.max(0, snapB(o.start + d, fine)); const r2 = document.elementsFromPoint(ev.clientX, ev.clientY).map(q => q.closest('.row')).find(Boolean), t2 = r2 && App.track(r2.dataset.t); if (t2 && t2 !== over && t2.kind === t.kind) { over.clips.splice(over.clips.indexOf(c), 1); t2.clips.push(c); over = t2; $('.lane', r2).append(el); el.style.setProperty('--c', t2.color); App.sel.t = t2.id; } }
      el.style.left = c.start * z + 'px'; el.style.width = E.clipLen(App.p, c) * z - 1 + 'px'; if (side) drawClip($('canvas', el), t, c);
    }, () => { if (moved) App.commit({ audio: c.dur != null }); });
  });
  App.select = (t, c) => { const ch = App.sel.t !== t; App.sel = { t, c }; $$('.row').forEach(r => r.classList.toggle('sel', r.dataset.t === t)); $$('.clip').forEach(k => k.classList.toggle('sel', k.dataset.c === c)); App.renderDock(); if (ch && ['sounds', 'vocals'].includes(App.panel)) App.renderPanel(); };
  $('#tl').addEventListener('dblclick', e => {
    const sec = e.target.closest('.sec'), row = e.target.closest('.row'); if (sec) { const s = App.p.sections[sec.dataset.s]; ask('Rename section', s.name, v => { s.name = v; App.commit(); }); return; } if (!row || e.target.closest('.head')) return; const t = App.track(row.dataset.t);
    if (e.target.closest('.clip')) { App.dock = 'edit'; $('#dock').classList.remove('shut'); App.renderDock(); return; } if (t.kind === 'audio') return; const b = Math.floor((e.clientX - $('.lane', row).getBoundingClientRect().left) / App.ppb / 4) * 4, c = { id: uid(), start: b, len: 16, src: 16, notes: [] }; const nx = Math.min(...t.clips.map(q => q.start).filter(q => q > b)); if (nx - b < 16) c.len = c.src = nx - b; t.clips.push(c); App.sel = { t: t.id, c: c.id }; App.dock = 'edit'; App.commit();
  });
  $('#ruler').addEventListener('click', e => { const b = e.target.closest('.sec'); if (!b) return; const s = App.p.sections[b.dataset.s]; App.p.loop = { on: true, a: s.start, b: s.start + s.len }; App.renderTL(); App.commit({ quiet: 1 }); state(); eng.seek(s.start); });
  const ask = App.ask = (title, val, ok) => { const d = App.dialog(`<form class="b"><h2>${esc(title)}</h2><input id="askv" aria-label="${esc(title)}" maxlength="60" autocomplete="off"><div class="grp end"><button type="button" class="soft">Cancel</button><button class="cta">Save</button></div></form>`); $('#askv').value = val; $('#askv').select(); d.onclick = null; $('[type=button]', d).onclick = () => d.close(); $('form', d).onsubmit = e => { e.preventDefault(); const v = $('#askv').value.trim(); d.close(); if (v) ok(v); }; };
  $('#rows').addEventListener('click', e => {
    const h = e.target.closest('.head'), k = e.target.closest('[data-h]')?.dataset.h; if (!h) return; const t = App.track(h.parentElement.dataset.t);
    if (k === 'mute' || k === 'solo') { t[k] = !t[k]; return App.commit(); } if (k === 'vol') return; if (App.sel.t !== t.id) App.select(t.id, t.clips[0]?.id || null); if (k === 'menu') trackMenu(t);
  });
  $('#rows').addEventListener('input', e => { if (e.target.dataset.h === 'vol') { App.track(e.target.closest('.row').dataset.t).vol = +e.target.value; eng.update(); } }); $('#rows').addEventListener('change', e => { if (e.target.dataset.h === 'vol') App.commit({ quiet: 1 }); });
  function trackMenu(t) {
    const p = App.p, i = p.tracks.indexOf(t), d = App.dialog(`<form class="b"><h2>Track</h2><label class="f">Name<input id="tname" type="text" maxlength="40" autocomplete="off"></label><div class="f"><span>Colour</span><div class="chips">${COLORS.map(c => `<button type="button" data-col="${c}" aria-label="Colour ${c}" aria-pressed="${c === t.color}" style="background:${c};width:38px;${c === t.color ? 'outline:3px solid #fff' : ''}"></button>`).join('')}</div></div><div class="chips">${t.kind !== 'audio' ? '<button type="button" data-m="inst">Change instrument</button>' : ''}<button type="button" data-m="copy">Duplicate</button><button type="button" data-m="up" ${i ? '' : 'disabled'}>Move up</button><button type="button" data-m="down" ${i < p.tracks.length - 1 ? '' : 'disabled'}>Move down</button><button type="button" data-m="del">Delete track</button></div><button class="cta">Done</button></form>`);
    $('#tname').value = t.name; const nm = () => t.name = $('#tname').value.trim() || t.name; $('form', d).onsubmit = e => { e.preventDefault(); nm(); d.close(); App.commit(); };
    d.onclick = e => { const c = e.target.dataset.col, m = e.target.dataset.m; if (!c && !m) return; nm(); if (c) t.color = c; if (m === 'inst') { App.panel = 'sounds'; App.renderPanel(); } if (m === 'copy') { const n = copy(t); n.id = uid(); n.name += ' copy'; delete n.part; n.clips.forEach(q => q.id = uid()); p.tracks.splice(i + 1, 0, n); App.sel = { t: n.id, c: null }; } if (m === 'up' || m === 'down') { p.tracks.splice(i, 1); p.tracks.splice(i + (m === 'up' ? -1 : 1), 0, t); } if (m === 'del') { p.tracks.splice(i, 1); if (App.sel.t === t.id) App.sel = { t: p.tracks[Math.max(0, i - 1)]?.id || null, c: null }; } d.close(); App.commit({ audio: 1 }); };
  }

  /* ---- small devices ----
     Phones close the whole app when a page asks for too much memory, and the page never gets to say so. So phones always take the light route,
     and each heavy step leaves a note first: if the note is still there next time, the app was closed in the middle of it. */
  App.small = !!(navigator.userAgentData?.mobile || /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) || navigator.maxTouchPoints > 1 && /Mac/.test(navigator.platform) || navigator.deviceMemory && navigator.deviceMemory <= 4);
  const ls = (k, v) => { try { if (v === undefined) return localStorage[k]; if (v === null) delete localStorage[k]; else localStorage[k] = v; } catch { } }; App.step = s => ls('bh_step', s || null); App.lite = () => App.small || ls('bh_lite') === '1';
  addEventListener('pagehide', () => { if (ls('bh_step') !== 'pick') App.step(); });
  const DOING = { pick: 'while you were choosing a file', read: 'while it was reading your file', load: 'while the splitter was loading', part: 'while it was pulling the song apart', note: 'while it was reading the notes', warp: 'while it was changing the tempo or key', lay: 'while it was laying out the tracks', open: 'while it was opening your last song' };
  const lastTime = () => { const s = ls('bh_step'); App.step(); if (!DOING[s]) return null; if (!App.small && ['load', 'part'].includes(s)) ls('bh_lite', '1'); setTimeout(() => App.toast(`Last time the app closed ${DOING[s]}. ${s === 'open' ? 'That song is still in Songs.' : s === 'pick' ? 'Your work is saved.' : App.small ? 'Your work is saved. Try a shorter piece of the song.' : 'It will use the lighter splitter from now on.'}`, 12000), 600); return s; };
  /* how long a file plays, without decoding it. NaN when the browser cannot tell */
  App.lengthOf = f => new Promise(ok => { const a = document.createElement('audio'), u = URL.createObjectURL(f), end = v => { clearTimeout(t); a.removeAttribute('src'); URL.revokeObjectURL(u); ok(v); }, t = setTimeout(() => end(NaN), 3000); a.preload = 'metadata'; a.onloadedmetadata = () => end(Number.isFinite(a.duration) ? a.duration : NaN); a.onerror = () => end(NaN); a.src = u; });

  /* ---- importing audio ---- */
  App.importFiles = async (files, tid, at) => {
    for (const f of files) try {
      if (/\.json$/i.test(f.name)) { App.fns.openFile(f); continue; } App.toast('Reading ' + f.name); const ask = async d => { if (!(d > 40) || App.fns.splitting()) return 'keep'; $('#toast').classList.remove('on'); return App.fns.offerSplit(f.name, d); }, len = await App.lengthOf(f); if (len > (App.small ? 600 : 1800)) throw Object.assign(new Error('long'), { say: `That file is too long for this device. ${App.small ? 10 : 30} minutes is the most.` });
      let k = len > 0 ? await ask(len) : null; if (len > 40 && !k) continue; if (k === 'split') { App.fns.splitSong(f); break; } // asked before the file is unpacked, so nothing big is waiting in memory
      App.step('read'); let b = await new OfflineAudioContext(2, 1, 44100).decodeAudioData(await Gallery.soundOf(f)); App.step(); const dur = b.duration; if (!k) { k = await ask(dur); if (!k) continue; if (k === 'split') { b = null; App.fns.splitSong(f); break; } }
      let t = tid && App.track(tid); if (!t || t.kind !== 'audio') { t = App.newTrack('audio', null, { name: f.name.replace(/\.[^.]+$/, '').slice(0, 40), fx: { ...E.FX0 } }); t.tune.on = false; App.p.tracks.push(t); } const id = App.putAudio(b, b.sampleRate, true); b = null; addClip(t, id, dur, at ?? Math.round(eng.pos()), f.name.replace(/\.[^.]+$/, '').slice(0, 40)); App.commit({ audio: 1 }); App.toast(t.tune.on ? 'Added and tuned to ' + M.NAMES[App.p.key] + ' ' + M.SCALE_NAMES[App.p.scale] : 'Added ' + f.name);
    } catch (e) { App.step(); App.toast(e?.say || `${f.name} could not be read as audio. Try MP3 or WAV.`, 5000); } App.renderPanel();
  };
  /* phones open their photo and video gallery for this one */
  App.pickGallery = to => { App.galleryTo = to; $('#gfile').click(); }; $('#gfile').onchange = e => { const f = e.target.files[0]; e.target.value = ''; if (!f) return; if (App.galleryTo === 'split') App.fns.splitSong(f); else App.importFiles([f], App.galleryTo); };
  $('#file').onchange = e => { const t = App.importTo; App.importFiles([...e.target.files], t === 'new' ? null : t || App.sel.t); e.target.value = ''; };
  for (const i of $$('input[type=file]')) { i.addEventListener('click', () => App.step('pick')); for (const e of ['change', 'cancel']) i.addEventListener(e, () => ls('bh_step') === 'pick' && App.step(), true); } addEventListener('pointerdown', () => ls('bh_step') === 'pick' && App.step(), true);
  addEventListener('dragover', e => { if ([...(e.dataTransfer?.types || [])].includes('Files')) { e.preventDefault(); document.body.classList.add('drop'); } }); addEventListener('dragleave', e => { if (!e.relatedTarget) document.body.classList.remove('drop'); });
  addEventListener('drop', e => { document.body.classList.remove('drop'); if (!e.dataTransfer?.files.length) return; e.preventDefault(); const row = document.elementFromPoint(e.clientX, e.clientY)?.closest('.row'), ln = row && $('.lane', row); App.importFiles([...e.dataTransfer.files], row?.dataset.t, ln ? Math.max(0, snapB((e.clientX - ln.getBoundingClientRect().left) / App.ppb)) : null); });

  /* ---- keyboard ---- */
  addEventListener('keydown', e => {
    const el = e.target, typing = /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName) && el.type !== 'range' || $('#dlg').open; if (typing) return; const k = e.key.toLowerCase(), cmd = e.ctrlKey || e.metaKey;
    if (cmd) { if (k === 'z') { e.preventDefault(); e.shiftKey ? A.redo() : A.undo(); } else if (k === 'y') { e.preventDefault(); A.redo(); } else if (App.fns.editKey && App.fns.editKey(k, e)) e.preventDefault(); else if (k === 'd') { e.preventDefault(); A.dup(); } else if (k === 'c' && App.clip()) App.cb = copy(App.clip()); else if (k === 'v' && App.cb) { const t = App.track(); if (t && (t.kind === 'audio') === (App.cb.dur != null)) { const n = copy(App.cb); n.id = uid(); n.start = Math.round(eng.pos()); t.clips.push(n); App.sel.c = n.id; App.commit({ audio: 1 }); } } return; }
    if (k === ' ') { e.preventDefault(); return A.play(); } if (App.fns.typeKey && App.fns.typeKey(k, e, true)) return e.preventDefault(); if (App.fns.editKey && App.fns.editKey(k, e)) return e.preventDefault(); if (e.repeat) return;
    const m = { enter: 'home', r: 'rec', l: 'loop', m: 'metro', s: 'split', delete: 'del', backspace: 'del', '+': 'zoomIn', '=': 'zoomIn', '-': 'zoomOut', f: 'fit' }[k]; if (m && !(k === 'enter' && el.tagName === 'BUTTON')) { e.preventDefault(); A[m](); }
  });
  addEventListener('keyup', e => App.fns.typeKey && App.fns.typeKey(e.key.toLowerCase(), e, false));
  /* space should always mean play, even with a button focused */
  addEventListener('keyup', e => { if (e.key === ' ' && e.target.tagName === 'BUTTON' && !$('#dlg').open) e.preventDefault(); });

  /* ---- per-frame ---- */
  let lx = -1; const frame = () => {
    if (App.p) {
      const pos = eng.pos(), x = pos * App.ppb; if (Math.abs(x - lx) > .2 || eng.playing) { lx = x; $('#ph').style.transform = `translateX(${hw_ + x - 1}px)`; const sec = pos * E.spb(App.p); $('#pos b').textContent = `${Math.floor(pos / 4) + 1}.${Math.floor(pos % 4) + 1}`; $('#pos span').textContent = `${Math.floor(sec / 60)}:${String(Math.floor(sec % 60)).padStart(2, '0')}`; }
      if (eng.playing) { const tl = $('#tl'), vw = tl.clientWidth - hw_; if (x > tl.scrollLeft + vw - 10 && !App.dragging) tl.scrollLeft = x - 40; else if (x < tl.scrollLeft) tl.scrollLeft = Math.max(0, x - 40); }
      if (eng.mix) for (const r of $$('.row')) { const s = eng.mix.strips[r.dataset.t]; if (s) $('.head>i b', r).style.height = eng.playing ? 100 - Math.min(100, eng.level(s.an) * 130) + '%' : 0; }
      const rk = App.recOn?.done ? null : App.recOn; let tk = $('.taking'); if (rk && eng.playing) { if (!tk) { tk = document.createElement('div'); tk.className = 'taking'; $(`.row[data-t="${rk.t}"] .lane`)?.append(tk); } tk.style.left = rk.start * App.ppb + 'px'; tk.style.width = Math.max(2, (pos - rk.start) * App.ppb) + 'px'; } else if (tk) tk.remove();
      App.fns.frame && App.fns.frame(pos);
    } requestAnimationFrame(frame);
  }; let hw_ = hw();
  let rT; addEventListener('resize', () => { hw_ = hw(); clearTimeout(rT); rT = setTimeout(() => App.p && App.render(), 120); });
  document.addEventListener('visibilitychange', () => { if (document.hidden && App.p) App.saveNow(); });

  App.boot = async () => {
    const was = lastTime(); let p; try { const id = was !== 'open' && localStorage.bouncehouse, r = id && await tx('songs', 'readonly', s => s.get(id)); if (r) p = JSON.parse(r.json); } catch { }
    if (innerHeight < 480) $('#dock').classList.add('shut'); // a phone held sideways starts on the song, not the editor
    if (p) { App.step('open'); try { await App.openSong(p); } finally { setTimeout(() => ls('bh_step') === 'open' && App.step(), 2500); } App.fns.home?.(true); } else { App.p = blank(); App.fns.firstSong(); U.last = JSON.stringify(App.p); App.fit(); App.fillTop(); App.render(); App.renderPanel(); save(); App.fns.home?.(true); } hw_ = hw(); requestAnimationFrame(frame);
  };
})(window);
