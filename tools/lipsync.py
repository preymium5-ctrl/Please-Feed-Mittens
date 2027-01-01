"""Finds when each sound of each spoken line is said, so mouths can follow the words -> "lips" in public/voice/voice.json.   python tools/lipsync.py
Tagalog is written as it is spoken, so the text gives the sounds; a small speech model (one state chain per sound) teaches itself on the game's own lines where each one starts.
lips: [time in 1/100 s, shape, time, shape, ...]; shapes: 0 rest, 1 a, 2 e, 3 i, 4 o, 5 u, 6 m/b/p, 7 f/v, 8 s, 9 t/d/n/l/r, 10 k/g/ng/h"""
import json, re, subprocess, sys, unicodedata, numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from scipy.fft import dct
ROOT = Path(__file__).resolve().parents[1]; VO = ROOT / 'public/voice'; SR = 16000; HOP = 160; WIN = 400
WORDS = dict(father='f a d e r', mga='m a N a', ng='n a N', randy='r a n d i', ronnie='r o n i', michael='m a y k e l', tesia='t e s y a', nene='n e n e', boy='b o y', signal='s i g n a l', basketball='b a s k e t b o l', bat='b a t', drowing='d r o w i N', hello='h e l o', ma='m a', maam='m a m', litrato='l i t r a t o', barangay='b a r a N g a y', kwarto='k w a r t o', ring='r i N', diyos='d y o s', diyan='d y a n', siya='s y a', niya='n y a', ayon='a y o n', nenas='n e n a s', sam='s a m', o='o')
SHAPE = dict(a=1, e=2, i=3, y=3, o=4, u=5, w=5, m=6, b=6, p=6, f=7, v=7, s=8, C=8, t=9, d=9, n=9, l=9, r=9, k=10, g=10, N=10, h=10, sil=0)
def sounds(text):
    out = []
    for w in re.findall(r"[a-zñ'’\-]+", unicodedata.normalize('NFC', text.lower())):
        q = re.sub(r"[^a-zñ]", '', w)
        if not q: continue
        if q in WORDS: out.append(WORDS[q].split()); continue
        q = q.replace('ng', 'N').replace('ts', 'C').replace('ch', 'C').replace('sh', 'C').replace('ñ', 'ny').replace('ll', 'l').replace('nn', 'n').replace('c', 'k').replace('q', 'k').replace('x', 'ks').replace('z', 's').replace('j', 'dy'); r = []
        for c in q:
            if c in SHAPE and not (r and r[-1] == c and c not in 'aeiou'): r.append(c)
        out.append(r)
    return out
def hear(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
def mel(n=26): hz = 700 * (10 ** (np.linspace(0, 2595 * np.log10(1 + 7600 / 700), n + 2) / 2595) - 1); b = np.fft.rfftfreq(512, 1 / SR); return np.stack([np.clip(np.minimum((b - a) / (c - a), (e - b) / (e - c)), 0, None) for a, c, e in zip(hz, hz[1:], hz[2:])])
MEL = mel()
def feats(x):
    x = np.r_[np.zeros(WIN // 2), x, np.zeros(WIN)]; y = np.r_[x[0], x[1:] - .97 * x[:-1]]; n = (len(x) - WIN) // HOP; I = np.arange(WIN)[None] + HOP * np.arange(n)[:, None]; P = np.abs(np.fft.rfft(y[I] * np.hamming(WIN), 512)) ** 2; E = np.log(P @ MEL.T + 1e-6); c = dct(E, axis=1, norm='ortho')[:, :13]
    rms = np.log(np.sqrt((x[I] ** 2).mean(1)) + 1e-4); c[:, 0] = (rms - np.percentile(rms, 95)) * 2.2; d = np.gradient(c, axis=0) * 1.5; hf = P[:, 125:].sum(1) / (P.sum(1) + 1e-9); return np.c_[c, d], rms, hf
def main():
    man = json.loads((VO / 'voice.json').read_text(encoding='utf8')); ids = [i for i in man if not man[i]['who'].startswith('it')]; ids = [i for i in ids if sounds(man[i]['tl'])]
    with ThreadPoolExecutor(8) as ex: F = dict(zip(ids, ex.map(lambda i: feats(hear(VO / f'{i}.ogg')), ids)))
    for w in {man[i]['who'] for i in ids}:                                     # every speaker on the same scale
        L = [i for i in ids if man[i]['who'] == w]; A = np.concatenate([F[i][0][F[i][1] > F[i][1].max() - 3.2] for i in L]); m, s = A.mean(0), A.std(0) + 1e-6; m[0], s[0] = -1., 1.4
        for i in L: F[i] = ((F[i][0] - m) / s, *F[i][1:])
    ph = sorted(set(SHAPE) - {'sil'}); S = {(p, k): n for n, (p, k) in enumerate([(p, k) for p in ph for k in range(3)] + [('sil', 0)])}; G = {}
    for i in ids:                                                              # states of the line; silence between words may be skipped
        q = [('sil', 0, 1)]
        for w in sounds(man[i]['tl']): q += [(p, k, 0) for p in w for k in range(3)] + [('sil', 0, 1)]
        G[i] = q
    al = {}
    for i in ids:                                                              # first guess: spread over the loud part, vowels twice as long
        x, rms, _ = F[i]; loud = rms > rms.max() - 3.0; q = G[i]; W = np.array([0 if p == 'sil' else 2. if p in 'aeiou' else 1. for p, _, _ in q]); c = np.cumsum(W) / W.sum(); pos = np.cumsum(loud) / max(1, loud.sum()); a = np.minimum(np.searchsorted(c, pos - 1e-9), len(q) - 1); al[i] = np.where(loud, a, -1)
    nS = len(S); idx = {i: np.array([S[(p, k)] for p, k, _ in G[i]]) for i in ids}; sil = S[('sil', 0)]
    R = len(ids); BIG = -1e15; TL = np.array([len(F[i][0]) for i in ids]); ML = [len(G[i]) for i in ids]; TM, M = TL.max(), max(ML); XX = np.zeros((R, TM, F[ids[0]][0].shape[1])); Q = np.zeros((R, M), int); OPT = np.zeros((R, M), bool); mask = np.zeros((R, M), bool)
    for r, i in enumerate(ids): XX[r, :TL[r]] = F[i][0]; Q[r, :ML[r]] = idx[i]; OPT[r, :ML[r]] = [o for *_, o in G[i]]; mask[r, :ML[r]] = True
    STAY = np.where(OPT, -.05, -.45); num = {}
    for i in ids: num[i] = np.cumsum([k == 0 for _, k, _ in G[i]])                # which sound each state belongs to
    for it in range(26):
        X = np.concatenate([F[i][0] for i in ids]); Y = np.concatenate([np.where(al[i] < 0, sil, idx[i][al[i]]) for i in ids]); g, gv = X.mean(0), X.var(0); mu = np.zeros((nS, X.shape[1])); va = np.zeros_like(mu)
        for s in range(nS): Z = X[Y == s]; n = len(Z); k = n / (n + 6.); mu[s] = (Z.mean(0) if n else g) * k + g * (1 - k); va[s] = np.maximum((Z.var(0) if n > 1 else gv) * k + gv * (1 - k), .12 * gv)
        lv = np.log(va).sum(1); iv = 1 / va; D = np.full((R, M), BIG); K = np.zeros((TM, R, M), np.int8); Bt = -.5 * ((XX ** 2) @ iv.T - 2 * XX @ (mu * iv).T + (mu ** 2 * iv).sum(1) + lv)      # all lines at once, padded
        for t in range(TM):
            b = np.where(mask, np.take_along_axis(Bt[:, t], Q, 1), BIG)
            if t == 0: D[:, :2] = b[:, :2]; continue
            one = np.full_like(D, BIG); one[:, 1:] = D[:, :-1] - .8; two = np.full_like(D, BIG); two[:, 2:] = np.where(OPT[:, 1:-1], D[:, :-2] - .8, BIG); C = np.stack([D + STAY, one, two]); k = C.argmax(0); live = (t < TL)[:, None]; K[t] = np.where(live, k, 0); D = np.where(live, np.take_along_axis(C, k[None], 0)[0] + b, D)
        tot = 0
        for r, i in enumerate(ids):
            m = ML[r]; j = m - 1 if D[r, m - 1] >= D[r, m - 2] else m - 2; tot += D[r, j]; path = np.zeros(TL[r], int)
            for t in range(TL[r] - 1, -1, -1): path[t] = j; j -= int(K[t, r, j])
            al[i] = path
        if it in (0, 5, 12, 25): print('pass', it, 'fit', round(tot / len(X), 3))
    st = {}; dur = {}
    for i in ids:
        x, rms, hf = F[i]; r = rms - rms.max(); L = []; q = G[i]; path = al[i]; t0 = 0
        for t in range(1, len(path) + 1):
            if t == len(path) or num[i][path[t]] != num[i][path[t0]]:
                p = q[path[t0]][0]; L.append([t0, p]); st.setdefault(p, []).append((r[t0:t].mean(), hf[t0:t].mean())); dur.setdefault(p, []).append(t - t0); t0 = t
        o = []
        for t, p in L:
            if not o or o[-1] != SHAPE[p] or p in 'aeiou': o += [int(t), SHAPE[p]]
        man[i]['lips'] = o
        if len(sys.argv) > 1 and i in sys.argv: print(i, man[i]['tl'], ' '.join(f'{p}@{t / 100:.2f}' for t, p in L))
    print('sound: loudness (dB below loudest), hiss share, length ms'); print('  '.join(f'{p}:{np.mean([a for a, _ in v]) * 8.7:.0f}/{np.mean([b for _, b in v]):.2f}/{np.median(dur[p]) * 10:.0f}' for p, v in sorted(st.items())))
    (VO / 'voice.json').write_text(json.dumps(man, ensure_ascii=False, separators=(',', ':')), encoding='utf8'); print('lines', len(ids), 'bytes', (VO / 'voice.json').stat().st_size)
if __name__ == '__main__': main()
