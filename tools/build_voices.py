"""Speaks every line in tools/lines.py -> public/voice/*.ogg + voice.json.  Run: python tools/build_voices.py [id ...]
Lines recorded with ElevenLabs (tools/eleven.py, tools/eleven/v1 and v2) are used when they exist; the better of the two takes is picked here, or named in TAKE.
Any other line falls back to two Filipino voices (Microsoft Angelo and Blessica, through edge-tts) are re-sized into the ten people of the house.
Resizing: speaking slower and then playing faster moves the whole throat, not only the pitch, so a boy sounds small and a father large.
Afterwards run python tools/lipsync.py, which finds when each sound is said so the mouths follow (without it they only follow the loudness)."""
import asyncio, json, subprocess, sys, tempfile, numpy as np, edge_tts
from pathlib import Path
from build_sounds import SR, N, T, E, filt, slow, norm, fade, hiss, bubbles, room, save as _save
from lines import LINES
OUT = Path(__file__).parent.parent/'public/voice'; A, B = 'fil-PH-AngeloNeural', 'fil-PH-BlessicaNeural'
#          voice size  pitch(Hz) speed%
CAST = dict(ronnie=(A,.88,-6,2), roberto=(A,.94,6,4), michael=(A,1.05,14,4), radio=(A,1.0,0,8), tesia=(B,.97,-6,2), lisa=(B,1.05,10,2), randy=(B,1.15,26,2), nena=(B,.89,-14,6), lola=(B,.84,-22,-10), it=(A,.74,-28,-22))
#          ElevenLabs actors: only a small change of size, so the acting stays as it was
SIZE = dict(ronnie=.97, tesia=.98, lisa=1.03, randy=1.10, nena=.94, lola=.88, it=.88); TAKE = dict(d3a=2, t5_lisa1=2, d6a=2)
def takes(i): return [f for v in ('v1', 'v2') if (f := Path(__file__).parent/'eleven'/v/f'{i}.wav').exists()]
def voice(x):                                       # pitch in Hz and how much of it is voiced (a whisper is not)
    y = x[::4]; sr = SR/4; n = int(sr*.04); lv = np.sqrt((y*y).mean())*.5; p = []; k = 0
    for s in range(0, len(y)-n, n//2):
        z = y[s:s+n]
        if np.sqrt((z*z).mean()) < lv: continue
        k += 1; r = np.fft.irfft(abs(np.fft.rfft((z-z.mean())*np.hanning(n), 2*n))**2)[:n]; a, b = int(sr/500), int(sr/70); j = a+np.argmax(r[a:b])
        if r[j] > .45*r[0]: p.append(sr/j)
    return (float(np.median(p)) if p else 0., len(p)/max(1, k))
def pick(i, tone):
    T = takes(i)
    if i in TAKE: return T[TAKE[i]-1]
    if len(T) < 2 or tone == 'n': return T[0]
    q = [voice(hear(f)) for f in T]; return T[int(q[1][0] > q[0][0]*1.03)] if tone in 'sf' else T[int(q[1][1] < q[0][1]-.05)]
def hear(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ar',str(SR),'-ac','1','-'], capture_output=True, check=True).stdout, '<f4').astype(float)
def trim(x): e = np.convolve(np.abs(x), np.ones(N(.02))/N(.02), 'same'); i = np.nonzero(e > .012)[0]; return x[max(0,i[0]-N(.03)):i[-1]+N(.09)]
def resize(x, k): n = int(len(x)/k); return np.interp(np.arange(n)*k, np.arange(len(x)), filt(x, hi=min(20000, 20000/k)) if k > 1 else x)
def beast(r, x):                                    # she has learned their voices, but not how a throat works
    n = len(x); w = 1+.035*slow(r, n, 2.2); ph = np.cumsum(w); y = np.interp(ph/ph[-1]*(n-1), np.arange(n), x); lo = resize(y, .80)[:n]; lo = np.pad(lo, (0, n-len(lo))); z = np.pad(resize(y, .5)[:n], (0, 0)); e = np.convolve(np.abs(x), np.ones(N(.05))/N(.05), 'same'); air = filt(r.standard_normal(n), 700, 5200)*e*1.6
    y = y*.62+lo*.55+z*.42+air; y = np.concatenate([y, np.zeros(N(.7))]); back = norm(room(r, y[::-1], .8, .8))[::-1]; return norm(np.tanh(1.8*norm(y[:len(back)]+back[:len(y)]*.35)))
async def say(q, i, who, tone, text, tmp):
    if takes(i): return
    base = who[3:] if who.startswith('it_') else who; v, size, pitch, speed = CAST[base]; dp, ds = dict(n=(0,0), s=(16,10), w=(-5,-14), f=(9,13))[tone]; rate = (1+(speed+ds)/100)/size-1; f = f'{tmp}/{i}.mp3'
    async with q:
        for k in range(4):
            try: await edge_tts.Communicate(text, v, rate=f'{round(rate*100):+d}%', pitch=f'{round(pitch+dp):+d}Hz').save(f); return
            except Exception as e:
                if k == 3: raise
                await asyncio.sleep(1.5*(k+1))
def finish(i, who, tone, tmp):
    r = np.random.default_rng(sum(map(ord, i))); base = who[3:] if who.startswith('it_') else who; real = bool(takes(i)); x = norm(resize(trim(norm(hear(pick(i, tone)))), SIZE.get(base, 1)) if real else resize(trim(hear(f'{tmp}/{i}.mp3')), CAST[base][1]))
    if real: x = norm(filt(x, 70))
    if tone == 's' and not real: x = norm(np.tanh(3.2*filt(x, 160))); x = x+.25*filt(x, 1500, 4200)
    if tone == 'w' and not real: air = filt(r.standard_normal(len(x)), 900, 6000)*np.convolve(np.abs(x), np.ones(N(.03))/N(.03), 'same'); x = norm(x*.9+air*.28)
    if who == 'radio': x = norm(np.tanh(2.2*filt(filt(x, 380, 3300), 380, 3300)))+.012*filt(r.standard_normal(len(x)), 500, 4000)
    if who == 'lola': x = norm(np.tanh(2.4*filt(filt(x, 330, 3100), 330, 3100)))*(1-.5*(slow(r, len(x), 5) > 1.6))+.02*filt(r.standard_normal(len(x)), 900, 3300)
    if who.startswith('it'): x = beast(r, x)
    x = fade(norm(x, .89), .004, .04); w = N(.04); h = np.sqrt(np.add.reduceat(x*x, np.arange(0, len(x), w))/w); g = .2/np.sort(h)[-max(3, len(h)//3):].mean(); x = norm(np.tanh(x*min(3., g*.9)), .89) if g > 1.1 else x
    import build_sounds; build_sounds.OUT = OUT; _save(i, x); h = np.sqrt(np.add.reduceat(x*x, np.arange(0, len(x), w))/w); return dict(len=round(len(x)/SR, 2), env=[round(float(q), 2) for q in h/h.max()])
async def main():
    want = sys.argv[1:]; todo = [l for l in LINES if not want or l[0] in want]; p = OUT/'voice.json'; man = json.loads(p.read_text(encoding='utf8')) if want and p.exists() else {}
    with tempfile.TemporaryDirectory() as tmp:
        q = asyncio.Semaphore(6); await asyncio.gather(*(say(q, i, who, tone, tl, tmp) for i, who, tone, tl, en in todo))
        for i, who, tone, tl, en in todo: man[i] = dict(who=who, tl=tl, en=en, **finish(i, who, tone, tmp))
    for i, who, tone, tl, en in LINES:
        if i in man: man[i].update(who=who, tl=tl, en=en)
    p.write_text(json.dumps(man, ensure_ascii=False, separators=(',', ':')), encoding='utf8'); print('DONE', len(todo), 'lines', round(sum(man[l[0]]['len'] for l in todo)), 'seconds')
if __name__ == '__main__': asyncio.run(main())
