"""ElevenLabs voices.  python eleven.py script [who]  prints what to paste into ElevenLabs (model Eleven v4, language Filipino) for each person.
python eleven.py cut who file.mp3 [file2.mp3 ...]  cuts a recording back into its lines -> tools/eleven/<version>/<id>.wav.  build_voices.py then uses them.
Only some lines:  ONLY="d1a d1b" python eleven.py ...  (or ONLY=@file with the ids in it)."""
import os, sys, subprocess, numpy as np, wave
from pathlib import Path
from lines import LINES
HERE = Path(__file__).parent/'eleven'; SR = 44100; GAP = ' [long pause] '
VOICE = dict(radio='Dante Castro - Radio Broadcaster', tesia='Madam Elena - Natural and Stoic', ronnie='Tito Juan - Mature, Trustworthy & Natural', michael='Kael - Airy, Cold, and Neutral', lisa='Amihan Reyes - Filipina Storyteller', randy='Trisha - Conversational', roberto='John Henry - Calm and Natural', nena='Esther - Natural, Clear, and Balanced', lola='Nene - Warm Filipino Storyteller', it='Ka Bano - Horror Storyteller')
TONE = dict(n='', s='shouting', w='whispers', f='scared')
HOW = dict(d1a='cheerful', d1b='tired', d1d='excited', t1_randy1='excited', d1g='cheerful', d1h='serious', t1_michael1='chuckles', t2_randy1='scared', e5='scared', t1_ronnie2='chuckles', n1a='angry, shouting', n1c='angry', n1e='angry, shouting', n1f='sighs', k1a='terrified, shouting', k1b='terrified, screaming', d2a='shocked', d2b='worried', d2d='stern', t2_michael1='worried', t2_lisa1='uneasy', t2_roberto1='worried',
  d3a='panicking, shouting', d3d='crying', d3e='worried', t3_tesia1='crying', t3_ronnie1='serious', t3_michael1='scared', t3_lisa1='scared', t3_roberto1='whispers', e3='determined', k3a='furious, shouting', k3c='hopeful, whispers', k3d='panicking, shouting', d4a='crying', d4d='scared', t4_tesia1='numb', t4_lisa1='scared', t4_michael1='scared', d5a='shaken', d5b='numb', t5_tesia1='sad', t5_michael1='determined', t5_lisa1='crying',
  p5a='warm', p5b='uneasy', p5c='scared', p5d='terrified, whispers', k5a='terrified, shouting', k5b='screaming', k5c='furious, shouting', f5a='screaming, crying', f5b='terrified', d6a='crying', d6b='whispers', d6c='crying', t6_lisa1='scared', t6_lisa2='determined', f6b='crying, hopeful', i_roberto='in pain, whispers', r_tesia='shocked', r_ronnie='shocked', r_randy='surprised', r_lisa='upset', z_tesia='exhausted, crying', z_lisa='relieved, crying', z_lola='warm')
ONLY = os.environ.get('ONLY', ''); ONLY = set((open(ONLY[1:]).read() if ONLY[:1] == '@' else ONLY).split())
def mine(who): return [l for l in LINES if (l[1][3:] if l[1].startswith('it_') else l[1]) == who and (not ONLY or l[0] in ONLY)]
def text(who): return GAP.join((f'[{t}] ' if (t := HOW.get(i, TONE[tone])) and who != 'radio' else '')+tl for i, w, tone, tl, en in mine(who))
def hear(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ar',str(SR),'-ac','1','-'], capture_output=True, check=True).stdout, '<f4').astype(float)
def cut(who, f, v):
    x = hear(f); L = mine(who); h = SR//100; n = len(x)//h; e = np.sqrt((x[:n*h].reshape(n, h)**2).mean(1)); top = np.percentile(e, 95); q = e < top*.022; runs = []; i = 0
    while i < n:
        j = i
        while j < n and q[j]: j += 1
        if j > i: runs.append((i, j))
        i = max(j, i+1)
    a = runs[0][1] if runs and runs[0][0] == 0 else 0; b = runs[-1][0] if runs and runs[-1][1] == n else n; mid = [r for r in runs if r[0] > a and r[1] < b and r[1]-r[0] > 12]
    # best set of len(L)-1 gaps: long silences, and pieces whose length fits the words in them
    C = np.array([len(l[3])+6 for l in L], float); K = len(L); pts = [(a, a)]+mid+[(b, b)]; M = len(pts); rate = ((b-a)-sum(sorted((r[1]-r[0] for r in mid), reverse=True)[:K-1]))/C.sum(); INF = 1e18; D = np.full((K+1, M), INF); P = np.zeros((K+1, M), int); D[0, 0] = 0
    for k in range(1, K+1):
        for m in range(k, M):
            if (m == M-1) != (k == K): continue
            for p in range(k-1, m):
                if D[k-1, p] >= INF: continue
                d = max(1, pts[m][0]-pts[p][1]); c = D[k-1, p]+4*np.log(d/(rate*C[k-1]))**2-(0 if m == M-1 else min(2.2, (pts[m][1]-pts[m][0])/60)*2)
                if c < D[k, m]: D[k, m] = c; P[k, m] = p
    m = M-1; out = []
    for k in range(K, 0, -1): p = P[k, m]; out.append((pts[p][1], pts[m][0])); m = p
    out = out[::-1]; (HERE/v).mkdir(parents=True, exist_ok=True); worst = 0
    for l, (s, t), k in zip(L, out, range(K)):
        y = x[max(0, s*h-SR//25):t*h+SR//12]; w = wave.open(str(HERE/v/f'{l[0]}.wav'), 'wb'); w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes((np.clip(y, -1, 1)*32767).astype('<i2').tobytes()); w.close(); r = (t-s)/(rate*C[k]); gap = (out[k+1][0]-t)/100 if k+1 < K else 0; print(f'{v} {l[0]:12} {(t-s)/100:5.2f}s x{r:4.2f} gap {gap:4.2f} {"  <-- CHECK" if not .55 < r < 1.8 or (gap and gap < .5) else ""}')
if __name__ == '__main__':
    if sys.argv[1] == 'script':
        for w in sys.argv[2:] or [w for w in VOICE if mine(w)]: print(f'\n== {w} | {VOICE[w]} | {len(text(w))}\n{text(w)}')
    else:
        for k, f in enumerate(sys.argv[3:], 1): cut(sys.argv[2], f, f'v{k}')
