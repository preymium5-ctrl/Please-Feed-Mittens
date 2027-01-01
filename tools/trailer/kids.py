"""The trailer's voices, all recorded with ElevenLabs (Eleven v4, Filipino): four children chanting "Tagu-taguan", the family's numbers, and her.
python tools/trailer/kids.py -> art/trailer/narration/<id>.wav (48 kHz stereo) + lengths.json          raw recordings: tools/eleven/raw/kids and tools/eleven/raw/count
One child begins, alone and close. The others join from further off, never quite together; they whisper behind you; then the whole group sinks like a dying tape,
falls silent, and a single child whispers the last line while something very large says it with them.   (The version before, with Microsoft's voice: art/old/trailer_voice_microsoft)"""
import json, subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from scipy.signal import butter, sosfiltfilt, fftconvolve
ROOT = Path(__file__).resolve().parents[2]; RAW = ROOT / 'tools/eleven/raw'; OUT = ROOT / 'art/trailer/narration'; SR = 48000
KID = dict(munni='munni_b', gudiya='gudiya2', piku='piku1', kavya='kavya1')
# where each child sings: lines 1+2, 3+4, 5+6, then the whispers of 1+2, 3+4, 6, and a giggle (seconds in the recording)
AT = dict(munni=((.18, 4.05), (5.45, 8.86), (9.90, 13.88), (14.86, 17.74), (18.58, 21.26), (21.92, 23.34), (23.87, 24.75)), gudiya=((.22, 4.19), (5.60, 8.94), (10.05, 13.72), (14.68, 17.39), (18.11, 20.52), (21.14, 22.49), (23.00, 24.17)),
    piku=((.22, 4.14), (6.01, 9.42), (10.63, 14.63), (15.72, 18.62), (19.69, 22.13), (23.23, 24.58), (25.19, 26.30)), kavya=((.12, 3.93), (5.64, 8.73), (9.81, 13.52), (14.55, 17.47), (18.39, 20.84), (21.49, 22.92), (23.47, 24.32)))
SIZE = dict(munni=1.04, gudiya=1.13, piku=1.16, kavya=1.11)                       # all of them pulled to about six years old
LAST = (1.50, 1.86, 1.36, 1.50, 1.48, 1.36)                                       # how long each line may take: the subtitles are already in the picture
# ---- spoken: recording, from, to, size, her throat underneath, room, how long it may last
SAY = dict(isa=('kids/piku1', 26.97, 28.10, 1.14, .0, .24, .80), dalawa=('kids/piku1', 28.97, 29.90, 1.12, .22, .28, .78), tatlo=('count/ronnie2', .03, 1.14, 1., .35, .26, .80), apat=('count/roberto2', .34, 1.45, 1., .40, .26, .76), lima=('count/michael2', .20, 1.02, 1., .42, .26, .72), anim=('count/tesia2', .08, .95, 1., .45, .26, .80),
    pito=('count/lisa2', .51, 1.22, 1., .5, .26, .62), walo=('count/her2', .23, 1.34, .90, .6, .26, .88), siyam=('count/her2', 2.68, 3.66, .88, .65, .26, 1.05), sampu=('count/her2', 4.98, 6.52, .84, .75, .26, 1.34), nandiyan=('count/her2', 7.76, 9.17, .91, .6, .22, 1.16), huli=('count/her2', 10.07, 11.17, .92, .55, .05, .98),
    taya=('kids/gudiya2', 28.17, 29.99, 1.10, .0, .13, 1.58), hinga=('count/lisa2', 2.52, 4.23, 1., .0, .10, 1.74))
def flt(x, a, b, o=2): return sosfiltfilt(butter(o, b, 'low', fs=SR, output='sos') if a is None else butter(o, a, 'high', fs=SR, output='sos') if b is None else butter(o, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def rms(x): a = np.abs(x); return np.sqrt((x[a > .05 * a.max()] ** 2).mean())
def pipe(x, af): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-'], input=x.astype('<f4').tobytes(), capture_output=True, check=True).stdout, '<f4').astype(float)
@lru_cache(None)
def hear(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(RAW / f'{f}.mp3'), '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
def env(x, n=960): return np.convolve(np.abs(x), np.ones(n) / n, 'same')
def trim(x, q=.045): e = env(x); i = np.nonzero(e > q * e.max())[0]; x = x[max(0, i[0] - 380):i[-1] + 1700].copy(); x[:200] *= np.linspace(0, 1, 200); x[-900:] *= np.linspace(1, 0, 900); return x
def resize(x, k): n = int(len(x) / k); return np.interp(np.arange(n) * k, np.arange(len(x)), flt(x, None, 20000 / k) if k > 1 else x)                     # a smaller (k > 1) or larger body
def fit(x, sec, most=1.34, pitch=1.):                                             # not longer than this; the pitch stays (or moves by 'pitch')
    k = min(most, max(1., len(x) / SR / sec)) if sec else 1.; return x if k < 1.01 and pitch == 1 else pipe(np.concatenate([x, np.zeros(2400)]), f'rubberband=tempo={k:.4f}:pitch={pitch:.4f}:transients=crisp:pitchq=quality')
def compress(x, k=.5): b = 96; p = np.sqrt(np.add.reduceat(x * x, np.arange(0, len(x), b)) / b); o = np.zeros_like(p); s = 0.; [(o.__setitem__(i, s := v + (s - v) * (.7 if v > s else .985))) for i, v in enumerate(p)]; e = np.interp(np.arange(len(x)), np.arange(len(o)) * b, o); t = rms(x); return x * np.minimum(1.6, (t / (e + .05 * t)) ** k)
def space(x, sec, wet, lo=250, hi=5200, seed=1, pre=.02): r = np.random.default_rng(seed); n = int(sec * SR); ir = np.stack([flt(r.standard_normal(n), lo, hi) for _ in (0, 1)], 1) * np.exp(-np.arange(n) / SR * 6.9 / sec)[:, None]; ir[:int(pre * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); d = np.concatenate([x, np.zeros((n,) + x.shape[1:])]); d2 = d if d.ndim == 2 else np.repeat(d[:, None], 2, 1); return d2 + wet * np.stack([fftconvolve(d2[:, c], ir[:, c])[:len(d2)] for c in (0, 1)], 1)
def beast(x, k, seed=3):                                                          # she has learned their voices, but not how a throat works
    if not k: return x
    r = np.random.default_rng(seed); n = len(x); t = np.arange(n) / SR; w = 1 + .03 * k * np.interp(t, np.linspace(0, t[-1], 9), r.standard_normal(9)); ph = np.cumsum(w); y = np.interp(ph / ph[-1] * (n - 1), np.arange(n), x); lo = np.pad(resize(y, .80), (0, 0))[:n]; lo2 = resize(y, .62)[:n]; e = env(x, 1400); rat = np.maximum(0, np.sin(2 * np.pi * np.cumsum(27 + 6 * np.interp(t, np.linspace(0, t[-1], 14), r.standard_normal(14))) / SR)) ** 9; air = flt(r.standard_normal(n), 700, 6000)
    return y * (1 - .30 * k) + .55 * k * lo + .42 * k * lo2 + k * e * (rat * 1.5 * flt(r.standard_normal(n), 120, 1500) * 2 + air * .55)
def tape(x, a, b): r = np.interp(np.linspace(0, 1, len(x)), (0, .25, 1), (a, a, b)); n = int(len(x) / r.mean()); return np.interp(np.cumsum(np.interp(np.linspace(0, 1, n), (0, .25, 1), (a, a, b))), np.arange(len(x)), x, right=0)       # the machine that plays them is dying
def pan(y, p, far=0.):                                                            # where a child stands: -1 left .. 1 right; the far ear hears it a little later and duller
    d = int(abs(p) * 30); near, off = y, np.concatenate([np.zeros(d), flt(y, None, 20000 - 15500 * abs(p))])[:len(y)] * (1 - .72 * abs(p)); return np.stack([near, off] if p < 0 else [off, near], 1) * (1 - .5 * far)
def halves(x):                                                                    # the breath between the two lines
    e = env(x, 1200); q = e < .055 * e.max(); a, b = int(.28 * len(x)), int(.66 * len(x)); best = (0, int(e[a:b].argmin()) + a); i = a
    while i < b:
        if q[i]:
            j = i
            while j < b and q[j]: j += 1
            best = max(best, (j - i, (i + j) // 2)); i = j
        i += 1
    return x[:best[1]], x[best[1]:], best[0] / SR
@lru_cache(None)
def line(k, n):                                                                   # one child, one line (1..6), at its size and no longer than the line may be
    p = (n - 1) // 2; a, b = AT[k][p]; h = halves(hear('kids/' + KID[k])[int(a * SR):int(b * SR)]); return compress(flt(fit(resize(trim(h[(n - 1) % 2]), SIZE[k]), LAST[n - 1]), 150, None), .35)
@lru_cache(None)
def breath(k, n): p = {1: 3, 2: 3, 3: 4, 4: 4, 6: 5}[n]; a, b = AT[k][p]; x = hear('kids/' + KID[k])[int(a * SR):int(b * SR)]; x = x if n == 6 else halves(x)[(n - 1) % 2]; return compress(flt(resize(trim(x), 1.06), 220, None), .5)
def together(parts):                                                              # (sound, seconds late, loudness, place, how far)
    n = max(int(s * SR) + len(y) for y, s, *_ in parts) + 2400; o = np.zeros((n, 2))
    for y, s, g, p, far in parts:
        z = flt(y, None, 20000 - 15000 * far) if far else y; z = space(pan(z / rms(y) * g, p, far), .9 + 1.6 * far, .9 * far, seed=int(50 + 20 * p)) if far else pan(z / rms(y) * g, p); m = min(n, int(s * SR) + len(z)); o[int(s * SR):m] += z[:m - int(s * SR)]
    return o
def finish(i, x, wet, sec, level=.16): y = space(x, sec, wet); y *= level / rms(y[:int(len(x))].mean(1)); m = 200; y[:m] *= np.linspace(0, 1, m)[:, None]; y[-9600:] *= np.linspace(1, 0, 9600)[:, None]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', str(OUT / f'{i}.wav')], input=y.astype('<f4').tobytes(), check=True); return dict(len=round(len(x) / SR, 2))
def under(x, k=.8, pitch=.5): return compress(beast(fit(x, 0, pitch=pitch), k), .45)          # the same words out of something very large
# ---- the rhyme ----
def r1(): return finish('r1', together([(line('munni', 1), 0, 1., 0, 0)]), .13, 1.2)
def r2(): return finish('r2', together([(line('munni', 2), 0, 1., 0, 0), (line('gudiya', 2), .05, .34, -.75, .55), (line('kavya', 2), .09, .30, .8, .7)]), .18, 1.6)
def crowd(n): return [(line('munni', n), 0, .95, .12, 0), (line('gudiya', n), .035, .62, -.7, .30), (line('kavya', n), .06, .58, .72, .35), (line('piku', n), .02, .50, -.3, .55)]
def r3(): return finish('r3', together(crowd(3)), .17, 1.8)
def r4(): return finish('r4', together(crowd(4)), .20, 2.0)
def r5():
    c = [(tape(y, 1.0, .80), s, g, p, f) for y, s, g, p, f in crowd(5)]; low = under(line('munni', 5)); low = low * np.linspace(.15, 1, len(low)); return finish('r5', together(c + [(tape(low, 1., .80), .02, .80, 0, .12)]), .40, 2.6)
def r6(): w, v = breath('gudiya', 6), line('munni', 6); low = under(fit(v, len(w) / SR)); return finish('r6', together([(w, 0, 1., -.25, 0), (low, .03, .62, .1, .15)]), .16, 2.4)
# ---- around it ----
def w3(): return finish('w3', together([(breath('piku', 3), 0, 1., -1, 0), (breath('kavya', 3), .16, .5, -.8, .2)]), .05, .8)
def w4(): return finish('w4', together([(breath('gudiya', 4), 0, 1., 1, 0), (breath('munni', 4), .19, .5, .8, .2)]), .05, .8)
def giggle(k): a, b = AT[k][6]; return compress(flt(resize(trim(hear('kids/' + KID[k])[int(a * SR):int(b * SR)]), SIZE[k]), 200, None), .4)
def gig1(): return finish('gig1', together([(giggle('gudiya'), 0, 1., .9, .25), (giggle('kavya'), .22, .6, .5, .6)]), .35, 2.4)
def gig2(): return finish('gig2', together([(giggle('munni'), 0, 1., -.8, .5)]), .6, 2.6)                                     # somebody further down the hall
def gig3(): g = giggle('munni'); return finish('gig3', together([(tape(g, 1.05, .52), 0, 1., -.55, 0), (beast(tape(fit(g, 0, pitch=.5), 1., .6), .7), .12, .8, .3, .1)]), .22, 2.0)         # a child that turns into her while it laughs
def her(n): v = line('munni', n); return finish(f'r{n}her', together([(under(v, .85), 0, 1., 0, 0), (line('piku', n), .03, .34, -.7, .5), (line('kavya', n), .07, .34, .7, .5), (v, 0, .22, 0, .4)]), .30, 1.8)
def r1her(): return her(1)
def r2her(): return her(2)
# ---- the numbers, and her ----
def say(i):
    f, a, b, size, k, wet, sec = SAY[i]; x = fit(resize(trim(hear(f)[int(a * SR):int(b * SR)], .07), size), sec); x = np.concatenate([x / np.abs(x).max(), np.zeros(int(.12 * SR) if k > .5 else 0)]); x = compress(beast(x, k), .45)
    if f.startswith('kids'): x = flt(x, 180, None)
    if k >= .5: x = x + .5 * flt(x, None, 190)
    if i in ('isa', 'taya', 'dalawa'): x = together([(x, 0, 1., {'isa': -.1, 'taya': -.25}.get(i, .1), 0)])
    return finish(i, x, wet, 1.9 if k else 1.4)
if __name__ == '__main__':
    OUT.mkdir(exist_ok=True); J = OUT / 'lengths.json'; L = {}; G = globals(); jobs = sys.argv[1:] or ['r1', 'r2', 'r3', 'r4', 'r5', 'r6', 'w3', 'w4', 'gig1', 'gig2', 'gig3', 'r1her', 'r2her', *SAY]
    for k in KID: print(k, 'breath between the lines:', [round(halves(hear('kids/' + KID[k])[int(a * SR):int(b * SR)])[2], 2) for a, b in AT[k][:5]], 'lines:', [round(len(line(k, n)) / SR, 2) for n in range(1, 7)])
    with ThreadPoolExecutor(5) as ex: L = dict(zip(jobs, ex.map(lambda i: say(i) if i in SAY else G[i](), jobs)))
    print({k: v['len'] for k, v in L.items()}); J.write_text(json.dumps({**(json.loads(J.read_text()) if sys.argv[1:] and J.exists() else {}), **L}))
