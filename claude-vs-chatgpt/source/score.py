"""Trailer score, 100 BPM, 75 bars per contender. Both halves get the same music: same tempo, same drops, same length."""
import numpy as np, soundfile as sf, mido, subprocess, json
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import fftconvolve, butter, sosfilt
SR = 44100; Q = .6; BAR = 2.4; HALF = 180.; N = int(SR * 180); rng = np.random.default_rng(5)
NM = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def n(s): return 12 * (int(s[-1]) + 1) + NM[s[0]] + (1 if '#' in s else -1 if 'b' in s else 0)
CH = {'Dm': 'D3 A3 D4 F4 A4', 'Bb': 'Bb2 F3 Bb3 D4 F4', 'F': 'F2 C3 A3 C4 F4', 'C': 'C3 G3 C4 E4 G4', 'Gm': 'G2 D3 Bb3 D4 G4', 'A': 'A2 E3 A3 C#4 E4', 'D': 'D3 A3 D4 F#4 A4', 'G': 'G2 D3 B3 D4 G4', 'Bm': 'B2 F#3 B3 D4 F#4', 'AM': 'A2 E3 A3 C#4 E4'}
CH = {k: [n(x) for x in v.split()] for k, v in CH.items()}; T = {}
def add(tr, t, p, d, v): T.setdefault(tr, []).append((max(0, t + rng.uniform(0, .006)), p, d, int(np.clip(v + rng.integers(-3, 4), 1, 127))))
def chord(tr, b, c, v, bars=1, o=0, sel=None):
    for i, p in enumerate(CH[c]):
        if sel is None or i in sel: add(tr, b * BAR, p + 12 * o, bars * BAR * .99, v)
def ost(b, c, v, tr='spic', o=0, pat=(0, 2, 1, 2, 3, 2, 1, 2, 0, 2, 1, 2, 3, 4, 3, 2)):
    for i, k in enumerate(pat): add(tr, b * BAR + i * Q / 4, CH[c][k] + 12 * o, .11, v + (16 if i % 4 == 0 else 0))
def mel(tr, b, s, v, o=0):
    x = 0
    for k in s.split():
        p, d = k.split(':'); d = float(d)
        if p != '-': add(tr, b * BAR + x * Q, n(p) + 12 * o, d * Q * .97, v)
        x += d
H = []      # (time, size) big hits
# 0-3 prologue: cold, one piano note like water
for b, c in enumerate(['Dm', 'Dm', 'Bb', 'Dm']): chord('low', b, c, 40 + 4 * b, 1, -1, (0, 1)); mel('piano', b, ['A4:2 D5:2', 'F5:1.5 E5:.5 D5:2', 'A4:2 Bb4:2', 'A4:4'][b], 54)
# 4-10 reveal: the contender
H += [(4, 1.), (6, .6), (8, .6)]
for b, c in zip(range(4, 11), ['Dm', 'Dm', 'Bb', 'Bb', 'F', 'C', 'Dm']): chord('low', b, c, 78, 1, -1, (0, 1)); chord('strings', b, c, 60 + 3 * (b - 4)); chord('brass', b, c, 66 + 3 * (b - 4), 1, -1, (0, 1, 2)) if b in (4, 6, 8, 10) else None
mel('horn', 6, 'D4:2 F4:1 A4:1', 80); mel('horn', 7, 'Bb4:3 A4:1', 84); mel('horn', 8, 'C5:2 A4:2', 88); mel('horn', 9, 'G4:2 E4:2', 88)
# trials: bars 11, 20, 30, 40, 50 open with a hit, then pulse, then lift
TR = [(11, 9, ['Dm', 'Bb', 'F', 'C']), (20, 10, ['D', 'G', 'Bm', 'AM']), (30, 10, ['Dm', 'F', 'Bb', 'C']), (40, 10, ['Bb', 'F', 'Gm', 'A']), (50, 10, ['Dm', 'Bb', 'F', 'C'])]
for k, (b0, L, pr) in enumerate(TR):
    H += [(b0, .9)] + [(b0 + 4, .55)] + ([(b0 + 7, .6)] if k > 1 else [])
    for j in range(L):
        c = pr[j % 4]; b = b0 + j; lv = min(1, (j + 1) / L) * .5 + .5 * k / 4
        if j: ost(b, c, int(52 + 26 * lv), 'spic'); 
        if j > 3: ost(b, c, int(44 + 26 * lv), 'spic', 1, (4, 3, 2, 3, 4, 3, 2, 3) * 2)
        chord('low', b, c, int(62 + 22 * lv), 1, -1, (0, 1)); chord('strings', b, c, int(44 + 34 * lv)); 
        if j > 3 and k: chord('choir', b, c, int(46 + 30 * lv))
        if j >= 4 and j % 2 == 0: chord('brass', b, c, int(64 + 28 * lv), 2, -1, (0, 1, 2))
th = [['A4:3 G4:.5 F4:.5', 'F4:2 D4:2', 'C5:3 A4:1', 'G4:4'], ['F#4:2 A4:2', 'B4:3 A4:1', 'F#4:2 D4:2', 'E4:4'], ['D5:2 A4:1 F4:1', 'C5:3 A4:1', 'D5:2 Bb4:2', 'E5:2 C5:2'], ['D5:3 C5:1', 'A4:2 C5:2', 'Bb4:2 D5:2', 'C#5:2 E5:2'], ['F5:3 E5:1', 'D5:2 Bb4:2', 'C5:2 F5:2', 'E5:2 G5:2']]
for k, (b0, L, _) in enumerate(TR):
    for i, m in enumerate(th[k]): mel('horn' if k != 1 else 'piano', b0 + 4 + i, m, 72 + 7 * k); mel('violin', b0 + 4 + i, m, 52 + 9 * k, 1) if k else None
# 60-66 honest limit: the floor drops out
for b, c in zip(range(60, 67), ['Dm', 'Bb', 'Gm', 'Dm', 'Bb', 'Gm', 'A']): chord('low', b, c, 38, 1, -1, (0,)); chord('strings', b, c, 30)
for b, m in enumerate(['-:2 A4:2', 'D5:2 F5:2', 'E5:2 D5:2', 'A4:4', '-:1 F4:1 A4:1 D5:1', 'D5:2 Bb4:2', 'C#5:4']): mel('piano', 60 + b, m, 56)
# 67-74 verdict: everything, then silence, then one last hit
H += [(67, 1.), (69, .7), (71, .8), (73, 1.2)]
for b, c in zip(range(67, 73), ['D', 'AM', 'Bm', 'G', 'D', 'AM']):
    v = 74 + 6 * (b - 67); chord('strings', b, c, v); chord('strings', b, c, v - 8, 1, 1); chord('brass', b, c, v, 1, -1, (0, 1, 2)); chord('choir', b, c, v - 6); chord('low', b, c, v, 1, -1, (0, 1)); ost(b, c, v - 8); ost(b, c, v - 12, 'spic', 1, (4, 3, 2, 3) * 4)
for i, m in enumerate(['A4:2 D5:1 F#5:1', 'E5:3 C#5:1', 'D5:2 F#5:2', 'G5:3 F#5:1', 'F#5:2 A5:2', 'E5:2 A5:2']): mel('horn', 67 + i, m, 96, -1); mel('violin', 67 + i, m, 92)
chord('strings', 73, 'D', 84, 1.9); chord('brass', 73, 'D', 92, 1.5, -1, (0, 1, 2)); chord('low', 73, 'D', 96, 1.9, -1, (0, 1)); chord('choir', 73, 'D', 74, 1.9); mel('piano', 74, 'D5:1 A5:3', 50)
PROG = dict(piano=0, low=43, strings=48, spic=48, brass=61, horn=60, violin=48, choir=52); GAIN = dict(piano=1.5, low=1.0, strings=.62, spic=1.15, brass=.62, horn=.75, violin=.55, choir=.55); PAN = dict(spic=-.15, horn=-.25, violin=.25, brass=.15)
def stem(tr):
    m = mido.MidiFile(ticks_per_beat=960); t = mido.MidiTrack(); m.tracks.append(t); t.append(mido.MetaMessage('set_tempo', tempo=500000)); t.append(mido.Message('program_change', program=PROG[tr]))
    if tr in ('spic',): t.append(mido.Message('control_change', control=73, value=20)); t.append(mido.Message('control_change', control=72, value=25))
    ev = sorted([(s, 1, p, v) for s, p, d, v in T[tr]] + [(s + d, 0, p, 0) for s, p, d, v in T[tr]] + ([(b * BAR + .05, 2, 127, 0) for b in range(75)] + [((b + 1) * BAR - .01, 2, 0, 0) for b in range(75)] if tr == 'piano' else [])); la = 0
    for s, k, p, v in ev: tk = round(s * 1920); t.append(mido.Message('control_change', control=64, value=p, time=tk - la) if k == 2 else mido.Message('note_on' if k else 'note_off', note=p, velocity=v, time=tk - la)); la = tk
    m.save(f'aud/{tr}.mid'); subprocess.run(['fluidsynth', '-ni', '-g', '.5', '-R', '0', '-C', '0', '-r', str(SR), '-F', f'aud/{tr}.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', f'aud/{tr}.mid'], check=True, stdout=-3, stderr=-3); x = sf.read(f'aud/{tr}.wav')[0][:N]; y = np.zeros((N, 2)); y[:len(x)] = x; p = PAN.get(tr, 0); return y * GAIN[tr] * [1 - max(0, p), 1 + min(0, p)]
with ThreadPoolExecutor(3) as ex: mix = sum(ex.map(stem, T))
def put(t, x, g):
    i = int(t * SR); k = min(len(x), N - i)
    if k > 0: mix[i:i + k] += (x[:k, None] if x.ndim == 1 else x[:k]) * g
t_ = lambda d: np.arange(int(d * SR)) / SR; bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def taiko(f=62, d=.9): t = t_(d); return np.sin(2 * np.pi * (f * t + f * .035 * (1 - np.exp(-t * 35)) * 20 / 20)) * np.exp(-t * 6) + .35 * bp(rng.normal(size=len(t)), 90, 900) * np.exp(-t * 30)
TK = [taiko(f) for f in (58, 66, 78)]
def boom(): t = t_(3.6); return np.tanh(2.2 * np.sin(2 * np.pi * (33 * t + 2.6 * (1 - np.exp(-t * 14)))) * np.exp(-t * 1.5)) + .5 * bp(rng.normal(size=len(t)), 60, 2500) * np.exp(-t * 7)
def braam(root=38):    # the trailer horn: stacked detuned saws through a closing filter
    t = t_(3.4); x = np.zeros((len(t), 2))
    for h, a in ((0, 1), (-12, 1), (7, .55), (12, .35)):
        f = 440 * 2 ** ((root + h - 69) / 12)
        for dt in (-.11, -.04, .05, .12): ph = f * 2 ** (dt / 12) * t + rng.random(); w = 2 * (ph % 1) - 1; x[:, 0] += a * w * (1 - .5 * (dt > 0)); x[:, 1] += a * w * (1 - .5 * (dt < 0))
    lo = sosfilt(butter(2, 260, fs=SR, output='sos'), x, axis=0); hi = sosfilt(butter(2, 1500, fs=SR, output='sos'), x, axis=0); e = np.exp(-t * 1.6)[:, None]; return np.tanh((lo * 1.3 + hi * .8 * e) * .32) * (np.minimum(1, t * 22) * np.exp(-t * .75))[:, None]
BO, BR = boom(), braam()
for b, s in H: put(b * BAR, BO, .55 * s); put(b * BAR, BR, .34 * s)
for k, (b0, L, _) in enumerate(TR):      # drums grow with every trial
    for j in range(1, L):
        b = b0 + j; lv = .35 + .13 * k + .25 * (j >= 4)
        for q in ((0, 1.5, 2, 3) if j < 4 else (0, .75, 1.5, 2, 2.75, 3, 3.5)): put(b * BAR + q * Q, TK[int(q * 2) % 3], .24 * lv)
    for q in range(8): put((b0 + L) * BAR - (8 - q) * Q / 4, TK[q % 3], .05 + .03 * q) if k < 4 else None
for b in range(67, 73):
    for q in (0, .5, .75, 1.5, 2, 2.5, 2.75, 3, 3.25, 3.5, 3.75): put(b * BAR + q * Q, TK[int(q * 4) % 3], .27)
def riser(d): t = t_(d); u = t / d; x = rng.normal(size=len(t)); return (bp(x, 400, 2500) * u ** 3 + bp(x, 2500, 9000) * u ** 5) * .8 + .25 * np.sin(2 * np.pi * np.cumsum(110 * 2 ** (u * 2.5)) / SR) * u ** 3
for b in (4, 11, 20, 30, 40, 50, 67, 73): put(b * BAR - 2.2, riser(2.15), .13)
ir = rng.normal(size=(int(3 * SR), 2)) * np.exp(-np.arange(int(3 * SR)) / SR * 2.2)[:, None]; ir = sosfilt(butter(2, [180, 5500], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); mix += .30 * np.stack([fftconvolve(mix[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
tx = np.arange(N) / SR; env = np.ones(N)
for b in (4, 11, 20, 30, 40, 50, 67, 73): env *= 1 - .9 * np.exp(-((tx - (b * BAR - .07)) / .06) ** 2)     # breath before each hit
ride = [(0, 8), (9, 5), (9.6, 0), (26, 0), (143, 0), (145, 9), (160, 9), (160.8, 0), (180, 0)]; mix *= (10 ** (np.interp(tx, *zip(*ride)) / 20) * env * np.minimum(1, (180 - tx) / .5))[:, None]
mix = np.tanh(mix / np.percentile(abs(mix), 99.9) * .95); sf.write('aud/HALF.wav', mix, SR); json.dump([[b * BAR, s] for b, s in H], open('aud/hits.json', 'w'))
print({k: len(v) for k, v in T.items()}); print('dB by 10s', [round(float(20 * np.log10(np.sqrt((mix[i * SR * 10:(i + 1) * SR * 10] ** 2).mean()) + 1e-9)), 1) for i in range(18)])
