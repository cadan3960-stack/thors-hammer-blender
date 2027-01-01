"""Score: 96 BPM, 48 bars of 2.5 s = exactly 120 s. Notes are numbers; FluidSynth plays them."""
import mido, subprocess, numpy as np, soundfile as sf, os
from concurrent.futures import ThreadPoolExecutor
SR = 44100; BEAT = .625; BAR = 2.5; A = '../aud/'
rng = np.random.default_rng(4)
NM = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def n(s):
    o = int(s[-1]); k = NM[s[0]] + (1 if '#' in s else 0); return 12 * (o + 1) + k
CH = {'D': ['D3', 'A3', 'D4', 'F#4', 'A4'], 'D9': ['D3', 'A3', 'E4', 'F#4', 'A4'], 'A': ['C#3', 'A3', 'C#4', 'E4', 'A4'], 'Bm': ['B2', 'F#3', 'B3', 'D4', 'F#4'], 'G': ['G2', 'D3', 'B3', 'D4', 'G4'],
      'Gm7': ['G2', 'D3', 'F#3', 'B3', 'D4'], 'Em': ['E3', 'B3', 'D4', 'G4', 'B4'], 'F#m': ['F#2', 'C#3', 'A3', 'C#4', 'F#4'], 'Asus': ['A2', 'E3', 'A3', 'D4', 'E4'], 'A7': ['A2', 'E3', 'A3', 'C#4', 'G4']}
CH = {k: [n(x) for x in v] for k, v in CH.items()}
T = {}
def add(tr, t, p, d, v): T.setdefault(tr, []).append((t + rng.uniform(0, .006), p, d, int(np.clip(v + rng.integers(-3, 4), 1, 127))))
def b(bar, beat=0): return bar * BAR + beat * BEAT
def chord(tr, bar, c, v, beats=4, roll=0, beat=0, octv=0):
    for i, p in enumerate(CH[c]): add(tr, b(bar, beat) + i * roll, p + 12 * octv, beats * BEAT * .98, v)
def mel(tr, bar, s, v, octv=0, leg=.95):
    """'A4:1 D5:.5 -:1'"""
    x = 0
    for tok in s.split():
        p, d = tok.split(':'); d = float(d)
        if p != '-': add(tr, b(bar, x), n(p) + 12 * octv, d * BEAT * leg, v)
        x += d
def groove(bar, c, v=70, bass=True, pat=(0, 2, 3, 2, 4, 2, 3, 2), tr='pizz'):
    for i, k in enumerate(pat):
        if k is not None: add(tr, b(bar, i * .5), CH[c][k] + 12, .2, v + (10 if i % 4 == 0 else 0))
    if bass:
        r = CH[c][0]; r = r - 12 if r > 45 else r
        for bt, d in ((0, 1.2), (1.5, .4), (2.5, 1)): add('bass', b(bar, bt), r, d * BEAT, v + 12)
# --- intro: one held breath, then a question
add('strings', 0.6, n('D3'), 9, 34); add('strings', 2.5, n('A3'), 7.3, 30)
mel('piano', 2, '-:1 A4:1 D5:2', 42); mel('piano', 3, '-:2 E5:2', 40)
chord('piano', 4, 'Gm7', 44, 4, .05); add('strings', 10, n('D3'), 2.6, 34)
# --- hello (bars 5-8)
for i, c in enumerate(['D', 'G', 'Bm', 'A']):
    groove(5 + i, c, 58, i > 0); 
mel('marimba', 5, 'F#5:.5 A5:.5 -:1 D5:1 -:1', 72); mel('marimba', 6, 'G5:.5 B5:.5 -:1 D5:1 -:1', 72); mel('marimba', 7, 'F#5:.5 E5:.5 D5:1 -:2', 74); mel('marimba', 8, '-:.5 E5:.5 F#5:.5 A5:.5 B5:.5 C#6:.5 D6:.5 E6:.5', 76)
# --- everything (9-11) and the spreadsheet (15-17)
for i, c in enumerate(['D', 'Bm', 'G']): groove(9 + i, c, 74); chord('strings', 9 + i, c, 44)
mel('marimba', 9, 'D5:.5 F#5:.5 A5:1 F#5:.5 E5:.5 D5:1', 80); mel('marimba', 10, 'D5:.5 F#5:.5 B5:1 A5:.5 F#5:.5 D5:1', 80); mel('marimba', 11, 'B4:.5 D5:.5 G5:1 -:2', 82)
for i, c in enumerate(['D', 'Bm', 'A7']): groove(15 + i, c, 76); chord('strings', 15 + i, c, 46 + 8 * i)
mel('marimba', 15, 'F#5:.5 E5:.5 D5:.5 E5:.5 F#5:1 A5:1', 78)
for i, p in enumerate('B4 D5 F#5 B5 D6 F#6 B5 D6'.split()): add('harp', 41.25 + i * .14, n(p), .6, 82)          # sorted!
mel('marimba', 17, 'A4:.5 C#5:.5 E5:.5 G5:.5 A5:.5 C#6:.5 E6:.5 G6:.5', 88)
# --- two in the morning (12-14)
for i, (c, m) in enumerate([('Gm7', 'D5:1.5 F#5:.5 B5:2'), ('D9', 'A5:1.5 F#5:.5 E5:2'), ('Em', 'G5:1 F#5:1 E5:1 D5:1')]):
    if i == 0: m = '-:2 B5:1 A5:1'
    mel('celesta', 12 + i, m, 76); chord('strings', 12 + i, c, 42)
    for k in range(8): add('harp', b(12 + i, k * .5), CH[c][[0, 1, 2, 3, 4, 3, 2, 1][k]] + (0 if k else 0), .9, 50)
# --- a hammer (18-20): one low joke
add('tuba', 47.5, n('D2'), .5, 92); add('tuba', 48.125, n('A1'), .4, 84); add('tuba', 48.75, n('D2'), .9, 88)
for i, t in enumerate((49.4, 49.9, 50.5)): add('pizz', t, n('D4') + i, .2, 78); add('pizz', t, n('G#3') + i, .2, 70)
add('tuba', 51.5, n('D1'), .7, 96)
# --- the tower (21-22): confidence climbing, then nothing holding it up
for i in range(28):
    add('pizz', 53.12 + i * .1323, n('D3') + [0, 2, 4, 7, 9][i % 5] + 12 * (i // 5) // 1 - (0 if i < 25 else 12), .15, 56 + i)
for i in range(6): add('strings', 56.7 + i * .13, n('G#4') + i % 2, .16, 50 + 4 * i)
# --- look again (24-26)
mel('piano', 24, '-:2 D4:1 F#4:1', 48); chord('piano', 25, 'Gm7', 50, 4, .06); mel('piano', 25, '-:2 B4:1 A4:1', 52)
for i in range(16): add('marimba', 63.75 + i * BEAT / 4, [n(x) for x in 'G3 B3 D4 G4 A3 C#4 E4 A4'.split()][(i // 8) * 4 + i % 4] + 12 * ((i % 8) // 4), .2, 60 + i)
chord('strings', 26, 'Asus', 52, 2); chord('strings', 26, 'A7', 60, 2, beat=2)
for k in range(4): groove(26, 'A7', 66) if k == 0 else None
# --- better (27-28): one note per stair
for i, c in enumerate(['D', 'G']): groove(27 + i, c, 78); chord('strings', 27 + i, c, 56)
for i, p in enumerate('D5 F#5 A5 B5 D6'.split()): add('celesta', 67.5 + i * .625, n(p), 1, 104); add('marimba', 67.5 + i * .625, n(p), .3, 96)
chord('harp', 28, 'G', 76, 2, .05, 2.72, 1)
# --- made of numbers (29-33)
for i, c in enumerate(['Bm', 'G', 'D', 'A', 'G']):
    for k in range(16):
        p = CH[c][[1, 2, 3, 4, 2, 3, 4, 3][k % 8]] + 12; add('arp', b(29 + i, k * .25), p, .12, 62 + (14 if k % 4 == 0 else 0))
    groove(29 + i, c, 64, True, (0, None, None, 3, None, None, 2, None)); chord('strings', 29 + i, c, 36 + 4 * i)
mel('piano', 29, 'F#5:1.5 D5:.5 B4:2', 62); mel('piano', 30, 'G5:1.5 F#5:.5 D5:2', 62); mel('piano', 31, 'A5:1.5 F#5:.5 E5:1 D5:1', 66); mel('piano', 32, 'C#5:1 E5:1 A5:2', 68); mel('piano', 33, 'B5:1.5 A5:.5 G5:1 D5:1', 66)
# --- never heard it (34-38): only the piano
for i, (c, m) in enumerate([('D9', '-:2 F#5:1 A5:1'), ('Gm7', 'B5:1.5 A5:.5 F#5:2'), ('Bm', 'D5:1 F#5:1 E5:2'), ('G', 'D5:1 B4:1 A4:1 B4:1'), ('Asus', 'E5:3 -:1')]):
    mel('piano', 34 + i, m, 58); L = CH[c]
    for k, q in enumerate((0, 1, 2, 1)): add('piano', b(34 + i, k), L[q], 1.6, 40)
chord('strings', 38, 'A7', 34, 2, beat=2)
# --- the field (39-44)
for i, c in enumerate(['D', 'A', 'Bm', 'G', 'D', 'A7']):
    v = 46 + 9 * i; chord('strings', 39 + i, c, v); chord('strings', 39 + i, c, v - 12, octv=1)
    for k in range(8): add('piano', b(39 + i, k * .5), CH[c][[0, 2, 3, 4, 3, 2, 3, 4][k]] + 12, .7, 48 + 6 * i)
    if i >= 2: groove(39 + i, c, 62 + 5 * i); chord('choir', 39 + i, c, 46 + 5 * i)
mel('horn', 41, 'F#4:1.5 D4:.5 B4:2', 74); mel('horn', 42, 'B4:1.5 A4:.5 G4:2', 80); mel('horn', 43, 'A4:1 D5:1 F#5:2', 90); mel('horn', 44, 'E5:1 C#5:1 A4:2', 90)
mel('celesta', 43, 'A5:.5 D6:.5 F#6:1 D6:.5 A5:.5 F#5:1', 84)
# --- your turn (45-47)
chord('piano', 45, 'D9', 60, 6, .04); chord('strings', 45, 'D', 46, 5); mel('piano', 46, 'A4:1 D5:1 E5:2', 56); mel('piano', 47, 'D5:3', 50); chord('strings', 47, 'D', 30, 2); add('piano', b(47), n('D2'), 2.3, 50); add('celesta', b(47), n('D6'), 1.5, 54)

PROG = dict(piano=0, strings=48, pizz=45, marimba=12, celesta=8, harp=46, bass=32, tuba=58, arp=6, choir=52, horn=60)
GAIN = dict(piano=2.3, strings=.8, pizz=1.15, marimba=1.0, celesta=.85, harp=.9, bass=1.0, tuba=1.0, arp=.9, choir=.5, horn=.65)
PAN = dict(piano=0, strings=0, pizz=-.25, marimba=.3, celesta=.35, harp=-.35, bass=0, tuba=.1, arp=-.1, choir=0, horn=-.2)
def stem(tr):
    m = mido.MidiFile(ticks_per_beat=960); t = mido.MidiTrack(); m.tracks.append(t); t.append(mido.MetaMessage('set_tempo', tempo=500000)); t.append(mido.Message('program_change', program=PROG[tr]))
    ev = []
    for s, p, d, v in T[tr]: ev += [(s, 1, p, v), (s + d, 0, p, 0)]
    if tr == 'piano':
        for bar in range(2, 48): ev += [(b(bar) + .06, 2, 127, 0), (b(bar + 1) - .01, 2, 0, 0)]
    ev.sort(); last = 0
    for s, k, p, v in ev:
        tk = round(s * 1920); dt = tk - last; last = tk
        t.append(mido.Message('control_change', control=64, value=p, time=dt) if k == 2 else mido.Message('note_on' if k else 'note_off', note=p, velocity=v, time=dt))
    m.save(A + tr + '.mid'); subprocess.run(['fluidsynth', '-ni', '-g', '0.6', '-R', '0', '-C', '0', '-r', str(SR), '-F', A + tr + '.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', A + tr + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x, _ = sf.read(A + tr + '.wav'); y = np.zeros((SR * 120, 2)); k = min(len(x), len(y)); y[:k] = x[:k]; pn = PAN[tr]; return y * GAIN[tr] * [1 - max(0, pn), 1 + min(0, pn)]
with ThreadPoolExecutor(3) as ex: S = dict(zip(T, ex.map(stem, T)))
for k, v in S.items(): print(k, len(T[k]), 'rms', round(float(np.sqrt((v ** 2).mean())), 4), 'peak', round(float(abs(v).max()), 3))
mix = sum(S.values())
# drums
def put(t, x, g=1):
    i = int(t * SR); k = min(len(x), len(mix) - i); mix[i:i + k] += (x[:k, None] if x.ndim == 1 else x[:k]) * g
tt = np.arange(int(.35 * SR)) / SR; kick = np.sin(2 * np.pi * (48 * tt + 9 * (1 - np.exp(-tt * 30)))) * np.exp(-tt * 11)
ts = np.arange(int(.07 * SR)) / SR; sh = np.diff(rng.normal(size=len(ts) + 1)) * np.exp(-ts * 70) * np.minimum(1, ts * 300)
tc = np.arange(int(.2 * SR)) / SR; clap = np.diff(rng.normal(size=len(tc) + 1), prepend=0)[:len(tc)] * np.exp(-tc * 28)
for bars, g in (((9, 10, 11, 15, 16, 17), .8), ((27, 28), .9), ((29, 30, 31, 32, 33), .7), ((41, 42), .8), ((43, 44), 1.0)):
    for br in bars:
        for bt in (0, 1.5, 2): put(b(br, bt), kick, .34 * g)
        for bt in (1, 3): put(b(br, bt), clap, .035 * g)
        for k in range(8): put(b(br, k * .5), sh, (.03 if k % 2 else .016) * g)
# hall
n_ = int(2.2 * SR); ir = rng.normal(size=(n_, 2)) * np.exp(-np.arange(n_)[:, None] / SR * 3.2); ir[:int(.012 * SR)] = 0
from scipy.signal import fftconvolve, butter, sosfilt
ir = sosfilt(butter(2, [220, 5200], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(mix[:, c], ir[:, c])[:len(mix)] for c in (0, 1)], 1); mix = mix + .22 * wet
from scipy.interpolate import interp1d
ride = [(0, 7), (9.5, 6), (12.5, 1), (22.5, 0), (29.5, 0), (30.5, 5), (36.5, 5), (37.5, 0), (52.5, 3), (60, 5), (65, 2), (67.5, 0), (84.8, 0), (86, 10), (96.5, 10), (98.5, 4), (104, 0), (112.3, 0), (114, 6), (120, 7)]
mix *= 10 ** (interp1d(*zip(*ride))(np.arange(len(mix)) / SR) / 20)[:, None]
# dead stops: hammer, tower
env = np.ones(len(mix)); tx = np.arange(len(mix)) / SR
for a, c in ((44.93, 47.35), (57.5, 60.9)): env *= np.where((tx > a) & (tx < c), np.exp(-(tx - a) * 9), 1)
k = int(.01 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); mix *= env[:, None]; mix *= np.minimum(1, (120 - tx) / .8)[:, None]
mix /= abs(mix).max() / .9; sf.write(A + 'MUSIC.wav', mix, SR)
import json; json.dump({k: [[round(a, 4), p, round(d, 3), v] for a, p, d, v in q] for k, q in T.items()}, open(A + 'notes.json', 'w'))
print('rms by 5s', [float(20 * np.log10(np.sqrt((mix[i * SR * 5:(i + 1) * SR * 5] ** 2).mean()) + 1e-9)).__round__(1) for i in range(24)])
