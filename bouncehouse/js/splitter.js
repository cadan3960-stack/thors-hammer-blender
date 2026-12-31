/* Split a song: separates a finished track into parts, reads the notes, and opens the result as an ordinary Bouncehouse project. */
(function () {
  'use strict';
  const { $, $$, esc, uid, clamp, copy, icon, COLORS } = App, M = Music, E = Eng, eng = App.eng, F = App.fns, SR = 44100, N = 343980, P = 6;
  const NAMES = ['Drums', 'Bass', 'Everything else', 'Vocals', 'Guitar', 'Piano'], ORDER = [3, 0, 1, 5, 4, 2], COL = [0, 1, 4, 5, 2, 3], MODEL = 'model-demucs6-1';
  let job = null; F.splitting = () => !!job; const S = App.split = { force: null, workers: 0 }; // force ('cpu' or 'gpu') and workers are for tests
  const clock = s => s < 50 ? 'under a minute' : s < 90 ? 'about a minute' : `about ${Math.round(s / 60)} minutes`, stop = () => { const e = new Error('stopped'); e.stopped = true; return e; };

  /* ---- progress card ---- */
  function card(title, text, v, btns = '<button data-j="stop">Cancel</button>') {
    const el = $('#job'); el.hidden = false; if (!$('.bar', el) || el.dataset.k !== btns) { el.dataset.k = btns; el.innerHTML = `<b></b><div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="100"><i></i></div><p role="status"></p><div class="grp">${btns}</div>`; }
    $('b', el).textContent = title; $('p', el).textContent = text; $('.bar i', el).style.width = clamp(v, 0, 1) * 100 + '%'; $('.bar', el).setAttribute('aria-valuenow', Math.round(v * 100));
  }
  $('#job').onclick = e => { const k = e.target.closest('[data-j]')?.dataset.j; if (k === 'stop' && job) { job.dead = true; job.kill.forEach(f => f()); } if (k === 'open' && S.ready) show(S.ready); if (k) $('#job').hidden = k !== 'stop'; if (k === 'hide') S.ready = null; };
  addEventListener('beforeunload', e => { if (job) { e.preventDefault(); e.returnValue = ''; } });

  async function bytes(urls, sizes, tick) { let got = 0; const all = sizes.reduce((a, b) => a + b, 0), parts = await Promise.all(urls.map(async u => { const r = await fetch(u); if (!r.ok) throw new Error('download ' + r.status); if (!r.body) return r.arrayBuffer(); const rd = r.body.getReader(), o = []; for (;;) { const { done, value } = await rd.read(); if (done) break; o.push(value); got += value.length; tick(Math.min(1, got / all)); if (job && job.dead) { rd.cancel(); throw stop(); } } return new Blob(o); })); return new Blob(parts).arrayBuffer(); }
  async function model(tick) { try { const m = await App.tx('audio', 'readonly', s => s.get(MODEL)); if (m && m.bin.byteLength > 5e7) return m.bin; } catch { } const b = await bytes([0, 1, 2].map(i => `models/split.${i}.bin`), [25165824, 25165824, 8047287], tick); App.tx('audio', 'readwrite', s => s.put({ id: MODEL, bin: b })).catch(() => { }); return b; }

  /* one worker holding the model; ask() resolves with its answer */
  function worker(j) { const w = new Worker('js/split-worker.js'); let q; const end = e => { const c = q; q = null; c && c[1](e); }; w.onmessage = e => { if (e.data.step != null) return w.onstep && w.onstep(e.data); const c = q; q = null; if (c) e.data.err ? c[1](new Error(e.data.err)) : c[0](e.data); }; w.onerror = e => end(new Error(e.message || 'worker')); const kill = () => { w.terminate(); end(stop()); }; j.kill.push(kill); return { w, kill, ask: (d, tr, ms) => new Promise((ok, no) => { let t; q = [v => { clearTimeout(t); ok(v); }, e => { clearTimeout(t); no(e); }]; if (ms) t = setTimeout(() => { w.terminate(); end(new Error('too slow')); }, ms); w.postMessage(d, tr || []); }) }; }

  /* ---- separation ---- */
  async function separate(j, L, R, name) {
    const len = L.length, title = 'Splitting ' + name; let bin = await model(v => card(title, 'Getting the splitter ready. This download happens once.', v * .06)); if (j.dead) throw stop();
    let gpu = false; if (S.force !== 'cpu') try { const a = navigator.gpu && await navigator.gpu.requestAdapter(); gpu = !!a && (S.force === 'gpu' || !(a.isFallbackAdapter || a.info?.isFallbackAdapter)); } catch { }
    const out = Array.from({ length: P }, () => [new Int16Array(len), new Int16Array(len)]), clean = new Float32Array(len); // clean: "everything else" before the leftovers go in, for reading notes
    const run = async gpu => {
      const ov = Math.round(N * (gpu ? .25 : .12)), st = N - ov, n = Math.max(1, Math.ceil((len - ov) / st)), cores = navigator.hardwareConcurrency || 2, W = gpu ? 1 : Math.min(n, S.workers || ((navigator.deviceMemory || 4) >= 8 && cores >= 8 ? 2 : 1)); // each needs close to 2 GB
      card(title, 'Starting up', .06); const ws = []; for (let i = 0; i < W; i++) { const w = worker(j), m = bin.slice(0); await w.ask({ op: 'init', gpu, model: m, threads: cores }, [m], 120000); ws.push(w); }
      let next = 0, done = 0, fin = 0; const t0 = performance.now(), held = new Map(), tail = Array.from({ length: P }, () => [new Float32Array(ov), new Float32Array(ov)]);
      const put = (i, o) => { // blend each window into the last one, in order
        const a = i * st, e = Math.min(N, len - a), last = i === n - 1; for (let k = 0; k < e; k++) {
          const at = a + k, inn = i && k < ov ? (k + 1) / (ov + 1) : 1, keep = !last && k >= st; let sl = 0, sr = 0;
          for (let p = 0; p < P; p++) { let l = o ? o[2 * p][k] : 0, r = o ? o[2 * p + 1][k] : 0; if (keep) { tail[p].nx ||= [new Float32Array(ov), new Float32Array(ov)]; tail[p].nx[0][k - st] = l; tail[p].nx[1][k - st] = r; continue; } if (inn < 1) { l = l * inn + tail[p][0][k] * (1 - inn); r = r * inn + tail[p][1][k] * (1 - inn); } sl += l; sr += r; if (p === 2) { clean[at] = (l + r) / 2; tail.l = l; tail.r = r; } else { out[p][0][at] = clamp(l, -1, 1) * 32767; out[p][1][at] = clamp(r, -1, 1) * 32767; } }
          if (!keep) { out[2][0][at] = clamp(tail.l + L[at] - sl, -1, 1) * 32767; out[2][1][at] = clamp(tail.r + R[at] - sr, -1, 1) * 32767; } // whatever no part claimed goes here, so the parts always add up to the song
        } for (let p = 0; p < P; p++) if (tail[p].nx) { tail[p][0] = tail[p].nx[0]; tail[p][1] = tail[p].nx[1]; tail[p].nx = null; }
      };
      await Promise.all(ws.map(async w => { while (next < n) { const i = next++, a = i * st, l = new Float32Array(N), r = new Float32Array(N); l.set(L.subarray(a, a + N)); r.set(R.subarray(a, a + N)); let pk = 0; for (let k = 0; k < N; k += 7) pk = Math.max(pk, Math.abs(l[k]), Math.abs(r[k])); const o = pk < 1e-4 ? null : (await w.ask({ op: 'run', id: i, L: l, R: r }, [l.buffer, r.buffer], 180000)).out; held.set(i, o); while (held.has(fin)) { put(fin, held.get(fin)); held.delete(fin++); } done++; const left = (performance.now() - t0) / 1000 / done * (n - done); card(title, done < Math.min(n, W + 1) ? 'Pulling the parts apart' : `Pulling the parts apart, ${clock(left)} left${left > 200 ? '. You can keep working meanwhile' : ''}`, .08 + .8 * done / n); } })); ws.forEach(w => w.w.terminate());
    };
    if (gpu) try { await run(true); S.used = 'gpu'; return { out, clean }; } catch (e) { if (j.dead) throw stop(); console.warn('graphics card path failed, using the processor:', e.message); j.kill.forEach(f => f()); j.kill = []; }
    await run(false); S.used = 'cpu'; bin = null; return { out, clean };
  }

  /* ---- turn the answer into a project ---- */
  const level = (a, x, y) => { let s = 0, n = 0; for (let i = Math.max(0, Math.floor(x)), e = Math.min(a[0].length, Math.floor(y)); i < e; i += 3) { const v = a[0][i] + a[1][i]; s += v * v; n++; } return n ? Math.sqrt(s / n) / 65534 : 0; };
  async function assemble(g, out, name) {
    const p = App.blank(), spb = 60 / g.bpm; Object.assign(p, { name: name.slice(0, 60), bpm: g.bpm, key: g.key, scale: g.scale, master: { vol: .9, preset: 'flat' }, sections: g.sections, split: { bpm: g.bpm, steady: g.steady } }); p.loop = { on: false, a: 0, b: Math.min(16, g.bars * 4) }; p.kits = {};
    const all = Math.hypot(...out.map(o => level(o, 0, Infinity))) || 1;
    for (const i of [4, 5, 1]) { // a trace of an instrument is not worth a track of its own: it joins the rest
      const q = g.parts.find(q => q.stem === i); if (q && level(out[i], 0, Infinity) < all * .13 && q.notes.length < g.bars) { for (const c of [0, 1]) for (let k = 0; k < out[2][c].length; k++) out[2][c][k] = clamp(out[2][c][k] + out[i][c][k], -32768, 32767); out[i] = null; }
    }
    for (const i of ORDER) {
      if (!out[i]) continue;
      const q = g.parts.find(q => q.stem === i), lv = level(out[i], 0, Infinity); if (lv < all * .02 || !q && i !== 2) continue; const fl = out[i].map(c => { const f = new Float32Array(c.length); for (let k = 0; k < f.length; k++) f[k] = c[k] / 32767; return f; }), a = App.putAudio(fl, SR, true); out[i] = null; const buf = E.audio.get(a), dur = buf.ch[0].length / SR, un = { color: COLORS[COL[i]], vol: .913, fx: { ...E.FX0 }, split: i + 1 };
      if (i === 3) { const t = App.newTrack('audio', null, { ...un, name: 'Vocals' }); t.tune.on = false; for (const s of g.sections) { const st = Math.max(s.start, g.pad / spb), off = st * spb - g.pad, d = Math.min(dur - off, (s.start + s.len - st) * spb); if (d > .05 && E_rms(buf, off, d) > all * .012) t.clips.push({ id: uid(), start: st, dur: d, off, audio: a, name: 'Vocals', gain: 1, fi: 0, fo: 0, edits: {} }); } p.tracks.push(t); continue; }
      let inst = q ? q.inst : 'y_pad', trim = 1; if (i === 0 && q && Object.keys(q.shots).length > 1) { const id = 'own_' + uid(); p.kits[id] = { name: 'Drums from this song', a, hits: q.shots, base: inst.startsWith('s_') ? inst : 's_house', level: clamp(lv * 6, .15, 1) }; App.useKits({ kits: p.kits }); inst = id; }
      const t = App.newTrack(i ? 'inst' : 'drum', inst, { ...un, name: NAMES[i] }), notes = q ? q.notes : [];
      for (const s of g.sections) { const ns = notes.filter(n => n.s >= s.start - .001 && n.s < s.start + s.len - .001).map(n => ({ p: n.p, s: Math.max(0, +(n.s - s.start).toFixed(4)), l: +Math.min(n.l, s.start + s.len - n.s).toFixed(4), v: n.v })), off = s.start * spb - g.pad; if (!ns.length && E_rms(buf, off, s.len * spb) < all * .012) continue; const c = { id: uid(), start: s.start, len: s.len, src: s.len, notes: ns, song: { a, off, bpm: g.bpm, inst, on: true } }; c.song.h = E.sig(c); t.clips.push(c); }
      if (inst.startsWith('own_')) trim = 1; else if (notes.length) trim = await match(t, buf, spb, g).catch(() => 1); t.trim = +trim.toFixed(3); if (t.clips.length) p.tracks.push(t);
    } return p;
  }
  const E_rms = (b, off, d) => { const a = Math.max(0, off * SR | 0), e = Math.min(b.ch[0].length, (off + d) * SR | 0); let s = 0, n = 0; for (let i = a; i < e; i += 3) { const v = (b.ch[0][i] + b.ch[1][i]) / 2; s += v * v; n++; } return n ? Math.sqrt(s / n) : 0; };
  /* set the instrument to the loudness the part had in the song */
  async function match(t, buf, spb) {
    const c = t.clips.filter(c => c.notes.length).sort((a, b) => b.notes.length / b.len - a.notes.length / a.len)[0]; if (!c) return 1; const beats = Math.min(c.len, 16), d = beats * spb, ctx = new OfflineAudioContext(1, Math.ceil(d * SR), SR); await Inst.load(t.inst, ctx); for (const n of c.notes) if (n.s < beats) Inst.play(ctx, ctx.destination, t.inst, n.p, n.v, n.s * spb, n.l * spb, 60 / spb);
    const x = (await ctx.startRendering()).getChannelData(0); let s = 0; for (const v of x) s += v * v; const a = Math.sqrt(s / x.length), b = E_rms(buf, c.song.off, d); return a > 1e-5 && b > 1e-5 ? clamp(b / a, .08, 3) : 1;
  }

  /* ---- the whole job ---- */
  F.splitSong = async f => {
    if (job) return App.toast('One song is already being split.'); const j = job = { kill: [], dead: false }, name = f.name.replace(/\.[^.]+$/, '').slice(0, 48), title = 'Splitting ' + name, mark = App.p.id + App.U.last.length; S.ready = null; App.renderPanel(); card(title, 'Reading the file', .01);
    try {
      let b; try { b = await new OfflineAudioContext(2, 1, SR).decodeAudioData(await f.arrayBuffer()); } catch { throw Object.assign(new Error('format'), { say: 'That file could not be read as audio. Try MP3 or WAV.' }); }
      if (b.duration < 4) throw Object.assign(new Error('short'), { say: 'That is too short to split. Pick a whole song.' }); if (b.duration > 600) throw Object.assign(new Error('long'), { say: 'Songs up to 10 minutes can be split. Trim this one first.' });
      let L = b.getChannelData(0), R = b.numberOfChannels > 1 ? b.getChannelData(1) : L; b = null; const { out, clean } = await separate(j, L, R, name); L = R = null; if (j.dead) throw stop();
      card(title, 'Reading the notes', .89); const mono = out.map((o, i) => { if (i === 2) return clean; const m = new Float32Array(o[0].length); for (let k = 0; k < m.length; k++) m[k] = (o[0][k] + o[1][k]) / 65534; return m; }), nm = await (await fetch('models/notes.bin')).arrayBuffer(), w = worker(j); w.w.onstep = s => card(title, s.step === 'beat' ? 'Finding the beat, key and sections' : `Reading the ${NAMES[s.step] === 'Everything else' ? 'other instruments' : NAMES[s.step].toLowerCase()} note by note`, .89 + .08 * s.v);
      const g = (await w.ask({ op: 'song', parts: mono, model: nm }, [nm, ...mono.map(m => m.buffer)])).song; w.w.terminate(); if (j.dead) throw stop(); S.last = g;
      card(title, 'Laying it out as tracks', .98); const keep = App.p.kits; const p = await assemble(g, out, name); App.useKits({ kits: keep }); if (j.dead) throw stop(); job = null;
      await App.tx('songs', 'readwrite', s => s.put({ id: p.id, name: p.name, at: Date.now(), bpm: p.bpm, json: JSON.stringify(p) })).catch(() => { }); S.ready = p;
      if (!eng.playing && !eng.recording && mark === App.p.id + App.U.last.length && !$('#dlg').open) { $('#job').hidden = true; await show(p); } else card(name + ' is ready', 'It is saved in Songs. Your current song stays as it is.', 1, '<button class="cta" data-j="open">Open it</button><button data-j="hide">Later</button>');
    } catch (e) { $('#job').hidden = true; if (!e.stopped) { console.warn(e); App.toast(e.say || (/download|fetch/i.test(e.message) ? 'The splitter could not download. Check your connection and try again.' : 'This device ran out of room for that song. Try a shorter one, close other tabs, or use a computer.'), 8000); } } finally { j.kill.forEach(k => { try { k(); } catch { } }); if (job === j) job = null; App.renderPanel(); }
  };
  async function show(p) { S.ready = null; await App.saveNow(); App.panel = innerWidth < 940 ? null : 'parts'; await App.openSong(p); App.sel = { t: p.tracks[0].id, c: p.tracks[0].clips[0]?.id || null }; const d = p.tracks.find(t => t.kind === 'drum'); if (d) App.sel = { t: d.id, c: [...d.clips].sort((a, b) => b.notes.length / b.len - a.notes.length / a.len)[0].id }; App.dock = 'edit'; App.render(); App.renderPanel(); App.toast(`${p.name} is open as ${p.tracks.length} tracks. It sounds like the record until you change something.`, 6500); }

  F.offerSplit = (name, dur) => new Promise(ok => { let r = null; const d = App.dialog(`<div class="b"><h2>Is this a whole song?</h2><p class="dim">${esc(name)}, ${Math.floor(dur / 60)}:${String(Math.floor(dur % 60)).padStart(2, '0')}</p><div class="opt"><button data-k="split"><b>Split it into parts</b><small>Vocals, drums, bass, guitar, piano and the rest, each as an editable track in a new song</small></button><button data-k="keep"><b>Add it as one track</b><small>A vocal, loop or backing track for the song you have open</small></button></div></div>`); d.onclick = e => { const k = e.target.closest('[data-k]')?.dataset.k; if (k) { r = k; d.close(); } }; d.addEventListener('close', () => ok(r), { once: true }); });
  F.pickSong = () => $('#sfile').click(); $('#sfile').onchange = e => { const f = e.target.files[0]; e.target.value = ''; if (f) F.splitSong(f); };

  /* switch clips between the song's own sound and the instrument */
  F.useSong = (clips, on) => { let off = 0; for (const t of App.p.tracks) for (const c of t.clips) if (c.song && clips.includes(c)) { if (!on && !c.notes.length && clips.length > 1) continue; if (on) { if (c.song.bpm !== App.p.bpm) { off = c.song.bpm; continue; } c.song.inst = t.inst; c.song.h = E.sig(c); } c.song.on = on; } App.commit({ audio: 1, swap: 1 }); App.renderPanel(); if (off) App.toast(`The song’s own sound only fits at its original tempo. Set Tempo to ${off} first.`, 5000); };
  /* the grid can be counted at half or double speed, or start on a different beat, without moving the sound */
  function regrid(f, by) {
    const p = App.p, on = new Set(eng.real); eng.retime(() => { p.bpm = +(p.bpm * f).toFixed(3); for (const s of p.sections) { s.start = s.start * f + (by && s.start ? by : 0); s.len = s.len * f + (by && !s.start ? by : 0); } for (const t of p.tracks) for (const c of t.clips) { if (c.dur == null) { const r = on.has(c), first = by > 0 && c.start === 0 && c.len === c.src; c.len *= f; c.src *= f; for (const n of c.notes) { n.s = n.s * f + (first ? by : 0); n.l *= f; } if (first) { c.len += by; c.src += by; if (c.song) c.song.off -= by * 60 / p.bpm; } else c.start = c.start * f + by; if (c.song) c.song.bpm = +(c.song.bpm * f).toFixed(3); if (r) c.song.h = E.sig(c); } else c.start = c.start * f + by; } p.loop.a = Math.round(p.loop.a * f); p.loop.b = Math.max(p.loop.a + 1, Math.round(p.loop.b * f)); if (p.split) p.split.bpm = p.bpm; });
    App.commit({ audio: 1, swap: 1 }); App.fillTop(); App.fit(); App.render(); App.renderPanel();
  }

  App.PANEL.parts = el => {
    const p = App.p, ts = p.tracks.filter(t => t.split && t.clips.length), note = ts.filter(t => t.kind !== 'audio' && t.clips.some(c => c.song && c.notes.length)), plain = t => t.kind !== 'audio' && !note.includes(t), real = t => { const c = t.clips.filter(c => c.song && c.notes.length), n = c.filter(c => eng.real.has(c)).length; return n === c.length ? 1 : n ? .5 : 0; };
    const drop = `<button class="drop" data-p="pick" ${job ? 'disabled' : ''}>${icon('parts')}<b>${job ? 'Working on it' : ts.length ? 'Split another song' : 'Choose a song'}</b><small>${job ? 'Progress is in the corner' : 'MP3, WAV or M4A, up to 10 minutes'}</small></button>`;
    el.innerHTML = `<h2>Split a song</h2>${ts.length ? '' : '<p class="dim">Put in a finished song. It comes back as separate tracks with real notes and drum hits, ready to edit.</p>'}${ts.length ? '' : drop}
      ${ts.length ? `<p class="dim">${esc(p.name)}: ${p.bpm} BPM, ${M.NAMES[p.key]} ${M.SCALE_NAMES[p.scale].toLowerCase()}.${p.split && !p.split.steady ? ' The band speeds up and slows down, so the bar lines are only a rough guide.' : ''}</p>
      <div class="f"><span>What you hear</span><div class="two"><button class="soft" data-p="all1" aria-pressed="${note.every(t => real(t) === 1)}">The song</button><button class="soft" data-p="all0" aria-pressed="${note.every(t => !real(t))}">Rebuilt</button></div></div>
      <div class="list">${ts.map(t => `<div class="item"><i class="dot" style="background:${t.color}"></i><div class="n">${esc(t.name)}<small>${t.kind === 'audio' ? 'Recording, with Auto-Tune' : plain(t) ? 'Recording of what is left' : real(t) === 1 ? 'Song’s sound' : (real(t) ? 'Part ' : '') + esc(Inst.NAME[t.inst] || '')}</small></div>${t.kind === 'audio' ? `<button data-v="${t.id}">Tune</button>` : plain(t) ? '' : `<button data-t="${t.id}" data-on="${real(t) === 1 ? 0 : 1}">${real(t) === 1 ? 'Rebuild' : 'Song'}</button>`}</div>`).join('')}</div>
      <p class="dim">Edit any note and that clip switches to a Bouncehouse sound by itself. Undo brings the song back. Notes are read by ear, so expect a few to fix.</p>
      <div class="f"><span>Bars don’t line up?</span><div class="chips">${p.bpm >= 80 ? `<button data-g="0.5">Count at ${+(p.bpm / 2).toFixed(2)}</button>` : ''}${p.bpm <= 120 ? `<button data-g="2">Count at ${+(p.bpm * 2).toFixed(2)}</button>` : ''}<button data-g="by">Move bar line one beat</button></div></div><hr>${drop}` : '<div class="list what">' + [['Vocals', 'Auto-Tune them, or mute them for karaoke', 5], ['Drums', 'Every hit on the grid, with a kit cut from the song', 0], ['Bass', 'Notes in the piano roll', 1], ['Guitar, piano and the rest', 'Notes and chords, with a matching instrument', 3]].map(([a, b, c]) => `<div><i class="dot" style="background:${COLORS[c]}"></i><b>${a}</b><small>${b}</small></div>`).join('') + '</div><p class="dim">It all happens on this device; the song is not uploaded. A computer with a graphics card is quickest. Without one it can take several minutes.</p>'}`;
    el.onclick = e => { const d = e.target.closest('button')?.dataset; if (!d) return; if (d.p === 'pick') F.pickSong(); if (d.p === 'all1' || d.p === 'all0') F.useSong(ts.flatMap(t => t.clips), d.p === 'all1'); if (d.t) F.useSong(App.track(d.t).clips, d.on === '1'); if (d.v) { App.select(d.v, App.track(d.v).clips[0]?.id || null); App.panel = 'vocals'; App.renderPanel(); } if (d.g) d.g === 'by' ? regrid(1, 1) : regrid(+d.g, 0); };
  };
  App.boot();
})();
