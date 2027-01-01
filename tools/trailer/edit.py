"""Cuts the trailer together: clips, the moon that is an eye, the count scratched on the wall, the crayon words, colour, grain, subtitles, and the sound from mix.py.
python tools/trailer/edit.py [moment names: only their parts are made again; the others are used if they are still in art/trailer/parts]"""
import os, subprocess, sys, cv2, numpy as np
cv2.setNumThreads(2)
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, str(Path(__file__).parent)); from plan import *
ROOT = Path(__file__).resolve().parents[2]; D = ROOT / 'art/trailer'; W, H, FPS = 1920, 1080, 30; PH = 804; BAR = (H - PH) // 2; WF = 'C:/Windows/Fonts/'; rng = np.random.default_rng(3)       # PH: the height of the wide picture
(D / 'parts').mkdir(exist_ok=True); PARTS = ['moon', 'eye', 'randy', 'paper2', 'c1', 'c3', 'c5', 'run', 'turn', 'card', 'inside', 'side', 'shot', 'g1', 'title', 'last']
if sys.argv[-1] != 'part':                                          # the parts are made five at a time, then joined and given their sound
    out = D / 'please-feed-mittens-trailer.mp4'; ends = [T0[n] for n in PARTS[1:]] + [LEN]; todo = [(n, T0[n], e) for n, e in zip(PARTS, ends) if len(sys.argv) < 2 or any(T0[n] - .01 <= T0[q] < e - .01 for q in sys.argv[1:] if q in T0) or not (D / f'parts/{n}.mp4').exists()]
    with ThreadPoolExecutor(5) as ex: bad = [n for n, r in zip(todo, ex.map(lambda q: subprocess.run([sys.executable, __file__, q[0], str(q[1]), str(q[2]), 'part']).returncode, todo)) if r]
    assert not bad, bad
    (D / 'parts/list.txt').write_text(''.join(f"file '{n}.mp4'\n" for n in PARTS)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(D / 'parts/list.txt'), *(['-i', str(D / 'mix.wav'), '-map', '0:v', '-map', '1:a'] if (D / 'mix.wav').exists() else []), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-t', str(LEN), '-movflags', '+faststart', '-metadata', 'title=Please Feed Mittens', str(out)], check=True)
    print('wrote', out); sys.exit()
part, a0, a1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); OUT = D / f'parts/{part}.mp4'
font = lambda f, s: ImageFont.truetype(WF + f, s); ss = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(min(1, max(0, (x - a) / (b - a)))); L = lambda a, b, k: a + (b - a) * k
yy, xx = np.mgrid[0:PH, 0:W].astype(np.float32); X_, Y_ = (xx - W / 2) / (W / 2), (yy - PH / 2) / (PH / 2)
def fractal(seed, w, h, top=6, k=.55):                       # soft clouds, 0..1
    r = np.random.default_rng(seed); y = np.zeros((h, w), np.float32); a = 1.
    for o in range(top): n = r.random((3 * 2 ** o + 1, 5 * 2 ** o + 1)).astype(np.float32); y += a * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC); a *= k
    y -= y.min(); return y / y.max()
# ---- words ----
def words(rows, y):                                          # subtitles in the black bar below the picture: (text, font, colour, gap below)
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for t, f, c, gap in rows: d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=c); y += gap
    a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; return a[..., :3] * al, al
def lay(f, p, k):
    if k <= 0: return f
    c, a = p; ys = np.flatnonzero(a.any((1, 2))); y0, y1 = ys[0], ys[-1] + 1; f[y0:y1] = f[y0:y1] * (1 - a[y0:y1] * k) + c[y0:y1] * k; return f
CREAM, WARM = (244, 240, 230), (190, 174, 146); S1, S2 = font('georgia.ttf', 42), font('georgiai.ttf', 30)
subt = [(a, b, words([(tl, S2, WARM, 41), (en, S1, CREAM, 50)], BAR + PH + 20)) for a, b, tl, en in subs() if b > a0 and a < a1]
GRIT = fractal(8, W, PH, 9, .86); GRIT2 = cv2.GaussianBlur(np.random.default_rng(5).standard_normal((PH, W)).astype(np.float32), (0, 0), 1.1); GRIT2 /= GRIT2.std()
def chalk(rows, seed):                                       # by hand, on black; drawn again for every tremble. rows: (text, size, top, grey)
    r = np.random.default_rng(seed); out = np.zeros((PH, W), np.float32)
    for t, size, top, g in rows:
        f = font('Inkfree.ttf', size); im = Image.new('L', (W, PH)); d = ImageDraw.Draw(im); x = (W - sum(f.getlength(c) * 1.03 for c in t)) / 2
        for c in t: d.text((x + r.normal(0, size * .012), top + r.normal(0, size * .025)), c, font=f, fill=255, stroke_width=max(1, size // 38)); x += f.getlength(c) * 1.03
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32) / 255; out = np.maximum(out, np.clip((m * 2.3 - 1.05 + GRIT2 * .42) * 1.6, 0, 1) * m * g)
    return out[..., None] * np.array([238, 234, 224], np.float32)
def marks(n, seed=2):                                        # the count, cut into the wall with a claw: one layer for every mark
    r = np.random.default_rng(seed); q = []
    for i in range(n):
        m = np.zeros((PH, W), np.float32); g, k = divmod(i, 5); x0 = 1560 + g * 190; cx, top, h = x0 + k * 34 + r.normal(0, 3), 300 + r.normal(0, 9), 200 + r.normal(0, 14); p = [(cx + r.normal(0, 2), top), (cx + r.normal(-6, 3), top + h)] if k < 4 else [(x0 - 26, top + h * .80), (x0 + 130, top + h * .16)]
        t = np.linspace(0, 1, 40); j = np.cumsum(r.normal(0, .7, 40)); px = L(p[0][0], p[1][0], t) + j; py = L(p[0][1], p[1][1], t) + (j if k == 4 else 0)
        for a in range(39): cv2.line(m, (int(px[a] * 8), int(py[a] * 8)), (int(px[a + 1] * 8), int(py[a + 1] * 8)), 1., max(2, int(8 * np.sin(np.pi * min(1, t[a] * 1.1 + .06)) ** .6 + r.normal(0, 1))), cv2.LINE_AA, 3)
        s = cv2.GaussianBlur(np.roll(m, (3, 3), (0, 1)), (0, 0), 2.); q.append((np.clip((cv2.GaussianBlur(m, (0, 0), .8) * 2. - .75 + GRIT2 * .28) * 1.5, 0, 1)[..., None], s[..., None], (py[0], py[-1], k == 4)))
    return q
TAL = marks(6) if a0 < T0['f6'] and a1 > T0['c1'] else []
def tally(f, n, u):
    for i in range(n):
        a, s, (p0, p1, diag) = TAL[i]; k = ss(0, .16, u) if i == n - 1 else 1.
        if k <= 0: continue
        if k < 1: v = (xx - 1534) / 156 if diag else (yy - p0) / (p1 - p0); w = (v < k).astype(np.float32)[..., None]; a, s = a * w, s * w
        f = f * (1 - .7 * s) ; f = f * (1 - a * .86) + np.array([214, 202, 178], np.float32) * a * .86
    return f
# ---- the moon ---- (the soft parts are made at half size)
MOON = a0 < T0['eye'] - .01 or a0 - .01 <= T0['title'] < a1
MR = 470; _u, _v = np.meshgrid(np.linspace(-1, 1, 2 * MR), np.linspace(-1, 1, 2 * MR)); _rr = np.sqrt(_u ** 2 + _v ** 2).astype(np.float32); _z = np.sqrt(np.clip(1 - _rr ** 2, 0, 1)); _a = np.arctan2(_v, _u)
def _moon():
    if not MOON: return np.zeros((2 * MR, 2 * MR), np.float32)
    n = fractal(21, 2 * MR, 2 * MR, 9, .66); big = fractal(33, 2 * MR, 2 * MR, 6, .52); sea = np.clip((big - .47 + .10 * (n - .5)) * 5., 0, 1); b = .70 + .34 * (n - .5) - .33 * sea; r = np.random.default_rng(4)
    for _ in range(150):                                     # small craters, lit from one side
        a, q = r.uniform(0, 6.28), np.sqrt(r.uniform(0, .9)); s = .004 + .020 * r.random() ** 3; cx, cy = q * np.cos(a), q * np.sin(a); d = np.sqrt((_u - cx) ** 2 + (_v - cy) ** 2) / s; b += .10 * np.exp(-((d - 1) / .35) ** 2) * ((_u - cx) / s * .8 + .2) - .05 * np.exp(-d ** 4)
    for cx, cy, s, g in ((-.18, .58, .020, .30), (.30, -.18, .016, .22), (-.42, -.10, .018, .2)):        # a few young ones, with rays
        dx, dy = _u - cx, _v - cy; d = np.sqrt(dx ** 2 + dy ** 2); ray = .5 + .5 * np.sin(np.arctan2(dy, dx) * 11 + 2 * np.sin(np.arctan2(dy, dx) * 3)); b += g * np.exp(-d / .10) * (.35 + .65 * ray) + g * .6 * np.exp(-(d / s) ** 2)
    return np.clip(b * (.42 + .58 * _z ** .5), 0, 1.)
DISC = (_moon()[..., None] * np.array([250, 234, 204], np.float32)).astype(np.float32); _n1 = cv2.GaussianBlur(np.random.default_rng(9).random((1, 720)).astype(np.float32).repeat(3, 0), (0, 0), 1.1)[1]; _n2 = cv2.GaussianBlur(np.random.default_rng(10).random((1, 720)).astype(np.float32).repeat(3, 0), (0, 0), 5)[1]; _ia = (((_a / 6.2832) % 1) * 719 + 1.6 * np.sin(_rr * 5)).astype(int) % 720; FIB = .70 + (1.5 * (_n1[_ia] - .5) + 1.6 * (_n2[_ia] - .5)) * np.clip(_rr * 1.5, 0, 1); IRIS = (np.stack([.86 - .30 * _rr, .80 - .28 * _rr, .16 + .0 * _rr], -1) * (FIB * (1.12 - .62 * _rr ** 3))[..., None] * 255).astype(np.float32); EDGE = np.clip((1 - _rr) * MR / 1.6, 0, 1).astype(np.float32)[..., None]
CL = np.clip((fractal(51, W, PH // 2, 7, .58) - .44) * 2.6, 0, 1) if MOON else None; xh, yh = xx[::2, ::2], yy[::2, ::2]; full = lambda a: cv2.resize(a, (W, PH), interpolation=cv2.INTER_LINEAR)
def _leaves(seed):                                           # two palm leaves against the light, out of focus
    im = Image.new('L', (W + 200, PH + 200)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for bx, by, ang, ln in ((-60, 420, -.62, 760), (-90, 760, -.30, 900), (250, PH + 250, -.95, 860), (W + 260, 520, 3.62, 820), (W + 240, 860, 3.35, 700), (1500, PH + 260, -1.35, 520)):
        px, py, a = bx, by, ang
        for i in range(46):
            s = ln / 46; nx, ny = px + s * np.cos(a), py + s * np.sin(a); d.line((px, py, nx, ny), 255, max(2, 11 - i // 5)); a += .020; l = ln * .30 * np.sin(np.pi * min(1, (i + 4) / 50)) ** .7
            for q in (-1, 1): e = a + q * (.75 + .012 * i) + r.normal(0, .05); m = l * r.uniform(.8, 1.1); d.polygon([(nx - 5 * np.sin(e), ny + 5 * np.cos(e)), (nx + m * np.cos(e), ny + m * np.sin(e) + m * .26), (nx + 5 * np.sin(e), ny - 5 * np.cos(e))], fill=255)
            px, py = nx, ny
    return np.asarray(im.filter(ImageFilter.GaussianBlur(7))).astype(np.float32) / 255
LEAF = _leaves(6) if MOON else None
def lids(f, k, cx=960., cy=402., half=760., tilt=.05):       # an eye closes: k = 1 open, 0 shut. What is outside it is skin
    if k >= 1.35: return f
    u = (xx - cx) / half; arch = np.clip(1 - u * u, 0, 1); up, lo = cy - 560 * k * arch ** .7 + 90 * (1 - min(1, k)) + tilt * (xx - cx), cy + 470 * k * arch ** .8 + 90 * (1 - min(1, k)) + tilt * (xx - cx); m = np.clip((yy - up) / 16, 0, 1) * np.clip((lo - yy) / 16, 0, 1); return f * m[..., None]
def moon(t, r, cx, cy, eye=0., bright=1., leaf=1.):          # r: how big; eye: how much of it is an eye already
    s = r / MR; M = np.float32([[s, 0, cx - r], [0, s, cy - r]]); disc = DISC if eye <= 0 else DISC * (1 - .85 * eye) + IRIS * .85 * eye
    if eye > 0: w = L(.012, .17, eye); al = np.sqrt(np.clip(1 - (_v / .86) ** 2, 0, 1)); slit = np.clip((w * al - np.abs(_u)) * MR / 5 + .5, 0, 1) * np.clip(eye * 3, 0, 1); disc = disc * (1 - slit[..., None].astype(np.float32))
    d = cv2.warpAffine(disc * EDGE, M, (W, PH), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR); al = cv2.warpAffine(EDGE, M, (W, PH), flags=cv2.INTER_LINEAR)[..., None]
    q = np.sqrt((xh - cx) ** 2 + (yh - cy) ** 2) / r; w2 = W // 2; x = int(20 + t * 4.5) % w2; c = CL[:, x:x + w2]; c2 = CL[::-1, w2 - x:W - x]; halo = .46 * np.exp(-np.clip(q - 1, 0, 9) * 1.5) + .14 * np.exp(-np.clip(q - 1, 0, 9) * .5)
    sky = full(np.array([12, 18, 30], np.float32) + (halo * (.35 + .9 * c)).astype(np.float32)[..., None] * np.array([150, 146, 130], np.float32)); f = sky * (1 - al) + d; veil = full((np.clip(c2 * 1.25 - .25, 0, 1) * (.50 * np.exp(-np.clip(q - .7, 0, 9) * 1.1) + .10)).astype(np.float32) * (1 - eye))[..., None]; f = f * (1 - veil * .8) + veil * np.array([66, 66, 64], np.float32)
    if leaf: dx, dy = 100 + 7 * np.sin(t * .9) + 60 * (leaf - 1), 100 + 5 * np.sin(t * 1.3 + 1); l = cv2.warpAffine(LEAF, np.float32([[1, .006 * np.sin(t * .8), -dx], [0, 1, -dy]]), (W, PH))[..., None]; f = f * (1 - .985 * l)
    return f * bright
# ---- the picture ----
def warp(f, k, dx=0., dy=0., border=cv2.BORDER_REPLICATE): h, w = f.shape[:2]; cx, cy = w / 2, h / 2; return cv2.warpAffine(f, np.float32([[k, 0, cx - k * (cx + dx)], [0, k, cy - k * (cy + dy)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=border)
def shift(f, k):                                             # red and blue slide apart when something hits
    k = int(round(k))
    if k: g = f.copy(); g[:, k:, 0] = f[:, :-k, 0]; g[:, :-k, 2] = f[:, k:, 2]; return g
    return f
VIG = (1 - .30 * np.clip(X_ ** 2 * .75 + Y_ ** 2 * .42, 0, 1.2) ** 1.25)[..., None].astype(np.float32); GRAIN = [cv2.GaussianBlur(rng.normal(0, 1, (PH, W)).astype(np.float32), (0, 0), .75) for _ in range(8)]; GRAIN = [(g / g.std())[..., None] for g in GRAIN]
def curve(lift): x = np.arange(1024, dtype=np.float32) / 1023; y = x ** (1 / lift); return y * (1 - .30) + .30 * (y * y * (3 - 2 * y)) * 1.02
def grade(f, lift=1., n=0, cold=1.):                         # shadows to the cold side, lamps to the warm one, bright things glow red at the rim, grain
    f = np.clip(f, 0, 255) / 255; y = f @ np.array([.30, .59, .11], np.float32); f = y[..., None] + (f - y[..., None]) * .90; f = np.take(curve(lift), (np.clip(f, 0, 1) * 1023).astype(np.int32)); y = np.clip(y, 0, 1)[..., None]
    f = f * (np.array([1.045, 1.0, .925], np.float32) * y + np.array([L(1, .90, cold), 1.0, L(1, 1.10, cold)], np.float32) * (1 - y)); s = cv2.resize(np.clip(f - .58, 0, 1), (480, 201), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(s, (0, 0), 5) * .36 + cv2.GaussianBlur(s, (0, 0), 20) * .46; f = f + cv2.resize(g, (W, PH), interpolation=cv2.INTER_LINEAR) * np.array([1.15, .62, .38], np.float32)
    f = f * VIG; l = np.clip(f.mean(2, keepdims=True), 0, 1); return (f + GRAIN[n % 8] * (.010 + .030 * np.sqrt(l) * (1 - l))) * 255
def whip(f, u): k = int(300 * (1 - u / .10)) | 1; return cv2.blur(f, (k, 1)) if u < .10 and k > 1 else f
name_ = Image.open(D / 'shots/logo.png').convert('RGBA'); name_ = name_.crop(name_.getbbox()); name_ = name_.resize((1040, int(1040 * name_.height / name_.width)), Image.LANCZOS); NAME = np.asarray(name_).astype(np.float32)
TAG = words([('Six cats. You count seven.', font('pala.ttf', 44), CREAM, 60)], BAR + PH + 34); CREDIT = words([('Voices made with elevenlabs.io', font('georgia.ttf', 22), (150, 142, 126), 30)], BAR + PH + 96)
WORD = {(i, v): cv2.resize(np.asarray(Image.open(D / f'word{i}{"ab"[v]}.png').convert('RGB'))[300:1160], (W, PH), interpolation=cv2.INTER_AREA).astype(np.float32) for i in range(3) for v in (0, 1)} if a0 < T0['g1'] and a1 > T0['side'] else {}
HOLD = [chalk([('HOLD YOUR BREATH', 168, 270, 1.), ], 70 + i) for i in range(4)] if a0 <= T0['card'] < a1 else []
# the moon ends as large as the iris of the cat that follows, at the same place
EYE0 = (905., 400., 330.)
LOOK = int(os.environ.get('LOOK', 0)); SHEET = []
enc = None if LOOK else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'h264_nvenc', '-preset', 'p6', '-tune', 'hq', '-rc', 'vbr', '-cq', '20', '-b:v', '0', '-maxrate', '24M', '-bufsize', '48M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', str(OUT)], stdin=subprocess.PIPE)
LIFT = dict(c1=1.12, c2=1.22, c3=1.1, c4=1.25, c5=1.1, turn=1.08, closet=1.45, inside=1.15, f2=1.3, f2b=.96, f3=1.05, f3b=1.2, f4=1.12, f4b=1.12, f5=1.12, f5b=1.3, f6=1.12, f6b=1.15, run=1.05, stairs=1.05, g1=1.1, g2=1.05)
for t0, shot, a, d, o in CUT:
    nm, n0, n1, rate = o['name'], round(t0 * FPS), round((t0 + d) * FPS), o.get('rate', 1.)
    if n1 <= a0 * FPS + .5 or n0 >= a1 * FPS - .5: continue
    N = n1 - n0; cy = o.get('cy', 0); src = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.4f}', '-i', str(D / f'shots/{shot}.mp4'), '-vf', (f'setpts=PTS/{rate},fps=30,' if rate != 1 else '') + f'crop={W}:{PH}:0:{BAR + cy}', '-frames:v', str(N), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE) if shot else None; last = np.zeros((PH, W, 3), np.uint8); short = 0
    for n in range(n0, n1):
        t = n / FPS; u = t - t0; v = (d - u); hit = o.get('hit', 0); e = np.exp(-u * 9) * hit if hit else 0; gw = (.7 * np.sin(t * 7.3) + .5 * np.sin(t * 11.9 + 1), .6 * np.sin(t * 9.1 + 2)); cold = 1.
        if LOOK and (n - n0) % LOOK != LOOK // 3:
            if src: src.stdout.read(W * PH * 3)
            continue
        if src:
            b = src.stdout.read(W * PH * 3); ok = len(b) == W * PH * 3; short += not ok; last = np.frombuffer(b, np.uint8).reshape(PH, W, 3) if ok else last; f = last.astype(np.float32); k, dx, dy = 1.006, *gw
            if hit and u < .5: j = 26 * e; k += .02 + .10 * e; dx += rng.uniform(-j, j); dy += rng.uniform(-j, j)
            if nm == 'turn': q = ss(CRACKS[3], OUT_, t); k += .10 * q; dy -= 14 * q; w = min([abs(t - c - .05) for c in CRACKS]); j = 7 * max(0, 1 - w / .12); dx += rng.uniform(-j, j); dy += rng.uniform(-j, j)
            if nm == 'paper2' and t >= SLAM: q = np.exp(-(t - SLAM) * 6); k += .28 * q + .10 * (t - SLAM); dx += rng.uniform(-30, 30) * q + 70 * ss(0, .5, t - SLAM); dy += rng.uniform(-24, 24) * q
            if nm == 'inside' and t >= BITE: q = t - BITE; k += .34 * ss(0, .22, q); j = 34; dx += rng.uniform(-j, j); dy += rng.uniform(-j, j)
            if nm == 'closet': k += .05 * ss(0, d, u)
            if nm == 'last': k += .04 * ss(HERS - .6, LOFF, t)
            if nm in ('g1', 'g2', 'g3'): dx += rng.uniform(-4, 4); dy += rng.uniform(-4, 4); cold = .2
            if nm in ('randy', 'paper', 'eye', 'scatter'): cold = .45
            if nm == 'lisa': f = f * np.array([.90, .99, 1.10], np.float32); y_ = f.mean(2, keepdims=True); f = y_ + (f - y_) * .80          # a softer, less orange lamp on her face
            f = warp(f, k, dx, dy)
            if 'whip' in o: f = whip(f, u)
            if nm == 'eye': f = lids(f, L(0, 1.4, ss(.02, .42, u)), 905, 400)
            f = grade(f, o.get('lift', LIFT.get(nm, 1.)), n, cold)
            if 'tally' in o: f = tally(f, o['tally'], u - (.56 if nm == 'c1' else .06))
            if hit and e > .03: f = shift(f, 20 * e)
            if hit and u < .10: f = f * (1 + 1.3 * hit * (1 - u / .10)) + np.array([54, 10, 6], np.float32) * hit * (1 - u / .10)
            if nm == 'inside' and t >= BITE: f = shift(f, 16); f = f * (1 + .8 * np.exp(-(t - BITE) * 12))
            if nm == 'paper2' and 0 <= t - SLAM < .12: f = shift(f, 24)
        elif nm == 'moon':
            q = ss(0, 4.3, u); eye = ss(2.7, 3.9, u); f = moon(t, L(196, EYE0[2], q ** 1.3), L(1010, EYE0[0], q), L(372, EYE0[1], q), eye, ss(0, 1.5, u), 1 + 1.6 * q ** 2); f = lids(f, 1.5 if t < WINK - .02 else L(1.4, 0, ss(WINK, WINK + .16, t)) if t < WINK + .28 else 0, EYE0[0], EYE0[1]); f = grade(f, 1.05, n, .7)
            if WINK + .16 < t < WINK + .30: f = f * 0
            if t >= WINK + .30: f = f * 0
        elif nm == 'title':
            q = ss(0, d, u); f = moon(t + 40, L(300, 318, q), 960, 400, .0, ss(0, .5, u), 2.2); f = f * (1 - .36 * ss(.3, .7, u)); f = lids(f, 1.5 if t < SHUT else L(1.4, 0, ss(SHUT, SHUT + .22, t)), 960, 402); f = grade(f, 1., n, .7); w = u - .45
            if w >= 0 and t < SHUT + .22:
                z = [1, .2, 1, 1, .35, 1][int(w * 15) % 6] if w < .4 else 1; jx, jy = (int(rng.integers(-12, 13)), int(rng.integers(-6, 7))) if w < .3 else (0, 0); x0, y0 = (W - NAME.shape[1]) // 2 + jx, 190 + jy; al = NAME[..., 3:] / 255 * z * (1 - ss(SHUT + .05, SHUT + .2, t)); s = f[y0:y0 + NAME.shape[0], x0:x0 + NAME.shape[1]]; s[:] = s * (1 - al) + NAME[..., :3] * al * (1 + 1.2 * np.exp(-w * 9))
        elif nm == 'card': f = HOLD[int(t * 9) % 4] * (1 - .9 * np.exp(-u * 16)) * ss(0, .25, v); f = warp(f, 1 + .03 * u)
        elif 'word' in o: f = WORD[o['word'], int(u * 10) % 2]; f = warp(f, 1.03 + .07 * u + .06 * np.exp(-u * 20), rng.uniform(-5, 5), rng.uniform(-5, 5)); f = grade(f * .93, 1., n, 0)
        else: f = np.zeros((PH, W, 3), np.float32)
        if n < round(a0 * FPS) or n >= round(a1 * FPS): continue
        F = np.zeros((H, W, 3), np.float32); F[BAR:BAR + PH] = f
        for p, q, c in subt:
            if p <= t <= q: F = lay(F, c, min(1, (t - p) / .1) * min(1, (q - t) / .1))
        if nm == 'title': F = lay(F, TAG, ss(1.0, 1.4, u) * ss(0, .3, v)); F = lay(F, CREDIT, ss(1.2, 1.6, u) * ss(0, .3, v))
        F = np.clip(F, 0, 255).astype(np.uint8)
        if LOOK: F = cv2.resize(F, (640, 360), interpolation=cv2.INTER_AREA); cv2.putText(F, f'{nm} {t:.2f}', (8, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); SHEET.append(F)
        else: enc.stdin.write(F.tobytes())
    if src: src.stdout.close(); src.kill()
    if short: print('ran out of film:', nm, short, 'pictures')
if LOOK: SHEET += [np.zeros((360, 640, 3), np.uint8)] * (-len(SHEET) % 4); Image.fromarray(np.vstack([np.hstack(SHEET[i:i + 4]) for i in range(0, len(SHEET), 4)])).save(D / f'_look_{part}.png')
else: enc.stdin.close(); enc.wait()
print('wrote', part)
