"""Mixes the trailer's sound: the game's own effects as each shot logged them, the family's lines at the moment their mouths say them, the children's rhyme and the count from kids.py, and music written here (its tune is the rhyme's).   python tools/trailer/mix.py [levels]"""
import json, subprocess, sys, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0, str(Path(__file__).parent)); from plan import *
ROOT = Path(__file__).resolve().parents[2]; SR = 48000; N = int(LEN * SR); T = np.arange(N) / SR; rng = np.random.default_rng(7)
bus = {k: np.zeros((N + SR * 8, 2)) for k in ('music', 'sfx', 'vox', 'wet')}; cache = {}
def load(p):
    if p not in cache: cache[p] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
    return cache[p]
def put(b, t, x, g=1., pan=0., wet=0.):
    if x.ndim == 1: x = np.repeat(x[:, None], 2, 1)
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(bus[b]) - i] * g * np.array([min(1, 1 - pan * .8), min(1, 1 + pan * .8)]); bus[b][i:i + len(x)] += x
    if wet: bus['wet'][i:i + len(x)] += x * wet
def fades(x, a=.004, b=.03): n, m = max(1, int(a * SR)), max(1, int(b * SR)); x = x.copy(); n = min(n, len(x)); m = min(m, len(x)); s = (slice(None),) + (None,) * (x.ndim - 1); x[:n] *= np.linspace(0, 1, n)[s]; x[-m:] *= np.linspace(1, 0, m)[s]; return x
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def tt(d): return np.arange(int(round(d, 4) * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# ---- the game's own sounds ----
spoken = lambda i: f if (f := Path(__file__).parent / f'voice/{i}.ogg').exists() else ROOT / f'public/voice/{i}.ogg'      # lines the game has re-recorded since the trailer was filmed
t00 = time.time(); SAY = lines(); need = {ROOT / 'public/sounds/ir.ogg'} | {spoken(i) for _, i, *_u in SAY} | {NAR / f'{i}.wav' for _, i in TALE}
for _, q, *_r in CUT:
    f = ROOT / f'art/trailer/shots/{q}.json'
    if q and f.exists(): need |= {ROOT / f"public/sounds/{e.get('f') or e['hold']}.ogg" for e in json.loads(f.read_text())['ev'] if not (e.get('f') or e['hold']).startswith('v_')}
with ThreadPoolExecutor(6) as ex: list(ex.map(load, need))
ss_ = lambda x: (lambda k: k * k * (3 - 2 * k))(min(1, max(0, x)))
SKIP = ('chase', 'kulay', 'morning', 'musicbox', 'drone', 'relief', 'riser', 'stinger', 'heart', 'v_'); A_, G_ = T0, END; CH = (A_['side'], A_['hush'])
LOUD = dict(eye=.6, randy=.5, paper=.3, paper2=.5, lisa=.4, c1=.8, c2=.5, c3=.5, c4=.5, c5=.5, c6=1.3, f1=.9, turn=1.2, closet=1.35, inside=1.2, cross=.7, last=.4, g1=1.1, g2=1.1, g3=1.1)
for t0, shot, a, d, o in CUT:
    nm = o['name']; f = ROOT / f'art/trailer/shots/{shot}.json'
    if not shot or not f.exists(): continue
    J = json.loads(f.read_text()); R_ = o.get('rate', 1); tail = .02 if nm in ('turn', 'inside', 'g3', 'cross') else .10 if CH[0] <= t0 < CH[1] or nm[0] in 'cf' and nm[1:2].isdigit() else .30; loud = LOUD.get(nm, 1.)
    for e in J['ev']:
        name = e.get('f') or e['hold']
        if name.startswith(SKIP): continue
        s = load(ROOT / f'public/sounds/{name}.ogg')
        if 'hold' in e:
            k = np.array(e['k']); u = tt(d + tail); g = np.interp(u * R_ + a, k[:, 0], k[:, 1], left=0 if k[0, 0] > .05 else None); pan = float(np.median(k[:, 2])); x = np.tile(s, (int(len(u) / len(s)) + 2, 1))[int(a * SR) % len(s):][:len(u)] * g[:, None]; put('sfx', t0, fades(x, .06, max(.05, tail)), 1.5 * loud, pan, e['wet'] * .5)
        else:
            r = e.get('rate', 1) or 1; x = s if abs(r - 1) < .01 else np.stack([np.interp(np.arange(0, len(s) - 1, r), np.arange(len(s)), s[:, c]) for c in (0, 1)], 1); t = (e['t'] - a) / R_; end = min(len(x) / SR, e.get('dur', 99))
            if t >= d or t + end <= 0: continue
            if e.get('lp'): x = lp(x, e['lp'])
            i = int(max(0, -t) * SR); x = x[i:int(min(end, d + tail - t) * SR)]
            if len(x) > 200: put('sfx', t0 + max(0, t), fades(x, .004 if t >= 0 else .03, .06 if t + end <= d + tail else max(.02, tail)), loud * e['vol'] * (.35 + .65 * e['at'][0] ** .5), e['at'][1], e['wet'])
S = lambda n: load(ROOT / f'public/sounds/{n}.ogg')
def fx(t, n, g=1., dur=None, wet=0., pan=0., at=0., a=.003, b=.08): x = S(n)[int(at * SR):]; x = x[:int(dur * SR)] if dur else x; put('sfx', t, fades(x, a, b), g, pan, wet)
# ---- voices ----
even = lambda x: x / (np.sqrt(np.mean(x[np.abs(x).max(1) > .02] ** 2)) + 1e-9) * .16
for t, i, n, *k in SAY:
    k = k[0] if k else 0; t += k; x = even(fades(load(spoken(i))[int(k * SR):int(n * SR)], .004, .06))
    if i == 'i_seek': x = lp(x, 1500) * 1.3                        # from the room, through the door of the wardrobe
    if i == 'f6a': x = x + lp(np.roll(x, 900, 0), 700) * .7
    put('vox', t, x, dict(k2b=1.5, t4_lisa1=1.1, f6a=1.35, x_run3=1.3, i_sam=1.25).get(i, 1.0), 0, dict(f6a=.5, i_seek=.5, i_sam=.06, t4_lisa1=.07).get(i, .10))
VOL = dict(r1=.95, r2=.95, r3=1.0, r4=1.0, r5=1.1, r6=1.2, isa=1.3, dalawa=1.5, tatlo=1.45, apat=1.55, lima=1.55, anim=1.55, pito=1.5, walo=2.0, siyam=2.1, sampu=2.55, nandiyan=1.45, hinga=1.0, huli=2.2, taya=1.1); WET = dict(isa=.55, dalawa=.5, tatlo=.45, apat=.4, lima=.35, anim=.35, siyam=.55, sampu=.5, r1=.10, r2=.14, r3=.12, r4=.14, r5=.26, r6=.12, huli=.02, nandiyan=.25, taya=.04)
for t, i in TALE: put('vox', t, load(NAR / f'{i}.wav'), VOL.get(i, 1.), 0, WET.get(i, .08))
KIDS = ROOT / 'tools/eleven/raw/kids'                         # around the rhyme: the ones who are already hiding
def kid(t, n, g=1., wet=.1, b='sfx', till=None): x = load(NAR / f'{n}.wav'); x = fades(x[:int((till - t) * SR)], .002, .05) if till else x; put(b, t, x, g, 0, wet)
def far(t, n, d, g, at=0., cut=None, rate=1., up=1., dn=1., wet=.4): x = load(KIDS / f'{n}.wav'); x = x / (np.sqrt((x ** 2).mean()) + 1e-9) * .05; x = x[int(at * SR):int((at + d * rate) * SR)]; x = x if rate == 1 else np.stack([np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x[:, c]) for c in (0, 1)], 1); x = x if cut is None else sosfilt(butter(2, cut, 'low', fs=SR, output='sos'), x, axis=0); put('sfx', t, fades(x, up, dn), g, 0, wet)
far(.05, 'hum1', 5.0, .55, .9, 1700, .94, .8, 1.2); far(A_['eye'] + .1, 'hum1', 6.9, .50, 7.7, 1200, .84, 1.0, .6)               # a lullaby somewhere in the house; the second time it has gone slow and low
kid(R[2] + .62, 'w3', .28, .05, 'vox'); kid(R[3] + .52, 'w4', .28, .05, 'vox'); far(A_['eye'] + .2, 'whisper2', 4.0, .34, 1.0, None, 1., 2.2, .5, .1); kid(R[4] - .30, 'gig1', .46, .3)
kid(A_['c1'] + .06, 'gig2', .42, .5); far(A_['c1'] - .6, 'whisper1', 1.5, .5, .6, None, 1., .7, .2, .1)
kid(LOFF + .16, 'gig3', 1.15, .25); far(A_['title'] + .5, 'hum2', 3.0, .42, 2.0, 1400, .88, .8, 1.0)
print('effects and voices', round(time.time() - t00, 1), 's')
# ---- instruments ----
def bell(m, d=2.4, bend=0.): t = tt(d); f = hz(m) * 2 ** (bend * t / 12); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) * np.exp(-t * 2.3) + .45 * np.sin(2 * p + .3) * np.exp(-t * 3.6) + .22 * np.sin(5.4 * p) * np.exp(-t * 9) + .05 * rng.standard_normal(len(t)) * np.exp(-t * 240)) * np.minimum(1, t / .002)
def saws(ms, d, det=.12, n=5, bright=9): return saws_(tuple(ms), round(d, 4), det, n, bright).copy()
@lru_cache(None)
def saws_(ms, d, det, n, bright):
    t = tt(d).astype(np.float32); y = np.zeros((len(t), 2), np.float32)
    for m in ms:
        for j in range(n):
            f = hz(m + det * (j / (n - 1) - .5) * 2); ph = rng.random() * 6.28; w = sum(np.sin(2 * np.pi * f * h * t + ph * h) / h for h in range(1, bright + 1) if f * h < 15000); q = j / (n - 1); y[:, 0] += w * (1 - .7 * q); y[:, 1] += w * (.3 + .7 * q)
    return y / (n * len(ms))
@lru_cache(None)
def noise_(d): return rng.standard_normal((int(d * SR), 2))
def boom(t, g=1., f=34, d=2.8): u = tt(d); p = 2 * np.pi * np.cumsum(f + 70 * np.exp(-u * 16)) / SR; x = np.tanh(np.sin(p) * 1.7) * np.exp(-u * 1.7) + lp(rng.standard_normal(len(u)), 900) * np.exp(-u * 26) * 1.3; put('music', t, fades(x, .001, .4), .62 * g, 0, .25)
def braam(t, g=1., root=26, d=1.9): u = tt(d); x = np.tanh(saws([root, root + 12, root + 19, root + 13], d, .16, 5, 14) * 5) ; e = np.minimum(1, u / .03) * np.exp(-u * 1.5); x = lp(x, 900) * e[:, None] + hp(lp(x, 3200), 900) * (e ** 3)[:, None] * .7; put('music', t, fades(x, .002, .3), .34 * g, 0, .3)
def taiko(t, g=1., f=62): u = tt(.7); x = np.sin(2 * np.pi * np.cumsum(f + 60 * np.exp(-u * 30)) / SR) * np.exp(-u * 7) + lp(rng.standard_normal(len(u)), 2400) * np.exp(-u * 60) * .5; put('music', t, x, .5 * g, 0, .16)
def tick(t, g=1.): u = tt(.09); put('music', t, hp(rng.standard_normal(len(u)), 6500) * np.exp(-u * 60), .09 * g, .3, .05)
def snare(t, g=1.): u = tt(.35); put('music', t, bp(rng.standard_normal(len(u)), 700, 5200) * np.exp(-u * 17) + .6 * np.sin(2 * np.pi * 180 * u) * np.exp(-u * 26), .26 * g, -.1, .25)
def riser(a, b, g=1.):
    d = b - a; u = tt(d); k = u / d; n = rng.standard_normal((len(u), 2)); y = np.zeros((len(u), 2)); K = 12
    for i in range(K): c = 300 * 2 ** (i / K * 5); w = np.exp(-((k * K - i) / 1.4) ** 2); y += bp(n, c * .8, min(20000, c * 1.3)) * w[:, None]
    f = 110 * 2 ** (k * 2.6); p = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(p * q) / 3 for q in (1, 1.059, 1.5, 2.02)); x = (y * 1.3 + (s * .5)[:, None]) * (k ** 2.2)[:, None] * (1 + .35 * np.sin(2 * np.pi * np.cumsum(4 + 12 * k) / SR))[:, None]; put('music', a, fades(x, .05, .012), .42 * g, 0, .12)
def swell(b, d=1.1, g=1.): u = tt(d); x = hp(rng.standard_normal((len(u), 2)), 1800) * (np.exp((u - d) * 4.2))[:, None]; put('music', b - d, fades(x, .02, .008), .17 * g, 0, .1)
def pad(a, b, ms, g=1., cut=900, trem=0., up=1.2, dn=1.): x = lp(saws(ms, b - a, .10, 5, 8), cut); u = tt(b - a); e = np.minimum(1, u / up) * np.minimum(1, (b - a - u) / dn); e = e * (1 - trem * (.5 + .5 * np.sin(2 * np.pi * 9 * u))); put('music', a, x * np.maximum(0, e)[:, None], .30 * g, 0, .35)
def heart(t, g=1.):
    for q, h in ((0, 1.), (.19, .7)): u = tt(.4); put('music', t + q, np.sin(2 * np.pi * np.cumsum(46 + 30 * np.exp(-u * 30)) / SR) * np.exp(-u * 13), .6 * g * h, 0, .04)
# ---- the music ----
F_, D_, G4 = 65, 62, 67; RHYME = dict(r1=[F_, F_, D_, G4, F_], r2=[F_, F_, D_, D_, G4, F_, D_], r3=[F_, F_, D_, G4, F_], r4=[F_, F_, D_, G4, D_], r5=[F_, F_, D_, D_, G4, F_], r6=[F_, F_, D_, D_, G4, F_, D_]); DUR = dict(r1=1.55, r2=1.85, r3=1.35, r4=1.45, r5=1.75, r6=1.85)
def tune(t, line, g=.10, up=12, bend=0., wet=.4, slow=1., out=None):     # the rhyme on a small music box
    for i, m in enumerate(RHYME[line]):
        q = t + (i + .05) * DUR[line] * slow / len(RHYME[line])
        if out is None or q < out: put('music', q, bell(m + up, 2.0, bend * (1 + i * .15)), g * (1.15 if i % 2 == 0 else .9), .25 * np.sin(i * 2), wet)
def hit(t, g=1., root=26, d=1.5): boom(t, g, 38, d); braam(t, g * .75, root, d)
def stop(t, till=None): i = int(t * SR); bus['music'][i:i + 300] *= np.linspace(1, 0, 300)[:, None]; bus['music'][i + 300:] = 0             # everything breaks off: the silence is the scare
def ring(a, b, f=3350, g=.010): u = tt(b - a); put('music', a, np.sin(2 * np.pi * f * u) * g * np.minimum(1, u / .5) * np.minimum(1, (b - a - u) / .1))
def scratch(t, g=1.):                                        # one mark cut into the wall
    u = tt(.20); n = rng.standard_normal((len(u), 2)); put('sfx', t, fades(bp(n, 1900, 6800) * (np.exp(-((u - .07) / .05) ** 2) * (1 + .7 * np.sin(2 * np.pi * 95 * u)))[:, None], .002, .03), .34 * g, .3, .35)
# a full moon, and children far away
fx(.0, 'windnight', .9, 9.8, 0, 0, 0, 1.2, 2.5); fx(.0, 'cricket', .55, 9.0, .1, -.3, 0, .8, 2.); pad(0, A_['eye'], [38, 45], .34, 420, 0, 2.5, .4)
for i, m in enumerate((F_, F_, D_, G4)): put('music', R[1] + 2.0 + i * (.30 + .05 * i), bell(m + 12, 2.4, -.25 - .25 * i), .07 - .008 * i, .3 * (-1) ** i, .5)            # a music box that runs down
boom(WINK + .02, .55, 30, 2.6); fx(WINK, 'slither', .35, .5, .3); swell(WINK + .1, .9, .7); pad(WINK, A_['randy'], [26, 38, 39], .42, 330, 0, 2.2, .25); pad(A_['eye'] + .6, A_['randy'], [86, 87], .07, 5200, .5, 3.6, .2); fx(A_['eye'] + .1, 'purr', .8, 3.4, .1, 0, 0, .5, .8)
for i in range(7): heart(A_['eye'] + .7 + i * 1.02, .18 + .04 * i)
boom(A_['scatter'] + 1.62, .42, 27, 2.4); pad(A_['scatter'] + 1.3, A_['randy'], [25, 31, 32], .55, 420, .25, .5, .08); fx(A_['scatter'] + 1.7, 'croak3', .22, 1.0, .5)          # somebody else goes by, at the back
# the drawing: a tune for a child, and under it something that does not belong to it
t = A_['randy'] + .15
for i, m in enumerate([F_, D_, F_, G4, F_, D_, 60, D_, F_, D_, 58, 57, D_, F_, D_, 56]): put('music', t, bell(m + 12, 2.2, -.1 * max(0, i - 5)), .085, .3 * np.sin(i * 1.7), .35); t += .46 + .012 * i
pad(A_['randy'], A_['paper'] + 2, [50, 57, 62], .16, 900, 0, .6, 1.5); pad(A_['paper'] + 1.6, GONE, [26, 27, 38], .62, 300, .2, 3.4, .02); pad(A_['paper'] + 2.6, GONE, [85, 86, 92], .20, 5200, .6, 3.6, .01); swell(GONE, 1.4, .9)
stop(GONE); fx(GONE, 'lightoff', 1.1, None, .25); ring(GONE + .1, SLAM, 3350, .012); fx(GONE + .30, 'skitter2', .8, .5, .4, -.5)
fx(at('paper2', 1.45), 'flicker2', 1.); hit(SLAM, 1.35, 26, 1.9); fx(SLAM, 'wscream2', .55, .8, .6); x = saws([85, 86, 91, 92], .9, .2, 3, 7); put('music', SLAM, fades(x, .001, .5), .30, 0, .5); fx(SLAM, 'slam', .9, None, .4)
# Lisa says what the rule is
pad(A_['lisa'] + .1, A_['c1'], [26, 38, 45], .40, 330, 0, 1.2, .3); pad(A_['lisa'] + 2.6, A_['c1'] + .2, [86, 87], .09, 5000, .6, 1.6, .2); t = A_['lisa'] + .35
while t < A_['c1'] + .3: fx(t, 'tick1' if int(t * 10) % 2 else 'tick2', .42, .1, .15, .3); t += .5
# the count: a quiet hall for every number, and then the one she has found. Every time sooner, and a half step higher
NUM = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']; FND = ['f1', 'f2', 'f3', 'f4', 'f5', 'f6']; NXT = NUM[1:] + ['run']
for i, (c, f, n) in enumerate(zip(NUM, FND, NXT)):
    t, h, z = A_[c], A_[f], A_[n]; fx(t, 'buzz', .55, h - t, .1, .2, .2 * i, .01, .02); ring(t, h, 3350 + 90 * i, .007); pad(t, h, [26 + i, 27 + i], .34 + .03 * i, 200, 0, .15, .02); boom(t, .42 + .07 * i, 34, 1.3); scratch(t + (.55 if i == 0 else .05), 1. + .08 * i)
    for q in np.arange(t + .1, h - .05, max(.38, .8 - .09 * i)): heart(q, .35 + .05 * i)
    if i: swell(h, min(.8, (h - t) * .8), .5 + .12 * i)
# one: a shadow that stands up
t, h = A_['f1'], A_['c2']; pad(t, h, [27, 38, 39, 45], .62, 520, .25, 2.4, .01); pad(t + .3, h, [84, 85, 91], .26, 5200, .7, 2.2, .01); fx(t + .9, 'creak3', .8, 1.6, .4, -.4); fx(t + 1.2, 'rattle', .9, 1.5, .3, -.5, 0, .5, .02); swell(h, 1.4, 1.5); stop(h); boom(h, .7, 40, 1.)
# two to six
for i, (f, fb, n) in enumerate((('f2', 'f2b', 'c3'), ('f3', 'f3b', 'c4'), ('f4', 'f4b', 'c5'), ('f5', 'f5b', 'c6'), ('f6', 'f6b', 'run'))):
    t, m, z = A_[f], A_[fb], A_[n]; r = 27 + i; pad(t, m, [r, r + 12, r + 13], .55 + .04 * i, 420 + 70 * i, .3, .1, .02); pad(t, m, [85 + i, 86 + i], .16 + .03 * i, 5200, .6, .8, .01); st = (.5, .375, .3, .25, .2)[i]
    for j, q in enumerate(np.arange(t, m - .05, st)): taiko(q, .40 + .08 * i, 58 + 4 * i); tick(q + st / 2, .6)
    swell(m, min(.9, m - t), .9 + .1 * i); hit(m, .95 + .07 * i, r, z - m + .3); x = saws([85 + i, 86 + i, 91 + i, 92 + i], z - m, .16, 3, 6); put('music', m, fades(x, .001, .02), .17 + .025 * i, 0, .35)
    for q in np.arange(m, z - .05, st): taiko(q, .7 + .06 * i, 60 + 4 * i); tick(q + st / 2, .8)
    stop(z) if i < 4 else None
# the blow itself, for each of them
for m, L_ in (('f2b', (('snap1', 1.0, .0), ('body1', 1.0, .05), ('growl', .9, .1))), ('f3b', (('slam', 1.2, .0), ('snarl2', 1.1, .05))), ('f4b', (('strain1', .9, .0), ('snarl1', 1.0, .1), ('limb2', 1.0, .65))), ('f5b', (('drag', 1.1, .0), ('fearscream2', .8, .05))), ('f6b', (('croak3', 1.2, .0), ('growl', 1.0, .2)))):
    for n, g, q in L_: fx(A_[m] + q, n, g, max(.2, G_[m] - A_[m] - q), .3)
# seven, eight: you run
t, z = A_['run'], A_['turn']; hit(t, 1.1, 32, 1.4); riser(t, z - .02, 1.1)
for j, q in enumerate(np.arange(t, z - .02, .2)): taiko(q, 1. if j % 4 == 0 else .55, 60 + 5 * (j % 3)); tick(q, 1.); tick(q + .1, .6); m = 32 + [0, 0, 1, 0, 6, 0, 1, -1][j % 8]; x = np.tanh(saws([m, m + 12], .18, .10, 3, 10) * 4); put('music', q, fades(lp(x, 1200), .003, .05), .24, 0, .05)
stop(z); boom(z, .8, 30, 2.6)
# nine. She stands still. Ten
fx(z, 'buzz', .6, OUT_ - z, .1, .15, .3, .01, .01); ring(z, OUT_, 3350, .009); pad(z + .2, OUT_, [26, 27], .42, 190, 0, 2.2, .01); pad(CRACKS[0], OUT_, [86, 87, 92], .22, 5400, .7, 2., .005); [heart(z + .35 + i * .92, .42 + .09 * i) for i in range(5)]
for i, q in enumerate(CRACKS): fx(q, ('bones1', 'bones2', 'necksnap', 'bones1')[i], .85 + .22 * i, None, .35); boom(q, .25 + .12 * i, 44, .7); swell(q, .3, .3 + .15 * i)
swell(OUT_, 1.2, 1.3); stop(OUT_); fx(OUT_, 'lightoff', 1.3, None, .5); boom(OUT_, .9, 28, 3.0)
# hold your breath: there is no music in here. Only you, and her
fx(A_['card'] + .75, 'inhale1', 1.5, None, .03); t0, t1 = A_['closet'], G_['closet']; pad(t0, t1, [26, 27], .16, 160, 0, 2., .5); fx(t0, 'room', .5, t1 - t0, 0, 0, 0, .3, .2)
t, st = t0 + .3, .98
while t < t1 - .1: heart(t, .30 + .42 * ss_((t - t0) / 7)); t += st; st *= .945
for q, n, g, p in ((at('closet', 3.0), 'creak2', .8, .6), (at('closet', 5.0), 'sniff1', 1.0, .3), (at('closet', 5.75), 'sniff2', 1.2, .1), (at('closet', 6.6), 'snuffle2', 1.3, .0), (at('closet', 7.5), 'nearbreath', 1.0, .1)): fx(q, n, g, 2.8 if n == 'nearbreath' else None, .08, p, 0, .01, .5 if n == 'nearbreath' else .05)
fx(PEEK, 'creak1', .7, 1., .05, .2); ring(PEEK, t1, 4200, .006); fx(at('closet', 10.4), 'croak2', 1.1, None, .1)
# she is gone. You breathe out
t0 = A_['inside']; fx(t0 + .10, 'exhale1', 1.5, None, .03); ring(EYES - .3, BITE, 3350, .010); pad(EYES, BITE, [26, 27, 32], .5, 260, .3, 1.1, .005); fx(EYES, 'purrbad', 1.0, BITE - EYES, .05, -.1, 0, .3, .01); heart(t0 + .5, .5); heart(EYES + .1, .7); heart(EYES + .7, .9); swell(BITE, .7, 1.2); stop(BITE)
for n, g in (('roar1', 1.5), ('enraged1', 1.1), ('wscream1', .8)): fx(BITE, n, g, A_['side'] - BITE + .05, .6, 0, 0, .001, .04)
hit(BITE, 1.5, 33, .9); x = saws([85, 86, 91, 92, 97], .5, .2, 3, 7); put('music', BITE, fades(x, .001, .05), .5, 0, .5)
# run, hide, pray: 150 beats a minute, every cut on a beat, and the children count along
s0, s1 = A_['side'], A_['g1']; up = lambda t: 0 if t < A_['stairs'] else 1 if t < A_['charge'] else 3
for i in range(int(round((s1 - s0) / (B / 4)))):
    t = s0 + i * B / 4; r = up(t); q = i % 16; word = any(A_[w] <= t + .01 < G_[w] for w in ('w1', 'w2', 'w3'))
    if word: 
        if i % 2 == 0: snare(t, 1.3)
        continue
    if q in (0, 3, 6, 8, 11, 14) or t > A_['charge'] and q % 2 == 0: taiko(t, 1.05 if q in (0, 8) else .66, 58 + 6 * (q % 3))
    if q in (4, 12): snare(t, 1.)
    tick(t, 1. if i % 2 == 0 else .55)
    if i % 2 == 0: m = [26, 26, 27, 26, 32, 26, 27, 25][i // 2 % 8] + r + 12; x = np.tanh(saws([m, m - 12], .20, .10, 3, 10) * 4); put('music', t, fades(lp(x, 1200), .003, .05), .24, 0, .05); x = saws([86 + r, 87 + r, 92 + r], .15, .1, 3, 6); put('music', t, fades(hp(x, 500), .003, .08), .17, 0, .3)
for i, n in enumerate(('isa', 'dalawa', 'tatlo', 'apat', 'lima', 'anim', 'pito', 'walo', 'siyam')):
    t = s0 + i * 2 * B * (s1 - s0 - .2) / (18 * B); x = load(NAR / f'{n}.wav')[:int(.5 * SR)]; put('sfx', t, fades(np.tanh(bp(x, 450, 3600) * 9) * .11, .002, .1), 1., (-1) ** i * .4, .3)
for w in ('w1', 'w2', 'w3'): t = A_[w]; fx(t, 'slam', 1.1, .38, .3); scratch(t + .05, 1.5); scratch(t + .16, 1.3); boom(t, .9, 42, .8)
for c in ('side', 'stairs', 'charge', 'shot', 'cross'): braam(A_[c], .62, 26 + up(A_[c]), 1.); boom(A_[c], .5, 36, 1.); fx(A_[c] - .08, 'whoosh1' if c in ('side', 'charge') else 'whoosh2', .7, .4, .05, 0, 0, .02, .1)
riser(A_['charge'], s1 - .02, 1.1); fx(A_['cross'], 'wscream3', .7, 1.2, .4)
# the gate: enormous, and she sings the rhyme
for i, (c, r) in enumerate((('g1', 26), ('g2', 27), ('g3', 29))): t = A_[c]; boom(t, 1.35, 32, 2.4); braam(t, 1.05 + .08 * i, r, 1.9)
for i, t in enumerate(np.arange(A_['g1'], A_['hush'] - .05, .2)): taiko(t, 1.05 if i % 4 == 0 else .5, 56 + 5 * (i % 3)); snare(t, .8) if i % 8 == 4 else None
x = saws([62, 65, 67, 74, 75], A_['hush'] - A_['g1'], .14, 5, 7); put('music', A_['g1'], fades(lp(hp(x, 250), 3400) * np.linspace(.35, 1, len(x))[:, None], .3, .02), .42, 0, .5); riser(A_['g2'], A_['hush'] - .02, 1.15)
for t, n in ((A_['g1'] + .1, 'r1her'), (A_['g2'] + .35, 'r2her')): put('sfx', t, load(NAR / f'{n}.wav')[:int((A_['hush'] - t) * SR)], 1.15, 0, .6)
stop(A_['hush']); boom(A_['hush'], 1.1, 30, 2.6)
# the name, and the moon closes its eye
t = A_['title']; boom(t, .8, 30, 3.); pad(t, G_['title'], [38, 45, 50], .42, 420, 0, .6, .8); fx(t, 'windnight', .8, 9., 0, 0, 0, .6, 1.); tune(t + .35, 'r1', .095, 12, -.5, .5, 1.5); fx(SHUT, 'slither', .3, .5, .3); boom(SHUT + .05, .5, 30, 1.8)
# and now it is you
t = A_['last']; fx(t + .1, 'flicker3', .9, None, .15); fx(t + .1, 'buzz', .4, LOFF - t, .05, 0, 0, .05, .01); ring(t, LOFF, 3350, .009); pad(t + .3, LOFF, [26, 27], .5, 240, 0, 2.6, .01); pad(TAYA, LOFF, [86, 87, 92], .17, 5200, .6, 1.8, .01); [heart(t + .5 + i * .8, .35 + .1 * i) for i in range(4)]
for i, m in enumerate((F_, F_, D_)): put('music', t + .45 + i * .34, bell(m + 12, 2.2, -.5 - .3 * i), .075, .2, .45)
boom(HERS, .9, 36, 1.4); swell(LOFF, .8, .9); stop(LOFF); fx(LOFF, 'lightoff', 1.2, None, .3); fx(LOFF + .30, 'chuckle2', .35, .7, .25, .3)
print('music', round(time.time() - t00, 1), 's')
# ---- together ----
ir = load(ROOT / 'public/sounds/ir.ogg'); ir = ir / np.sqrt((ir ** 2).sum(0).mean()) * .55; wet = hp(np.stack([fftconvolve(bus['wet'][:, c], ir[:, c])[:N + SR * 8] for c in (0, 1)], 1), 120)
env = lp(np.abs(bus['vox']).max(1), 5); duck = 1 - .70 * np.clip(env / .05, 0, 1); duck = duck[:, None]
g = lambda a: a[:N]
if len(sys.argv) > 1: print({k: round(20 * np.log10(np.sqrt(np.mean(v[:N] ** 2)) + 1e-9), 1) for k, v in bus.items()})
y = g(bus['music']) * .80 * g(duck) + g(bus['sfx']) * 1.0 * g(duck) ** .7 + g(bus['vox']) * 1.25 + g(wet) * .8 * g(duck) ** .5
K = [(0, 1.), (WINK, .95), (A_['randy'], .9), (GONE, .95), (GONE + .02, .55), (SLAM - .01, .55), (SLAM, 1.15), (A_['lisa'] + .2, .9)]
for i, (c, f, n) in enumerate(zip(NUM, FND, NXT)): K += [(A_[c] - .01, 1.08 + .04 * i), (A_[c], .44), (A_[f] - .01, .48), (A_[f], .92 + .04 * i)]
K += [(A_['run'], 1.2), (A_['turn'] - .01, 1.35), (A_['turn'], .48), (OUT_, .66), (OUT_ + .05, .55), (A_['closet'], .40), (PEEK, .46), (G_['closet'], .60), (A_['inside'], .44), (BITE - .01, .58), (BITE, 1.55), (s0, 1.35), (s1 - .01, 1.45), (s1, 1.1), (A_['hush'], 1.15), (A_['hush'] + .1, .6), (A_['title'], .8), (A_['last'], .62), (LOFF, .8), (LEN, .7)]; level = np.interp(T, *zip(*K)); y *= level[:, None]
_v = bp(g(bus['vox']) * 1.25, 300, 4000); _o = bp(g(bus['music']) * .8 * g(duck) + g(bus['sfx']) * g(duck) ** .7, 300, 4000); print('voice above everything else, dB:', {i: round(float(10 * np.log10(np.mean(_v[(q := slice(int(t * SR), int((t + min(1.2, .6 if i in ('isa', 'apat', 'lima') else 1.2)) * SR)))] ** 2) / np.mean(_o[q] ** 2))), 1) for t, i in [(q[0] + (q[3] if len(q) > 3 else 0), q[1]) for q in SAY] + TALE})
y = hp(y, 25); y = np.tanh(y * 1.12); y[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]
out = ROOT / 'art/trailer/mix_raw.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', str(out)], input=y.astype(np.float32).tobytes(), check=True)
m = subprocess.run(['ffmpeg', '-i', str(out), '-af', 'loudnorm=I=-14:TP=-1.2:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; m = json.JSONDecoder().raw_decode(m[m.rindex('{'):])[0]; gain = -14 - float(m['input_i']); print('measured', m['input_i'], 'LUFS, peak', m['input_tp'], ', gain', round(gain, 1))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out), '-af', f'volume={gain}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000', '-c:a', 'pcm_s24le', str(ROOT / 'art/trailer/mix.wav')], check=True)

# ---- how loud each part is, so the quiet before the leap stays quiet ----
z = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ROOT / 'art/trailer/mix.wav'), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2); db = lambda a, b: round(float(20 * np.log10(np.sqrt(np.mean(hp(z[int(a * SR):int(b * SR)], 90) ** 2)) + 1e-9)), 1)
print({o['name']: db(t0, t0 + d) for t0, _s, _a, d, o in CUT if d > .45})
