"""The picture Facebook, Messenger and others show when somebody shares the game's address: her head turned round, hell open behind her, six pairs of eyes in the dark, the game's logo, the tag line.
python tools/share_picture.py -> public/share.jpg (1200 x 630)          needs art/trailer/shots (not in the public repo); the still is filmed with await still_('poster', 1.2, true, 64), see tests/trailer.js
Facebook keeps a picture by its address: after a change, raise the number in og:image (share.jpg?v=2) in index.html."""
import cv2, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = Path(__file__).resolve().parents[1]; W, H = 1200, 630; SHOTS = ROOT / 'art/trailer/shots'
x = Image.open(SHOTS / 'poster.png').convert('RGB'); w = x.width; h = round(w * H / W); im = np.asarray(x.crop((0, 6, w, 6 + h)).resize((W, H), Image.LANCZOS))
m = np.zeros((H, W), np.uint8); m[0:16, 926:964] = 255; m[274:292, 922:968] = 255; im = cv2.inpaint(im.copy(), m, 4, cv2.INPAINT_TELEA).astype(float) / 255          # two ends of thorns that stick out from behind her
im = im ** .88 * 1.08; X, Y = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, 1, H)); s = lambda a, b, v: (lambda k: k * k * (3 - 2 * k))(np.clip((v - a) / (b - a), 0, 1))
im *= (1 - .80 * s(.62, .30, X) * s(.42, .86, Y))[:, :, None] * (1 - .35 * s(.10, .0, X))[:, :, None] * (1 - .42 * s(.45, 1., Y) * s(.30, .45, X) * s(.80, .66, X))[:, :, None]
# the six: nothing of them is seen but their eyes. x, y, size, how the head is held, how bright
Z = 4; eyes = np.zeros((H, W, 3))
for ex, ey, r, a, k in [(1046, 46, 7.5, -8, .55), (1142, 92, 10, 6, .80), (1094, 226, 12.5, -5, 1.0), (1168, 318, 8, 12, .60), (1098, 420, 10.5, 4, .85), (1160, 536, 9, -10, .65)]:
    n = int(r * 9); t = Image.new('L', (2 * n * Z, 2 * n * Z)); d = ImageDraw.Draw(t); u = np.linspace(-1, 1, 41)
    for m in (-1, 1):
        cx, cy = n * Z + m * r * 1.62 * Z, n * Z; up = .78 * (1 - np.abs(u) ** 2.1); lo = .62 * (1 - np.abs(u) ** 1.7); slant = -.20 * m * u
        d.polygon([(cx + q * r * Z, cy + (-p + e) * r * Z) for q, p, e in zip(u, up, slant)] + [(cx + q * r * Z, cy + (p + e) * r * Z) for q, p, e in zip(u[::-1], lo[::-1], slant[::-1])], fill=255); d.ellipse([cx - .13 * r * Z, cy - .66 * r * Z, cx + .13 * r * Z, cy + .60 * r * Z], fill=0)
    v = np.linspace(-n / r, n / r, 2 * n * Z)[:, None]; t = Image.fromarray((np.asarray(t) * np.clip(.50 + .62 * s(-.75, .15, v), 0, 1)).astype(np.uint8))          # the upper lid throws a shadow
    t = t.rotate(a, Image.BICUBIC).resize((2 * n, 2 * n), Image.LANCZOS); core = np.asarray(t.filter(ImageFilter.GaussianBlur(.75 + r * .035))).astype(float) / 255; halo = np.asarray(t.filter(ImageFilter.GaussianBlur(r * 1.1))).astype(float) / 255
    lit = (core[:, :, None] * np.array([.92, .80, .30]) + halo[:, :, None] * np.array([.80, .42, .08]) * .50) * k * .88; y0, x0 = ey - n, ex - n; y1, x1 = max(0, y0), max(0, x0); y2, x2 = min(H, y0 + 2 * n), min(W, x0 + 2 * n); eyes[y1:y2, x1:x2] = np.maximum(eyes[y1:y2, x1:x2], lit[y1 - y0:y2 - y0, x1 - x0:x2 - x0])
im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(eyes, 0, 1)); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
logo = Image.open(SHOTS / 'logo.png'); logo = logo.crop(logo.getbbox()); k = 520 / logo.width; logo = logo.resize((520, round(logo.height * k)), Image.LANCZOS); px, py = 48, H - 62 - 40 - logo.height
sh = Image.new('RGBA', (W, H)); sh.paste((0, 0, 0, 255), (px, py), logo.split()[3]); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(logo, (px, py))
d = ImageDraw.Draw(im); d.text((px + 8, H - 48), 'Six cats. You count seven.', font=ImageFont.truetype('C:/Windows/Fonts/pala.ttf', 36), fill=(238, 230, 212), anchor='ls')
im.convert('RGB').save(ROOT / 'public/share.jpg', quality=88, optimize=True, progressive=True); print((ROOT / 'public/share.jpg').stat().st_size // 1000, 'kB')
