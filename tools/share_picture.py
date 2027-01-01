"""The picture Facebook, Messenger and others show when somebody shares the game's address: her head turned round, the game's logo, the tag line.
python tools/share_picture.py [second of the shot] -> public/share.jpg (1200 x 630)          needs art/trailer/shots (not in the public repo)"""
import sys, cv2, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = Path(__file__).resolve().parents[1]; W, H = 1200, 630; t = float(sys.argv[1]) if len(sys.argv) > 1 else 4.4
c = cv2.VideoCapture(str(ROOT / 'art/trailer/shots/turn.mp4')); c.set(1, int(t * 30)); ok, x = c.read(); assert ok; x = x[:, :, ::-1]
x0, y0, w = 0, 78, 1560; h = round(w * H / W); im = np.asarray(Image.fromarray(x[y0:y0 + h, x0:x0 + w].copy()).resize((W, H), Image.LANCZOS)).astype(float) / 255
im = im ** .90 * 1.06; X, Y = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, 1, H)); s = lambda a, b, v: (lambda k: k * k * (3 - 2 * k))(np.clip((v - a) / (b - a), 0, 1))
im *= (1 - .78 * s(.55, .05, X) * s(.25, .80, Y))[:, :, None] * (1 - .45 * s(.80, 1.02, X))[:, :, None]; im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
logo = Image.open(ROOT / 'art/trailer/shots/logo.png'); logo = logo.crop(logo.getbbox()); k = 520 / logo.width; logo = logo.resize((520, round(logo.height * k)), Image.LANCZOS); px, py = 48, H - 62 - 40 - logo.height
sh = Image.new('RGBA', (W, H)); sh.paste((0, 0, 0, 255), (px, py), logo.split()[3]); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(logo, (px, py))
d = ImageDraw.Draw(im); d.text((px + 8, H - 48), 'Six cats. You count seven.', font=ImageFont.truetype('C:/Windows/Fonts/pala.ttf', 36), fill=(238, 230, 212), anchor='ls')
im.convert('RGB').save(ROOT / 'public/share.jpg', quality=88, optimize=True, progressive=True); print((ROOT / 'public/share.jpg').stat().st_size // 1000, 'kB')
