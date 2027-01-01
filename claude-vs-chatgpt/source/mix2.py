import numpy as np, soundfile as sf, json
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
import post
from script import L
SR = 44100; N = SR * 360; rng = np.random.default_rng(2); fx = np.zeros((N, 2)); T = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def put(t, x, g=1, pan=0):
    i = int(t * SR); k = min(len(x), N - i)
    if i >= 0 and k > 0: fx[i:i + k, 0] += x[:k] * g * (1 - max(0, pan)); fx[i:i + k, 1] += x[:k] * g * (1 + min(0, pan))
# weather beds follow the picture
air = rng.normal(size=(N, 2)).astype(np.float32); tx = np.arange(N) / SR; env = {k: np.zeros(N) for k in ('rain', 'sea', 'wind')}
for s in post.SHOTS:
    a, b = int(s[1] * SR), int(s[2] * SR); w = {'plain': (1, 0, .8), 'sea': (.7, 1, .5), 'peak': (1, 0, 1), 'bridge': (.7, 0, .9), 'hammer': (0, 0, .6), 'paint': (0, 0, .35), 'city': (0, 0, .3), 'library': (0, 0, .15), 'data': (0, 0, .25)}[s[3]]
    for k, v in zip(env, w): env[k][a:b] = v
k = int(.25 * SR); sm = np.hanning(k) / np.hanning(k).sum()
for e in env: env[e] = fftconvolve(env[e], sm, 'same')[:, None]
fx += bp(air, 1800, 9000) * env['rain'] * .022 + bp(air, 90, 700) * env['sea'] * (.6 + .4 * np.sin(tx * .9))[:, None] * .11 + bp(air, 180, 620) * env['wind'] * (.5 + .3 * np.sin(tx * .7) + .2 * np.sin(tx * 1.9))[:, None] * .07
# thunder on every bolt the picture draws
for t, s in post.BOLTS:
    sh = next((z for z in post.SHOTS if z[1] <= t < z[2]), None); q = .9 * s if sh and sh[3] in ('plain', 'sea', 'peak', 'bridge', 'hammer') else .2 * s; x = T(3.5); r = np.cumsum(rng.normal(size=len(x))); r = bp(r - r.mean(), 28, 160); r /= abs(r).max(); put(t + .05, r * np.exp(-x * 1.2) * (1 - np.exp(-x * 25)) * (1 + .5 * np.sin(x * 23) * np.exp(-x)), .34 * q, rng.uniform(-.5, .5)); put(t, bp(rng.normal(size=len(x)), 900, 7000) * np.exp(-x * 13), .05 * q)
def key(): t = T(.05); return bp(rng.normal(size=len(t)), 900, 6000) * np.exp(-t * 130)
for a, b, p in post.PROMPTS:
    for i, c in enumerate(p): put(a + (i + 1) / 26 + rng.uniform(0, .01), key(), .10 if c != ' ' else .06, -.3)
for i in range(28): put(331 + (i + 1) / 20, key(), .13)
for i in range(72): put(222 + (i + 1) / 19, key(), .05, -.2)
for a, b, i in post.CARD: t = T(1.6); put(a, sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((196, 2), (392.7, 3), (589, 4.2), (1180, 7))), .035)
for s in post.SHOTS:
    if s[3] == 'bridge' and s[4].get('ad', 0) < 5:
        for j in range(160 if len(s[4].get('lanes', (0,))) > 1 else 90): u = s[1] + (s[2] - s[1]) * rng.random(); t = T(.16); put(u, np.sin(2 * np.pi * rng.uniform(70, 190) * t) * np.exp(-t * 32) + .4 * bp(rng.normal(size=len(t)), 300, 2200) * np.exp(-t * 60), rng.uniform(.03, .09), rng.uniform(-.6, .6))
    if s[3] == 'library':
        for j in range(int((s[2] - s[1]) * 7)): t = T(.25); u = s[1] + (s[2] - s[1]) * rng.random(); put(u, bp(rng.normal(size=len(t)), 1500, 6500) * np.sin(np.pi * t / .25) ** 2 * (1 + np.sin(t * 190)), rng.uniform(.012, .035), rng.uniform(-.9, .9))
for j in range(130): t = T(.5); u = 336.9 + rng.exponential(.28); f = rng.uniform(1800, 7500); put(u, (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t * rng.uniform(9, 30)), rng.uniform(.008, .03), rng.uniform(-.9, .9))
t = T(.5); put(336.9, bp(rng.normal(size=len(t)), 800, 9000) * np.exp(-t * 14), .3)
for o in (0, 180):
    for j in range(5): t = T(.06); put(o + 175 + j + .0, np.sin(2 * np.pi * 1150 * t) * np.exp(-t * 90), .035)
ir = rng.normal(size=(int(1.8 * SR), 2)) * np.exp(-T(1.8) * 3.4)[:, None]; ir = bp(ir, 200, 5000); ir /= np.sqrt((ir ** 2).sum(0)); fx += .2 * np.stack([fftconvolve(fx[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
# voice: close, deep, in a big room
vo = np.zeros(N); cues = []
for i, (s, cap, _, _) in enumerate(L):
    x, sr = sf.read(f'vo/{i:02d}.wav'); x = resample_poly(x, 147, 80); k = int(.006 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); x *= .12 / np.sqrt((x[abs(x) > .02] ** 2).mean()); j = int(s * SR); m = min(len(x), N - j); vo[j:j + m] += x[:m]; cues.append((s, s + len(x) / SR, cap))
vo = sosfilt(butter(2, 55, 'high', fs=SR, output='sos'), vo); vo = vo + .30 * sosfilt(butter(1, 170, fs=SR, output='sos'), vo) + .42 * sosfilt(butter(1, 3200, 'high', fs=SR, output='sos'), vo); e = np.sqrt(np.maximum(0, np.convolve(vo ** 2, np.ones(1500) / 1500, 'same'))); vo = np.tanh(vo * np.minimum(1, (.12 / np.maximum(e, 1e-4)) ** .5) * 2.1) / 1.5
wet = np.stack([fftconvolve(vo, ir[:, c])[:N] for c in (0, 1)], 1) * .085
h = sf.read('aud/HALF.wav')[0]; mus = np.concatenate([h, h]); act = np.zeros(N)
for a, b, _ in cues: act[int((a - .2) * SR):int((b + .12) * SR)] = 1
k = int(.2 * SR); act = fftconvolve(act, np.hanning(k) / np.hanning(k).sum(), 'same')[:, None]; raw = mus * .62 + fx * .9; gd = np.zeros(N); D_ = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
for a, b, _ in cues: i, j = int((a - .22) * SR), int((b + .12) * SR); gd[i:j] = min(-4., D_(vo[i:j]) - 11.5 - D_(raw[i:j]))      # always leave the voice 11 dB of room
gd = fftconvolve(gd, np.hanning(k) / np.hanning(k).sum(), 'same')[:, None]; bed = raw * 10 ** (gd / 20); mid = bp(bed, 1100, 7500); bed = bed - mid * (1 - 10 ** (-11 / 20)) * np.clip(act, 0, 1); o = np.tanh((bed + vo[:, None] + wet) * 1.05) / 1.05; sf.write('aud/MIX_raw.wav', o, SR)
def ts(x): return f'{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(x % 1 * 1000):03d}'
open('out/captions.srt', 'w').write('\n'.join(f'{i + 1}\n{ts(a)} --> {ts(b + .3)}\n{c}\n' for i, (a, b, c) in enumerate(cues)))
d = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); R = [(d(vo[int(a * SR):int(b * SR)]) - d(bed[int(a * SR):int(b * SR)]), c) for a, b, c in cues]; print('voice over bed dB: min %.1f median %.1f' % (min(R)[0], np.median([x for x, _ in R]))); print([(round(float(x), 1), c[:25]) for x, c in sorted(R)[:5]]); print('halves rms dB', round(d(o[:N // 2]), 1), round(d(o[N // 2:]), 1))
