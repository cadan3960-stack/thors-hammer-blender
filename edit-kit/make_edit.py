#!/usr/bin/env python3
"""Beat-synced kinetic edit: drop clips in my_clips/, add a song, run this.

  python3 make_edit.py --clips my_clips --song song.mp3 --words words.txt --title "YOUR NAME"
"""
import argparse, json, math, os, random, re, subprocess, sys, tempfile
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = os.path.join(HERE, "fonts/anton_Anton-Regular.ttf")
THIN = os.path.join(HERE, "fonts/bebasneue_BebasNeue-Regular.ttf")
FPS = 30
CREAM, RED = (255, 240, 196), (240, 22, 26)
VIDEO = (".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v")

# ---------------------------------------------------------------- timeline
def timeline():
    """Slots in beats. mood: calm/action. text: None, 'ghost' or 'line'."""
    s = []
    def add(beats, mood, text=None, **fx): s.append(dict(beats=beats, mood=mood, text=text, fx=fx))
    # 1. intro: giant letters over dark, slow shots (8 beats)
    for i in range(4): add(2, "calm", "ghost", focus_in=1, zoom=.10, dark=.75 if i == 0 else 0, black_out=i == 3)
    # 2. words section (50 beats)
    for i, b in enumerate([4, 4, 2, 4, 4, 2, 4, 4, 2, 4, 4, 2, 4, 4, 2]):
        if b == 2: add(2, "action", "ghost", focus_in=1, flash=1, zoom=-.12)
        else: add(b, "calm", "line", focus_in=1, focus_out=i % 2, zoom=.12, dark=.35, shake=.25)
    # 3. breather (16 beats)
    for i in range(4): add(4, "calm", None, slow=.55, zoom=.16, focus_in=i in (0, 2), flash=i == 0)
    # 4. montage (22 beats)
    for i, b in enumerate([2, 2, 2, 1, 1, 2, 2, 1, 1, 1, 1, 2, 2, 1, 1]):
        add(b, "action", None, punch=1, shake=.8, focus_in=b == 2, flash=i % 3 == 0, slow=1.25, zoom=.10)
    # 5. strobe (10 beats)
    for i in range(20): add(.5, "action", None, punch=1, shake=1.3, invert=i % 2, slow=1.5, rgb=1)
    # 6. drop out: long holds (10 beats)
    for i, b in enumerate([2, 3, 2, 3]): add(b, "calm", None, zoom=.14, flash=1, punch=.6, slow=.7, black_out=i == 3)
    # 7. title card
    add(5, "title", None)
    return s

DROP_BEAT = 74   # the montage starts here; the song's biggest rise is lined up with it

# ---------------------------------------------------------------- clips -> shots
def find_shots(path):
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    shots, prev, ph, start, mot, lum, n = [], None, None, 0, [], [], 0
    def close(end):
        a, b = start + 2, end - 2
        if (b - a) / fps >= .5 and np.mean(lum) > 14:
            shots.append(dict(path=path, t=a / fps, dur=(b - a) / fps, motion=float(np.mean(mot or [0]))))
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.resize(f, (96, 54), interpolation=cv2.INTER_AREA)
        h = cv2.calcHist([cv2.cvtColor(g, cv2.COLOR_BGR2HSV)], [0, 2], None, [16, 16], [0, 180, 0, 256]); cv2.normalize(h, h)
        d = float(np.abs(g.astype(np.int16) - prev).mean()) if prev is not None else 0
        if ph is not None and d > 16 and cv2.compareHist(ph, h, cv2.HISTCMP_BHATTACHARYYA) > .35:
            close(n); start, mot, lum = n, [], []
        else: mot.append(d)
        lum.append(float(g.mean())); prev, ph, n = g.astype(np.int16), h, n + 1
    if n: close(n)
    return shots

def assign(slots, shots, durs, seed):
    rnd = random.Random(seed)
    med = float(np.median([s["motion"] for s in shots])); used, last = {}, []
    for sl, d in zip(slots, durs):
        if sl["mood"] == "title": continue
        need = d * sl["fx"].get("slow", 1)
        def cost(i):
            s = shots[i]; c = 3 * used.get(i, 0) + rnd.random()
            if s["path"] in last[-3:]: c += 2.5
            if (s["motion"] > med) != (sl["mood"] == "action"): c += 1.5
            return c + max(0, need - s["dur"]) * 4
        i = min(range(len(shots)), key=cost); s = shots[i]
        room = max(0, s["dur"] - need)
        sl["src"], sl["at"] = s["path"], s["t"] + room * ((used.get(i, 0) * .37 + .1) % 1)
        sl["fit"] = min(1, s["dur"] / need)          # slow a short shot down instead of freezing
        used[i] = used.get(i, 0) + 1; last.append(s["path"])

# ---------------------------------------------------------------- song -> beats
def song_beats(path, total, start):
    import librosa
    y, sr = librosa.load(path, sr=22050, mono=True); length = len(y) / sr
    _, b = librosa.beat.beat_track(y=y, sr=sr, start_bpm=123)
    b = librosa.frames_to_time(b, sr=sr)
    if len(b) < 8: return 0., [i * 60 / 123 for i in range(total + 1)]
    p = float(np.median(np.diff(b)))
    while p < .36: b, p = b[::2], p * 2
    while p > .75: b, p = np.sort(np.r_[b, b[:-1] + np.diff(b) / 2]), p / 2
    while b[0] > p: b = np.r_[b[0] - p, b]
    while b[-1] < length: b = np.r_[b, b[-1] + p]
    if start is not None: k = int(np.argmin(np.abs(b - start)))
    else:
        r = librosa.feature.rms(y=y)[0]; tr = librosa.times_like(r, sr=sr)
        def avg(a, c): m = (tr >= a) & (tr < c); return r[m].mean() if m.any() else 0
        last = max(0, len(b) - 1 - total)
        k = max(range(last + 1), key=lambda k: avg(b[k + DROP_BEAT], b[k + DROP_BEAT] + 8) - avg(b[k + DROP_BEAT] - 6, b[k + DROP_BEAT]))
    b = list(b[k:k + total + 1])
    while len(b) < total + 1: b.append(b[-1] + p)
    return max(0., b[0]), [x - b[0] for x in b]

# ---------------------------------------------------------------- text
def read_words(path):
    ghost, line = [], []
    if path and os.path.exists(path):
        for l in open(path, encoding="utf8"):
            l = l.strip()
            if not l or l.startswith("//"): continue
            (ghost if l[0] == "#" else line).append(l.lstrip("# ").upper())
    return ghost, line

def fit_font(path, text, w, h):
    size = 20; f = ImageFont.truetype(path, size); b = f.getbbox(text)
    return ImageFont.truetype(path, max(8, int(size * min(w / max(1, b[2] - b[0]), h / max(1, b[3] - b[1])))))

def ghost_img(text, W, H):
    """One huge word filling the frame."""
    f = fit_font(BOLD, text, W * .86, H * .5); b = f.getbbox(text)
    im = Image.new("L", (b[2] - b[0] + 8, b[3] - b[1] + 8)); ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), text, 255, font=f)
    h2 = int(min(H * .84, im.height * 2.6)); im = im.resize((im.width, h2), Image.BICUBIC)
    m = Image.new("L", (W, H)); m.paste(im, ((W - im.width) // 2, (H - h2) // 2)); return np.asarray(m, np.float32) / 255

def layout_line(text, W, H, idx):
    """-> [(word, colour, font, x, y, w, h)]. *starred* words become big red ones."""
    words = text.split(); star = [w.startswith("*") for w in words]; words = [w.strip("*") for w in words]
    out = []
    if any(star) and len(words) <= 7:                       # stacked block, left or right
        rows, cur = [], []
        for w, s in zip(words, star):
            if s:
                if cur: rows.append((cur, False))
                rows.append(([w], True)); cur = []
            else:
                cur.append(w)
                if len(cur) == 3: rows.append((cur, False)); cur = []
        if cur: rows.append((cur, False))
        bw = W * .40; items = []
        for ws, s in rows:
            f = fit_font(BOLD, " ".join(ws), bw * (1 if s else .8), H * (.26 if s else .12)); items.append((ws, s, f))
        th = sum((f.getbbox("H")[3] - f.getbbox("H")[1]) * 1.16 for _, _, f in items)
        k = min(1, H * .8 / th); y = H / 2 - th * k / 2; left = idx % 2 == 0
        for ws, s, f in items:
            if k < 1: f = f.font_variant(size=int(f.size * k))
            b = f.getbbox("H"); hh = b[3] - b[1]; full = f.getlength(" ".join(ws)); x = W * .06 if left else W * .94 - full
            for w in ws:
                out.append((w, RED if s else CREAM, f, x, y - b[1], f.getlength(w), hh)); x += f.getlength(w + " ")
            y += hh * 1.16
    else:
        lines = [words] if len(" ".join(words)) <= 30 else [words[:(len(words) + 1) // 2], words[(len(words) + 1) // 2:]]
        path = BOLD if idx % 3 else THIN; f = min((fit_font(path, " ".join(l), W * .74, H * .14) for l in lines), key=lambda f: f.size)
        b = f.getbbox("H"); hh = b[3] - b[1]; y = H / 2 - hh * 1.25 * len(lines) / 2; n = 0
        for l in lines:
            x = W / 2 - f.getlength(" ".join(l)) / 2
            for w in l:
                out.append((w, RED if star[n] else CREAM, f, x, y - b[1], f.getlength(w), hh)); x += f.getlength(w + " "); n += 1
            y += hh * 1.25
    return out

def draw_line(items, t, dur, W, H):
    """Words pop in one by one: solid block for two frames, then the word."""
    im = Image.new("RGB", (W, H)); a = Image.new("L", (W, H)); d, da = ImageDraw.Draw(im), ImageDraw.Draw(a)
    step = dur * .62 / len(items); fresh = 0
    for i, (w, c, f, x, y, ww, hh) in enumerate(items):
        age = t - i * step
        if age < 0: break
        if age < 2.5 / FPS:
            top = y + f.getbbox("H")[1]; box = [x, top, x + ww, top + hh]; d.rectangle(box, c); da.rectangle(box, 255); fresh = 1
        else: d.text((x, y), w, c, font=f); da.text((x, y), w, 255, font=f)
    rgb, al = np.asarray(im, np.float32) / 255, np.asarray(a, np.float32) / 255
    return (cv2.GaussianBlur(rgb, (0, 0), W / 260), cv2.GaussianBlur(al, (0, 0), W / 260)) if fresh else (rgb, al)

# ---------------------------------------------------------------- picture
def blur(img, s):
    if s < .6: return img
    k = max(1, int(s / 3)); h, w = img.shape[:2]
    sm = cv2.resize(img, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(sm, (0, 0), s / k), (w, h), interpolation=cv2.INTER_LINEAR)

def cover(f, W, H, zoom, dx, dy, rot):
    h, w = f.shape[:2]; k = max(W / w, H / h) * zoom
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, k); M[0, 2] += W / 2 - w / 2 + dx; M[1, 2] += H / 2 - h / 2 + dy
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

class Look:
    def __init__(s, W, H):
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x / W - .5) * 2) ** 2 + ((y / H - .5) * 2) ** 2)
        k = np.clip(r / 1.25, 0, 1)[..., None] ** 1.5
        s.white = np.float32([1, .955, .79]) * (1 - k) + np.float32([1, .70, .56]) * k      # cream middle, peach edge
        s.vig = (1 - .62 * np.clip(r - .45, 0, 1) ** 1.6)[..., None].astype(np.float32)
        s.W = W
    def __call__(s, x, bloom=1.):
        g = x.mean(2, keepdims=True); x = np.clip(g + (x - g) * 1.28, 0, 1)
        x = x * x * (3 - 2 * x) * .55 + x * .45                                             # contrast
        sh = np.clip(1 - g * 2.4, 0, 1); x = x + sh * np.float32([-.012, .006, .016])       # cool shadows
        hot = np.clip(x - .55, 0, 1) * 1.5; b = blur(hot, s.W / 40) * .75 + blur(hot, s.W / 130) * .45
        x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(b * bloom, 0, 1))
        return x * s.white * s.vig

G = {}
def setup(cfg):
    G.update(cfg); G["look"] = Look(*cfg["size"]); G["cap"] = None; G["ghosts"] = {}

def source(i, u):
    """Frame of slot i at source time offset u; reads forward only."""
    sl = G["slots"][i]
    if not G["cap"] or G["cap"][0] != i:
        c = cv2.VideoCapture(sl["src"]); fps = c.get(cv2.CAP_PROP_FPS) or 30
        c.set(cv2.CAP_PROP_POS_FRAMES, max(0, int((sl["at"] + u) * fps))); ok, f = c.read()
        G["cap"] = [i, c, fps, max(0, int((sl["at"] + u) * fps)), f if ok else np.zeros((90, 160, 3), np.uint8)]
    cap = G["cap"]; want = int((sl["at"] + u) * cap[2])
    while cap[3] < want:
        ok, f = cap[1].read(); cap[3] += 1
        if not ok: break
        cap[4] = f
    return cap[4]

def title_frame(t, dur, W, H):
    if "tm" not in G:
        f = fit_font(BOLD, G["title"], W * .62, H * .3); b = f.getbbox(G["title"]); im = Image.new("L", (W, H))
        ImageDraw.Draw(im).text((W / 2 - (b[0] + b[2]) / 2, H / 2 - (b[1] + b[3]) / 2), G["title"], 255, font=f)
        G["tm"] = np.asarray(im, np.float32) / 255
    e = 1 - math.exp(-t * 7); m = cover(G["tm"], W, H, 1.35 - .35 * e + .03 * t, 0, 0, 0); m = blur(m, 26 * (1 - e))
    x = m[..., None] * np.float32([1, .97, .86]); glow = blur(m, W / 45)[..., None] * np.float32([1, .72, .42]) * .75
    out = (x + glow * (1 - x)) * min(1, (dur - t) / .45)
    return out + max(0, 1 - t * 6) * G["look"].white

def render(n):
    W, H = G["size"]; T = n / FPS; i = max(k for k, s in enumerate(G["slots"]) if s["a"] <= T + 1e-6)
    sl = G["slots"][i]; t, dur = T - sl["a"], sl["b"] - sl["a"]; p = min(1, t / dur); fx = sl["fx"]; look = G["look"]
    if sl["mood"] == "title": return title_frame(t, dur, W, H)
    f = source(i, t * fx.get("slow", 1) * sl["fit"])
    beat = min((T - b for b in G["beats"] if b <= T + 1e-6), default=9)
    z = fx.get("zoom", 0); zoom = 1.05 + (z * p if z >= 0 else -z * (1 - p))
    zoom += .16 * fx.get("punch", 0) * math.exp(-t * 11) + .025 * math.exp(-beat * 9)
    sk = fx.get("shake", 0) * W / 1280; amp = sk * (3 + 20 * math.exp(-t * 7))
    dx, dy = amp * math.sin(T * 47 + i), amp * math.cos(T * 39 + 2 * i); rot = .05 * amp * math.sin(T * 31 + i)
    x = cover(f, W, H, zoom, dx, dy, rot)[..., ::-1].astype(np.float32) / 255
    s = 0.
    if fx.get("focus_in"): s += W / 32 * max(0, 1 - t / min(.5, dur * .5)) ** 2
    if fx.get("focus_out"): s += W / 32 * max(0, 1 - (dur - t) / .35) ** 2
    x = blur(x, s)
    if fx.get("rgb"):
        o = int(W / 160 * math.exp(-t * 8)) + 1; x = np.dstack([np.roll(x[..., 0], o, 1), x[..., 1], np.roll(x[..., 2], -o, 1)])
    if fx.get("invert"): x = np.repeat(np.clip((1 - x.mean(2, keepdims=True)) * 1.5 - .45, 0, 1), 3, 2)
    x = x * (1 - fx.get("dark", 0) * (1 if sl["text"] == "line" else max(0, 1 - p)))
    x = look(x, 1 + 1.2 * math.exp(-beat * 8) * bool(fx.get("punch")))
    if sl["text"] == "ghost" and sl.get("words"):
        if sl["words"] not in G["ghosts"]: G["ghosts"][sl["words"]] = ghost_img(sl["words"], W, H)
        m = cover(G["ghosts"][sl["words"]], W, H, 1 + .12 * p, dx, dy, 0); e = max(0, 1 - t / .3) ** 2
        a = min(1, t / .1) * min(1, (dur - t) / .2)
        x = x * (1 - .38 * a)
        # letters light up what is behind them, so the shot reads through
        lit = (.34 + .9 * np.sqrt(x.mean(2, keepdims=True))) * np.float32([1, .84, .58]); m1 = blur(m, 2 + 30 * e)[..., None]
        x = x + (np.clip(lit, 0, 1) - x) * m1 * .82 * a + blur(m, W / 50)[..., None] * np.float32([1, .5, .2]) * .22 * a
    if sl["text"] == "line" and sl.get("words"):
        rgb, al = draw_line(layout_line(sl["words"], W, H, sl["idx"]), t - .06, dur, W, H); fade = min(1, (dur - t) / .15)
        x = x * (1 - blur(al, W / 60)[..., None] * .45 * fade)
        x = x + (rgb - x) * al[..., None] * fade + blur(rgb, W / 90) * .6 * fade
    if fx.get("flash"): x = x + (look.white - x) * .9 * math.exp(-t * 13)
    if fx.get("black_out"): x = x * min(1, (dur - t) / (.35 * dur))
    return x

def chunk(job):
    a, b, out = job; W, H = G["size"]; rs = np.random.default_rng(a)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p", "-threads", "1", out], stdin=subprocess.PIPE)
    for n in range(a, b):
        x = render(n) + cv2.resize(rs.normal(0, .012, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None]
        p.stdin.write((np.clip(x, 0, 1) * 255).astype(np.uint8).tobytes())
    p.stdin.close(); 
    if p.wait(): raise RuntimeError("ffmpeg failed")
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clips", default="my_clips"); ap.add_argument("--song"); ap.add_argument("--words", default="words.txt")
    ap.add_argument("--title", default="MY EDIT"); ap.add_argument("--out", default="edit.mp4"); ap.add_argument("--size", default="1280x720")
    ap.add_argument("--start", type=float, help="song start in seconds (default: line the drop up automatically)")
    ap.add_argument("--seed", type=int, default=1, help="change it for a different choice of shots")
    ap.add_argument("--jobs", type=int, default=os.cpu_count()); a = ap.parse_args()
    W, H = (int(v) // 2 * 2 for v in a.size.split("x"))
    files = sorted(os.path.join(r, f) for r, _, fs in os.walk(a.clips) for f in fs if f.lower().endswith(VIDEO))
    if not files: sys.exit(f"No video files in {a.clips}/. Put your clips there and run again.")
    with Pool(a.jobs) as p: shots = sum(p.map(find_shots, files, chunksize=1), [])
    if not shots: sys.exit("No usable shots: every one was shorter than half a second or nearly black.")
    slots = timeline(); total = int(sum(s["beats"] for s in slots))
    off, beats = song_beats(a.song, total, a.start) if a.song else (0., [i * 60 / 123 for i in range(total + 1)])
    pos = 0.; at = lambda b: float(np.interp(b, range(len(beats)), beats))
    for s in slots: s["a"], pos = at(pos), pos + s["beats"]; s["b"] = at(pos)
    ghost, line = read_words(a.words); gi = li = 0
    for s in slots:
        if s["text"] == "ghost": s["words"] = ghost[gi] if gi < len(ghost) else None; gi += 1
        if s["text"] == "line": s["words"] = line[li] if li < len(line) else None; s["idx"] = li; li += 1
    assign(slots, shots, [s["b"] - s["a"] for s in slots], a.seed)
    print(f"{len(files)} files, {len(shots)} shots, {beats[-1]:.1f}s; song from {off:.2f}s; text slots: {gi} ghost, {li} line")
    N = int(beats[-1] * FPS); tmp = tempfile.mkdtemp(); k = a.jobs * 3; cuts = [N * j // k for j in range(k + 1)]
    jobs = [(cuts[j], cuts[j + 1], f"{tmp}/{j:03d}.mp4") for j in range(k)]
    with Pool(a.jobs, setup, (dict(size=(W, H), slots=slots, beats=beats, title=a.title.upper()),)) as p: parts = p.map(chunk, jobs, chunksize=1)
    open(f"{tmp}/l.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt"]
    if a.song: cmd += ["-ss", str(off), "-i", a.song, "-map", "0:v", "-map", "1:a", "-af", f"apad,afade=t=out:st={N / FPS - 1.2}:d=1.2", "-c:a", "aac", "-b:a", "192k"]
    subprocess.run(cmd + ["-c:v", "copy", "-t", str(N / FPS), "-movflags", "+faststart", a.out], check=True)
    print("wrote", a.out)

if __name__ == "__main__": main()
