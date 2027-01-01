/* Theory helpers and the beat generator. Pure functions, no DOM, no audio. Times are in beats (quarter notes). */
(function (root) {
  'use strict';
  const NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B'];
  const SCALES = {
    major: [0, 2, 4, 5, 7, 9, 11], minor: [0, 2, 3, 5, 7, 8, 10], harmonic: [0, 2, 3, 5, 7, 8, 11], dorian: [0, 2, 3, 5, 7, 9, 10], phrygian: [0, 1, 3, 5, 7, 8, 10], mixolydian: [0, 2, 4, 5, 7, 9, 10],
    majorPenta: [0, 2, 4, 7, 9], minorPenta: [0, 3, 5, 7, 10], blues: [0, 3, 5, 6, 7, 10], chromatic: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
  };
  const SCALE_NAMES = { major: 'major', minor: 'minor', harmonic: 'harmonic minor', dorian: 'dorian', phrygian: 'phrygian', mixolydian: 'mixolydian', majorPenta: 'major pentatonic', minorPenta: 'minor pentatonic', blues: 'blues', chromatic: 'all 12 notes' };
  const pcs = (key, scale) => (SCALES[scale] || SCALES.minor).map(i => (i + key) % 12);
  const noteName = m => NAMES[((m % 12) + 12) % 12] + (Math.floor(m / 12) - 1);
  const rng = seed => { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
  const pick = (r, a) => a[Math.floor(r() * a.length)];
  /* 7-note scales to build chords from, whatever the project scale is */
  const seven = s => SCALES[s] && SCALES[s].length === 7 ? SCALES[s] : ['majorPenta'].includes(s) ? SCALES.major : SCALES.minor;
  const deg = (key, sc, d, base) => base + key + sc[((d % 7) + 7) % 7] + 12 * Math.floor(d / 7);

  const DRUMS = [[36, 'Kick'], [38, 'Snare'], [39, 'Clap'], [37, 'Rim'], [42, 'Closed hat'], [46, 'Open hat'], [51, 'Ride'], [49, 'Crash'], [45, 'Low tom'], [47, 'Mid tom'], [50, 'High tom'], [54, 'Tambourine'], [70, 'Shaker'], [56, 'Cowbell'], [63, 'Conga high'], [64, 'Conga low']];
  const D = { k: 36, s: 38, c: 39, r: 37, h: 42, o: 46, d: 51, x: 49, l: 45, m: 47, t: 50, b: 54, a: 70, w: 56, g: 63, j: 64 };

  /* Drum strings: 16 sixteenths a bar. x hit, o soft, 2/3/4 = that many quick hits in the step. */
  const G = {
    trap: { name: 'Trap', bpm: [134, 150], kit: 's_808', sc: ['minor', 'harmonic', 'phrygian'], sw: 0, prog: [[0, 0, 5, 4], [0, 5, 2, 6], [0, 3, 5, 4], [0, 0, 1, 0]], ch: { i: ['piano', 'musicbox', 'choir', 'bells'], st: ['hold', 'arp'] }, bs: { i: ['y_808'], st: '808' }, ml: { i: ['bells', 'musicbox', 'flute', 'kalimba', 'piano', 'koto'], den: .45 }, pad: ['y_pad', 'choir', 'strings'],
      dr: [{ k: 'x.....x...x.....', s: '........x.......', c: '........x.......', h: 'x.x.x.x.x.x.x.x.' }, { k: 'x..x......x..x..', c: '........x.......', h: 'x.x.x.3.x.x.x.2.', o: '..............x.' }, { k: 'x.......x.x...x.', c: '........x.......', h: 'xxxxxxx3x.x.xx4.', r: '...x......x.....' }], roll: 1 },
    drill: { name: 'Drill', bpm: [138, 146], kit: 's_drill', sc: ['minor', 'harmonic', 'phrygian'], sw: 0, prog: [[0, 0, 5, 4], [0, 5, 3, 4], [0, 1, 0, 6]], ch: { i: ['strings', 'piano', 'choir'], st: ['hold', 'stab'] }, bs: { i: ['y_808'], st: 'slide' }, ml: { i: ['piano', 'violin', 'bells', 'oohs'], den: .5 }, pad: ['strings', 'choir'],
      dr: [{ k: 'x..x......x.....', s: '......x.......x.', h: 'x..x..x.x..x..x.', a: 'o.o.o.o.o.o.o.o.' }, { k: 'x.....x...x..x..', s: '......x......x..', h: 'x..x..x3.x.x..2.', r: '..........o.....' }], roll: 1 },
    boombap: { name: 'Boom bap', bpm: [84, 96], kit: 's_dusty', sc: ['minor', 'dorian'], sw: .55, prog: [[0, 3, 0, 4], [1, 4, 0, 0], [0, 5, 3, 4]], ch: { i: ['rhodes', 'piano', 'jazzgtr'], st: ['stab', 'chop'] }, bs: { i: ['upright', 'finger'], st: 'walk' }, ml: { i: ['mutetpt', 'vibes', 'tenor', 'flute'], den: .4 }, pad: ['strings'],
      dr: [{ k: 'x.....xx..x.....', s: '....x.......x..o', h: 'x.x.x.x.x.x.x.x.' }, { k: 'x..x...x..x.....', s: '....x..o....x...', h: 'x.xxx.x.x.x.x.x.', o: '..............x.' }, { k: 'x.x.......xx....', s: '....x.......x...', h: 'x.x.x.x.x.x.x.xo', r: '.......o........' }] },
    lofi: { name: 'Lo-fi', bpm: [72, 86], kit: 's_dusty', sc: ['major', 'dorian', 'minor'], sw: .5, prog: [[1, 4, 0, 5], [3, 2, 1, 0], [0, 5, 1, 4]], ch: { i: ['rhodes', 'nylon', 'fmep'], st: ['lazy', 'chop'], sev: 1 }, bs: { i: ['upright', 'fretless'], st: 'root' }, ml: { i: ['vibes', 'piano', 'kalimba', 'flute'], den: .35 }, pad: ['y_pad', 'oohs'],
      dr: [{ k: 'x......x..x.....', s: '....x.......x...', h: 'x.x.x.x.x.x.x.x.', a: 'o.o.o.o.o.o.o.o.' }, { k: 'x..x......x.....', r: '....x.......x..o', h: 'x.xox.x.x.xox.x.' }] },
    rnb: { name: 'R&B', bpm: [66, 92], kit: 's_808', sc: ['minor', 'dorian', 'major'], sw: .25, prog: [[3, 4, 2, 5], [5, 3, 0, 4], [1, 4, 0, 5], [0, 2, 3, 4]], ch: { i: ['rhodes', 'fmep', 'clean'], st: ['lazy', 'hold'], sev: 1 }, bs: { i: ['y_808', 'finger'], st: 'root' }, ml: { i: ['oohs', 'nylon', 'fmep', 'alto'], den: .4 }, pad: ['y_pad', 'strings'],
      dr: [{ k: 'x......x..x.....', c: '....x.......x...', h: 'x.x.x.xxx.x.x.x2', r: '..........o..o..' }, { k: 'x..x...x.x......', s: '....x.......x...', h: 'x.xxx.x.x.x3x.x.', o: '......x.........' }], roll: .6 },
    pop: { name: 'Pop', bpm: [98, 122], kit: 's_house', sc: ['major', 'major', 'minor'], sw: 0, prog: [[0, 4, 5, 3], [5, 3, 0, 4], [0, 5, 3, 4]], ch: { i: ['piano', 'y_super', 'steel'], st: ['pulse', 'hold', 'strum'] }, bs: { i: ['y_sub', 'finger', 'pick'], st: 'eighth' }, ml: { i: ['y_pluck', 'bells', 'y_lead', 'clean'], den: .55 }, pad: ['y_super', 'strings'],
      dr: [{ k: 'x.......x.......', c: '....x.......x...', h: 'x.x.x.x.x.x.x.x.', o: '..............x.' }, { k: 'x..x..x...x.....', s: '....x.......x...', c: '....x.......x...', h: 'x.x.x.x.x.x.x.x.', b: '..x...x...x...x.' }] },
    house: { name: 'House', bpm: [120, 128], kit: 's_house', sc: ['minor', 'dorian'], sw: .15, prog: [[0, 0, 5, 6], [0, 3, 5, 4], [5, 6, 0, 0]], ch: { i: ['piano', 'organ', 'y_super'], st: ['house', 'off'], sev: 1 }, bs: { i: ['y_reese', 'y_sub', 'y_acid'], st: 'off' }, ml: { i: ['y_pluck', 'vibes', 'y_lead'], den: .5 }, pad: ['y_pad', 'strings'], duck: .75,
      dr: [{ k: 'x...x...x...x...', c: '....x.......x...', o: '..x...x...x...x.', h: 'x.xxx.xxx.xxx.xx' }, { k: 'x...x...x...x...', c: '....x.......x..o', o: '..x...x...x...x.', a: 'xoxoxoxoxoxoxoxo', g: '...x..x....x....' }] },
    afro: { name: 'Afrobeats', bpm: [98, 112], kit: 's_house', sc: ['minor', 'major', 'dorian'], sw: .2, prog: [[0, 5, 3, 4], [3, 4, 5, 5], [0, 3, 4, 3]], ch: { i: ['clean', 'rhodes', 'marimba'], st: ['off', 'chop'] }, bs: { i: ['y_sub', 'finger'], st: 'sync' }, ml: { i: ['kalimba', 'marimba', 'nylon', 'flute'], den: .55 }, pad: ['y_pad', 'oohs'],
      dr: [{ k: 'x...x...x...x...', r: '...x..x....x..x.', a: 'xoxoxoxoxoxoxoxo', g: '..x....x..x....x', j: '......x.......x.' }, { k: 'x.....x.x.....x.', s: '...x..x....x..x.', h: 'x.xxx.xxx.xxx.xx', g: '..x..x....x..x..' }] },
    reggaeton: { name: 'Reggaeton', bpm: [88, 98], kit: 's_808', sc: ['minor', 'harmonic'], sw: 0, prog: [[0, 5, 2, 6], [0, 3, 5, 4], [5, 6, 0, 0]], ch: { i: ['nylon', 'piano', 'y_pluck'], st: ['off', 'hold'] }, bs: { i: ['y_sub', 'y_808'], st: 'dembow' }, ml: { i: ['y_pluck', 'nylon', 'steelpan', 'flute'], den: .5 }, pad: ['y_pad', 'choir'],
      dr: [{ k: 'x...x...x...x...', s: '...x..x....x..x.', h: 'x.x.x.x.x.x.x.x.' }, { k: 'x...x...x...x...', s: '...x..x....x..x.', a: 'xoxoxoxoxoxoxoxo', r: '..........x..x..', c: '...x..x....x..x.' }] },
    phonk: { name: 'Phonk', bpm: [128, 142], kit: 's_phonk', sc: ['phrygian', 'minor'], sw: 0, prog: [[0, 0, 1, 0], [0, 0, 5, 6]], ch: { i: ['choir', 'y_super'], st: ['hold', 'stab'] }, bs: { i: ['y_808', 'y_reese'], st: 'sync' }, ml: { i: ['y_cow'], den: .8, riff: 1 }, pad: ['choir'], duck: .5,
      dr: [{ k: 'x..x..x.x..x..x.', c: '....x.......x...', h: 'x.x.x.x.x.x.x.x.', o: '..x...x...x...x.' }, { k: 'x...x..xx...x...', s: '....x.......x...', h: 'xxxxxxxxxxxxxxxx' }] },
    jersey: { name: 'Jersey club', bpm: [134, 144], kit: 's_house', sc: ['minor', 'dorian'], sw: 0, prog: [[5, 6, 0, 2], [3, 4, 5, 0]], ch: { i: ['y_super', 'rhodes', 'piano'], st: ['off', 'hold'], sev: 1 }, bs: { i: ['y_808', 'y_sub'], st: 'root' }, ml: { i: ['y_pluck', 'bells', 'oohs'], den: .5 }, pad: ['y_pad'], duck: .6,
      dr: [{ k: 'x...x...x..x..x.', c: '....x.......x...', h: '..x...x...x...x.' }, { k: 'x...x...x..x..x.', c: '....x.......x...', a: 'xoxoxoxoxoxoxoxo', w: '..........x.....' }] },
    dnb: { name: 'Drum & bass', bpm: [170, 176], kit: 'k_studio', sc: ['minor', 'dorian'], sw: 0, prog: [[0, 5, 3, 4], [0, 0, 5, 6]], ch: { i: ['y_pad', 'rhodes'], st: ['hold'], sev: 1 }, bs: { i: ['y_reese'], st: 'long' }, ml: { i: ['piano', 'y_pluck', 'flute'], den: .4 }, pad: ['y_pad', 'choir'],
      dr: [{ k: 'x.........x.....', s: '....x..o.o..x...', h: 'x.x.x.x.x.x.x.x.' }, { k: 'x.x.......xx....', s: '....x..o....x..o', d: 'x.x.x.x.x.x.x.x.' }] },
    rock: { name: 'Rock', bpm: [108, 142], kit: 'k_power', sc: ['minor', 'mixolydian', 'major'], sw: 0, prog: [[0, 5, 2, 6], [0, 3, 4, 0], [0, 6, 3, 0]], ch: { i: ['dist', 'overdrive'], st: ['power'] }, bs: { i: ['pick'], st: 'eighth' }, ml: { i: ['dist', 'overdrive', 'organ'], den: .55 }, pad: ['organ', 'strings'],
      dr: [{ k: 'x.......x.x.....', s: '....x.......x...', h: 'x.x.x.x.x.x.x.x.' }, { k: 'x.x...x.x.x.....', s: '....x.......x...', o: 'x...x...x...x...' }] },
    country: { name: 'Country', bpm: [92, 124], kit: 'k_studio', sc: ['major', 'mixolydian'], sw: .15, prog: [[0, 3, 4, 0], [0, 4, 5, 3], [0, 0, 3, 4]], ch: { i: ['steel', 'clean'], st: ['strum'] }, bs: { i: ['upright', 'finger'], st: 'rootfive' }, ml: { i: ['fiddle', 'banjo', 'harmonica', 'steel'], den: .55 }, pad: ['strings', 'accordion'],
      dr: [{ k: 'x.......x.......', s: '....x.......x...', h: 'x.x.x.x.x.x.x.x.' }, { k: 'x.....x.x.......', r: '....x.......x...', a: 'xoxoxoxoxoxoxoxo', b: '....x.......x...' }] },
    gospel: { name: 'Gospel soul', bpm: [70, 96], kit: 'k_room', sc: ['major', 'mixolydian'], sw: .35, prog: [[0, 3, 4, 0], [0, 5, 1, 4], [3, 2, 1, 4]], ch: { i: ['piano', 'organ'], st: ['pulse', 'lazy'], sev: 1 }, bs: { i: ['finger'], st: 'walk' }, ml: { i: ['organ', 'alto', 'choir', 'trumpet'], den: .45 }, pad: ['choir', 'organ'],
      dr: [{ k: 'x.....x.x.......', s: '....x.......x...', h: 'x.x.x.x.x.x.x.x.', b: '....x.......x...' }, { k: 'x..x......x.....', s: '....x..o.o..x...', d: 'x.x.x.x.x.x.x.x.' }] },
    amapiano: { name: 'Amapiano', bpm: [110, 115], kit: 's_house', sc: ['minor', 'dorian'], sw: .25, prog: [[0, 3, 4, 0], [5, 4, 0, 0], [0, 5, 3, 4]], ch: { i: ['rhodes', 'piano', 'organ'], st: ['off', 'lazy'], sev: 1 }, bs: { i: ['y_sub', 'y_reese'], st: 'sync' }, ml: { i: ['vibes', 'flute', 'kalimba', 'oohs'], den: .45 }, pad: ['y_pad', 'oohs'], duck: .3,
      dr: [{ k: 'x...x...x...x...', a: 'xoxxxoxxxoxxxoxx', r: '...x..x...x..x..', c: '............x...' }, { k: 'x...x...x...x...', a: 'xoxxxoxxxoxxxoxx', j: '..x..x.x..x..x.x', g: '......x.......x.', o: '..x...x...x...x.' }] },
    plugg: { name: 'Plugg', bpm: [140, 156], kit: 's_808', sc: ['major', 'dorian', 'minor'], sw: .1, prog: [[3, 4, 2, 5], [0, 2, 3, 3], [1, 4, 0, 5]], ch: { i: ['bells', 'y_glass', 'fmep'], st: ['lazy', 'hold'], sev: 1 }, bs: { i: ['y_808'], st: '808' }, ml: { i: ['y_glass', 'musicbox', 'y_square'], den: .5 }, pad: ['y_pad', 'oohs'],
      dr: [{ k: 'x.....x..x......', c: '........x.......', h: 'x.x.x.x.x.x.x.3.' }, { k: 'x..x.......x..x.', c: '........x.......', h: 'x.x.x.x.x.3.x.x.', w: '...x......x.....', o: '......x.........' }], roll: .6 },
    hyper: { name: 'Hyperpop', bpm: [150, 170], kit: 's_phonk', sc: ['major', 'minor'], sw: 0, prog: [[3, 4, 5, 2], [0, 4, 5, 3], [5, 3, 0, 4]], ch: { i: ['y_super'], st: ['off', 'pulse'] }, bs: { i: ['y_808', 'y_square'], st: 'eighth' }, ml: { i: ['y_lead', 'y_square', 'bells'], den: .7 }, pad: ['y_super', 'choir'], duck: .7,
      dr: [{ k: 'x...x...x...x...', c: '....x.......x...', h: 'x.xxx.xxx.xxx.xx', x: 'x...............' }, { k: 'x..x..x...x..x..', s: '....x.......x...', c: '....x.......x..2', h: 'xxxxxxxxxxxxxx4.' }], roll: .5 },
    synthwave: { name: 'Synthwave', bpm: [84, 112], kit: 'k_electro', sc: ['minor', 'dorian'], sw: 0, prog: [[0, 5, 2, 6], [0, 3, 5, 6], [5, 6, 0, 0]], ch: { i: ['y_super', 'y_pad'], st: ['hold', 'pulse'] }, bs: { i: ['y_reese', 'y_acid', 'y_square'], st: 'eighth' }, ml: { i: ['y_lead', 'y_square', 'bells'], den: .45 }, pad: ['y_pad', 'strings'], duck: .45,
      dr: [{ k: 'x...x...x...x...', s: '....x.......x...', h: 'x.x.x.x.x.x.x.x.' }, { k: 'x.......x.x.....', s: '....x.......x...', h: 'xxxxxxxxxxxxxxxx', l: '..............xx' }] },
    techno: { name: 'Techno', bpm: [128, 138], kit: 's_house', sc: ['phrygian', 'minor'], sw: 0, prog: [[0, 0, 0, 0], [0, 0, 1, 0]], ch: { i: ['y_pluck', 'y_super'], st: ['stab', 'off'] }, bs: { i: ['y_acid', 'y_reese'], st: 'off' }, ml: { i: ['y_acid', 'y_pluck', 'y_glass'], den: .6, riff: 1 }, pad: ['y_pad'], duck: .8,
      dr: [{ k: 'x...x...x...x...', o: '..x...x...x...x.', h: 'xxxxxxxxxxxxxxxx', r: '...x......x.....' }, { k: 'x...x...x...x...', c: '....x.......x...', d: 'x.x.x.x.x.x.x.x.', l: '......x..x....x.' }] },
    ukg: { name: 'UK garage', bpm: [130, 136], kit: 's_house', sc: ['minor', 'dorian'], sw: .55, prog: [[0, 5, 3, 4], [0, 3, 5, 6]], ch: { i: ['organ', 'rhodes', 'y_pluck'], st: ['off', 'chop'], sev: 1 }, bs: { i: ['y_reese', 'y_sub'], st: 'sync' }, ml: { i: ['oohs', 'y_pluck', 'vibes'], den: .5 }, pad: ['y_pad', 'strings'], duck: .4,
      dr: [{ k: 'x.........x.....', c: '....x.......x...', h: '..x..xx...x..xx.', o: '......x.......x.', r: '...x.....x......' }, { k: 'x......x..x.....', s: '....x.......x...', h: 'x.xx.xx.x.xx.xx.', a: 'o.o.o.o.o.o.o.o.' }] },
    disco: { name: 'Disco', bpm: [112, 124], kit: 'k_studio', sc: ['minor', 'dorian', 'major'], sw: .05, prog: [[0, 3, 6, 2], [0, 5, 3, 4], [1, 4, 0, 5]], ch: { i: ['clav', 'muted', 'piano'], st: ['off', 'house'], sev: 1 }, bs: { i: ['finger', 'slap'], st: 'octave' }, ml: { i: ['strings', 'brass', 'flute'], den: .5 }, pad: ['strings', 'y_super'],
      dr: [{ k: 'x...x...x...x...', s: '....x.......x...', o: '..x...x...x...x.', b: 'x.xxx.xxx.xxx.xx' }, { k: 'x...x...x...x...', s: '....x.......x..o', h: 'x.x.x.x.x.x.x.x.', o: '..x...x...x...x.', g: '..x..x....x..x.x' }] },
    funk: { name: 'Funk', bpm: [96, 112], kit: 'k_room', sc: ['dorian', 'mixolydian'], sw: .2, prog: [[0, 0, 3, 0], [0, 0, 0, 4], [1, 4, 0, 0]], ch: { i: ['clav', 'muted', 'organ'], st: ['chop', 'house'], sev: 1 }, bs: { i: ['slap', 'finger'], st: 'octave' }, ml: { i: ['brass', 'alto', 'trumpet'], den: .5 }, pad: ['organ', 'strings'],
      dr: [{ k: 'x.x.......x..x..', s: '....x..o.o..x..o', h: 'x.xxx.x.x.x.x.x.' }, { k: 'x..x..x...x.....', s: '....x..o.o..x...', h: 'xxxxxxxxxxxxxxxx', o: '......x.........', w: 'x...x...x...x...' }] },
    reggae: { name: 'Reggae', bpm: [72, 88], kit: 'k_room', sc: ['minor', 'major'], sw: .3, prog: [[0, 3, 0, 3], [0, 4, 3, 0], [0, 6, 5, 4]], ch: { i: ['organ', 'clean', 'muted'], st: ['skank'] }, bs: { i: ['finger', 'y_sub'], st: 'dub' }, ml: { i: ['trombone', 'harmonica', 'organ', 'trumpet'], den: .4 }, pad: ['organ'],
      dr: [{ k: '........x.......', s: '........x.......', r: '........x.......', h: 'x.x.x.x.x.x.x.x.' }, { k: 'x.......x.......', r: '........x....o..', h: 'x.xxx.xxx.xxx.xx', o: '..............x.' }] },
    jazz: { name: 'Jazz', bpm: [92, 148], kit: 'k_jazz', sc: ['dorian', 'major'], sw: .7, prog: [[1, 4, 0, 0], [0, 5, 1, 4], [2, 5, 1, 4]], ch: { i: ['piano', 'jazzgtr', 'rhodes'], st: ['chop', 'stab'], sev: 1 }, bs: { i: ['upright'], st: 'stroll' }, ml: { i: ['mutetpt', 'tenor', 'clarinet', 'vibes'], den: .55 }, pad: ['strings'],
      dr: [{ d: 'x...x..xx...x..x', h: '....x.......x...', k: 'o.......o.......' }, { d: 'x...x..xx...x..x', h: '....x.......x...', s: '.......o......o.', k: 'x.........o.....' }] },
    cinematic: { name: 'Cinematic', bpm: [78, 110], kit: 'k_orch', sc: ['minor', 'harmonic'], sw: 0, prog: [[0, 5, 2, 6], [0, 3, 5, 4], [0, 5, 3, 4]], ch: { i: ['strings', 'horn'], st: ['hold', 'pulse'] }, bs: { i: ['cello', 'tuba'], st: 'root' }, ml: { i: ['violin', 'horn', 'harp', 'oboe', 'piano'], den: .4 }, pad: ['choir', 'brass'],
      dr: [{ k: 'x.......x.......', l: '......x...x...x.' }, { k: 'x..x..x.x..x..x.', m: '....x.......x...', t: '..............xx' }] }
  };

  const N = (p, s, l, v) => ({ p, s: Math.round(s * 960) / 960, l: Math.round(l * 960) / 960, v: Math.round(Math.min(1, Math.max(.05, v)) * 100) / 100 });
  const chordAt = (cx, bar) => cx.prog[Math.floor(bar / cx.cb) % cx.prog.length];
  /* close-voiced chord around middle C, root stays recognisable */
  function voice(cx, d, sev) {
    const t = [0, 2, 4].concat(sev ? [6] : []).map(i => deg(cx.key, cx.s7, d + i, 48));
    return t.map(p => { while (p > 70) p -= 12; while (p < 54) p += 12; return p; }).sort((a, b) => a - b);
  }
  function drums(cx, r, bars, o) {
    const g = cx.g, A = g.dr[cx.dv ?? Math.floor(r() * g.dr.length)], out = [];
    for (let b = 0; b < bars; b++) for (const ln in A) {
      if (o.only && !o.only.includes(ln)) continue; const st = A[ln];
      for (let i = 0; i < 16; i++) {
        let ch = st[i]; const hat = ln === 'h', at = b * 4 + i / 4;
        if (ln === 'k' && b % 2 && i > 5 && i !== 8 && g.kit !== 's_house' && r() < .16) ch = ch === '.' ? 'x' : '.';
        if (ln === 'h' && g.roll && b % 2 && ch === 'x' && r() < .12 * g.roll) ch = pick(r, ['2', '3', '4']);
        if (ch === '.') continue;
        const soft = ch === 'o', n = +ch || 1, v = soft ? .35 : ln === 'k' ? .95 : hat ? (i % 4 ? .5 : .68) + r() * .1 : ln === 'a' ? .45 : .85;
        for (let q = 0; q < n; q++) out.push(N(D[ln], at + q / 4 / n, .25 / n, n > 1 ? v * (.6 + .4 * (q + 1) / n) : v));
      }
    }
    if (o.fill) {
      const f = (bars - 1) * 4 + 3, keep = out.filter(n => n.s < f || n.p === 36);
      const seq = pick(r, g.kit[0] === 'k' ? [[50, 50, 47, 47, 45, 45, 36, 36], [38, 38, 50, 50, 47, 45, 45, 36]] : [[38, 38, 38, 38, 39, 39, 39, 39], [42, 42, 38, 42, 38, 38, 39, 39]]);
      const n = g.kit[0] === 'k' ? 4 : 8; for (let i = 0; i < n; i++) keep.push(N(seq[Math.floor(i * 8 / n)], f + i / n, 1 / n, .5 + .4 * i / n)); return keep;
    }
    if (o.crash) out.push(N(g.kit === 'k_orch' ? 49 : 49, 0, 2, .6));
    return out;
  }
  function bass(cx, r, bars) {
    const out = [], st = cx.g.bs.st, base = cx.bassInst && cx.bassInst[0] === 'y' ? 24 : 24, alt = r() < .5;
    for (let b = 0; b < bars; b++) {
      const d = chordAt(cx, b), nx = chordAt(cx, b + 1); let R = deg(cx.key, cx.s7, d, base); while (R < 28) R += 12; while (R > 40) R -= 12;
      const Q = R + 7 > 45 ? R - 5 : R + 7, at = b * 4, p = (n, s, l, v = .85) => out.push(N(n, at + s, l, v));
      let W = deg(cx.key, cx.s7, nx, base); while (W < 28) W += 12; while (W > 40) W -= 12;
      if (st === '808') { p(R, 0, alt ? 1.4 : 2.4, .95); if (alt) p(R, 1.5, .9); p(R, 2.5, 1.2, .9); if (b % 2 && r() < .7) p(R + 12, 3.5, .45, .8); }
      else if (st === 'slide') { p(R, 0, .7, .95); p(R, .75, 1.6, .9); p(R, 2.5, .9, .9); p(b % 2 ? R + 12 : Q, 3.25, .5, .85); if (b % 2) p(R + 7, 3.75, .25, .8); }
      else if (st === 'walk') { p(R, 0, .9); if (r() < .6) p(R, 1.5, .4, .6); p(Q, 2, .8, .75); p(W + (W > R ? -1 : 1), 3.5, .45, .7); if (r() < .4) p(R + 12, 2.75, .25, .6); }
      else if (st === 'root') { p(R, 0, 2.3, .85); p(r() < .5 ? Q : R, 2.5, 1.2, .7); }
      else if (st === 'long') { p(R, 0, 2.4); p(R, 2.5, 1.4, .8); }
      else if (st === 'eighth') for (let i = 0; i < 8; i++) p(i === 7 && b % 4 === 3 ? Q : R, i / 2, .45, i % 2 ? .65 : .82);
      else if (st === 'off') for (let i = 0; i < 4; i++) { p(R, i + .5, .4, .9); if (alt && i % 2) p(R + 12, i + .75, .2, .6); }
      else if (st === 'sync') { p(R, 0, .6, .95); p(R, .75, .6, .8); p(R, 1.5, .4, .8); p(Q, 2.5, .6, .8); p(R, 3.25, .5, .75); }
      else if (st === 'dembow') { p(R, 0, .65, .95); p(R, .75, .7, .8); p(R, 1.5, .4, .85); p(R, 2, .65, .95); p(Q, 2.75, .6, .8); p(R, 3.5, .4, .85); }
      else if (st === 'octave') for (let i = 0; i < 8; i++) p(i % 2 ? R + 12 : R, i / 2, i % 2 ? .3 : .4, i % 2 ? .7 : .88);
      else if (st === 'dub') { p(R, 0, 1.3, .95); p(Q, 1.5, .45, .8); p(R, 2, .9, .9); if (b % 2) { p(Q, 3, .4, .7); p(W - 1, 3.5, .4, .65); } }
      else if (st === 'stroll') { const s7 = cx.s7, t3 = R + (deg(0, s7, d + 2, 0) - deg(0, s7, d, 0)); [R, t3, Q, W > R ? W - 1 : W + 1].forEach((n, i) => p(n, i, .92, i % 2 ? .72 : .84)); }
      else if (st === 'rootfive') { p(R, 0, .9); p(Q, 2, .9, .78); if (b % 4 === 3) { p(W - 2, 3, .45, .65); p(W - 1, 3.5, .45, .65); } }
    }
    return out;
  }
  function chords(cx, r, bars) {
    const out = [], c = cx.g.ch, st = cx.cst || pick(r, c.st);
    for (let b = 0; b < bars; b++) {
      const d = chordAt(cx, b), V = voice(cx, d, c.sev), at = b * 4, hold = b % cx.cb === 0 ? 4 * cx.cb : 0;
      const hit = (s, l, v, sp = 0) => V.forEach((p, i) => out.push(N(p, at + s + i * sp, l - i * sp, v - i * .03)));
      if (st === 'hold') { if (hold) hit(0, hold - .1, .6); }
      else if (st === 'arp') { const S = [0, 1, 2, 1, V.length - 1, 1, 2, 1]; for (let i = 0; i < 8; i++) out.push(N(V[S[i] % V.length] + (i === 4 ? 12 : 0), at + i / 2, .5, i % 4 ? .5 : .66)); }
      else if (st === 'stab') { hit(0, .5, .7); hit(1.5, .35, .55); if (b % 2) hit(3, .5, .6); }
      else if (st === 'chop') { hit(.5, .4, .6); hit(1.75, .6, .5); hit(3, .5, .55); }
      else if (st === 'lazy') { hit(0, 1.8, .6, .03); hit(2.5, 1.3, .48, .03); }
      else if (st === 'pulse') for (let i = 0; i < 4; i++) hit(i, .85, i % 2 ? .52 : .66);
      else if (st === 'off') for (let i = 0; i < 4; i++) hit(i + .5, .3, i % 2 ? .6 : .52);
      else if (st === 'skank') for (const s of [1, 3]) { hit(s, .22, .7); hit(s + .5, .18, .42); }
      else if (st === 'house') for (const s of [0, .75, 1.5, 2.5, 3.25]) hit(s, .35, s ? .6 : .72);
      else if (st === 'strum') { const G2 = [V[0] - 12].concat(V, V[0] + 12), S = [[0, .9, .7, 1], [1, .45, .5, 1], [1.5, .45, .45, 0], [2.5, .45, .48, 0], [3, .45, .62, 1], [3.5, .45, .45, 0]]; for (const [s, l, v, down] of S) (down ? G2 : [...G2].reverse().slice(0, 4)).forEach((p, i) => out.push(N(p, at + s + i * .018, l, v - i * .02))); }
      else if (st === 'power') { let R = deg(cx.key, cx.s7, d, 36); while (R > 47) R -= 12; while (R < 36) R += 12; for (const [s, l, v] of [[0, 1.4, .8], [1.5, .45, .62], [2, .45, .7], [2.5, .45, .6], [3, .9, .72]]) for (const k of [0, 7, 12]) out.push(N(R + k, at + s, l, v)); }
    }
    return out;
  }
  function melody(cx, r, bars) {
    const m = cx.g.ml, out = [], major = cx.s7[2] === 4, scl = m.riff ? cx.s7 : major ? SCALES.majorPenta : cx.s7[6] === 11 ? [0, 3, 5, 7, 11] : SCALES.minorPenta, L = scl.length;
    const at = (i, b = cx.mb || 72) => b + cx.key - (cx.key > 6 ? 12 : 0) + scl[((i % L) + L) % L] + 12 * Math.floor(i / L);
    const grid = m.riff ? .5 : .25, len = 2; // motif: two bars
    const mk = () => { const a = []; let t = r() < .6 ? 0 : .5; while (t < len * 4 - .5) { const l = m.riff ? pick(r, [.5, .5, .5, 1]) : pick(r, m.den > .5 ? [.5, .5, .75, 1, .25] : [.5, .75, 1, 1.5, 2]); if (r() < .55 + m.den * .5) a.push([t, l]); t += l; } return a; };
    const A = mk(), B = mk(); let pos = Math.floor(r() * 3) + 1; const walk = A.map(() => pick(r, [-2, -1, -1, 0, 1, 1, 2])), walkB = B.map(() => pick(r, [-2, -1, 0, 1, 1, 2, 3]));
    for (let q = 0; q < bars / len; q++) {
      const useB = q % 4 === 3, S = useB ? B : A, K = useB ? walkB : walk; let i = useB ? pos + 1 : pos;
      S.forEach(([t, l], n) => {
        const bar = q * len + Math.floor(t / 4), d = chordAt(cx, bar); i = Math.max(-2, Math.min(L + 2, i + K[n])); let p = at(i);
        if (t % 2 === 0 || l >= 1) { const ct = [0, 2, 4].map(z => ((deg(cx.key, cx.s7, d + z, 0) % 12) + 12) % 12); let bd = 9, bp = p; for (let z = p - 4; z <= p + 4; z++) if (ct.includes(((z % 12) + 12) % 12) && Math.abs(z - p) < bd) { bd = Math.abs(z - p); bp = z; } p = bp; }
        if (q % 4 === 2 && n === S.length - 1) p += r() < .5 ? 12 : 0;
        while (p > (cx.mb === 60 ? 80 : 90)) p -= 12;
        out.push(N(p, q * len * 4 + t, Math.min(l, len * 4 - t) * .95, (t % 1 ? .55 : .7) + r() * .1));
      });
    }
    return out;
  }
  function pad(cx, r, bars) {
    const out = [];
    for (let b = 0; b < bars; b += cx.cb) { const d = chordAt(cx, b), V = voice(cx, d, 0); V.forEach(p => out.push(N(p, b * 4, 4 * cx.cb - .05, .42))); out.push(N(V[0] - 12, b * 4, 4 * cx.cb - .05, .4)); }
    return out;
  }
  const PARTS = { drums, bass, chords, melody, pad };

  /* Everything a part needs. Same seeds, same music. */
  function context(o) {
    const g = G[o.genre] || G.trap, r = rng(o.seed), scale = o.scale || pick(r, g.sc), key = o.key ?? Math.floor(r() * 12), bpm = o.bpm || Math.round(g.bpm[0] + r() * (g.bpm[1] - g.bpm[0]));
    return { genre: o.genre, g, scale, key, bpm, s7: seven(scale), prog: o.prog || pick(r, g.prog), cb: 1, sw: g.sw };
  }
  const SECT = {
    loop: [['Loop', 8, 'dbcm']], every: [['Loop', 8, 'dbcmp']],
    short: [['Intro', 4, 'cp'], ['Verse', 8, 'dbc'], ['Hook', 8, 'dbcmp'], ['Outro', 4, 'cm']],
    full: [['Intro', 4, 'cm'], ['Verse 1', 16, 'dbc'], ['Hook', 8, 'dbcmp'], ['Verse 2', 16, 'dbcp'], ['Hook', 8, 'dbcmp'], ['Bridge', 8, 'hcp'], ['Hook', 8, 'dbcmp'], ['Outro', 4, 'cp']]
  };
  const COL = { drums: 0, bass: 1, chords: 2, melody: 3, pad: 4, vocal: 5 };
  /* o: {genre, seed, key, scale, bpm, length, seeds:{part:n}, insts:{part:id}} -> song description */
  function generate(o) {
    const cx = context(o), secs = SECT[o.length] || SECT.short, seeds = o.seeds || {}, insts = o.insts || {}, sections = []; let at = 0;
    for (const [name, bars, on] of secs) { sections.push({ name, start: at, len: bars * 4, on }); at += bars * 4; }
    const sd = p => (o.seed * 31 + (seeds[p] || 0) * 977 + { drums: 1, bass: 2, chords: 3, melody: 4, pad: 5 }[p] * 7919) >>> 0;
    const instOf = p => { const r = rng(sd(p) + 5), g = cx.g; return insts[p] || (p === 'drums' ? g.kit : p === 'bass' ? pick(r, g.bs.i) : p === 'chords' ? pick(r, g.ch.i) : p === 'melody' ? pick(r, g.ml.i) : pick(r, g.pad)); };
    const I = {}; for (const p in PARTS) I[p] = instOf(p); if (!insts.pad && I.pad === I.chords) I.pad = I.chords === 'y_pad' ? 'strings' : 'y_pad'; if (!insts.melody && I.melody === I.chords) I.melody = cx.g.ml.i.find(i => i !== I.chords) || I.melody;
    cx.bassInst = I.bass; cx.mb = ['tenor', 'horn', 'dist', 'overdrive', 'steel', 'nylon', 'clean', 'cello', 'organ', 'choir', 'steelpan', 'banjo', 'alto', 'oohs', 'y_cow'].includes(I.melody) ? 60 : 72; cx.dv = Math.floor(rng(sd('drums'))() * cx.g.dr.length); cx.cst = pick(rng(sd('chords')), cx.g.ch.st); if (cx.cst === 'arp' && ['choir', 'strings'].includes(I.chords)) cx.cst = 'hold';
    const tracks = Object.keys(PARTS).map(part => {
      const ltr = { drums: 'd', bass: 'b', chords: 'c', melody: 'm', pad: 'p' }[part], clips = [], f = PARTS[part];
      sections.forEach((s, si) => {
        const has = s.on.includes(ltr), hats = part === 'drums' && s.on.includes('h'); if (!has && !hats) return; const bars = s.len / 4, r = () => rng(sd(part));
        if (part === 'drums') {
          const only = hats ? ['h', 'a', 'o', 'r', 'd', 'm'] : null; let body = bars - 4;
          if (body > 0) clips.push({ start: s.start, len: body * 4, src: 16, notes: f(cx, r(), 4, { only, crash: 0 }) });
          clips.push({ start: s.start + Math.max(0, body) * 4, len: 16, src: 16, notes: f(cx, r(), 4, { only, fill: si < sections.length - 1 || o.length === 'loop' }) });
        } else { const src = Math.min(s.len, part === 'melody' ? 32 : 16); clips.push({ start: s.start, len: s.len, src, notes: f(cx, r(), src / 4, {}) }); }
      });
      return { part, kind: part === 'drums' ? 'drum' : 'inst', inst: I[part], clips: clips.filter(c => c.notes.length) };
    }).filter(t => t.clips.length);
    return { genre: o.genre, bpm: cx.bpm, key: cx.key, scale: cx.scale, swing: cx.sw, beats: at, sections: sections.map(({ name, start, len }) => ({ name, start, len })), tracks, duck: cx.g.duck || 0 };
  }
  /* one four-bar loop for the loop browser */
  function loop(genre, part, seed, key, scale, prog) {
    const s = generate({ genre, seed, key, scale, prog, length: 'every', seeds: { [part]: seed % 97 } }), t = s.tracks.find(t => t.part === part);
    const notes = t.clips[t.clips.length - 1].notes.filter(n => n.s < 16); return { inst: t.inst, kind: t.kind, part, notes, src: 16 };
  }

  /* Turn "dark drill beat at 142 in F minor with violin" into settings, without any AI. */
  function readPrompt(txt, instNames) {
    const s = ' ' + txt.toLowerCase().replace(/[^a-z0-9#&.\- ]/g, ' ') + ' ', o = {};
    const W = { trap: 'trap|travis|metro|808', drill: 'drill|pop smoke', boombap: 'boom ?bap|old school|90s|east coast', lofi: 'lo-?fi|study|chill', rnb: 'r ?& ?b|rnb|soulful|slow jam|sza', pop: 'pop', house: 'house|edm|dance|club', afro: 'afro|burna', reggaeton: 'reggaeton|dembow|latin|bad bunny', phonk: 'phonk|drift', jersey: 'jersey', dnb: 'drum ?(and|&|n) ?bass|dnb|jungle', rock: 'rock|metal|punk|guitar', country: 'country|folk|western', gospel: 'gospel|church|soul ', cinematic: 'cinematic|epic|movie|orchestr|score' };
    Object.assign(W, { amapiano: 'amapiano|log drum', plugg: 'plugg|pluggnb', hyper: 'hyper|glitch', synthwave: 'synth ?wave|retro|80s|outrun', techno: 'techno|rave', ukg: 'garage|ukg|2-?step', disco: 'disco|groovy', funk: 'funk|motown', reggae: 'reggae|dub |ska', jazz: 'jazz|swing|bebop' });
    for (const g of ['amapiano', 'plugg', 'hyper', 'synthwave', 'techno', 'ukg', 'disco', 'funk', 'jazz', 'drill', 'phonk', 'jersey', 'dnb', 'lofi', 'boombap', 'reggaeton', 'reggae', 'afro', 'gospel', 'country', 'cinematic', 'rnb', 'house', 'trap', 'rock', 'pop']) if (new RegExp('[ ](' + W[g] + ')').test(s)) { o.genre = g; break; }
    let m = s.match(/(\d{2,3})\s*(bpm)?/); if (m && +m[1] >= 50 && +m[1] <= 220) o.bpm = +m[1];
    m = s.match(/ ([a-g])(#| ?sharp| ?flat|b)? ?(major|minor|maj|min|m) /); if (m) { let k = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11 }[m[1]]; if (m[2]) k += /#|sharp/.test(m[2]) ? 1 : -1; o.key = (k + 12) % 12; o.scale = /^maj/.test(m[3]) ? 'major' : 'minor'; }
    if (!o.scale) { if (/dark|sad|evil|moody|angry|night|cold|hard/.test(s)) o.scale = /evil|dark/.test(s) ? 'harmonic' : 'minor'; else if (/happy|bright|uplift|sunny|summer|love/.test(s)) o.scale = 'major'; }
    if (/ slow/.test(s) && !o.bpm) o.slow = 1; if (/ fast|hype|energetic/.test(s) && !o.bpm) o.fast = 1;
    if (/full song|whole song|full length/.test(s)) o.length = 'full'; else if (/ loop/.test(s)) o.length = 'loop';
    if (instNames) for (const [id, name] of instNames) if (s.includes(' ' + name.toLowerCase())) { o.inst = id; break; }
    return o;
  }

  /* a chord progression in a chosen rhythm, with a bass line to match */
  const STYLES = { hold: 'Long', lazy: 'Lazy', pulse: 'Pulse', stab: 'Stabs', strum: 'Strum', arp: 'Arpeggio', off: 'Off-beat', house: 'House', skank: 'Skank' };
  const comp = (key, scale, prog, style, sev) => chords({ key, s7: seven(scale), prog, cb: 1, cst: style, g: { ch: { sev, st: [style] } } }, rng(1), prog.length);
  const under = (key, scale, prog, style) => bass({ key, s7: seven(scale), prog, cb: 1, g: { bs: { st: style } } }, rng(3), prog.length);
  const Music = { STYLES, comp, under, NAMES, SCALES, SCALE_NAMES, pcs, noteName, rng, pick, seven, deg, DRUMS, GENRES: G, SECT, COL, generate, loop, voice, readPrompt };
  root.Music = Music; if (typeof module !== 'undefined') module.exports = Music;
})(typeof globalThis !== 'undefined' ? globalThis : this);
