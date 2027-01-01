"""Finishing: skies, weather, lenses, titles, captions. post.py OUT worker nworkers [t0 t1 stride]"""
import sys, os, json, math, glob, re, numpy as np, cv2, skia, soundfile as sf
sys.path.insert(0, '../src'); cv2.setNumThreads(1)
from script import L
W, H, FPS = 1920, 1080, 24; IH = 804; TOP = (H - IH) // 2; SW, SH = 1280, 534 if False else int(1280 / 2.39 / 2) * 2
import ast
_s = open('world.py').read(); ns = dict(V=lambda p, t, l: (p, t, l)); exec(_s[_s.index('SHOTS = ['):_s.index('def cam(')], ns); SHOTS = ns['SHOTS']
cl = lambda x: max(0., min(1., x)); ease = lambda x: cl(x) ** 2 * (3 - 2 * cl(x)); out = lambda x: 1 - (1 - cl(x)) ** 3
def cam(s, t):
    _, a, b, st, o, A, B, k_ = s; k = cl((t - a) / (b - a)); k = k * .8 + ease(k) * .2; return tuple(np.array(A[i], float) + (np.array(B[i], float) - np.array(A[i], float)) * k for i in range(3))
TEAL, CLAY, CREAM, INK = 0xFF8FE8D8, 0xFFF08A5A, 0xFFF3EEE2, 0xFF0B0C0F; RGB = dict(gpt=np.array([130, 232, 214], np.float32), claude=np.array([255, 138, 84], np.float32))
T_ = {k: skia.Typeface.MakeFromFile(f'../fonts/{v}.ttf') for k, v in dict(cin='cinzel-500-normal', cinb='cinzel-700-normal', serif='newsreader-500-normal', ital='newsreader-400-italic', mono='jetbrains-mono-400-normal').items()}
def font(k, s): f = skia.Font(T_[k], s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def P(c, a=1., blur=0, stroke=0):
    p = skia.Paint(AntiAlias=True, Color=c); p.setAlphaf(cl(a) * (c >> 24) / 255)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def text(c, s, x, y, k, size, col, a=1., al=0., blur=0, sp=0, paint=None):
    f = font(k, size); w = f.measureText(s) + sp * (len(s) - 1); x -= w * al; p = paint or P(col, a, blur)
    if not sp: c.drawString(s, x, y, f, p); return w
    for ch in s: c.drawString(ch, x, y, f, p); x += f.measureText(ch) + sp
    return w
LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
def simg(a): return skia.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]) if a.shape[2] == 3 else a, colorType=skia.kRGBA_8888_ColorType)
# ---- plates: rendered frames, with flow in-betweens ----
D = os.environ.get('PLATES', 'out/full'); MEM = {}
def load(f):
    if f not in MEM:
        if len(MEM) > 6: MEM.clear()
        x = cv2.imread(f'{D}/{f:05d}.png', -1); x = None if x is None else cv2.cvtColor(x, cv2.COLOR_BGRA2RGBA).astype(np.float32)
        if x is not None: x[..., :3] *= x[..., 3:] / 255
        MEM[f] = x
    return MEM[f]
gx, gy = np.meshgrid(np.arange(1280, dtype=np.float32), np.arange(SH, dtype=np.float32)); FL = {}
def plate(s, f):
    a, b, k = round(s[1] * FPS), round(s[2] * FPS), s[7]; q = (f - a) % k; f0 = f - q; f1 = min(f0 + k, b - 1); A = load(f0)
    if q == 0 and A is not None: return A
    if f == b - 1 and load(f) is not None: return load(f)
    B = load(f1)
    if A is None or B is None: 
        if A is not None or B is not None: return A if A is not None else B
        c = sorted(int(x[-9:-4]) for x in glob.glob(D + '/[0-9]*.png') if a <= int(x[-9:-4]) < b); return load(min(c, key=lambda z: abs(z - f))) if c else None
    u = (f - f0) / (f1 - f0)
    if (f0, f1) not in FL:
        FL.clear(); g = [np.clip(cv2.cvtColor(np.clip(x[..., :3] + 40 * (1 - x[..., 3:] / 255), 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY) * 1.6, 0, 255).astype(np.uint8) for x in (A, B)]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g = [cv2.resize(x, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for x in g]; FL[(f0, f1)] = tuple(cv2.resize(d.calc(g[i], g[1 - i], None), (1280, SH)) * 2 for i in (0, 1))
    F, G = FL[(f0, f1)]; X = cv2.remap(A, gx - F[..., 0] * u, gy - F[..., 1] * u, 1, borderMode=cv2.BORDER_REPLICATE); Y = cv2.remap(B, gx - G[..., 0] * (1 - u), gy - G[..., 1] * (1 - u), 1, borderMode=cv2.BORDER_REPLICATE); return X * (1 - u) + Y * u
# ---- sky ----
def fbm(w, h, seed, b=3):
    r = np.random.default_rng(seed); v = np.zeros((h, w), np.float32); a = 1.
    for o in range(7):
        n = b * 2 ** o; g = r.random((max(2, n // 3) + 1, n)).astype(np.float32); g = np.concatenate([g, g[:, :2]], 1); m = cv2.resize(g, (int(w * (n + 2) / n), h), interpolation=cv2.INTER_CUBIC)[:, :w]; v += a * m; a *= .52
    return (v - v.min()) / (v.max() - v.min())
if not os.path.exists('tex/c1.npy'): np.save('tex/c1.npy', fbm(4096, 1024, 1, 4)); np.save('tex/c2.npy', fbm(4096, 1024, 2, 6))
C1, C2 = np.load('tex/c1.npy'), np.load('tex/c2.npy'); sx, sy = np.meshgrid(np.linspace(-1, 1, 640, dtype=np.float32), np.linspace(-1, 1, SH // 2, dtype=np.float32))
def basis(p, q): f = q - p; f = f / np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); return f, r, np.cross(r, f)
def project(p, q, l, X): f, r, u = basis(p, q); d = np.asarray(X, float) - p; z = d @ f; k = l / 36 * 1280; return (640 + d @ r / z * k, SH / 2 - d @ u / z * k, k / z) if z > 1 else None
def sky(p, q, l, t, day, fl, who):
    f, r, u = basis(p, q); tx = 18 / l; d = f + sx[..., None] * tx * r - sy[..., None] * tx * SH / 1280 * u; d /= np.linalg.norm(d, axis=2, keepdims=True); az = (np.arctan2(d[..., 0], d[..., 1]) / (2 * np.pi)).astype(np.float32); el = np.clip(d[..., 2], 0, 1).astype(np.float32); v = (1 - np.sqrt(el)) * 1000
    a = cv2.remap(C1, ((az * 2 + t * .0035) % 1) * 4095, v, 1); b = cv2.remap(C2, ((az * 3 - t * .006 + .3) % 1) * 4095, v, 1); c = np.clip(a * .65 + b * .5 - .28, 0, 1)[..., None]; e = el[..., None]
    if day: return np.clip(np.array([92, 142, 205]) * (.75 + .25 * e) * (1 - ease_a(c * 1.9 - .35)) + np.array([255, 226, 196]) * ease_a(c * 1.9 - .35) + np.array([120, 80, 45]) * np.exp(-e * 9), 0, 255)
    base = np.array([11, 15, 25]) + np.array([30, 40, 58]) * np.exp(-e * 7) + c ** 1.7 * np.array([64, 76, 100]); return base + fl * (30 + 230 * c ** 1.3) * np.array([.72, .82, 1.])
ease_a = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
HITS = [h for o in (0, 180) for h in [(a + o, s) for a, s in json.load(open('aud/hits.json'))]]; rz = np.random.default_rng(8)
BOLTS = sorted([(h + .0, s) for h, s in HITS] + [(x, .5) for x in np.cumsum(rz.uniform(3.2, 7.5, 70)) if x < 360])
def flash(t):
    v = 0
    for b, s in BOLTS:
        q = t - b
        if 0 <= q < .55: v = max(v, min(1, s) * [.3, .46, .44, .39, .33, .27, .21, .16, .11, .07, .045, .025, .01, 0][min(13, int(q * FPS))])      # one soft flash per strike, never a flicker
    return v
def bolt(im, b, w, h, a):
    r = np.random.default_rng(int(b * 100)); s = skia.Surface(w, h); c = s.getCanvas(); c.clear(0xFF000000)
    def go(x, y, dx, n, wd):
        pth = skia.Path(); pth.moveTo(x, y)
        for i in range(n):
            x += dx + r.normal(0, 9); y += r.uniform(6, 17); pth.lineTo(x, y)
            if wd > 1.4 and r.random() < .16: go(x, y, r.choice([-1, 1]) * r.uniform(4, 9), int(n * .45), wd * .5)
        c.drawPath(pth, P(0xFF7FA0FF, .7, 7, wd * 4)); c.drawPath(pth, P(0xFFEAF1FF, 1, 0, wd))
    go(r.uniform(.12, .88) * w, -8, r.uniform(-3, 3), 46, 2.6); return im + s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32) * a
# ---- weather ----
_r = np.random.default_rng(3); RAIN = np.zeros((SH * 2, 1280), np.float32)
for _ in range(1500): x, y, l = _r.uniform(0, 1280), _r.uniform(0, SH * 2), _r.uniform(14, 52); cv2.line(RAIN, (int(x), int(y)), (int(x - l * .22), int(y + l)), float(_r.uniform(.15, .8)), 1, cv2.LINE_AA)
RAIN = cv2.GaussianBlur(RAIN, (1, 3), 0); EM = _r.random((170, 6))
def particles(c, t, col, up=1, n=110, a=1.):
    for i in range(n):
        x0, y0, z, sp, ph, br = EM[i]; z = .3 + z * 1.6; y = (y0 - up * t * (.03 + .09 * sp) * z) % 1.1 - .05; x = (x0 + .025 * math.sin(t * (.6 + sp) + ph * 6.3) + t * .012 * z) % 1.1 - .05; k = (.55 + .45 * math.sin(t * (3 + 5 * ph) + i)) * br * a; R = 1.3 * z + (5 * max(0, z - 1.5) * 2)
        c.drawCircle(x * W, TOP + y * IH, R, P(col, k * (.9 if z < 1.5 else .35), 0 if z < 1.5 else 3)); 
        if z > .9: c.drawCircle(x * W, TOP + y * IH, R * 3, P(col, k * .25, 5))
yy, xx = np.mgrid[0:IH, 0:W].astype(np.float32); VIG = (1 - .42 * np.clip(((xx / W - .5) * 1.5) ** 2 + ((yy / IH - .5) * 1.25) ** 2, 0, 1) ** 1.2)[..., None]; GR = [np.random.default_rng(i).normal(0, 1, (IH, W, 1)).astype(np.float32) for i in range(6)]
def lens(x, bloom=1., streak=1.):
    s = cv2.resize(x, (W // 8, IH // 8), interpolation=cv2.INTER_AREA); m = np.clip(s.max(2, keepdims=True) / 255 - .55, 0, 1) * 2.2; s = s * m; g = cv2.GaussianBlur(s, (0, 0), 4) * .38 + cv2.GaussianBlur(s, (0, 0), 18) * .42; k = cv2.GaussianBlur(s * np.clip(m - .55, 0, 1), (0, 0), sigmaX=46, sigmaY=.8) * np.array([.55, .8, 1.25], np.float32); g = g * bloom + k * .9 * streak
    return 255 - (255 - np.clip(x, 0, 255)) * (1 - np.clip(cv2.resize(g, (W, IH), interpolation=cv2.INTER_LINEAR), 0, 255) / 255 * .85)
MON = dict(plain=dict(gpt=(0, 125, 32), claude=(0, 120, 26), both=[('gpt', (-62, 125, 32)), ('claude', (62, 120, 26))]), sea=dict(gpt=(0, 150, 25), claude=(0, 146, 19)), bridge=dict(gpt=(0, 190, 32), claude=(0, 186, 26)), library=dict(gpt=(0, 150, 17), claude=(0, 147, 14)), city=dict(gpt=(0, 470, 71), claude=(0, 460, 58)), peak=dict(both=[('gpt', (-150, 330, 14)), ('claude', (150, 322, -7))]))
_p = np.random.default_rng(31); PN = 760; PA, PR, PY, PZ, PV = _p.uniform(0, 6.28, PN), 1.4 + 5.4 * _p.random(PN) ** .7, _p.uniform(-10, 140, PN), _p.uniform(-1, 1, PN), _p.uniform(4, 10, PN); PO = _p.normal(size=(PN, 3)) * 2
def pages(x, p, q_, l, t, who):      # every sheet is projected exactly on every frame, so nothing smears
    y = (PY + PV * t) % 150 - 12; q = np.clip((138 - y) / 60, 0, 1); q = q * q * (3 - 2 * q); a = PA + t * .45 + y * .03; c = np.stack([PR * q * np.cos(a), y, 13 + 9 * q * np.sin(a) + PZ], 1); e = PO + np.stack([t * .9 + PA, t * .6 + PZ, a], 1)
    (cx, sx_), (cy, sy_), (cz, sz) = [(np.cos(e[:, i]), np.sin(e[:, i])) for i in range(3)]; U = np.stack([cy * cz, cy * sz, -sy_], 1) * .36; V_ = np.stack([cz * sy_ * cx + sz * sx_, sz * sy_ * cx - cz * sx_, cy * cx], 1) * .5; n = np.cross(U, V_) / .18; f, r, u = basis(p, q_); k = l / 36 * 1280
    Q = np.stack([c - U - V_, c + U - V_, c + U + V_, c - U + V_], 1) - p; z = Q @ f; X = 640 + Q @ r / np.maximum(z, .05) * k; Y = SH / 2 - Q @ u / np.maximum(z, .05) * k; zc = z.mean(1); S = skia.Surface(1280, SH); cv = S.getCanvas(); cv.clear(0); lw = abs(n @ np.array([.1, -.55, .83])); lm = abs(n[:, 1])
    for i in np.argsort(-zc):
        if z[i].min() < .5 or X[i].max() < -5 or X[i].min() > 1285 or Y[i].max() < -5 or Y[i].min() > SH + 5: continue
        g = math.exp(-zc[i] * .011); col = (np.array([214, 190, 156]) * (.2 + .62 * lw[i]) * g + RGB[who] * (.10 + .75 * (1 - q[i])) * (.35 + .65 * lm[i]) + np.array([16, 24, 26]) * (1 - g)).clip(0, 255).astype(int); al = cl((z[i].min() - .5) / 1.6); pth = skia.Path(); pth.addPoly([skia.Point(float(X[i, j]), float(Y[i, j])) for j in range(4)], True); cv.drawPath(pth, P(0xFF000000 | int(col[0]) << 16 | int(col[1]) << 8 | int(col[2]), al))
        if zc[i] < 22:
            A = np.stack([X[i], Y[i]], 1)
            for h in np.linspace(.14, .84, 9): b0 = A[0] + (A[3] - A[0]) * h; b1 = A[1] + (A[2] - A[1]) * h; m = b0 + (b1 - b0) * .12; w = b0 + (b1 - b0) * (.88 if h < .8 else .5); cv.drawLine(float(m[0]), float(m[1]), float(w[0]), float(w[1]), P(0xFF1A1512, .38 * al, 0, max(.5, 26 * k / 1280 * .8 / zc[i])))
    o = S.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32); al = o[..., 3:] / 255; o[..., :3] *= al; return o + x * (1 - al)
def shot_img(s, f, t):
    x = plate(s, f); p, q, l = cam(s, t); st, o = s[3], s[4]; who = o.get('who'); day = st == 'paint'; fl = 0 if st in ('paint', 'library') else flash(t) * (.55 if st == 'city' else 1)
    if x is None: return np.zeros((IH, W, 3), np.float32)
    if st == 'library': x = pages(x, p, q, l, t, who)
    S = sky(p, q, l, t, day, fl, who)
    if fl > 0 and not day and st in ('plain', 'sea', 'peak', 'bridge', 'hammer'):
        b = [b for b, z in BOLTS if 0 <= t - b < .55]
        if b: S = bolt(S.astype(np.float32), b[-1], 640, SH // 2, fl)
    S = cv2.resize(S.astype(np.float32), (1280, SH), interpolation=cv2.INTER_LINEAR); ms = MON.get(st, {}); ms = ms.get('both') if who == 'both' or st == 'peak' else [(who, ms[who])] if who in ms else []; lit = {.55: .35}.get(o.get('es'), 1.)
    def glow(im, k):
        for w_, pos in ms or []:
            c = project(p, q, l, pos)
            if c: R = c[2] * (30 if st != 'library' else 14) * (3.2 if st == 'city' else 1); d = ((gx - c[0]) ** 2 + ((gy - c[1]) * 1.1) ** 2) / (R * R * 4 + 1); im = im + (RGB[w_] * k * lit * (.9 + .1 * math.sin(t * 3)))[None, None] / (1 + d * 2.2)[..., None] ** 1.5
        return im
    S = glow(S, .62); al = x[..., 3:] / 255; y = x[..., :3] * (1 + fl * 1.5) + fl * 10 * al + S * (1 - al); y = glow(y, .16)
    if st in ('plain', 'sea', 'peak', 'bridge'): off = int(t * 1500) % SH; rn = RAIN[off:off + SH] if off + SH <= SH * 2 else RAIN[:SH]; y = y + rn[..., None] * (34 + 120 * fl) * np.array([.8, .9, 1.])
    y = cv2.resize(y.astype(np.float32), (W, IH), interpolation=cv2.INTER_CUBIC); y = y + .45 * (y - cv2.GaussianBlur(y, (0, 0), 1.5)); 
    if day: g = y.mean(2, keepdims=True); y = g + (y - g) * 1.28; y = np.clip(y, 0, 255) / 255; y = 255 * (y * .55 + .45 * y * y * (3 - 2 * y)) * np.array([1.03, .99, .93]) * 1.03; y = y.astype(np.float32)
    return lens(y, .45 if day else 1.1, .2 if day else 1.)
def punch(im, t):
    z = 1 + .012 * 0; dx = dy = 0
    for b, s in HITS:
        q = t - b
        if 0 <= q < .9: z += .05 * s * math.exp(-q * 6); dx += 9 * s * math.exp(-q * 7) * math.sin(q * 70); dy += 7 * s * math.exp(-q * 7) * math.cos(q * 83)
    if z < 1.0005: return im
    return cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, IH / 2 * (1 - z) + dy]]), (W, IH), flags=1, borderMode=cv2.BORDER_REPLICATE)
# ---- cards ----
TR = ['SPEAK', 'IMAGINE', 'BUILD', 'KNOW', 'WORK']; CARD = [(o + a, o + b, i) for o in (0, 180) for i, (a, b) in enumerate([(26.4, 28.8), (48, 50.4), (72, 74.4), (96, 98.4), (120, 122.4)])]
def metal(c, s, x, y, size, sp, t, col, a=1.):
    f = font('cinb', size); w = f.measureText(s) + sp * (len(s) - 1); h = (t % 4) / 2.2; text(c, s, x, y, 'cinb', size, col, a * .55, .5, size * .16, sp); g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y - size * .8), (0, y + size * .05)], [0xFFFFFFFF, 0xFFD9D4CA, 0xFF8E8A84, 0xFFF4F0E8], [0, .42, .55, 1])); g.setAlphaf(cl(a)); text(c, s, x, y, 'cinb', size, 0, al=.5, sp=sp, paint=g)
    X = x - w * .7 + w * 1.4 * h; q = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(X - size, 0), (X + size, 0)], [0x00FFFFFF, 0xCCFFFFFF, 0x00FFFFFF], [0, .5, 1])); q.setAlphaf(cl(a)); text(c, s, x, y, 'cinb', size, 0, al=.5, sp=sp, paint=q); return w
def backdrop(t, who, k=1.):
    p = np.array([0., 0, 0]); q = np.array([math.sin(t * .01), 1, .34]); S = cv2.resize(sky(p, q, 26., t * 3, False, flash(t) * .8, who).astype(np.float32), (W, IH)) * .55; r = ((xx - W / 2) ** 2 / 1.9 + (yy - IH * .52) ** 2) / 330 ** 2; return S + (RGB[who] * .42 * k)[None, None] / (1 + r)[..., None] ** 1.4
def prompt(c, s, t, a, who, x=96, y=None):
    y = y or TOP + IH - 74; n = int((t - a) * 26); k = ease((t - a) / .25); f = font('mono', 31); tx = s[:max(0, n)]; w = f.measureText(s) + 74; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y - 46, w + 24, 70), 16, 16), P(INK, .72 * k)); c.drawString(tx, x + 28, y, f, P(CREAM, k)); X = x + 34 + f.measureText(tx)
    if n < len(s) + 4 or (t % .9) < .55: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(X, y - 27, 15, 33), 3, 3), P(TEAL if who == 'gpt' else CLAY, k))
PROMPTS = [(33., 42.8, 'wait, go back. what did you mean by that?'), (51., 57.4, 'a green valley at golden hour, with hot-air balloons'), (75.4, 81.4, 'build me a booking site for my barber shop'), (99.2, 105.4, 'which used car under $8k is the most reliable?'), (123.2, 130.4, 'every friday, summarise the week and send it to me'),
    (209.4, 213.8, 'can we just talk this through?'), (231.2, 236.2, 'turn this budget into a chart i can play with'), (255.4, 261.4, 'checkout is broken. find it, fix it, run the tests'), (279.4, 284.2, 'here are 300 pages. what should worry me?'), (303.4, 308.8, 'sort my invoices, chase the late ones, every monday')]
NOTES = [(14.3, 19.6, 'OpenAI’s figure, February 2026'), (20.4, 26.2, 'Not an official ad for ChatGPT or for Claude'), (78.6, 87, 'Free plan access is limited'), (102.2, 111.4, 'Free plan access is limited'), (126.6, 140, 'Features vary by plan'), (199.8, 206.2, 'Not an official ad for ChatGPT or for Claude'), (222, 228, 'Written by Claude'), (257.8, 267, 'Claude Code needs a paid plan'), (306.6, 320, 'Needs a paid plan')]
CODE = [l.rstrip('\n')[:150] for l in open('world.py')]; KW = set('def return if else for in import from lambda while and or not elif class'.split())
def code(c, t, a, x=90, top=TOP, h=IH, pos=0, size=20, wmax=1000):
    f = font('mono', size); lh = 31; c.save(); c.clipRect(skia.Rect.MakeXYWH(0, top, wmax, h))
    for i in range(int(pos), int(pos) + int(h / lh) + 2):
        if not 0 <= i < len(CODE): continue
        y = top + (i - pos) * lh + 20; X = x; fd = a * cl((y - top) / 90) * cl((top + h - y) / 90); text(c, str(i + 1), X - 18, y, 'mono', 14, 0xFF77808C, fd, 1)
        for tok in re.findall(r"'[^']*'|\"[^\"]*\"|\w+|\s+|[^\w\s]", CODE[i]):
            if X > wmax: break
            c.drawString(tok, X, y, f, P(0xFF9CC79A if tok[0] in '\'"' else CLAY if tok in KW else 0xFFFFCB6B if tok[0].isdigit() else 0xFFE4E0D6, fd)); X += f.measureText(tok)
    c.restore()
def old(f): x = cv2.imread(f'../out/comp/{f:05d}.jpg'); return np.zeros((1080, 1920, 3), np.uint8) if x is None else x[..., ::-1].copy()
SH_R = np.random.default_rng(4); SEED = np.stack([SH_R.uniform(0, 1, 70), SH_R.uniform(0, 1, 70)], 1); SUB = cv2.Subdiv2D((0, 0, 1000, 563)); [SUB.insert((float(a * 998 + 1), float(b * 561 + 1))) for a, b in SEED]; FAC = SUB.getVoronoiFacetList([])[0]
VERD = [('SPEAK', 'ChatGPT', 'gpt'), ('IMAGINE', 'ChatGPT', 'gpt'), ('WRITE', 'Claude', 'claude'), ('BUILD', 'Try both', None), ('KNOW', 'Try both', None), ('WORK', 'Try both', None)]
durs = [len(x) / r for x, r in (sf.read(f'vo/{i:02d}.wav') for i in range(len(L)))]
def render(f):
    t = f / FPS; half = 0 if t < 180 else 1; who = ('gpt', 'claude')[half]; acc = (TEAL, CLAY)[half]; s = next((s for s in SHOTS if round(s[1] * FPS) <= f < round(s[2] * FPS)), None); post = []
    if s: im = shot_img(s, f, t)
    else: im = backdrop(t, who, .25 if 243.2 <= t < 252 or 328.2 <= t < 345 else 1.)
    im = np.clip(punch(im.astype(np.float32), t), 0, 255) * VIG; S = skia.Surface(W, H); c = S.getCanvas(); c.clear(0xFF000000); c.drawImage(simg(im.astype(np.uint8)), 0, TOP); c.save(); c.clipRect(skia.Rect.MakeXYWH(0, TOP, W, IH))
    for a, b, i in CARD:
        if a <= t < b: q = (t - a) / (b - a); particles(c, t, acc, 1, 120); e = min(1, (t - a) * 12) * (1 - ease((t - b + .2) / .2)); c.save(); z = 1 + .07 * q; c.translate(W / 2, H / 2); c.scale(z, z); metal(c, TR[i], 0, 62, 210, 26, t - a + .3, acc, e); text(c, f'TRIAL {["ONE", "TWO", "THREE", "FOUR", "FIVE"][i]}', 0, -150, 'cin', 34, CREAM, e * .85, .5, 0, 16); c.restore()
    if s and (s[3] in ('hammer', 'peak', 'library') or (who == 'claude' and s[3] in ('plain', 'bridge', 'data'))) and not (s[3] == 'library' and who == 'gpt'): particles(c, t, 0xFFFFB070 if s[3] != 'library' else 0xFFFFE2B8, 1, 90, .8)
    elif s and s[3] in ('library', 'paint'): particles(c, t, 0xFFEFFFF8 if s[3] == 'library' else 0xFFFFF2D0, .3, 60, .55)
    for a, b, p_ in PROMPTS:
        if a <= t < b: prompt(c, p_, t, a, who)
    if 10.2 <= t < 14.4 or 190.2 <= t < 194.4: a = 10.2 + 180 * half; e = ease((t - a - .5) / .5) * (1 - ease((t - a - 3.7) / .4)); metal(c, ('CHATGPT', 'CLAUDE')[half], W / 2, TOP + 738, 120, 22 + 4 * (t - a), t - a, acc, e)
    if 175.2 <= t < 180: particles(c, t, acc, 1, 120); e = min(1, (t - 175.2) * 10) * (1 - ease((t - 179.5) / .45)); c.save(); z = 1 + .03 * (t - 175.2); c.translate(W / 2, H / 2); c.scale(z, z); metal(c, 'CHATGPT', 0, 56, 190, 26, t - 175.2, acc, e); text(c, 'TALK IT THROUGH. SEE IT. ALL IN ONE PLACE.', 0, 150, 'cin', 32, CREAM, e * ease((t - 176.2) / .5), .5, 0, 8); c.restore()
    if 221.6 <= t < 228:
        ls = ['“Dad never said much.', 'He just made sure there was always', 'petrol in my car.”']; n = int((t - 222.) * 19); k = 1 - ease((t - 227.6) / .35); c.drawRect(skia.Rect.MakeXYWH(0, TOP, 1500, IH), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (1500, 0)], [0xEE0B0C0F, 0xD80B0C0F, 0x000B0C0F], [0, .72, 1]), Alphaf=k * ease((t - 221.6) / .3))); text(c, 'a speech for my dad’s 70th', 120, TOP + 190, 'mono', 27, CLAY, k * ease((t - 221.6) / .3))
        for i, l in enumerate(ls):
            if n > 0: text(c, l[:n], 120, TOP + 290 + i * 84, 'serif', 68, 0xFF000000, k * .8, 0, 12); text(c, l[:n], 120, TOP + 290 + i * 84, 'serif', 68, CREAM, k)
            n -= len(l)
    if 243.2 <= t < 252:
        q = t - 243.2; e = ease(q / .4) * (1 - ease((t - 251.5) / .45)); k0 = next(i for i, l in enumerate(CODE) if l.startswith('def s_bridge')) - 20; code(c, t, e, pos=k0 + q * 4.2); g = skia.Paint(Shader=skia.GradientShader.MakeLinear([(640, 0), (1000, 0)], [0x000B0C0F, 0xFF0B0C0F])); c.drawRect(skia.Rect.MakeXYWH(640, TOP, 360, IH), g) if 0 else None; ids = ['a09', 'a12', 'b20', 'b25', 'a15', 'b14']; i = min(5, int(q / 1.46)); sh = next(z for z in SHOTS if z[0] == ids[i]); ff = round((sh[1] + 1.2 + (q % 1.46)) * FPS); x = shot_img(sh, ff, ff / FPS); r = skia.Rect.MakeXYWH(1040, TOP + 232, 810, 339); c.save(); c.clipRRect(skia.RRect.MakeRectXY(r, 12, 12), True); c.drawImageRect(simg(np.clip(x, 0, 255).astype(np.uint8)), r, LIN, P(0xFFFFFFFF, e)); c.restore(); c.drawRRect(skia.RRect.MakeRectXY(r, 12, 12), P(CLAY, e * .6, 0, 2))
    if 328.2 <= t < 340.6:
        q = t - 328.2; e = ease(q / .5); br = t - 336.9; fo = round((24 + min(q, 8.7) * 2.6) * FPS); im2 = simg(old(fo)); ox, oy = (W - 1000) / 2, TOP + 70
        if br < 0: c.drawImageRect(im2, skia.Rect.MakeXYWH(ox, oy, 1000, 563), LIN, P(0xFFFFFFFF, e)); text(c, 'VERSION ONE', ox, oy - 18, 'cin', 22, CREAM, e * .7, 0, 0, 6)
        else:
            for i, fc in enumerate(FAC):
                ctr = fc.mean(0); dv = (ctr - [500, 281]) / 300; rr = np.random.default_rng(i); c.save(); c.translate(ox + ctr[0] + dv[0] * 420 * br, oy + ctr[1] + dv[1] * 200 * br + 900 * br * br); c.rotate(float(rr.normal(0, 130) * br)); pth = skia.Path(); pth.addPoly([skia.Point(*map(float, v - ctr)) for v in fc], True); c.clipPath(pth, True); c.drawImageRect(im2, skia.Rect.MakeXYWH(-ctr[0], -ctr[1], 1000, 563), LIN, P(0xFFFFFFFF, 1 - ease((br - .7) / .8))); c.restore()
        u = 'U could have done Way better'; n = int((t - 331.) * 20)
        if n > 0: k = 1 - ease((t - 340.1) / .4); fu = font('mono', 40); w = fu.measureText(u) + 80; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - w / 2, TOP + 672, w, 92), 24, 24), P(0xFF22252C, .96 * k)); c.drawString(u[:n], W / 2 - w / 2 + 40, TOP + 731, fu, P(CREAM, k))
    if 340.6 <= t < 345:
        e = 1 - ease((t - 344.6) / .4); text(c, 'ONE CONTENDER’S HONEST OPINION', W / 2, TOP + 108, 'cin', 32, CREAM, e * ease((t - 340.6) / .3), .5, 0, 9)
        for i, (a, b, w_) in enumerate(VERD): k = ease((t - 340.9 - i * .22) / .25) * e; y = TOP + 212 + i * 88; c.drawLine(480, y + 28, 1440, y + 28, P(CREAM, .18 * k, 0, 1.5)); text(c, a, 480, y, 'cinb', 46, CREAM, k, 0, 0, 7); text(c, b, 1440, y, 'serif', 50, {'gpt': TEAL, 'claude': CLAY, None: 0xFFB9B4AA}[w_], k, 1)
    if t >= 357.3: metal(c, 'CLAUDE', W / 2, TOP + 748, 112, 30, t - 357.3, acc, ease((t - 357.3) / .25) * (1 - ease((t - 359.55) / .4)))
    c.restore(); g = 1.
    for a, b in ((0, 1.2), (180, 180.5)): g = min(g, ease((t - a) / (b - a)) if a <= t < b else 1)
    for a, b in ((179.5, 180), (359.5, 360)): g = min(g, 1 - ease((t - a) / (b - a - .04)) if a <= t < b else 1)
    if g < 1: c.drawRect(skia.Rect.MakeXYWH(0, TOP, W, IH), P(0xFF000000, 1 - g))
    # bars: who, trials, clock
    rem = max(0, 180 - (t - 180 * half)); m = math.ceil(rem - 1e-6); text(c, ('CHATGPT', 'CLAUDE')[half], 72, 84, 'cinb', 30, acc, .95, 0, 0, 6); text(c, f'{m // 60}:{m % 60:02d}', W - 72, 88, 'mono', 38, CREAM if m > 10 else acc, .95, 1)
    for i in range(5): a = CARD[i + 5 * half][0]; on = t >= a; now = on and t < (CARD[i + 5 * half + 1][0] if i < 4 else 144 + 180 * half); x = W / 2 + (i - 2) * 190; text(c, TR[i], x, 82, 'cin', 19, acc if now else CREAM, 1 if now else .6 if on else .25, .5, 0, 3); c.drawRect(skia.Rect.MakeXYWH(x - 60, 98, 120, 3), P(acc if on else CREAM, 1 if now else .5 if on else .15))
    for i, (a, cap, _, _) in enumerate(L):
        b = a + durs[i]; nx = L[i + 1][0] if i + 1 < len(L) else 361
        if a - .05 <= t < min(b + .6, nx - .05): k = ease((t - a + .05) / .15) * (1 - ease((t - min(b + .6, nx - .05) + .2) / .2)); text(c, cap.replace("'", '’'), W / 2, H - 58, 'serif', 47, CREAM, k, .5)
    for a, b, s_ in NOTES:
        if a <= t < b: text(c, s_, W - 40, H - TOP - 20, 'serif', 24, 0xFF000000, .8, 1, 5); text(c, s_, W - 40, H - TOP - 20, 'serif', 24, CREAM, .8 * ease((t - a) / .3) * (1 - ease((t - b + .3) / .3)), 1)
    a = S.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32); a[TOP:TOP + IH] += GR[f % 6] * 2.1; return np.clip(a + .5, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    o, w, nw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t0, t1, st = (float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 4 else (0, 360, 1); os.makedirs(o, exist_ok=True); fr = list(range(round(t0 * FPS), round(t1 * FPS), st)); k = -(-len(fr) // nw)
    for f in fr[w * k:(w + 1) * k]:
        if not os.path.exists(f'{o}/{f:05d}.jpg'): cv2.imwrite(f'{o}/.t{f}.jpg', render(f)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95]); os.replace(f'{o}/.t{f}.jpg', f'{o}/{f:05d}.jpg')
