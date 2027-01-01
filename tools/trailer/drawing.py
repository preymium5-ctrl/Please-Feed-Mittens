"""Randy's crayon drawing, in three states: with his playmate, after she has left the paper, and with you on it.   python tools/trailer/drawing.py -> art/trailer/drawing{1,2,3}.png
Wax strokes: every line is laid over the tooth of the paper, so the grain shows through and pressing harder fills it in."""
import numpy as np, cv2
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parents[2] / 'art/trailer'; W, H = 2048, 1400; S = 1; rng = np.random.default_rng(12)
def noise(sig, seed, amp=1.): r = np.random.default_rng(seed); n = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), sig); return amp * n / n.std()
TOOTH = .62 * noise(1.1, 1) + .38 * noise(2.6, 2)
def paper():
    b = np.ones((H, W, 3), np.float32) * np.array([226, 216, 192], np.float32); b += (noise(1.0, 3, 2.2) + noise(60, 4, 5.))[..., None]; yy, xx = np.mgrid[0:H, 0:W]; e = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / 170.; b *= (1 - .16 * np.exp(-e * 2.2))[..., None]
    for x, s in ((W * .5, 1), (W * .252, -1), (W * .748, -1)): d = xx - x - 2 * np.sin(yy / 90.); b += (s * 9 * np.exp(-(d / 5.) ** 2) - 7 * np.exp(-((d - 7 * s) / 9.) ** 2))[..., None]          # folded, and kept in a pocket
    d = yy - H * .5 - 2 * np.sin(xx / 120.); b += (-8 * np.exp(-(d / 5.) ** 2) + 6 * np.exp(-((d - 8) / 9.) ** 2))[..., None]; return np.clip(b, 0, 255)
class Sheet:
    def __init__(s, seed=12): s.im = paper(); s.r = np.random.default_rng(seed)
    def wax(s, pts, w, col, press=.62, wob=2.2, al=.93):
        pts = np.asarray(pts, float); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; n = max(3, int(seg[-1] / 7)); u = np.linspace(0, seg[-1], n); q = np.stack([np.interp(u, seg, pts[:, k]) for k in (0, 1)], 1); k = np.ones(7) / 7
        j = np.stack([np.convolve(s.r.normal(0, wob * 2.4, n + 6), k, 'valid') for _ in (0, 1)], 1); q = q + j; pr = np.convolve(s.r.normal(0, .5, n + 6), k, 'valid')
        x0, y0 = np.maximum(0, q.min(0).astype(int) - int(w) - 4); x1, y1 = np.minimum([W, H], q.max(0).astype(int) + int(w) + 4)
        if x1 <= x0 or y1 <= y0: return
        m = np.zeros((y1 - y0, x1 - x0), np.float32); o = np.array([x0, y0])
        for i in range(n - 1): cv2.line(m, tuple((((q[i] - o) * 8).astype(int)).tolist()), tuple((((q[i + 1] - o) * 8).astype(int)).tolist()), float(np.clip(.82 + pr[i] * .55, .45, 1)), max(1, int(w * (1 + .18 * pr[i]))), cv2.LINE_AA, 3)
        m = cv2.GaussianBlur(m, (0, 0), max(.7, w * .10)); t = TOOTH[y0:y1, x0:x1]; a = np.clip((m * (press * 3.4) - 1.25 + t * .62) * 1.9, 0, 1) * np.minimum(1, m * 2.2) * al; c = np.array(col, np.float32); p = s.im[y0:y1, x0:x1]; s.im[y0:y1, x0:x1] = p * (1 - a[..., None]) + (c * (.86 + .14 * np.clip(t, -1, 1))[..., None]) * a[..., None]
    def hatch(s, box, col, w=13, ang=.9, gap=15, press=.5, inside=None):          # filled in the way a child does: back and forth, over the edge
        x0, y0, x1, y1 = box; c, d = np.cos(ang), np.sin(ang); L = np.hypot(x1 - x0, y1 - y0) / 2 + 20; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; pts = []; flip = 1
        for k in np.arange(-L, L, gap):
            a = np.array([cx - d * k - c * L, cy + c * k - d * L]); b = np.array([cx - d * k + c * L, cy + c * k + d * L]); t = np.linspace(0, 1, 90)[:, None]; l = a + (b - a) * t; ok = (l[:, 0] > x0) & (l[:, 0] < x1) & (l[:, 1] > y0) & (l[:, 1] < y1)
            if inside is not None: ok &= np.array([inside(*q) for q in l])
            l = l[ok]
            if len(l) > 1: l = np.stack([l[0], l[-1]]) + s.r.normal(0, 5, (2, 2)); pts += list(l[::flip]); flip *= -1
        if len(pts) > 1: s.wax(pts, w, col, press, 1.5)
    def ring(s, cx, cy, rx, ry, w, col, press=.66, a0=-1.9, turns=1.08): t = np.linspace(a0, a0 + 2 * np.pi * turns, 50); g = np.linspace(0, .04, 50) * s.r.choice([-1, 1]); s.wax(np.stack([cx + rx * (1 + g) * np.cos(t), cy + ry * (1 + g) * np.sin(t)], 1), w, col, press)
    def text(s, x, y, tx, size, col, tilt=0., w=None):
        f = ImageFont.truetype('C:/Windows/Fonts/Inkfree.ttf', size); im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); q = x
        for ch in tx: d.text((q, y + s.r.normal(0, size * .045) + (q - x) * tilt), ch, font=f, fill=255, stroke_width=max(1, int(size * (w or .045)))); q += f.getlength(ch) * s.r.uniform(.98, 1.08)
        m = np.asarray(im).astype(np.float32) / 255; a = np.clip((m * 2.5 - 1.15 + TOOTH * .6) * 1.9, 0, 1) * m; s.im = s.im * (1 - a[..., None]) + np.array(col, np.float32) * a[..., None]; return q
    def save(s, n): Image.fromarray(np.clip(s.im, 0, 255).astype(np.uint8)).save(OUT / n)
K, RED, BLUE, GRN, YEL, BRN, ORG, SKIN, PINK, GREY, TEAL = (34, 30, 32), (196, 38, 32), (42, 70, 150), (58, 128, 62), (226, 178, 36), (112, 70, 40), (216, 116, 36), (222, 168, 124), (222, 120, 140), (128, 126, 124), (44, 140, 128)
def person(s, x, y, h, shirt, legs, hair, name, extra=None, smile=True, at=0):
    r = h * .115; cy = y - h + r; body = y - h + 2 * r; hip = y - h * .36
    s.hatch((x - r * .8, cy - r * .7, x + r * .8, cy + r * .9), SKIN, 11, .7, 12, .42); s.ring(x, cy, r, r, 7, K)
    for q in (-.36, .36): s.ring(x + r * q, cy - r * .1, 3, 4, 6, K, .9)
    s.wax([(x - r * .45, cy + r * .38), (x, cy + r * (.62 if smile else .34)), (x + r * .45, cy + r * .38)], 5, RED if smile else K)
    s.hatch((x - h * .11, body, x + h * .11, hip), shirt, 14, 1.2, 13, .62); s.wax([(x - h * .11, body + 4), (x + h * .11, body), (x + h * .12, hip), (x - h * .12, hip + 3), (x - h * .11, body)], 7, K)
    for q in (-1, 1): s.wax([(x + q * h * .11, body + 12), (x + q * h * .23, body + h * .13), (x + q * h * .27, body + h * .24)], 8, K); s.wax([(x + q * h * .05, hip), (x + q * h * .07, y)], 15, legs); s.wax([(x + q * h * .07, y), (x + q * h * .13, y + 3)], 10, K)
    hair(s, x, cy, r); 
    if extra: extra(s, x, cy, r, body, hip)
    f = ImageFont.truetype('C:/Windows/Fonts/Inkfree.ttf', 52); s.text(x - f.getlength(name) / 2 + at, y + 22, name, 52, BLUE)
short = lambda s, x, c, r: s.hatch((x - r, c - r * 1.15, x + r, c - r * .45), K, 11, .2, 9, .7); long_ = lambda s, x, c, r: (short(s, x, c, r), [s.wax([(x + q * r, c - r * .6), (x + q * r * 1.2, c + r * .6), (x + q * r * 1.1, c + r * 1.5)], 13, K) for q in (-1, 1)]); bald = lambda s, x, c, r: [s.hatch((x + q * r - 14, c - r * .5, x + q * r + 14, c + r * .2), K, 8, 1.3, 7, .6) for q in (-1, 1)]; tail = lambda s, x, c, r: (short(s, x, c, r), s.wax([(x + r * .8, c - r * .5), (x + r * 1.7, c), (x + r * 1.6, c + r)], 14, K))
def cat(s, x, y, k, col, seated=True):
    s.hatch((x - 40 * k, y - 66 * k, x + 40 * k, y), col, 12, .9, 11, .6); s.ring(x, y - 34 * k, 42 * k, 34 * k, 6, K); s.hatch((x - 22 * k, y - 104 * k, x + 22 * k, y - 66 * k), col, 11, .4, 10, .6); s.ring(x, y - 86 * k, 26 * k, 23 * k, 6, K)
    for q in (-1, 1): s.wax([(x + q * 24 * k, y - 98 * k), (x + q * 20 * k, y - 126 * k), (x + q * 6 * k, y - 108 * k)], 7, K); s.ring(x + q * 9 * k, y - 89 * k, 2, 3, 5, K, .9); s.wax([(x + q * 8 * k, y - 78 * k), (x + q * 40 * k, y - 82 * k)], 3, K, .55)
    s.wax([(x + 40 * k, y - 16 * k), (x + 74 * k, y - 30 * k), (x + 66 * k, y - 68 * k)], 9, K)
def tree(s, x, y):
    for q in (-34, -14, 8, 30): s.wax([(x + q, y), (x + q * .7 + 6, y - 260), (x + q * 1.5, y - 520), (x + q * 3, y - 700)], 21, BRN, .6, 4)
    for i in range(7): a = s.r.uniform(-.9, .9); s.wax([(x + a * 60, y - 560), (x + a * 170, y - 720 + abs(a) * 120), (x + a * 230, y - 640 + s.r.uniform(-60, 200))], 9, BRN, .55, 4)
    for i in range(16): cx, cy = x + s.r.normal(0, 125), y - 760 + s.r.normal(0, 62); s.hatch((cx - 62, cy - 42, cx + 62, cy + 42), GRN if i % 3 else (34, 92, 48), 15, s.r.uniform(0, 3), 15, .5)
def tall(s, x, y, h, arms, eyes=False, seed=5, press=.80):        # far too tall for the paper, and gone over and over until the crayon broke
    r = np.random.default_rng(seed); o = s.r; s.r = r; 
    for i in range(16): d = r.normal(0, 17); s.wax([(x + d * .5 + 26 * np.sin(i), y), (x + d + 10, y - h * .34), (x + d * 1.5 - 8, y - h * .62), (x + d * 1.3 - 26, y - h * .84)], 20, K, press, 6)
    hx, hy = x - 46, y - h * .90
    for i in range(15): k = 1 - (i % 5) * .22; s.ring(hx + r.normal(0, 6), hy + r.normal(0, 6), (54 + r.normal(0, 8)) * k, (60 + r.normal(0, 8)) * k, 19, K, press)
    for q in (-1, 1): s.wax([(hx + q * 40, hy - 36), (hx + q * 46, hy - 128), (hx + q * 6, hy - 62)], 19, K, press)
    for a in arms: 
        for i in range(3): s.wax([(p[0] + r.normal(0, 6), p[1] + r.normal(0, 6)) for p in a], 15, K, press, 4)
        e = np.array(a[-1]); d = e - np.array(a[-2]); d = d / np.hypot(*d)
        for k in (-.75, -.28, .2, .7): c, t = np.cos(k), np.sin(k); v = np.array([d[0] * c - d[1] * t, d[0] * t + d[1] * c]); s.wax([e, e + v * 46, e + v * 80 + [0, 18]], 8, K, .8)
    for i in range(20): a = r.uniform(0, 6.28); b = np.array([x + r.normal(0, 30), y - h * r.uniform(.2, .8)]); s.wax([b, b + 62 * np.array([np.cos(a), np.sin(a)])], 6, K, .5)
    if eyes: [(s.ring(hx + q * 22, hy - 4, 9, 9, 13, (238, 232, 214), 1.), s.ring(hx + q * 22, hy - 4, 2, 2, 6, K, 1.)) for q in (-1, 1)]; s.wax([(hx - 34, hy + 34), (hx - 16, hy + 46), (hx, hy + 34), (hx + 16, hy + 46), (hx + 34, hy + 32)], 9, RED, .9)
    s.r = o
def scene(state):
    s = Sheet(); G = 1060
    s.hatch((40, G + 40, W - 40, G + 150), (96, 150, 74), 17, .15, 22, .42); s.wax([(30, G + 36), (W * .5, G + 26), (W - 30, G + 40)], 8, GRN)
    for i in range(7): s.ring(1180, 190, 76 - i * 12, 76 - i * 12, 15, YEL, .6)                       # the moon
    s.ring(1180, 190, 92, 92, 7, ORG)
    for x, y in ((960, 130), (1360, 120), (1420, 260), (820, 230), (240, 150)): [s.wax([(x - 16 * np.cos(a), y - 16 * np.sin(a)), (x + 16 * np.cos(a), y + 16 * np.sin(a))], 5, YEL, .7) for a in (0, 1.05, 2.1)]
    s.text(120, 60, 'PAMILYA KO', 118, RED, .03)
    person(s, 190, G, 470, (236, 232, 222), BRN, bald, 'PAPA', lambda s, x, c, r, b, h: s.wax([(x - 26, c + 16), (x, c + 10), (x + 26, c + 17)], 10, K)); person(s, 390, G, 440, RED, SKIN, long_, 'MAMA', lambda s, x, c, r, b, h: [s.ring(x + dx, b + dy, 5, 5, 7, (240, 232, 210), .9) for dx, dy in ((-22, 30), (18, 50), (-8, 88), (26, 104))])
    person(s, 590, G, 450, BLUE, BLUE, short, 'KUYA', lambda s, x, c, r, b, h: s.text(x - 30, b + 18, '18', 62, YEL)); person(s, 780, G, 400, (226, 214, 222), GREY, tail, 'ATE', lambda s, x, c, r, b, h: s.hatch((x - 22, b + 46, x + 22, b + 84), PINK, 9, .5, 8, .8)); person(s, 950, G, 320, RED, BRN, short, 'AKO', at=-14)
    person(s, 1120, G, 440, TEAL, BLUE, tail, 'ROBERTO', lambda s, x, c, r, b, h: (s.wax([(x + 104, b + 40), (x + 134, G)], 9, BRN), [s.wax([(x + 134, G - 12), (x + 134 + q, G + 16)], 7, GREY) for q in (-26, -12, 2, 16, 28)]), at=34)
    for i, (x, col) in enumerate(((120, (214, 210, 200)), (300, ORG), (480, GREY), (665, ORG), (845, BRN), (1030, K))): cat(s, x, 1318, .96, col)
    s.text(1120, 1242, 'mga pusa namin', 66, BLUE, -.02)
    tree(s, 1850, G + 16)
    if state == 1:
        tall(s, 1640, G + 10, 770, [[(1630, 520), (1720, 430), (1800, 372)], [(1640, 560), (1742, 520), (1806, 452)]]); cat_ = None
        s.text(1350, 1150, 'KALARO KO', 92, RED, -.06); s.wax([(1560, 1140), (1596, 1096), (1606, 1062)], 9, RED); s.wax([(1584, 1086), (1606, 1060), (1624, 1092)], 9, RED)
    else:                                                                                                                            # where she was the paper is rubbed thin, and there are marks on the tree
        y, x = np.mgrid[0:H, 0:W]; m = np.exp(-((x - 1630) / 95.) ** 2 - ((y - 700) / 330.) ** 4)[..., None]; s.im = s.im * (1 - .20 * m) + np.array([150, 144, 136]) * .20 * m
        for k in range(4): s.wax([(1800 + k * 26, 610 + k * 8), (1816 + k * 26, 700), (1806 + k * 26, 812 - k * 14)], 7, K, .8)
        if state == 2: s.text(1350, 1150, 'KALARO KO', 92, RED, -.06); s.wax([(1560, 1140), (1596, 1096), (1606, 1062)], 9, RED); s.wax([(1584, 1086), (1606, 1060), (1624, 1092)], 9, RED)
    if state == 3:                                                                                                                   # everybody has been found. There is one more person in the picture
        for x in (190, 390, 590, 780, 950, 1120):
            for i in range(3): s.wax([(x - 84 + s.r.normal(0, 9), G - 400), (x + 84 + s.r.normal(0, 9), G - 14)], 17, RED, .85, 5); s.wax([(x + 84 + s.r.normal(0, 9), G - 404), (x - 84 + s.r.normal(0, 9), G - 10)], 17, RED, .85, 5)
        tall(s, 1560, G + 16, 830, [[(1540, 520), (1400, 560), (1372, 742)], [(1580, 520), (1690, 640), (1592, 770)]], True, 9, .95)
        x0, c0 = 1462, G + 24; s.im[c0 - 420:c0 + 8, x0 - 66:x0 + 62] = s.im[c0 - 420:c0 + 8, x0 - 66:x0 + 62] * .25 + np.array([214, 203, 178]) * .75                     # he was there first: she is drawn round him
        person(s, x0, c0, 400, (96, 96, 104), (70, 70, 78), short, '', lambda s, x, c, r, b, h: (s.wax([(x - 14, b + 6), (x + 14, b + 6)], 13, (250, 246, 236), 1.), s.wax([(x, b + 44), (x, b + 108)], 11, YEL, 1.), s.wax([(x - 24, b + 66), (x + 24, b + 66)], 11, YEL, 1.)), False)
        q = s.text(1352, 1120, 'TAYA', 132, RED, -.04); s.wax([(1452, 1136), (1458, 1108), (1460, 1094)], 11, RED, .9)
    s.save(f'drawing{state}.png')
if __name__ == '__main__':                                   # each picture in its own process
    import subprocess, sys
    if len(sys.argv) > 1: scene(int(sys.argv[1])); sys.exit()
    P = [subprocess.Popen([sys.executable, __file__, str(k)]) for k in (1, 2, 3)]; assert not any(p.wait() for p in P)
    im = np.vstack([np.asarray(Image.open(OUT / f'drawing{k}.png').resize((1024, 700))) for k in (1, 3)]); Image.fromarray(im).save(OUT / '_look.png'); print('ok')
