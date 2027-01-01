// node tools/rhymes.mjs <dir holding unpacked cmu-pronouncing-dictionary, popular-english-words, wordlist-english> > data/rhymes.txt
// One line for each rhyme: its sound, then the words that end in it, most used first, each with its number of syllables.
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const D = path.resolve(process.argv[2]), { dictionary } = await import(D + '/cmu-pronouncing-dictionary/package/index.js'), W = D + '/wordlist-english/package/', ok = new Set();
for (const l of ['english', 'american']) for (const n of [10, 20, 35, 40]) for (const w of JSON.parse(fs.readFileSync(`${W}${l}-words-${n}.json`))) ok.add(w);
const src = fs.readFileSync(D + '/popular-english-words/package/words.js', 'utf8'), order = [...src.matchAll(/'([a-z']+)'/g)].map(m => m[1]), rank = new Map(order.map((w, i) => [w, i]));
const skip = /^(nigg|fag|cunt|rape|rapi|retard|spic|kike|tranny|slut|whore|porn|nazi)/;
const extra = "tonight baby crazy gonna wanna ain't can't don't won't forever goodbye heaven lonely summer dancing heartbreak moonlight sunrise midnight whiskey diamonds hallelujah paradise champagne".split(' ');
const list = [...new Set([...extra, ...ok])].filter(w => dictionary[w] && /^[a-z']+$/.test(w) && !skip.test(w) && (w.length > 1 || 'ai'.includes(w))).sort((a, b) => (extra.includes(a) ? 500 : rank.get(a) ?? 1e9) - (extra.includes(b) ? 500 : rank.get(b) ?? 1e9)).slice(0, 14000);
const g = new Map(); for (const w of list) { const p = dictionary[w].split(' '), v = p.map((x, i) => /\d/.test(x) ? i : -1).filter(i => i >= 0); let k = v.filter(i => /[12]/.test(p[i])).pop() ?? v[v.length - 1]; const key = p.slice(k).join(' ').replace(/\d/g, ''); if (!g.has(key)) g.set(key, []); g.get(key).push(w + v.length); }
process.stdout.write([...g].map(([k, l]) => k.replace(/ /g, '-') + ' ' + l.join(' ')).join('\n'));
