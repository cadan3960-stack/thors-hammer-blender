/* Sound out of a video from the phone's gallery. Phone videos are huge, so for MP4 and MOV only the index and the sound are read from the file,
   and the sound is handed on as a plain AAC stream. Other files are read whole. */
(function (root) {
  'use strict';
  const RATES = [96000, 88200, 64000, 48000, 44100, 32000, 24000, 22050, 16000, 12000, 11025, 8000, 7350], MAX = 300e6, no = say => Object.assign(new Error('video'), { say });
  const isVideo = f => /^video\//.test(f.type) || /\.(mp4|mov|m4v|webm|mkv|3gp|avi)$/i.test(f.name), read = async (f, a, b) => new DataView(await f.slice(a, b).arrayBuffer());
  const name = (d, o) => String.fromCharCode(d.getUint8(o), d.getUint8(o + 1), d.getUint8(o + 2), d.getUint8(o + 3));
  function* boxes(d, a, b) { while (a + 8 <= b) { let n = d.getUint32(a), h = 8; if (n === 1) { n = Number(d.getBigUint64(a + 8)); h = 16; } else if (!n) n = b - a; if (n < h || a + n > b) return; yield { t: name(d, a + 4), a: a + h, b: a + n }; a += n; } }
  const find = (d, x, ...path) => { for (const p of path) { let hit = null; for (const y of boxes(d, x.a, x.b)) if (y.t === p) { hit = y; break; } if (!hit) return null; x = hit; } return x; };
  /* the AAC settings: which profile, sample rate and channel count */
  function aac(d, e) {
    let p = -1; for (let i = e.a; i + 4 <= e.b; i++) if (d.getUint32(i) === 0x65736473) { p = i + 8; break; } if (p < 0) return null; const size = () => { let n = 0, c; do { c = d.getUint8(p++); n = n << 7 | c & 127; } while (c & 128); return n; };
    if (d.getUint8(p++) !== 3) return null; size(); p += 2; const fl = d.getUint8(p++); if (fl & 128) p += 2; if (fl & 64) p += 1 + d.getUint8(p); if (fl & 32) p += 2; if (d.getUint8(p++) !== 4) return null; size(); if (d.getUint8(p) !== 0x40) return null; p += 13; if (d.getUint8(p++) !== 5) return null; size();
    const v = d.getUint16(p), kind = v >> 11, rate = v >> 7 & 15, ch = v >> 3 & 15; return [2, 5, 29].includes(kind) && rate < RATES.length && ch > 0 && ch < 8 ? { rate, ch } : null;
  }
  async function fromMp4(f) {
    let moov = null; for (let a = 0; a + 8 <= f.size;) { const h = await read(f, a, Math.min(f.size, a + 16)); let n = h.getUint32(0); if (n === 1 && h.byteLength >= 16) n = Number(h.getBigUint64(8)); else if (!n) n = f.size - a; if (n < 8) return null; if (name(h, 4) === 'moov') { moov = await read(f, a, a + n); break; } a += n; } if (!moov) return null;
    const d = moov; let sound = false; const top = [...boxes(d, 0, d.byteLength)][0]; if (!top) return null;
    for (const k of boxes(d, top.a, top.b)) {
      if (k.t !== 'trak') continue; const md = find(d, k, 'mdia'), hd = md && find(d, md, 'hdlr'); if (!hd || name(d, hd.a + 8) !== 'soun') continue; sound = true; const st = find(d, md, 'minf', 'stbl'), sd = st && find(d, st, 'stsd'), sz = st && find(d, st, 'stsz'), sc = st && find(d, st, 'stsc'), co = st && (find(d, st, 'stco') || find(d, st, 'co64')); if (!sd || !sz || !sc || !co) continue;
      const e = [...boxes(d, sd.a + 8, sd.b)][0]; if (!e || e.t !== 'mp4a') continue; const c = aac(d, e); if (!c) continue; const one = d.getUint32(sz.a + 4), n = d.getUint32(sz.a + 8), chunks = d.getUint32(co.a + 4), runs = d.getUint32(sc.a + 4), big = co.t === 'co64'; if (!n) continue;
      const jobs = []; let s = 0, r = 0; for (let i = 0; i < chunks && s < n; i++) { while (r + 1 < runs && d.getUint32(sc.a + 8 + (r + 1) * 12) <= i + 1) r++; const at = big ? Number(d.getBigUint64(co.a + 8 + i * 8)) : d.getUint32(co.a + 8 + i * 4), l = []; let len = 0; for (let q = d.getUint32(sc.a + 12 + r * 12); q > 0 && s < n; q--, s++) { const z = one || d.getUint32(sz.a + 12 + s * 4); l.push(z); len += z; } jobs.push({ at, len, l }); }
      const out = new Uint8Array(jobs.reduce((a, j) => a + j.len + 7 * j.l.length, 0)); let o = 0; for (const j of jobs) { j.o = o; o += j.len + 7 * j.l.length; }
      for (let i = 0; i < jobs.length; i += 24) await Promise.all(jobs.slice(i, i + 24).map(async j => { const b = new Uint8Array(await f.slice(j.at, j.at + j.len).arrayBuffer()); let p = 0, w = j.o; for (const z of j.l) { const t = z + 7; out.set([255, 241, 64 | c.rate << 2 | c.ch >> 2, (c.ch & 3) << 6 | t >> 11, t >> 3 & 255, (t & 7) << 5 | 31, 252], w); out.set(b.subarray(p, p + z), w + 7); p += z; w += t; } })); return out.buffer;
    }
    if (!sound) throw no('That video has no sound in it.'); return null;
  }
  /* the bytes to decode, for any file somebody picks */
  async function soundOf(f) {
    if (!isVideo(f)) return f.arrayBuffer(); const b = await fromMp4(f).catch(e => { if (e.say) throw e; return null; }); if (b) return b;
    if (f.size > MAX) throw no('That video is too big to read here. Trim it in your gallery first.'); return f.arrayBuffer();
  }
  root.Gallery = { isVideo, soundOf }; if (typeof module !== 'undefined') module.exports = root.Gallery;
})(typeof globalThis !== 'undefined' ? globalThis : this);
