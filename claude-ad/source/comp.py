"""2D scenes, captions and grade. comp.py OUTDIR worker nworkers [t0 t1 stride]   (mosaic needs ../out/thumbs)"""
import sys, os, json, math, numpy as np, cv2, skia
from typing_times import *
cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 24; ROOT = os.path.dirname(os.path.abspath(__file__)) + '/../'
CLAY, CREAM, INK, DARK = 0xFFD9704E, 0xFFF2EDE0, 0xFF2B2926, 0xFF12110F
PAL = dict(piano=0xFFF2EDE0, strings=0xFF6C9CCB, pizz=0xFFD9704E, marimba=0xFFFFC861, celesta=0xFFE9A79B, harp=0xFFDDA877, bass=0xFF7F9F7A, arp=0xFFB7AEE0, tuba=0xFF999999, choir=0xFF6C9CCB, horn=0xFFFFC861)
F = {k: skia.Typeface.MakeFromFile(ROOT + f'fonts/{v}.ttf') for k, v in dict(serif='newsreader-500-normal', serifl='newsreader-400-normal', ital='newsreader-400-italic', mono='jetbrains-mono-400-normal', monob='jetbrains-mono-500-normal').items()}
def font(k, s): f = skia.Font(F[k], s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
cl = lambda x: max(0., min(1., x)); ease = lambda x: cl(x) ** 2 * (3 - 2 * cl(x)); out = lambda x: 1 - (1 - cl(x)) ** 3
def P(c, a=1., blur=0, stroke=0):
    p = skia.Paint(AntiAlias=True, Color=c); p.setAlphaf(cl(a) * (c >> 24) / 255)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
    return p
def text(c, s, x, y, k, size, col, a=1., align=0., blur=0):
    f = font(k, size); w = f.measureText(s); c.drawString(s, x - w * align, y, f, P(col, a, blur)); return w
cues = json.load(open(ROOT + 'aud/cues.json')); notes = json.load(open(ROOT + 'aud/notes.json'))
FILM = None
def film():
    global FILM
    if FILM is None:
        import film as m; m.SIMM = np.load(ROOT + 'src/tower.npz')['m']; FILM = m
    return FILM
def frame3d(f):
    for g in (f, f - 1, f + 1, f - 2, f + 2, f - 3, f + 3):
        p = f'{ROOT}out/full/{g:05d}.png'
        if os.path.exists(p): return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    return np.zeros((648, 1152, 3), np.uint8)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = 1 - .20 * np.clip((((xx / W - .5) * 1.15) ** 2 + ((yy / H - .5) * 1.0) ** 2) * 2.2, 0, 1)[..., None] ** 1.3
GR = [np.random.default_rng(i).normal(0, 1, (H, W, 1)).astype(np.float32) for i in range(6)]
def grade(im, dark):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32); x += .35 * (x - cv2.GaussianBlur(x, (0, 0), 1.6))
    if dark > 0:
        s = cv2.resize(np.clip(x, 0, 255), (W // 8, H // 8), interpolation=cv2.INTER_AREA); s = s * np.clip(s.max(2, keepdims=True) / 255 - .35, 0, 1) * 1.5
        g = cv2.GaussianBlur(s, (0, 0), 5) * .45 + cv2.GaussianBlur(s, (0, 0), 20) * .5; x = 255 - (255 - np.clip(x, 0, 255)) * (1 - dark * np.clip(cv2.resize(g, (W, H)), 0, 255) / 255 * .7)
    return np.clip(x * VIG, 0, 255).astype(np.uint8)
def img(a): return skia.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]), colorType=skia.kRGBA_8888_ColorType)
LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
def darkness(t): return 1. if t < 12.5 or t >= 97.5 else ease((t - 31.4) / .8) * (1 - ease((t - 36.9) / .5))
def cam_project(pts, t):
    m = film(); K = m.CAM if t < 52.5 else m.CAMD; cp, ct, lens = m.spline(t, K); f = ct - cp; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = np.asarray(pts) - cp; z = d @ f; k = float(lens) / 36 * W; return np.stack([W / 2 + d @ r / z * k, H / 2 - d @ u / z * k], -1), z
def cursor(c, x, y, w, h, a=1., glow=0., col=CLAY):
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), w * .14, w * .14)
    if glow: c.drawRRect(r, P(col, a * glow * .5, w * .7))
    c.drawRRect(r, P(col, a))
# ---- scenes ----
def s_intro(c, t):
    c.clear(0xFF000000); f = font('mono', 66); full = f.measureText(TEXT); x0 = (W - full - 50) / 2; y = 560; n = sum(t >= k for k in TYPE); go = ease((t - ENTER) / .75)
    tx = f.measureText(TEXT[:n]) if n else 0
    if n: c.drawString(TEXT[:n], x0, y - 60 * go, f, P(CREAM, 1 - 1.8 * go))
    typing = TYPE[0] - .2 < t < TYPE[-1] + .25; on = typing or t > ENTER - .3 or ((t - (0 if t < 2 else TYPE[-1] + .25)) % 1.0) < .58
    q, _ = cam_project([(-.475, -.25, 0), (.475, -.25, 1.9)], 10.0); X = (q[0, 0], q[1, 1], q[1, 0] - q[0, 0], q[0, 1] - q[1, 1])
    a = (x0 + tx + 10, y - 62, 40, 80); r = [p + (v - p) * go for p, v in zip(a, X)]
    if on: cursor(c, *r, glow=.5 + .5 * go)
    if t > 9.7: c.drawImageRect(img(grade(frame3d(240), 1)), skia.Rect.MakeWH(W, H), LIN, P(0xFFFFFFFF, ease((t - 9.7) / .28)))
CODE = [l.rstrip('\n')[:118] for l in open(ROOT + 'src/film.py')]; KW = set('def return if else for in import from lambda while and or not elif class'.split())
def code(c, x, y0, t, a, size=21):
    import re
    st = next(i for i, l in enumerate(CODE) if l.startswith('def cubes')); hl = next(i for i, l in enumerate(CODE) if 'the hammer lands' in l); lh = 34
    pos = st - 26 + (hl - st + 8) * (1 - (1 - cl((t - 72.6) / 2.6)) ** 2.2) + max(0, t - 75.2) * .35; f = font('mono', size)
    for i in range(int(pos) - 1, int(pos) + 34):
        if not 0 <= i < len(CODE): continue
        y = y0 + (i - pos) * lh; on = hl <= i <= hl + 7 and t > 74.9; xx_ = x
        if on and i == hl: c.drawRect(skia.Rect.MakeXYWH(x - 24, y - 25, 6, lh * 8), P(CLAY, a * ease((t - 74.9) / .2)))
        fade = a * cl((y - 40) / 160) * cl((H - 120 - y) / 160) * (1 if on or t < 74.9 else .42); text(c, f'{i + 1:3d}', x - 44, y, 'mono', 15, 0xFF6B665E, fade, 1)
        s = CODE[i]; cm = s.find('# '); body, com = (s, '') if cm < 0 else (s[:cm], s[cm:])
        for tok in re.findall(r"'[^']*'|\"[^\"]*\"|\w+|\s+|[^\w\s]", body) + ([com] if com else []):
            col = 0xFF8A8478 if tok == com and com else 0xFF7FA97A if tok[0] in '\'"' else CLAY if tok in KW else 0xFFFFC861 if tok[0].isdigit() else 0xFFE8E2D4
            c.drawString(tok, xx_, y, f, P(col, fade)); xx_ += f.measureText(tok)
def s_code(c, t):
    c.clear(DARK); k = ease((t - 72.5) / .7); e = ease((t - 76.95) / .5)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 960, H)); code(c, 130, 120, t, ease((t - 72.8) / .5) * (1 - e)); g = skia.Paint(Shader=skia.GradientShader.MakeLinear([(800, 0), (955, 0)], [DARK & 0xFFFFFF, DARK])); c.drawRect(skia.Rect.MakeLTRB(800, 0, 960, H), g); c.restore()
    L, T_, R, B = 1010 * k, 283 * k, W + (1850 - W) * k, H + (756 - H) * k; r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(L, T_, R, B), 18 * k, 18 * k)
    c.save(); c.clipRRect(r, True); q = ease((t - 73.05) / .25)
    if q < 1: c.drawImageRect(img(grade(frame3d(1739), 0)), skia.Rect.MakeLTRB(L, T_, R, B), LIN, P(0xFFFFFFFF, 1 - e))
    if q > 0: c.drawImageRect(img(grade(frame3d(round((t - 72.5 + 42.55) * FPS)), 0)), skia.Rect.MakeLTRB(L, T_, R, B), LIN, P(0xFFFFFFFF, q * (1 - e)))
    c.restore(); text(c, f'line {next(i for i, l in enumerate(CODE) if "the hammer lands" in l) + 1}, running', 1012, 800, 'mono', 20, 0xFF8A8478, ease((t - 74.9) / .3) * (1 - e))
CUBE = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); EDG = [(a, b) for a in range(8) for b in range(a + 1, 8) if abs(CUBE[a] - CUBE[b]).sum() == 1]
def s_wire(c, t):
    tt = 63.0 + (t - 77.5); fr = round(tt * FPS); tt = fr / FPS; m = film(); c.clear(DARK); q, M, s = m.tower(tt); ap = ease((t - 77.5) / .5)
    for gx_ in range(-12, 17):
        a_, z = cam_project([(gx_, -6, 0), (gx_, 9, 0)], tt); c.drawLine(*a_[0], *a_[1], P(0xFF3A362F, .8 * ap, stroke=1.2))
    for gy_ in range(-6, 10):
        a_, z = cam_project([(-12, gy_, 0), (16, gy_, 0)], tt); c.drawLine(*a_[0], *a_[1], P(0xFF3A362F, .8 * ap, stroke=1.2))
    for i in range(60):
        v = np.einsum('ij,kj->ki', M[i], CUBE * s[i]) + q[i]; p, z = cam_project(v, tt); col = m.TCOL[i]; sc = (np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(int); C = 0xFF000000 | int(sc[0]) << 16 | int(sc[1]) << 8 | int(sc[2])
        if C & 0xFFFFFF < 0x404040: C = CREAM
        for a_, b_ in EDG: c.drawLine(*p[a_], *p[b_], P(C, .85 * ap, stroke=1.6))
        pc, _ = cam_project(q[i][None], tt)
        if i % 3 == 0: text(c, f'{q[i][0]:.2f} {q[i][1]:.2f} {q[i][2]:.2f}', pc[0, 0] + 26, pc[0, 1] - 34, 'mono', 15, CREAM, .75 * ap)
    hp, sz, lean, nod, yaw, g = m.hero(tt); v = CUBE * [.95, .5, 1.9 * sz] + [0, 0, .95 * sz]; cs, sn = math.cos(lean), math.sin(lean); v = np.stack([v[:, 0] * cs + v[:, 2] * sn, v[:, 1], -v[:, 0] * sn + v[:, 2] * cs], 1) + hp + [0, 0, abs(sn) * .25]; p, z = cam_project(v, tt)
    for a_, b_ in EDG: c.drawLine(*p[a_], *p[b_], P(CLAY, ap, stroke=3))
    text(c, f'x {hp[0]:.2f}  y {hp[1]:.2f}  z {hp[2]:.2f}', p[:, 0].mean(), p[:, 1].min() - 22, 'mono', 19, CLAY, ap, .5)
    k = ease((t - 79.75) / 1.5)
    if k > 0:
        x = W * k; c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, x, H)); c.drawImageRect(img(grade(frame3d(fr), 0)), skia.Rect.MakeWH(W, H), LIN, None); c.restore()
        if k < 1: c.drawRect(skia.Rect.MakeXYWH(x - 5, 0, 10, H), P(CLAY))
    if t > 82.2: c.drawRect(skia.Rect.MakeWH(W, H), P(DARK, ease((t - 82.2) / .3)))
AUD = None
def s_roll(c, t):
    global AUD
    c.clear(DARK); a = ease((t - 82.5) / .4) * (1 - ease((t - 85.5) / .8)); px = 620; X = lambda s: px + (s - t) * 330; Y = lambda p: 860 - (p - 26) * 10.6
    if a > 0:
        for p in range(26, 98):
            if p % 12 == 2: c.drawLine(0, Y(p), W, Y(p), P(0xFF2A2723, a, stroke=1))
        for tr, q in notes.items():
            for s, p, d, v in q:
                if s > 86.1 or X(s) > W or X(s + d) < 0: continue
                act = s <= t < s + max(d, .12); r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(X(s), Y(p) - 8, max(8, d * 330 - 4), 9.5), 4, 4)
                if act: c.drawRRect(r, P(PAL[tr], .6 * a, 12))
                c.drawRRect(r, P(PAL[tr], a * (1 if act else .55 if s > t else .22)))
                if act and tr != 'strings': text(c, f'{440 * 2 ** ((p - 69) / 12):.1f} Hz', X(s) + 4, Y(p) - 16, 'mono', 15, CREAM, a * .85)
        cursor(c, px - 5, 90, 10, 790, a * .9)
    b = ease((t - 85.9) / .7) * (1 - ease((t - 89.15) / .25))
    if b > 0:
        if AUD is None: import soundfile as sf; AUD = sf.read(ROOT + 'aud/MUSIC.wav')[0].mean(1)
        i = int(t * 44100); seg = AUD[i - 1800:i + 1800]; seg = cv2.GaussianBlur(seg.astype(np.float32)[:, None], (1, 31), 8)[:, 0]; z = int(np.argmax(seg[300:1100] * (np.diff(seg[299:1100]) > 0))) + 300; path = skia.Path(); n = 2400; w_ = np.hanning(n); env = max(.02, abs(seg).max())
        for k in range(0, n, 4): (path.moveTo if k == 0 else path.lineTo)(260 + k / n * 1400, 470 - seg[min(z - 300 + k, 3599)] / env * 210 * w_[k] * min(1, env * 9))
        c.drawPath(path, P(CLAY, b * .5, 9, 5)); c.drawPath(path, P(CLAY, b, 0, 3.5))
COLS, ROWS = 64, 45; ATL = {}
def tile(i, full): return f'{ROOT}out/comp/{i:05d}.jpg' if full else f'{ROOT}out/thumbs/{i:05d}.jpg'
def s_wall(c, t):
    c.clear(0xFF0B0A09); k0 = 1076
    n = sum(t >= s - 1e-6 for s in STEPS); i0 = k0 + max(0, n - 1); k = ease((t - 91.95) / 2.7); s0, s1 = 1920., 29.0; s = math.exp(math.log(s0) + (math.log(s1) - math.log(s0)) * k); u = (1 / s - 1 / s1) / (1 / s0 - 1 / s1)
    cx = COLS / 2 + (i0 % COLS + .5 - COLS / 2) * u; cy = ROWS / 2 - .9 + (i0 // COLS + .5 - ROWS / 2 + .9) * u; h = s * 9 / 16; ox, oy = W / 2 - cx * s, H / 2 - cy * h; lab = 1 - ease((t - 91.95) / .5)
    dim = 1 - ease((t - 96.9) / .55)
    if s < 110:
        if 'a' not in ATL:
            A = np.zeros((ROWS * 54, COLS * 96, 3), np.uint8)
            for i in range(COLS * ROWS):
                p = cv2.imread(tile(i, False))
                if p is not None: A[i // COLS * 54:i // COLS * 54 + 54, i % COLS * 96:i % COLS * 96 + 96] = cv2.resize(p, (96, 54), interpolation=cv2.INTER_AREA)[..., ::-1]
            ATL['a'] = img(A).withDefaultMipmaps()
        c.drawImageRect(ATL['a'], skia.Rect.MakeXYWH(ox, oy, COLS * s, ROWS * h), LIN, P(0xFFFFFFFF, dim))
        if k >= 1 or t > 94.5: 
            j = int((t - 94.5) / 2.6 * 2879); j = min(max(j, 0), 2879); x, y = ox + j % COLS * s, oy + j // COLS * h; c.drawRect(skia.Rect.MakeXYWH(ox, y - 1, COLS * s, h + 2), P(0xFFFFFFFF, .10 * dim)); c.drawRect(skia.Rect.MakeXYWH(x, y - 1, s, h + 2), P(CLAY, dim))
    else:
        for r in range(max(0, int(-oy / h)), min(ROWS, int((H - oy) / h) + 1)):
            for q in range(max(0, int(-ox / s)), min(COLS, int((W - ox) / s) + 1)):
                i = r * COLS + q; p = cv2.imread(tile(i, s > 600)); 
                if p is None: continue
                c.drawImageRect(img(p[..., ::-1].copy()), skia.Rect.MakeXYWH(ox + q * s, oy + r * h, s - min(3, s * .01) * (k > 0), h - min(3, s * .01) * (k > 0)), LIN, None)
    if lab > 0:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(64, 56, 372, 58), 10, 10), P(DARK, .82 * lab)); text(c, f'frame {i0:04d} of 2880', 84, 94, 'mono', 27, CREAM, lab)
def s_end(c, t):
    c.clear(CREAM); a = ease((t - 112.75) / .35) * (1 - ease((t - 114.55) / .3)); text(c, 'I’m Claude.', W / 2, 560 - 14 * out((t - 112.75) / .8), 'serif', 168, INK, a, .5)
    b = ease((t - 114.9) / .35); text(c, 'Your turn.', W / 2, 462 - 14 * out((t - 114.9) / .8), 'serif', 168, INK, b, .5)
    e = out((t - 114.7) / .7); y = 580 + 60 * (1 - e); r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - 560, y, 1120, 138), 34, 34); c.drawRRect(r.makeOffset(0, 10), P(0xFF6B4A35, .16 * e, 24)); c.drawRRect(r, P(0xFFFFFFFF, e)); c.drawRRect(r, P(0xFFD9CFBB, e, 0, 2))
    if ((t - 115.0) % 1.25) < .72 or t > 118.7: cursor(c, W / 2 - 508, y + 33, 36, 72, e)
    g = ease((t - 116.6) / .6); text(c, 'Written, animated, scored and edited by Claude, with Blender, Python, FluidSynth and the Kokoro voice model.', W / 2, 938, 'serifl', 27, 0xFF6F685C, g, .5)
    text(c, 'Made because someone asked. Not an official Anthropic ad.', W / 2, 978, 'serifl', 27, 0xFF6F685C, g, .5)
    c.drawRect(skia.Rect.MakeWH(W, H), P(0xFF000000, 1 - ease((t - 112.5) / .3)))
def caption(c, t):
    for i, (a, b, s) in enumerate(cues):
        if i >= 27 or not a - .05 <= t < b + .45: continue
        k = ease((t - a + .05) / .18) * (1 - ease((t - b - .2) / .25)); dk = darkness(t) if (t < 72.5 or t >= 97.5) else 1.; col = CREAM if dk > .5 else INK; halo = 0xFF0B0A09 if dk > .5 else 0xFFF0E7D6; s = s.replace("'", '’')
        if i == 20: text(c, s, W / 2, 740, 'ital', 84, CREAM, k, .5); continue
        y = 992 + 8 * (1 - k); pill = t > 12.5
        if pill: f = font('serif', 54); w = f.measureText(s); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - w / 2 - 34, y - 56, w + 68, 82), 16, 16), P(0xFF1B1916, .84 * k)); col = CREAM
        else:
            for bl in (16, 7): text(c, s, W / 2, y, 'serif', 54, halo, .9 * k, .5, bl)
        text(c, s, W / 2, y, 'serif', 54, col, k, .5)
def render(f):
    t = f / FPS; sf_ = skia.Surface(W, H); c = sf_.getCanvas()
    if t < 10: s_intro(c, t)
    elif t < 72.5 or 97.5 <= t < 112.5:
        c.drawImage(img(grade(frame3d(f), darkness(t))), 0, 0)
        if t >= 112.1: c.drawRect(skia.Rect.MakeWH(W, H), P(0xFF000000, ease((t - 112.1) / .38)))
    elif t < 77.5: s_code(c, t)
    elif t < 82.5: s_wire(c, t)
    elif t < 89.4: s_roll(c, t)
    elif t < 97.5: s_wall(c, t)
    else: s_end(c, t)
    caption(c, t); a = sf_.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32); a += GR[f % 6] * 1.5; return np.clip(a + .5, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    o, w, nw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t0, t1, st = (float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 4 else (0, 120, 1); os.makedirs(o, exist_ok=True); os.makedirs(ROOT + 'out/thumbs', exist_ok=True)
    for f in range(round(t0 * FPS), round(t1 * FPS), st)[w::nw]:
        a = render(f)[..., ::-1]; cv2.imwrite(f'{o}/{f:05d}.jpg', a, [cv2.IMWRITE_JPEG_QUALITY, 96])
        if o.endswith('/comp'): cv2.imwrite(f'{ROOT}out/thumbs/{f:05d}.jpg', cv2.resize(a, (480, 270), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
