#!/usr/bin/env python3
"""Original procedural footage + original music used to test make_edit.py."""
import os, subprocess, sys
from multiprocessing import Pool
import cv2, numpy as np
cv2.setNumThreads(1)
W, H, FPS, SEC = 1280, 720, 30, 5
OUT = sys.argv[1] if len(sys.argv) > 1 else "demo_assets"
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); X = (X - W / 2) / (H / 2); Y = (Y - H / 2) / (H / 2)
R, A = np.hypot(X, Y), np.arctan2(Y, X)
c = lambda *v: np.float32(v)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, m): return a + (b - a) * (m[..., None] if getattr(m, "ndim", 0) == 2 else m)
def grid(seed, n=24):
    g = np.random.default_rng(seed).random((n, n)).astype(np.float32); return cv2.resize(np.tile(g, (3, 3)), (1536, 1536), interpolation=cv2.INTER_CUBIC)
N = [grid(i) for i in range(4)]
def noise(x, y, i=0): return cv2.remap(N[i], ((x * 60) % 512 + 512).astype(np.float32), ((y * 60) % 512 + 512).astype(np.float32), cv2.INTER_LINEAR)
def fbm(x, y): return noise(x, y) * .5 + noise(x * 2.1, y * 2.1, 1) * .28 + noise(x * 4.3, y * 4.3, 2) * .15 + noise(x * 8, y * 8, 3) * .07
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def sky(top, bot): return mix(c(*top), c(*bot), (Y + 1) / 2)
def poly(img, pts, col, soft=0):
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [np.int32((np.float32(pts) + [W / H, 1]) * H / 2 * 16)], 1., cv2.LINE_AA, 4)
    return mix(img, c(*col), blur(m, soft) if soft else m)
def petals(img, t, n, seed, col, vx=.35, vy=.3, size=.05, soft=(0, 7)):
    r = np.random.default_rng(seed)
    for d in range(3):
        lay, m = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
        for k in range(n):
            x0, y0, ph, sp = r.random(4); s = size * (.6 + d * .75); sp = .7 + sp * .6 + d * .4
            x = (x0 * 4.4 + vx * t * sp) % 4.4 - 2.2; y = (y0 * 2.8 + vy * t * sp) % 2.8 - 1.4 + .06 * np.sin(t * 2 + ph * 9)
            a = ph * 6.3 + t * 1.7 * sp; sq = .35 + .6 * abs(np.sin(t * 2.3 * sp + ph * 6)); u = np.linspace(0, 1, 14)
            wd = np.sin(np.pi * u ** .8) * .5 * sq; px = np.r_[u - .5, u[::-1] - .5] * 2 * s; py = np.r_[wd, -wd[::-1]] * 1.6 * s
            pt = np.stack([x + px * np.cos(a) - py * np.sin(a), y + px * np.sin(a) + py * np.cos(a)], 1); q = [np.int32((pt + [W / H, 1]) * H / 2 * 16)]
            cv2.fillPoly(m, q, 1., cv2.LINE_AA, 4); cv2.fillPoly(lay, q, (c(*col) * (.65 + .35 * sq + .1 * ph)).tolist(), cv2.LINE_AA, 4)
        s = [soft[1] * .4, soft[0], soft[1]][d]
        if s: lay, m = blur(lay, s), blur(m, s)
        img = img * (1 - m[..., None]) + lay
    return img

def bloom(t):                       # flower opening at night
    img = sky((.02, .04, .10), (.05, .10, .13)) + fbm(X + t * .05, Y)[..., None] * c(.03, .07, .09); o = ss(0, 4.2, t)
    for k in range(7):
        n = 8 - k // 2; Rk = (1.02 - k * .13) * (.35 + .65 * ss(k * .05, .75 + k * .04, o)); a = A + k * .47 + .10 * t * (1 - k / 9)
        f = np.abs(np.cos(a * n / 2)); edge = Rk * (.42 + .58 * f ** .55); m = ss(0, .012, edge - R); q = np.clip(R / np.maximum(edge, .01), 0, 1)
        col = mix(c(.50, .05, .22), c(1, .66, .74), q ** 1.5) * (.55 + .45 * f)[..., None] * (1 - .07 * (np.abs(np.sin(a * n * 4)) < .12))[..., None]
        img = img * (1 - .45 * ss(-.10, 0, edge - R + .02)[..., None] * (1 - m[..., None])); img = mix(img, col, m)
    d = np.exp(-(R / .10) ** 2); img = mix(img, c(1, .83, .35), np.clip(d * 1.6 * o, 0, 1)); return petals(img, t, 5, 3, (1, .6, .7))
def drift(t):                       # petals against dusk
    img = sky((.12, .16, .36), (.98, .55, .42)); s = np.exp(-((X - .6) ** 2 + (Y - .45) ** 2) / .08); img = img + s[..., None] * c(.5, .4, .2)
    img = mix(img, c(1, .72, .62), .45 * ss(.5, .75, fbm(X * .6 + t * .04, Y * 1.8))); return petals(img, t, 16, 5, (1, .72, .80), .7, .35, .06)
def moon(t):                        # moon on water
    img = sky((.01, .02, .09), (.08, .14, .30)); d = np.hypot(X, Y + .38); img = img + np.exp(-d * 3)[..., None] * c(.25, .3, .4)
    img = mix(img, c(1, .96, .84) * (.86 + .14 * fbm(X * 2, Y * 2))[..., None], ss(.262, .254, d)); w = Y > .22; dep = np.clip(Y - .2, .02, 1)
    wv = noise(X * 1.5 / (dep + .2), 1.4 / dep + t * .6); rx = np.abs(X + (wv - .5) * .5 * dep); wat = mix(c(.02, .05, .13), c(.06, .12, .24), wv)
    wat = wat + (np.exp(-(rx / (.12 + dep * .25)) ** 2) * ss(.45, .7, wv))[..., None] * c(1.2, 1.1, .85); return petals(mix(img, wat, w.astype(np.float32)), t, 5, 8, (.9, .7, .85), .25, .2, .04)
def lanterns(t):                    # paper lanterns and fireflies
    img = sky((.02, .02, .07), (.10, .05, .09))
    for k, (x, y, s) in enumerate([(-1.2, -.35, .16), (1.25, -.5, .2), (.55, -.1, .13), (-.35, 0, .34)]):
        x += .05 * np.sin(t * 1.3 + k); g = np.hypot(X - x, (Y - y) * .85); img = img + np.exp(-g / s * 1.3)[..., None] * c(.75, .30, .07)
        m = ss(1.02, .98, ((np.abs(X - x) / s) ** 2.4 + (np.abs(Y - y) / s / 1.2) ** 2.4)); rib = .82 + .18 * np.cos((Y - y) / s * 22)
        img = mix(img, mix(c(1, .86, .5), c(.85, .22, .06), np.clip(g / s, 0, 1)) * rib[..., None], m); img[(np.abs(X - x) < .004) & (Y < y - s * 1.1)] = .03
    r = np.random.default_rng(4)
    for k in range(40):
        x, y, p = r.random(3); px, py = x * 3.6 - 1.8 + .15 * np.sin(t + p * 9), y * 2 - 1 - .06 * t + .05 * np.sin(2 * t + p * 7)
        cv2.circle(img, (int((px + W / H) * H / 2), int((py + 1) * H / 2)), 2 + k % 4, (c(1, .85, .35) * (.5 + .5 * np.sin(t * 3 + p * 20))).tolist(), -1, cv2.LINE_AA)
    return img
def rain(t):                        # city bokeh behind wet glass
    img = np.zeros((H, W, 3), np.float32) + c(.02, .04, .08); r = np.random.default_rng(6)
    for k in range(46):
        x, y, s, h = r.random(4); d = np.hypot(X - (x * 4 - 2 + .05 * t), Y - (y * 1.7 - .7)); s = .09 + s * .20
        img += (ss(s, s * .88, d) * (.35 + .4 * h))[..., None] * [c(1, .45, .2), c(.2, .7, .9), c(1, .25, .4), c(1, .8, .5)][k % 4] * .6
    dx, dy = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    for k in range(260):                                        # each drop is a tiny lens, worked out in its own box
        x, y, s, v = r.random(4); s = .016 + .055 * s ** 3; px, py = x * 3.6 - 1.8, (y * 2.4 + (v > .6) * v * .45 * t) % 2.4 - 1.2
        q = int(s * 1.5 * H / 2) + 2; cx, cy = int((px + W / H) * H / 2), int((py + 1) * H / 2); b = np.s_[max(0, cy - q):max(0, cy + q), max(0, cx - q):max(0, cx + q)]
        if not X[b].size: continue
        d = np.hypot(X[b] - px, (Y[b] - py) * .8); m = ss(s, s * .8, d); dx[b] = dx[b] * (1 - m) - m * (X[b] - px) * .5 / s; dy[b] = dy[b] * (1 - m) - m * (Y[b] - py) * .5 / s
    mx = ((X + dx + W / H) * H / 2).astype(np.float32); my = ((Y + dy + 1) * H / 2).astype(np.float32); return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def ink(t):                         # ink clouds
    q = fbm(X * .7 + t * .12, Y * .7); r = fbm(X * .7 + q * 2.4 - t * .1, Y * .7 + q * 2 + t * .15); r2 = fbm(X + r * 2.5, Y + q * 2.5 - t * .2)
    img = mix(c(.03, .05, .12), c(.05, .45, .50), ss(.3, .65, r)); return mix(img, c(1, .45, .55), ss(.5, .72, r2) * ss(.35, .6, q))
def bolt(img, seed, x, col, w=1.):
    r = np.random.default_rng(seed); m = np.zeros((H, W), np.float32)
    def go(x, y, dx, n, th):
        for _ in range(n):
            nx, ny = x + dx + r.normal(0, .05), y + r.uniform(.03, .1); cv2.line(m, (int((x + W / H) * H / 2), int((y + 1) * H / 2)), (int((nx + W / H) * H / 2), int((ny + 1) * H / 2)), 1., max(1, int(th)), cv2.LINE_AA); x, y = nx, ny
            if r.random() < .16 and th > 2: go(x, y, r.normal(0, .06), n // 2, th * .5)
    go(x, -1.05, r.normal(0, .02), 26, 6 * w); return img + m[..., None] + (blur(m, 9) * 1.6 + blur(m, 40) * 2)[..., None] * c(*col)
def storm(t):                       # lightning over a hill
    img = sky((.05, .02, .13), (.30, .12, .30)) * (.4 + 1.1 * fbm(X * .8 + t * .3, Y * 1.5 + t * .05))[..., None]; k = int(t * 5)
    img = bolt(img, k, np.sin(k * 2.4) * 1.3, (.75, .3, 1)); img = bolt(img, k + 90, np.sin(k * 5.1) * 1.4, (.4, .5, 1), .6)
    return mix(img, c(.015, .01, .03), ss(0, .01, Y - .62 - .12 * np.sin(X * 1.7 + 1) - .02 * noise(X * 6, X * 0)))
def vortex(t):                      # spiral of embers and petals
    a = A + 2.2 * np.log(R + .06) - t * 2.6; v = fbm(np.cos(a) * 1.5 + 4, np.sin(a) * 1.5 + R * .9 - t * .9); s = ss(.42, .75, v + .16 * np.cos(a * 3))
    img = mix(c(.05, .01, .02), c(1, .38, .08), s); img = mix(img, c(1, .92, .55), ss(.62, .9, v + .22 * np.cos(a * 3)) + np.exp(-R * 7)); return petals(np.clip(img, 0, 1), t, 9, 9, (1, .55, .35), 1.8, -.9, .05)
def meadow(t):                      # flowers against the sun
    img = sky((.96, .62, .36), (1, .90, .60)); d = np.hypot(X - .35, Y - .05); img = img + np.exp(-d * 2.4)[..., None] * c(.5, .4, .25); r = np.random.default_rng(12)
    for l in range(3):
        col = [(.62, .30, .20), (.32, .13, .12), (.07, .03, .05)][l]; lay = img
        m = np.zeros((H, W), np.float32)
        for k in range(110 - l * 20):
            x = r.random() * 4 - 2; h = (.35 + .45 * r.random()) * (.7 + l * .25); b = .10 * np.sin(t * 1.6 + x * 2) + r.normal(0, .06); u = np.linspace(0, 1, 9)
            p = np.stack([(x + b * u * u + W / H) * H / 2, (1.05 - h * u + 1) * H / 2], 1); cv2.polylines(m, [np.int32(p * 16)], False, 1., 2 + l * 2, cv2.LINE_AA, 4)
            if k % 5 == 0:
                for j in range(5): e = p[-1] + 11 * (1 + l * .6) * np.array([np.cos(j * 1.257 + b * 4), np.sin(j * 1.257 + b * 4)]); cv2.circle(m, tuple(int(v) for v in e), int(9 * (1 + l * .6)), 1., -1, cv2.LINE_AA)
        img = mix(img, c(*col), blur(m, [3, .6, 5][l]))
    return petals(img, t, 5, 13, (1, .85, .7), .5, .1, .035)
def ripple(t):                      # drops on dark water
    h = np.zeros((H, W), np.float32)
    for k in range(9):
        t0 = k * .62 - .8; x, y = np.sin(k * 2.3) * 1.1, np.cos(k * 3.7) * .55; d = np.hypot(X - x, (Y - y) * 1.7); q = t - t0
        if q > 0: h += np.sin((d - q * .75) * 42) * np.exp(-((d - q * .75) / .13) ** 2) * np.exp(-q * .6)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0) * .5; img = mix(c(.02, .10, .14), c(.10, .38, .42), fbm(X * .5 + h * .06 + t * .05, Y * .8)); img = img + np.clip(gx, 0, 1)[..., None] * c(1, .85, .8) * 1.3 - np.clip(-gx, 0, .3)[..., None] * .5
    return petals(img, t * .5, 4, 21, (1, .55, .68), .1, .04, .06, (0, 1))
def burst(t):                       # rush through light
    a = A * 12.8 / np.pi; s = noise(a, .7 / (R + .05) + t * 5) * ss(.05, .9, R); s2 = noise(a * 2 + 5, .5 / (R + .05) + t * 7, 2); o = .10 + .06 * np.sin(t * 9)
    img = mix(c(.10, .02, .20), c(1, .30, .62), ss(.35, .7, s)); img = mix(img, c(1, .9, .85), ss(.66, .9, s2) * ss(.2, .8, R)); img = img + np.exp(-((R - o) / .06) ** 2)[..., None] * c(1, .7, .9); return mix(img, c(.01, 0, .02), ss(o, o - .02, R))
def walker(t):                      # someone with an umbrella on a windy hill
    img = sky((.10, .22, .36), (.96, .70, .56)); img = mix(img, c(1, .86, .76), .75 * ss(.46, .7, fbm(X * .5 - t * .08, Y * 1.2 + 3))); hill = Y - .52 - .16 * (X * .55) ** 2
    img = mix(img, c(.05, .09, .12), ss(0, .008, hill)); x = -.25 + .07 * t; b = .012 * abs(np.sin(t * 4)); K = (.04, .06, .09); y = .53 - b; g = np.sin(t * 4) * .05
    for s in (1, -1): img = poly(img, [(x - .018, y - .2), (x + .018, y - .2), (x + s * g + .016, y + .02 + b), (x + s * g - .016, y + .02 + b)], K)
    w = .03 * np.sin(t * 3); img = poly(img, [(x - .035, y - .42), (x + .035, y - .42), (x + .07, y - .14), (x - .02, y - .12), (x - .14 - w, y - .15 + w)], K)
    img = mix(img, c(*K), ss(.044, .038, np.hypot(X - x, Y - (y - .47)))); img = poly(img, [(x + .055, y - .32), (x + .062, y - .32), (x + .075, y - .74), (x + .067, y - .74)], K)
    cx, cy = x + .07, y - .60; u = np.linspace(np.pi, 2 * np.pi, 30); top = np.stack([cx + .25 * np.cos(u), cy + .17 * np.sin(u)], 1); v = np.linspace(1, -1, 41); bot = np.stack([cx + .25 * v, cy - .028 * np.abs(np.sin(v * np.pi * 2))], 1)
    img = poly(img, np.r_[top, bot], (.80, .16, .20)); return petals(img, t, 9, 30, (1, .80, .82), 1.2, .12, .035)
def eye(t):                         # an eye whose iris is a flower
    img = mix(c(.96, .74, .66), c(.70, .42, .46), ss(-.2, -1.1, Y) + .3 * ss(.5, 1.4, np.abs(X))); op = .12 + .88 * ss(.2, .9, t) * (1 - .9 * np.exp(-((t - 3.1) / .10) ** 2)); u = np.linspace(-1, 1, 50)
    up, lo = -.58 * op * (1 - np.abs(u) ** 2.2) + .10 * u + .1, .40 * op ** .5 * (1 - np.abs(u) ** 2.6) + .10 * u + .1; m = np.zeros((H, W), np.float32)
    P = np.r_[np.stack([u, up], 1), np.stack([u, lo], 1)[::-1]]; cv2.fillPoly(m, [np.int32((P + [W / H, 1]) * H / 2 * 16)], 1., cv2.LINE_AA, 4)
    lx = .10 * np.sin(t * 1.4); x, y = X - lx, Y - .06; r, a = np.hypot(x, y * .92), np.arctan2(y, x) + t * .15; I = .43; q = r / I
    ir = mix(c(.95, .50, .30), c(.28, .06, .26), ss(.3, 1, q)); pe = (.42 + .5 * np.abs(np.cos(a * 4)) ** .6); ir = mix(ir, c(1, .78, .52), .75 * ss(0, .05, pe - q)); ir = mix(ir, c(.10, .02, .10), ss(.34, .30, q)); ir = ir * (1 - .5 * ss(0, -.4, y))[..., None]; ir = mix(ir, c(.07, .02, .08), ss(.90, .96, q))
    for hx, hy, s in ((-.15, -.17, .085), (.14, .16, .045)): ir = mix(ir, c(1, 1, 1), ss(s, s * .86, np.hypot(x - hx, y - hy)))
    b = mix(c(.97, .95, .95) * (1 - .3 * ss(.1, -.45, Y))[..., None], ir, ss(I, I - .01, r)); img = mix(img, b, m); K = (.10, .03, .07)
    img = poly(img, np.r_[np.stack([u * 1.05, up - .02 - .05 * (1 - u * u)], 1), np.stack([u, up + .015], 1)[::-1]], K); img = poly(img, np.r_[np.stack([u, lo], 1), np.stack([u, lo + .012], 1)[::-1]], (.45, .18, .20))
    for k in range(9): i = 26 + k * 3 - (k > 7); s = .10 + .012 * k; img = poly(img, [(u[i] - .03, up[i] - .03), (u[i] + .03, up[i] - .02), (u[i] + .05 + s * .7, up[i] - s - .04)], K)
    img = poly(img, np.r_[np.stack([u * .9, up - .17 - .02 * u], 1), np.stack([u * .9, up - .155 - .02 * u], 1)[::-1]], (.55, .26, .28))
    for k in range(7): x0 = -1.7 + k * .23 + .02 * np.sin(t * 2 + k); img = poly(img, [(x0 - .12, -1.1), (x0 + .16, -1.1), (x0 + .30 - k * .02, .05 + .16 * np.sin(k * 2.1))], (.20 + .03 * (k % 2), .07, .12))
    return img

SC = [bloom, drift, moon, lanterns, rain, ink, storm, vortex, meadow, ripple, burst, walker, eye]
def one(f):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-threads", "1", f"{OUT}/clips/{f.__name__}.mp4"], stdin=subprocess.PIPE)
    for n in range(FPS * SEC): p.stdin.write((np.clip(f(n / FPS), 0, 1) * 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return f.__name__

def music():
    import soundfile as sf
    sr, bt, beats = 44100, 60 / 123, 122; L = int((beats * bt + 1) * sr); o, rv = np.zeros(L), np.zeros(L); r = np.random.default_rng(1); f = lambda m: 440 * 2 ** ((m - 69) / 12)
    def put(b, s, g, wet=0.):
        i = int(b * bt * sr); s = s[:L - i]; o[i:i + len(s)] += s * g; rv[i:i + len(s)] += s * g * wet
    T = lambda d: np.arange(int(d * sr)) / sr
    def pluck(m, d=.9): t = T(d); return sum(np.sin(2 * np.pi * f(m) * h * t) * np.exp(-t * (4 + 3 * h)) / h for h in range(1, 6)) * np.minimum(1, t * 400)
    def pad(m, d): t = T(d); return sum(np.sin(2 * np.pi * f(m) * (h * (1 + e)) * t) / h ** 1.6 for h in range(1, 5) for e in (-.003, .003)) * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .3)
    def bass(m, d): t = T(d); return np.tanh(2.2 * sum(np.sin(2 * np.pi * f(m) * h * t) / h for h in range(1, 6))) * np.minimum(1, t * 200) * np.exp(-t * 2.2)
    t = T(.35); kick = np.sin(2 * np.pi * (48 * t + 11 * (1 - np.exp(-t * 28)))) * np.exp(-t * 9); t = T(.3); w = r.normal(0, 1, len(t)); clap = np.diff(w, prepend=0) * np.exp(-t * 17) * .5; hat = np.diff(np.diff(r.normal(0, 1, len(T(.08))), prepend=0), prepend=0) * np.exp(-T(.08) * 60) * .3
    t = T(2.6); boom = np.sin(2 * np.pi * (34 * t + 9 * (1 - np.exp(-t * 9)))) * np.exp(-t * 1.7) + blur(r.normal(0, 1, len(t)).astype(np.float32).reshape(-1, 1), 5).ravel() * np.exp(-t * 3) * .9
    CH = [(50, 57, 62, 65, 69), (46, 53, 58, 62, 69), (53, 57, 60, 65, 72), (48, 55, 60, 64, 67)]; AR = [0, 2, 4, 3, 1, 3, 4, 2]
    for b in range(0, 116, 4):
        ch = CH[(b // 4) % 4]; hot = 74 <= b + 2 < 106
        for m in ch[1:]: put(b, pad(m, 4 * bt), .030 if not hot else .036, .5)
        if b >= 8 and not 58 <= b < 72:
            for k in range(8): put(b + k * .5, bass(ch[0] - 12, .5 * bt), .10 if not hot else .17)
    for k in range(4, 232):
        b = k / 2; ch = CH[int(b // 4) % 4]; g = .10 if b < 74 else .13
        if b < 106: put(b, pluck(ch[AR[k % 8]] + 12), g, .7)
        if 96 <= b < 106: put(b + .25, pluck(ch[AR[(k + 3) % 8]] + 24), .12, .5)
    for b in range(8, 106):
        if 58 <= b < 74: continue
        put(b, kick, .75 if b >= 74 else .5)
        if b % 2: put(b, clap, .30, .3)
        for q in ((.5,) if b < 74 else (.25, .5, .75)): put(b + q, hat, .35)
    for b in (0, 8, 58, 74, 96, 106, 108, 111, 113, 116): put(b, boom, .55, .5)
    for b, d in ((4, 4), (66, 8), (102, 4)):
        t = T(d * bt); n = np.diff(r.normal(0, 1, len(t)), prepend=0); put(b, n * (t / t[-1]) ** 2.5 * .22 + np.sin(2 * np.pi * np.cumsum(180 + 900 * (t / t[-1]) ** 2) / sr) * (t / t[-1]) ** 2 * .05, 1, .4)
    from scipy.signal import fftconvolve
    t = T(2.4); st = [o + .30 * fftconvolve(rv, r.normal(0, 1, len(t)) * np.exp(-t * 2.8) * .05)[:L] for _ in range(2)]; s = np.stack(st, 1); s = np.tanh(s / np.percentile(np.abs(s), 99.7) * .9)
    sf.write(f"{OUT}/song.wav", (s * .85).astype(np.float32), sr)

if __name__ == "__main__":
    os.makedirs(f"{OUT}/clips", exist_ok=True); music()
    with Pool() as p: print(*p.imap_unordered(one, [f for f in SC if not sys.argv[2:] or f.__name__ in sys.argv[2:]], chunksize=1))
