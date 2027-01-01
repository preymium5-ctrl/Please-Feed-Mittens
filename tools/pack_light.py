"""Turns the baked light into the pictures the game loads (art/house/out/light/<floor><sheet>.jpg). Stored as the square root of brightness / 3."""
import sys, json, numpy as np
from pathlib import Path
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, median_filter as mf
ROOT = Path(__file__).parent.parent; TOP = 3.
def one(a):
    f, s, k = a; x = np.load(ROOT/f'art/house/lm{f}{s}.npy', mmap_mode='r')[..., k].astype('f4'); full = x > 1e-7
    y = np.sqrt(np.maximum(x, 0)); m = mf(y, 3); y = np.where(np.abs(y-m) > .10*m+.01, m, y); out = np.zeros_like(y); wt = out.copy()   # drop sparkles, then smooth flat areas while keeping shadow edges
    pad = np.pad(y, 2, mode='edge'); ok = np.pad(full, 2)
    for dy in range(-2, 3):
        for dx in range(-2, 3): q = pad[2+dy:2+dy+y.shape[0], 2+dx:2+dx+y.shape[1]]; o = ok[2+dy:2+dy+y.shape[0], 2+dx:2+dx+y.shape[1]]; w = np.exp(-(dx*dx+dy*dy)/4.)*np.exp(-((q-y)/(.09*y+.012))**2)*o; out += w*q; wt += w
    return a, (np.clip(np.where(wt > 0, out/np.maximum(wt, 1e-6), y)/np.sqrt(TOP), 0, 1)*255+np.random.default_rng(1).random(y.shape)).clip(0, 255).astype('u1')
if __name__ == '__main__':
    (ROOT/'art/house/out/light').mkdir(exist_ok=True); sheets = [(f, s) for f in (0, 1) for s in (0, 1, 2) if (ROOT/f'art/house/lm{f}{s}.npy').exists()]; res = {}
    with Pool(4) as p: res = dict(p.imap_unordered(one, [(f, s, k) for f, s in sheets for k in range(3)]))
    for f, s in sheets: fn = ROOT/f'art/house/out/light/{f}{s}.jpg'; Image.fromarray(np.stack([res[f, s, k] for k in range(3)], -1)).save(fn, quality=93, subsampling=0); print(fn.name, round(fn.stat().st_size/1e6, 1), 'MB')
