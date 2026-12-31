// node tests/music.test.js : every genre, many seeds: notes stay in range, in key and inside their clip.
const M = require('../js/music.js'), assert = require('assert'); let n = 0;
for (const g in M.GENRES) for (const line of M.GENRES[g].dr) for (const k in line) assert.strictEqual(line[k].length, 16, g + ' ' + k);
for (const g in M.GENRES) for (let seed = 1; seed < 60; seed++) for (const length of ['loop', 'short', 'full']) {
  const s = M.generate({ genre: g, seed, length }), ok = M.seven(s.scale).map(i => (i + s.key) % 12); assert(s.tracks.length >= 4, g);
  for (const t of s.tracks) { let off = 0, tot = 0; for (const c of t.clips) { assert(c.start + c.len <= s.beats && c.notes.length, g + t.part); for (const x of c.notes) { n++; tot++; assert(x.p > 20 && x.p < 100 && x.s >= 0 && x.s < c.src && x.l > 0 && x.v > 0 && x.v <= 1, JSON.stringify([g, t.part, x])); if (!ok.includes(x.p % 12)) off++; } } if (['chords', 'melody', 'pad'].includes(t.part) && !(g === 'rock' && t.part === 'chords')) assert.strictEqual(off, 0, g + ' ' + t.part + ' off-key'); }
  assert.deepStrictEqual(s, M.generate({ genre: g, seed, length }));
}
console.log(M.readPrompt('dark drill beat at 142 in F# minor with violin', [['violin', 'Violin']]), M.readPrompt('happy country song in Bb major'), M.readPrompt('sad lofi loop'));
const a = M.generate({ genre: 'trap', seed: 5, length: 'short' }), b = M.generate({ genre: 'trap', seed: 5, length: 'short', seeds: { melody: 1 } });
assert.deepStrictEqual(a.tracks[0], b.tracks[0]); assert.notDeepStrictEqual(a.tracks[3], b.tracks[3]); console.log('ok', n, 'notes');
