"""Sound effects synthesised from the animation's own timing, then the final mix."""
import numpy as np, soundfile as sf, re, sys
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from lines import L
SR = 44100; N = SR * 120; fx = np.zeros((N, 2)); rng = np.random.default_rng(9)
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def put(t, x, g=1, pan=0):
    i = int(t * SR); 
    if i < 0 or i >= N: return
    k = min(len(x), N - i); fx[i:i + k, 0] += x[:k] * g * (1 - max(0, pan)); fx[i:i + k, 1] += x[:k] * g * (1 + min(0, pan))
def thud(f=95, d=.22): t = T(d); return np.sin(2 * np.pi * (f * .6 * t + f * .018 * (1 - np.exp(-t * 40)))) * np.exp(-t * 20) + .25 * filt(rng.normal(size=len(t)), 300, 1800) * np.exp(-t * 90)
def tick(f): t = T(.05); return np.sin(2 * np.pi * f * t) * np.exp(-t * 110) + .25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 160)
def key(): t = T(.06); f = rng.uniform(1700, 2600); return filt(rng.normal(size=len(t)), 900, 6000) * np.exp(-t * 130) * .9 + np.sin(2 * np.pi * f * .25 * t) * np.exp(-t * 80) * .4
def whoosh(d, lo, hi):
    t = T(d); u = t / d; x = rng.normal(size=len(t)); y = np.zeros(len(t))
    for c in np.geomspace(lo, hi, 7): y += filt(x, c * .8, c * 1.25) * np.exp(-((u - np.log(c / lo) / np.log(hi / lo) * .7 - .15) / .18) ** 2)
    return y * np.sin(np.pi * u) ** 1.5
# typing (same clock as the picture)
from typing_times import TYPE, ENTER
for t in TYPE: put(t, key(), .30, rng.uniform(-.2, .2))
put(ENTER, key(), .45); put(ENTER, thud(120, .12), .25)
# hops, read straight from the animation file
src = open('film.py').read(); a = src.index('HOPS = ['); ns = {}; exec(src[a:src.index('def hero')], ns)
for s, d, q, h in ns['HOPS']:
    g = .20 + .10 * min(h, 3); put(s + d, thud(rng.uniform(85, 105)), g, np.clip(q[0] / 8, -.5, .5)); put(s, whoosh(max(.15, d * .8), 300, 1400), .05 + .03 * min(h, 3))
put(12.45, whoosh(.5, 500, 5000), .12)
t = T(1.4); put(12.5, sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (3 + i)) for i, f in enumerate((1174.7, 1760, 2349.3))) * np.minimum(1, t * 20), .025)
# cubes raining, morphing
R1 = np.random.default_rng(7).random(800)
for r in R1[:330]:
    put(22.5 + r * 1.1 + .54, tick(rng.uniform(700, 2400)), rng.uniform(.015, .05), rng.uniform(-.8, .8)); put(22.5 + r * 1.1 + .765, tick(rng.uniform(700, 2400)), rng.uniform(.005, .02), rng.uniform(-.8, .8))
for s, d in ((24.9, 1.4), (30, 1.9), (37.5, 1.6)):
    put(s, whoosh(d * .8, 250, 3200), .16)
    for r in R1[:150]: put(s + d * (.45 + .55 * r), tick(rng.uniform(900, 2600)), rng.uniform(.008, .028), rng.uniform(-.3, .7))
for i in range(24): put(26.3 + i * .143, tick(420 + 60 * (i % 2)), .035, .5 - i * .02)       # bug feet
for g in range(16): put(41.3 + g / 16 * .7, tick(600 * 2 ** (g / 12)), .06, g / 16 - .3)
# the hammer
put(43.9, whoosh(1.05, 200, 2600) * np.linspace(.2, 1, int(1.05 * SR)) ** 2, .4)
t = T(3.2); rum = np.cumsum(rng.normal(size=len(t))); rum = filt(rum - rum.mean(), 28, 130); rum /= abs(rum).max()
put(45, np.tanh(1.8 * np.sin(2 * np.pi * (36 * t + 2.2 * (1 - np.exp(-t * 18)))) * np.exp(-t * 2.6)), .8); put(45, rum * np.exp(-t * 1.1), .55)
put(45, filt(rng.normal(size=len(t)), 400, 7000) * np.exp(-t * 16), .28)
put(45, sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dd) * w for f, dd, w in ((311, 2.2, 1), (523, 2.8, .7), (837, 3.5, .5), (1277, 5, .35), (1931, 7, .2))), .075)
for k in (1.9, 4.5, 9): put(45 + k / 14, filt(rng.normal(size=4000), 1500, 9000) * np.exp(-np.arange(4000) / 500), .09)
for i in range(260): x = rng.gamma(4, .2); put(45.35 + x, tick(rng.uniform(600, 2200)), .05 * np.exp(-x * .9) * rng.uniform(.3, 1), rng.uniform(-.9, .9))
for s in (49.4, 49.9, 50.5): t = T(.3); put(s, filt(np.sign(np.sin(2 * np.pi * (70 * t + 60 * t * t))) * (1 + .5 * rng.normal(size=len(t))), 200, 900) * np.sin(np.pi * t / .3), .09)
put(51.5, thud(70, .35), .6)
# the tower
for i in range(60): put(52.7 + i * .062 + .36, tick(500 + i * 14), .10, .1)
put(57.45, whoosh(1.5, 150, 1200), .16); put(56.6, filt(rng.normal(size=int(.9 * SR)), 120, 420) * np.repeat(rng.random(30), SR)[:int(.9 * SR)] * np.hanning(int(.9 * SR)), .12)
m = np.load('tower.npz')['m']; p = m[:, :, :3, 3]; v = np.linalg.norm(np.diff(p, axis=0), axis=2) * 24; hit = np.maximum(0, v[:-1] - v[1:])
for f, b in zip(*np.where(hit > 1.6)): put(57.5 + (f + 1) / 24 + rng.uniform(0, .03), thud(rng.uniform(110, 210), .14), min(.2, .022 * hit[f, b]), np.clip(p[f, b, 0] / 9 - .2, -.6, .8))
for i in range(60): put(63.75 + i * .03 + .85, tick(500 + i * 16), .10, i / 60 - .4)
# making of
put(72.55, whoosh(.5, 400, 3000), .12)
for i in range(60): put(72.9 + i * .07 + rng.uniform(0, .03), key(), .05, -.4)
put(79.7, whoosh(.8, 300, 4000), .13)
from typing_times import STEPS
for s in STEPS: put(s, key(), .22); put(s + .03, tick(1500), .07)
put(91.9, whoosh(2.6, 150, 1500), .13)
# the field waking up, and the last click
for i in range(150): x = rng.beta(2, 2.2) * 3.4; put(99.9 + x, tick(rng.choice([587.3, 740, 880, 1174.7, 1480, 1760])), rng.uniform(.01, .03), rng.uniform(-.9, .9))
put(115.9, tick(880), .05)
ir = rng.normal(size=(int(.5 * SR), 2)) * np.exp(-np.arange(int(.5 * SR)) / SR * 11)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
fx += .12 * np.stack([fftconvolve(fx[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
# voice
vo = np.zeros(N); cues = []
for i, (s, cap, _, _) in enumerate(L):
    x, sr = sf.read(f'../tts/af_heart/{i:02d}.wav'); x = resample_poly(x, 147, 80); k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    x *= .11 / np.sqrt((x[abs(x) > .02] ** 2).mean()); j = int(s * SR); vo[j:j + len(x)] += x; cues.append((s, s + len(x) / SR, cap))
vo = sosfilt(butter(2, 75, 'high', fs=SR, output='sos'), vo); vo += .10 * sosfilt(butter(1, 4500, 'high', fs=SR, output='sos'), vo)
e = np.sqrt(np.convolve(vo ** 2, np.ones(1024) / 1024, 'same')); gain = np.minimum(1, (.11 / np.maximum(e, 1e-4)) ** .35); vo = np.tanh(vo * np.minimum(gain, 1) * 2.0) / 1.55
room = fftconvolve(vo, ir[:, 0])[:N] * .05
mus, _ = sf.read('../aud/MUSIC.wav')
act = np.zeros(N)
for a, b, _ in cues: act[int((a - .12) * SR):int((b + .15) * SR)] = 1
k = int(.22 * SR); act = fftconvolve(act, np.hanning(k) / np.hanning(k).sum(), 'same'); duck = 10 ** (-5.5 * act / 20)
out = mus * .85 * duck[:, None] + fx * .8 * (1 - .35 * act)[:, None] + (vo + room)[:, None] * 1.0
pk = abs(out).max(); out = np.tanh(out * 1.1) / 1.1; sf.write('../aud/MIX_raw.wav', out, SR); print('peak', round(float(pk), 2))
def ts(x): h = int(x // 3600); return f'{h:02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(x % 1 * 1000):03d}'
open('../out/captions.srt', 'w').write('\n'.join(f'{i + 1}\n{ts(a)} --> {ts(b + .25)}\n{c}\n' for i, (a, b, c) in enumerate(cues)))
import json; json.dump(cues, open('../aud/cues.json', 'w'))
d = lambda x: round(float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)), 1)
for a, b, c in cues: s = slice(int(a * SR), int(b * SR)); print(f'{a:6.1f}-{b:6.2f} vo {d(vo[s])} bed {d(mus[s] * .85 * duck[s, None] + fx[s] * .8)} {c}')
