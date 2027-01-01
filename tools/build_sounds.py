"""Every sound in the game, synthesised from nothing: python tools/build_sounds.py [name ...]
Voices are a buzzing source pushed through moving mouth resonances; gore is bubbles, grains and tearing noise; wood is struck resonances."""
import sys, json, subprocess, zlib, numpy as np
from pathlib import Path
from multiprocessing import Pool
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve, stft, istft
SR = 44100; OUT = Path(__file__).parent.parent / 'public/sounds'; PI2 = 2*np.pi
N = lambda d: int(d*SR)
T = lambda d: np.arange(N(d))/SR
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], 'band', fs=SR, output='sos')
    elif lo: s = butter(o, lo, 'high', fs=SR, output='sos')
    else: s = butter(o, hi, 'low', fs=SR, output='sos')
    return sosfilt(s, x)
def E(d, *p):                                   # breakpoints (time, value), eased
    t = T(d); xs, ys = zip(*p); i = np.clip(np.searchsorted(xs, t, 'right')-1, 0, len(xs)-2); xs, ys = np.array(xs, float), np.array(ys, float)
    k = np.clip((t-xs[i])/np.maximum(xs[i+1]-xs[i], 1e-6), 0, 1); k = k*k*(3-2*k); return ys[i]+(ys[i+1]-ys[i])*k
def slow(r, n, f): x = filt(r.standard_normal(n+SR), hi=f, o=2)[SR:]; return x/(x.std()+1e-9)
def put(a, b, t, g=1.):
    i = int(t*SR); j = min(len(a), i+len(b))
    if j > i >= 0: a[i:j] += b[:j-i]*g
    return a
def norm(x, p=.9): return x/(np.abs(x).max()+1e-9)*p
def fade(x, a=.004, b=.03): x = x.copy(); a, b = N(a), N(b); x[:a] *= np.linspace(0,1,a); x[-b:] *= np.linspace(1,0,b)**1.5; return x
def loop(x, c=.5): c = N(c); y = x[:-c].copy(); k = np.linspace(0, np.pi/2, c); y[:c] = x[:c]*np.sin(k)+x[-c:]*np.cos(k); return y
def room(r, x, d=.5, g=.25, hi=3500):
    ir = filt(r.standard_normal(N(d))*np.exp(-T(d)*7/d), 150, hi); y = np.concatenate([x, np.zeros(N(d))]); return y+fftconvolve(y, ir/np.sqrt((ir**2).sum()))[:len(y)]*g

VOW = dict(a=(760,1180,2550,3400,4300), A=(930,1480,2750,3700,4700), e=(530,1840,2480,3500,4500), i=(300,2250,3000,3600,4600), o=(500,860,2500,3300,4200), u=(320,800,2300,3200,4200), m=(240,1050,2150,3000,4000), x=(600,1400,2500,3500,4500))
def tract(x, vows, size=1., bw=1.):             # vows: (time, vowel); resonances glide between them
    f, tt, Z = stft(x, SR, nperseg=1024, noverlap=768); ts = [q[0] for q in vows]; F = np.array([VOW[q[1]] for q in vows], float)*size; G = np.array([.10 if q[1] == 'm' else 1. for q in vows]); H = np.zeros((len(f), len(tt)))+.012
    for i, (g, w) in enumerate(zip((1,.72,.42,.26,.16), (95,120,170,240,320))):
        fc = np.interp(tt, ts, F[:,i]); gg = g*(np.interp(tt, ts, G) if i else 1); H += gg/np.sqrt(1+((f[:,None]-fc)/(w*bw*.5))**2)
    y = istft(Z*H, SR, nperseg=1024, noverlap=768)[1]; return np.pad(y, (0, max(0, len(x)-len(y))))[:len(x)]
def voice(r, d, f0, vows, amp, rough=.1, breath=.08, tilt=2600, jit=.012, size=1., drive=1.2, sub=0., bw=1.):
    n = N(d); f = E(d, *f0)*(1+jit*slow(r, n, 7)+jit*.6*slow(r, n, 45)); ph = np.cumsum(np.repeat(f, 4))/(4*SR); saw = resample_poly(2*(ph%1)-1, 1, 4)[:n]; p1 = np.cumsum(f)/SR
    src = filt(saw, hi=tilt, o=1); src *= 1+rough*.55*slow(r, n, 75)+rough*.35*slow(r, n, 24)
    if sub: src = src*(1-sub*.5*(1+np.sin(PI2*p1/2)))+sub*.5*np.sin(PI2*p1/3)*src
    air = r.standard_normal(n)*(.45+.55*(p1%1 < .5)); y = tract(src+breath*air, vows, size, bw); a = E(d, *amp); y = norm(y/ (np.sqrt(filt(y*y, hi=6)[:n].clip(1e-7))+.02*np.abs(y).max()), 1.) if drive > 3 else norm(y, 1.)
    return fade(np.tanh(y*a*drive)/np.tanh(drive))
def modal(r, d, fs, ds, gs=None, hit=.003):     # struck object
    t = T(d); y = np.zeros(len(t)); gs = gs or [1/(i+1)**.6 for i in range(len(fs))]
    for f, q, g in zip(fs, ds, gs): y += g*np.sin(PI2*f*(1+.004*r.standard_normal())*t+r.random()*.5)*np.exp(-t/q)
    k = N(hit); y[:k] *= np.linspace(0,1,k); return y
def thump(r, d, f0, f1, q, n=.5, hi=400): t = T(d); return np.sin(PI2*np.cumsum(f1+(f0-f1)*np.exp(-t*28))/SR)*np.exp(-t/q)+n*filt(r.standard_normal(len(t)), hi=hi)*np.exp(-t/(q*.5))*2.2
def bubbles(r, d, dens, lo=220, hi=1500, q=.022):   # wet flesh: a cloud of tiny rising chirps
    y = np.zeros(N(d)+SR//4); rate = E(d, *dens); n = r.poisson(rate.mean()*d); pick = r.choice(len(rate), n, p=rate/rate.sum())
    for i in pick:
        L = int(SR*(.012+r.random()*.05)); t = np.arange(L)/SR; f = np.exp(r.uniform(np.log(lo), np.log(hi))); y[i:i+L] += np.sin(PI2*(f*t+f*r.uniform(1,7)*t*t))*np.exp(-t/(q*r.uniform(.3,1.2)))*np.minimum(1, t*900)*r.random()**1.6
    return y[:N(d)]
def grains(r, d, dens, lo, hi, q=.0025, pw=2.):     # crackle: many filtered clicks
    rate = E(d, *dens); x = (r.random(len(rate)) < rate/SR)*r.standard_normal(len(rate))*r.random(len(rate))**pw; k = T(.03); ir = r.standard_normal(len(k))*np.exp(-k/q); return filt(fftconvolve(x, ir)[:len(rate)], lo, hi)
def rip(r, d, f0, f1, lo=300, hi=5200): ph = np.cumsum(E(d, (0,f0),(d,f1))*(1+.35*slow(r, N(d), 30)))/SR; g = np.exp(-(ph%1)*5)*(.5+.5*r.random(int(ph[-1])+3)[ph.astype(int).clip(0)]); return filt(r.standard_normal(N(d)), lo, hi)*g*2
def hiss(r, d, lo, hi, *amp): return filt(r.standard_normal(N(d)), lo, hi)*E(d, *amp)
def wood(r, base=1., d=.35): return modal(r, d, [f*base*r.uniform(.96,1.04) for f in (92,168,247,391,640)], [.07,.05,.035,.022,.012])
S = {}
def snd(name, n=1, gain=1., lp=0, env=0, wet=.25, hrtf=1):
    def w(f): S[name] = (f, n, gain, lp, env, wet, hrtf); return f
    return w

# ---- the house -------------------------------------------------------------------------------------------
@snd('room', gain=0.085, lp=1, hrtf=0)
def _(r, k):
    d = 12.5; n = N(d); y = filt(r.standard_normal(n), hi=130)*3.0*(1+.35*slow(r, n, .25))+filt(r.standard_normal(n), 250, 700)*.16*(1+.6*slow(r, n, .3)); wind = sum(filt(r.standard_normal(n), f*.94, f*1.06)*(slow(r, n, .22)*.5+.5).clip(0)*g for f, g in ((390,1.2),(520,.9),(735,.5))); return loop(y+wind*.8+.05*np.sin(PI2*60*T(d)), .5)
@snd('buzz', gain=0.06, lp=1)
def _(r, k): t = T(4.5); y = sum(np.sin(PI2*120*h*t+h)/h**.75 for h in range(1, 26))*(1+.12*slow(r, len(t), 5)); return loop(filt(y, 180, 6000)+.3*filt(r.standard_normal(len(t)), 3000, 8000)*(np.sin(PI2*120*t) > .5), .5)
@snd('drone', gain=0.15, lp=1, hrtf=0)
def _(r, k):
    d = 14.8; t = T(d); y = sum(g*np.sin(PI2*f*t+2*slow(r, len(t), .3)*.3+i)*(1+.4*np.sin(PI2*t*q+i)) for i, (f, g, q) in enumerate(((41.2,1.,.07),(43.7,.8,.11),(61.7,.5,.05),(87.3,.34,.13),(92.5,.30,.09),(130.8,.10,.17),(138.6,.10,.21)))); bow = filt(np.sign(np.sin(PI2*np.cumsum(196*(1+.004*slow(r, len(t), 4)))/SR)), 500, 1500)*.05*(1+slow(r, len(t), .4)).clip(0); return loop(np.tanh(y*.7)+bow+filt(r.standard_normal(len(t)), hi=70)*1.5, .8)
@snd('heart', gain=0.62, hrtf=0, wet=.05)
def _(r, k): y = np.zeros(N(.8)); put(y, thump(r, .3, 74, 42, .060, .5, 160), .0); return fade(put(y, thump(r, .3, 88, 50, .045, .4, 180), .25, .62))
@snd('creak', 4, gain=0.34)
def _(r, k):
    d = r.uniform(.7, 1.5); f = E(d, (0, r.uniform(28,50)), (d*.5, r.uniform(60,120)), (d, r.uniform(25,60)))*(1+.2*slow(r, N(d), 9)); ph = np.cumsum(f)/SR; x = np.diff(np.floor(ph), prepend=0)*(.4+.6*r.random(N(d))); y = np.zeros(N(d))
    for fc, q in ((310*r.uniform(.8,1.2),.012),(730*r.uniform(.8,1.2),.008),(1450*r.uniform(.8,1.3),.005),(2600,.003)): t = T(.08); y += fftconvolve(x, np.sin(PI2*fc*t)*np.exp(-t/q))[:N(d)]
    return fade(y*E(d, (0,0),(d*.2,1),(d*.8,.7),(d,0)), .02, .1)
@snd('flicker', 4, gain=.30)
def _(r, k): d = .22; t = T(d); return fade(grains(r, d, ((0,900),(d,60)), 1500, 9000, .0012)*2+filt(np.sign(np.sin(PI2*120*t)), 300, 5000)*np.exp(-t*22)*.35)
@snd('lightoff', gain=.95)
def _(r, k): t = T(1.6); y = put(thump(r, 1.6, 95, 38, .22, .6, 500), modal(r, .4, (610,1330,2240,3900), (.03,.02,.012,.006)), 0, .8); return fade(y+.5*np.sin(PI2*np.cumsum(118*np.exp(-t*2.4)+20)/SR)*np.exp(-t*3)+.5*filt(r.standard_normal(len(t)), 1500, 7000)*np.exp(-t*40), .001, .3)
@snd('lighton', gain=.55)
def _(r, k): y = put(np.zeros(N(.7)), modal(r, .3, (820,1710,2900), (.02,.012,.006)), 0); return fade(y+filt(np.sign(np.sin(PI2*120*T(.7))), 300, 5000)*E(.7,(0,0),(.05,.5),(.7,.0))*.5)
# ---- the cat ---------------------------------------------------------------------------------------------
@snd('purr', gain=0.28, lp=1)
def _(r, k): d = 4.44; t = T(d); w = np.sin(PI2*t/2.0); f = 25+2.5*w; ph = np.cumsum(f)/SR; g = np.exp(-(ph%1)*4.5); return loop(filt(r.standard_normal(len(t)), 60, 420)*g*(.65+.35*w)*3+filt(r.standard_normal(len(t)), 900, 2600)*(.06+.05*w)*g, .44)
@snd('meow', 3, gain=.42, wet=.3)
def _(r, k): d = (.72,.95,1.35)[k]; a = (640,560,470)[k]; return voice(r, d, ((0,a*.85),(d*.3,a*1.25),(d*.7,a*1.1),(d,a*(.7,.7,.42)[k])), ((0,'m'),(d*.14,'i'),(d*.42,'a'),(d,'u')), ((0,0),(d*.12,.6),(d*.4,1),(d,0)), .05+.4*(k==2), .12, 4200, .010+.02*(k==2), 1.32, 1.4)
@snd('paw', 3, gain=.16)
def _(r, k): d = .14; return fade(thump(r, d, 170, 95, .014, .8, 900)+grains(r, d, ((0,260),(d,0)), 2500, 7000, .001)*.5)
@snd('kibble', 4, gain=.36)
def _(r, k): d = .26; return fade(grains(r, d, ((0,500),(.05,1400),(d,30)), 1200, 6500, .0016)*2+thump(r, d, 240, 160, .010, .5, 900)*.4+bubbles(r, d, ((0,20),(d,60)), 500, 1800, .01)*.4)
@snd('bones', 2, gain=.85)
def _(r, k):
    d = 1.75; y = np.zeros(N(d)); ts = np.sort(r.uniform(.05, 1.35, 15))
    for t in ts: y = put(y, crackle(r), t, r.uniform(.4,1))
    y += rip(r, d, 12, 34, 200, 2600)*E(d,(0,0),(.4,.5),(1.3,.4),(d,0))+bubbles(r, d, ((0,20),(1,160),(d,20)))*.8; g = voice(r, d, ((0,190),(.7,120),(d,58)), ((0,'i'),(.7,'e'),(d,'o')), ((0,0),(.3,.5),(1.2,1),(d,0)), .9, .3, 2600, .04, .80, 2.4, .5); return fade(y+g*.75, .01, .2)
def crackle(r, b=1.): d = .16; return modal(r, d, [f*b*r.uniform(.85,1.2) for f in (540,1120,1980,3300)], (.012,.008,.005,.003), hit=.0004)*1.1+grains(r, d, ((0,1600),(.03,500),(d,0)), 900, 7000, .001)*2.4+thump(r, d, 170, 90, .02, .5)*.8
# ---- the monster -----------------------------------------------------------------------------------------
def rasp(r, d, f0, vows, amp, size=.62, breath=.9, rough=1.2, drive=2.6, sub=.7): return voice(r, d, f0, vows, amp, rough, breath, 1500, .05, size, drive, sub, 1.4)
@snd('breath', gain=0.24, lp=1)
def _(r, k):
    d = 5.9; y = tract(filt(r.standard_normal(N(d)), 120, 6000), ((0,'o'),(1.1,'x'),(2.2,'e'),(3.2,'a'),(4.8,'o'),(d,'o')), .66, 1.6); y = norm(y)*E(d,(0,0),(.35,.35),(1.6,.55),(1.95,.0),(2.35,.1),(2.8,1),(3.6,.7),(5.1,.05),(d,0)); g = rasp(r, d, ((0,52),(2.3,50),(3.2,62),(5,38),(d,38)), ((0,'o'),(3,'a'),(d,'o')), ((0,0),(2.3,0),(2.8,.9),(4,.5),(5.1,0),(d,0))); return loop(y+g*.55+bubbles(r, d, ((0,6),(1.5,30),(2.5,6),(3.5,40),(d,4)), 180, 700, .03)*.32, .5)
@snd('growl', gain=0.3, lp=1)
def _(r, k): d = 4.6; return loop(rasp(r, d, ((0,47),(1.4,56),(2.8,43),(d,48)), ((0,'o'),(1.5,'a'),(3,'u'),(d,'o')), ((0,.9),(1.4,1),(2.6,.7),(d,.9)), .58, .7, 1.4, 3.), .6)
@snd('snarl', 3, gain=.85)
def _(r, k): d = (.75,1.0,1.3)[k]; return rasp(r, d, ((0,70),(d*.35,145-20*k),(d,55)), ((0,'e'),(d*.4,'A'),(d,'o')), ((0,0),(d*.12,.8),(d*.45,1),(d,0)), .72, 1.2, 1.6, 3.2)
@snd('roar', 2, gain=1.)
def _(r, k):
    d = (2.5,2.9)[k]; a = rasp(r, d, ((0,65),(.5,135),(1.6,118),(d,46)), ((0,'o'),(.4,'A'),(1.7,'a'),(d,'o')), ((0,0),(.25,.9),(1.7,1),(d,0)), .60, 1.1, 1.7, 3.4); b = voice(r, d, ((0,330),(.45,980+120*k),(1.5,860),(d,300)), ((0,'e'),(.5,'A'),(d,'e')), ((0,0),(.35,.8),(1.5,1),(d*.9,.1),(d,0)), 1.5, .7, 5200, .05, .95, 3., .6); return norm(room(r, a+b*.55+bubbles(r, d, ((0,20),(1,70),(d,20)), 150, 700, .03)*.5, .7, .22))
@snd('sniff', 3, gain=0.45)
def _(r, k):
    d = .9; y = np.zeros(N(d))
    for i, t in enumerate((.02,.26,.44)[:2+k%2]): q = .17+.1*(i == 1); put(y, norm(tract(filt(r.standard_normal(N(q)), 300, 7000), ((0,'x'),(q,'i')), .8, 1.6))*E(q,(0,0),(q*.6,1),(q,0)), t, .8+.2*i)
    return fade(y+bubbles(r, d, ((0,18),(d,8)), 300, 1200)*.25)
@snd('step', 4, gain=.62)
def _(r, k): d = .42; y = thump(r, d, 105, 52, .055, .8, 350)+wood(r, .9, d)*.45; [put(y, modal(r, .05, (2300*r.uniform(.8,1.2),4100), (.004,.002)), .012+.013*i+r.random()*.01, .22) for i in range(4)]; return fade(y+bubbles(r, d, ((0,60),(.1,20),(d,0)), 300, 900)*.35)
@snd('tap', 3, gain=.40)
def _(r, k): y = np.zeros(N(.3)); [put(y, modal(r, .08, (1500*r.uniform(.9,1.1),2700,4300), (.008,.005,.003), hit=.0005), .055*i+r.random()*.012, .6+.4*r.random()) for i in range(4)]; return fade(y+0*T(.3))
@snd('jaw', 2, gain=.55)
def _(r, k): d = 1.1; f = E(d,(0,22),(d,70)); x = np.diff(np.floor(np.cumsum(f)/SR), prepend=0); t = T(.05); c = sum(fftconvolve(x, np.sin(PI2*q*t)*np.exp(-t/.004))[:N(d)] for q in (620,1240,2300)); return fade(norm(c)*.45*E(d,(0,0),(.3,1),(d,0))+bubbles(r, d, ((0,20),(.6,200),(d,40)), 200, 900, .03)+rasp(r, d, ((0,44),(d,60)), ((0,'u'),(d,'a')), ((0,0),(.7,.7),(d,0)))*.45, .02, .15)
@snd('bite', 2, gain=1.)
def _(r, k): d = .75; y = put(np.zeros(N(d)), crackle(r, .8), .01, 1.1); put(y, crackle(r, .6), .055, .9); put(y, crackle(r, 1.), .16, .4); return fade(np.tanh(1.6*(y+thump(r, d, 130, 55, .06, .9)+bubbles(r, d, ((0,500),(.2,200),(d,30)), 180, 1100, .03)+hiss(r, d, 500, 3500, (0,.9),(.06,.4),(.3,.05),(d,0))*.7)), .0008, .15)
@snd('shake', gain=0.72)
def _(r, k):
    d = 1.35; w = .5+.5*np.sin(PI2*3.34*T(d)*2-1); y = rasp(r, d, ((0,85),(.3,125),(.9,115),(d,70)), ((0,'e'),(.4,'A'),(d,'o')), ((0,0),(.1,.9),(1.1,1),(d,0)), .7, 1.3, 1.7, 3.2)*(.45+.55*w); y += hiss(r, d, 250, 1800, (0,.2),(.2,.8),(1.1,.8),(d,0))*w*.8+bubbles(r, d, ((0,100),(.6,330),(d,60)), 180, 1000, .025); [put(y, crackle(r, .8), t, .5) for t in (.18,.5,.83,1.05)]; return fade(y, .01, .15)
@snd('chew', 5, gain=.72)
def _(r, k): d = .52; y = put(np.zeros(N(d)), crackle(r, r.uniform(.55,.9)), .02, .9); put(y, crackle(r, r.uniform(.6,1.1)), .09+r.random()*.05, .5); return fade(filt(y, hi=3800)*1.2+bubbles(r, d, ((0,160),(.15,60),(.3,320),(d,30)), 170, 800, .03)*1.1+thump(r, d, 110, 65, .04, .6)*.7+hiss(r, d, 300, 1300, (0,.3),(.1,.1),(.3,.4),(d,0))*.5, .002, .1)
@snd('gulp', gain=.90)
def _(r, k):
    d = 1.0; y = np.zeros(N(d))
    for t0, f, q in ((.05,160,.16),(.27,230,.12),(.42,120,.26)): t = T(q); put(y, np.sin(PI2*np.cumsum(f+f*1.6*(t/q)**2)/SR)*np.sin(np.pi*t/q)**.7, t0)
    return fade(np.tanh(y*1.4)+bubbles(r, d, ((0,60),(.4,160),(d,10)), 140, 600, .04)*.6+rasp(r, d, ((0,50),(d,42)), ((0,'u'),(d,'o')), ((0,0),(.55,0),(.7,.7),(d,0)))*.6, .01, .1)
@snd('nearbreath', gain=.95)
def _(r, k): d = 1.5; y = norm(tract(filt(r.standard_normal(N(d)), 150, 9000), ((0,'o'),(.6,'a'),(d,'o')), .72, 1.5))*E(d,(0,0),(.35,.9),(.9,.6),(d,0)); return fade(y+rasp(r, d, ((0,42),(.6,50),(d,34)), ((0,'o'),(.6,'a'),(d,'o')), ((0,0),(.4,.9),(d,0)))*.6+bubbles(r, d, ((0,20),(.6,60),(d,10)), 250, 900)*.3, .02, .2)
@snd('spit', gain=.6)
def _(r, k): d = .4; return fade(hiss(r, d, 500, 4500, (0,0),(.03,1),(.12,.2),(d,0))+bubbles(r, d, ((0,300),(d,10)), 300, 1500))
# ---- Roberto ---------------------------------------------------------------------------------------------
TUNE = [(0,.42,57),(.45,.20,61),(.68,.42,64),(1.13,.42,62),(1.6,.75,61),(2.5,.20,59),(2.72,.42,61),(3.17,.20,62),(3.4,.42,59),(3.85,.9,57),(5.0,.42,64),(5.45,.20,66),(5.68,.42,64),(6.13,.42,61),(6.6,.75,62),(7.5,.20,61),(7.72,.42,59),(8.17,.20,56),(8.4,1.1,57)]
@snd('hum', gain=0.22, lp=1, wet=.35)
def _(r, k):                                    # an original little tune, hummed with his mouth shut
    d = 10.0; f, a = [], []
    for t, l, m in TUNE: h = 440*2**((m-69)/12)*.75; f += [(t,h*.97),(t+.06,h),(t+l,h)]; a += [(t,.12),(t+.05,1),(t+l*.8,.75),(t+l+.02,.12 if l < .7 else 0)]
    return voice(r, d, f+[(d,f[-1][1])], ((0,'m'),(d,'m')), [(0,0)]+a[1:]+[(d,0)], .04, .05, 900, .006, 1.02, 1.1)*(1+.10*np.sin(PI2*5.1*T(d)))
@snd('hey', gain=.62, env=1, wet=.3)
def _(r, k): d = .85; return voice(r, d, ((0,150),(.16,215),(.45,172),(d,120)), ((0,'e'),(.25,'e'),(.6,'i'),(d,'i')), ((0,0),(.06,.7),(.2,1),(.55,.7),(d,0)), .08, .16, 2600, .010, 1., 1.3)
@snd('gasp', 2, gain=.62, env=1)
def _(r, k): d = (.55,.8)[k]; return fade(norm(tract(filt(r.standard_normal(N(d)), 300, 8000), ((0,'o'),(d*.5,'A'),(d,'a')), 1.05, 1.3))*E(d,(0,0),(d*.55,1),(d*.75,.5),(d,0))+voice(r, d, ((0,240),(d*.5,420),(d,380)), ((0,'e'),(d,'a')), ((0,0),(d*.35,.0),(d*.6,.7),(d,0)), .3, .8, 3000, .03)*.35)
@snd('pant', gain=0.26, lp=1)
def _(r, k):
    d = 3.8; y = np.zeros(N(d)); t = .02; i = 0
    while t < 3.3: q = r.uniform(.26,.36); b = norm(tract(filt(r.standard_normal(N(q)), 300, 7000), ((0,'e' if i%2 else 'a'),(q,'x')), 1.05, 1.4))*E(q,(0,0),(q*.4,1),(q,0)); b += voice(r, q, ((0,250),(q*.5,300),(q,230)), ((0,'e'),(q,'a')), ((0,0),(q*.5,1),(q,0)), .3, .6, 2200, .03)*(.30 if i%2 else .08); put(y, b, t, .7+.3*(i%2)); t += q+r.uniform(.02,.07); i += 1
    return loop(y, .4)
@snd('whimper', 3, gain=.60, env=1)
def _(r, k):
    d = (1.1,1.4,1.7)[k]; m = 4+k; f = [(0,250)]; a = [(0,0)]
    for i in range(m): t = d*(i+.1)/m; h = r.uniform(280,390)*(1-.08*k); f += [(t,h*.85),(t+d*.35/m,h),(t+d*.8/m,h*.72)]; a += [(t,.1),(t+d*.3/m,1-.1*i),(t+d*.8/m,.08)]
    return voice(r, d, f+[(d,200)], ((0,'m'),(d*.3,'e'),(d*.6,'u'),(d,'m')), a+[(d,0)], .35, .5, 2300, .03, 1.02, 1.4)
def scr(r, d, f, v, a, rough=1., drive=3.4): y = voice(r, d, f, v, a, rough, .35, 6500, .022, 1.04, drive, .28); z = voice(r, d, [(t,q*1.007+3) for t, q in f], v, a, rough*1.4, .6, 5200, .035, 1.0, 3.2, .5); return norm(y+.45*z)
SC = [(1.55,((0,300),(.12,560),(.7,610),(1.2,520),(1.55,300)),((0,'e'),(.2,'A'),(1.1,'a'),(1.55,'e'))), (1.25,((0,420),(.08,690),(.6,640),(1.25,360)),((0,'a'),(.15,'A'),(1.25,'a'))), (2.1,((0,380),(.1,720),(.5,780),(1.2,690),(1.8,540),(2.1,280)),((0,'A'),(1.2,'A'),(1.8,'a'),(2.1,'o'))), (1.75,((0,340),(.12,640),(.45,590),(.7,740),(1.3,610),(1.75,310)),((0,'e'),(.2,'A'),(.6,'a'),(.9,'A'),(1.75,'o'))), (1.0,((0,330),(.12,520),(.6,470),(1.0,220)),((0,'o'),(.2,'a'),(1.0,'o')))]
@snd('scream', 5, gain=0.95, env=1, wet=.38)
def _(r, k): d, f, v = SC[k]; return norm(room(r, scr(r, d, f, v, ((0,0),(.07,1),(d*.65,.9),(d*.9,.3),(d,0)), 1.0+.2*k), .5, .15))
@snd('oof', gain=.8, env=1)
def _(r, k): d = .55; return voice(r, d, ((0,260),(.06,300),(.3,150),(d,110)), ((0,'a'),(.15,'o'),(d,'u')), ((0,0),(.02,1),(.18,.5),(d,0)), .8, .9, 2600, .03, 1., 2.4, .3)
@snd('choke', gain=.62, env=1)
def _(r, k): d = 1.5; a = [(0,0)]+[q for t in (.1,.42,.70,1.05) for q in ((t,.05),(t+.05,1),(t+.17,.3),(t+.22,.03))]+[(d,0)]; return voice(r, d, ((0,190),(.5,240),(1.0,170),(d,120)), ((0,'x'),(.7,'e'),(d,'o')), a, 1.6, .9, 1900, .06, 1., 2.4, .7)+bubbles(r, d, ((0,10),(d,60)), 300, 900)*.2
@snd('gurgle', gain=0.62, env=1)
def _(r, k): d = 2.1; b = bubbles(r, d, ((0,60),(.6,200),(1.5,90),(d,10)), 180, 800, .035); return fade(voice(r, d, ((0,310),(.35,210),(1.2,130),(d,80)), ((0,'A'),(.4,'a'),(1.2,'o'),(d,'u')), ((0,0),(.06,1),(.5,.6),(1.3,.25),(d,0)), 1.6, .8, 1700, .06, 1., 2.2, .7)*(.55+.45*np.sign(slow(r, N(d), 16)))+norm(b)*.75, .01, .3)
@snd('mop', 4, gain=0.24)
def _(r, k): d = (1.55,1.6,1.5,1.65)[k]; e = E(d,(0,0),(d*.4,1),(d*.65,.75),(d,0)); y = filt(r.standard_normal(N(d)), 350+60*k, 2600)*e*(1+.25*slow(r, N(d), 14))+filt(r.standard_normal(N(d)), 3500, 9000)*e**2*.16; y += bubbles(r, d, ((0,10),(d*.5,90),(d,30)), 500, 2200, .012)*.35; s = E(d,(0,620),(d*.5,790),(d,640))*(1+.02*slow(r, N(d), 20)); return fade(y+(.10*np.sin(PI2*np.cumsum(s)/SR)*E(d,(0,0),(d*.45,0),(d*.55,1),(d*.7,0),(d,0))*(1+slow(r, N(d), 40)) if k%2 else 0), .05, .2)
def knock(r, b=1.): return modal(r, .4, [f*b for f in (372,1015,1960,3150,4700)], (.055,.035,.02,.01,.006), hit=.0006)+thump(r, .4, 140, 80, .02, .5)*.4
@snd('clatter', gain=.85)
def _(r, k):
    y = np.zeros(N(1.5)); t, g, q = .005, 1., .21
    while q > .014: put(y, knock(r, r.uniform(.94,1.08)), t, g); t += q; q *= .68; g *= .72
    return fade(y+0, .0005, .2)
@snd('shoe', 4, gain=.40)
def _(r, k): d = .3; y = thump(r, d, 150, 85, .026, .8, 700)+wood(r, 1.15, d)*.5; return fade(put(y, thump(r, .15, 190, 120, .012, 1., 1600), .055+.01*k, .4)+hiss(r, d, 1500, 5000, (0,.3),(.03,.05),(d,0))*.25)
# ---- violence --------------------------------------------------------------------------------------------
@snd('whoosh', 2, gain=.6)
def _(r, k): d = .55; n = r.standard_normal(N(d)); c = E(d,(0,0),(d*.55,1),(d,0)); return fade(filt(n, 200, 900)*c+filt(n, 900, 3200)*c**3)
@snd('stinger', 2, gain=0.68, hrtf=0, wet=.3)
def _(r, k):                                    # shrieking strings over a boom
    d = 2.6; t = T(d); y = np.zeros(len(t))
    for i, f in enumerate((587,622,659,932,988,1397)): v = f*(1+.012*np.sin(PI2*(6+i*.3)*t+i))*(1+(.03 if k else -.02)*t); y += filt(2*((np.cumsum(v)/SR+i*.17)%1)-1, 300, 6500)*(.8+.2*slow(r, len(t), 25))/3
    return fade(np.tanh(y*E(d,(0,0),(.012,1),(.5,.7),(d,0)))*.6+thump(r, d, 85, 31, .5, .6, 200), .001, .5)
@snd('riser', gain=.62, hrtf=0)
def _(r, k):
    d = 2.6; t = T(d); y = sum(np.sin(PI2*np.cumsum(E(d,(0,f),(d,f*1.9))*(1+.006*np.sin(PI2*7*t+i)))/SR+i) for i, f in enumerate((110,116.5,155,233,247,370,392,740)))/4; return fade((np.tanh(y)+filt(r.standard_normal(len(t)), 600, 5000)*.5)*(t/d)**2.4, .05, .012)
@snd('boom', gain=1., hrtf=0)
def _(r, k): d = 2.4; return fade(np.tanh(1.5*thump(r, d, 78, 27, .55, .7, 160)), .001, .6)
@snd('grab', gain=.85)
def _(r, k): d = .5; return fade(thump(r, d, 150, 65, .045, 1.1, 700)+hiss(r, d, 400, 3500, (0,1),(.05,.35),(.2,.12),(d,0))*.9+rip(r, d, 60, 110)*E(d,(0,.4),(.2,.1),(d,0)), .001)
@snd('slam', gain=1.)
def _(r, k):
    d = 1.7; y = thump(r, d, 100, 36, .15, 1.2, 420)*1.4; put(y, wood(r, .62, .9)*1., 0); put(y, wood(r, 1.1, .4), .018, .7); y += grains(r, d, ((0,500),(.1,900),(.5,260),(d,8)), 1200, 8000, .0012)*.9*E(d,(0,1),(.4,.6),(d,.1)); return fade(np.tanh(norm(room(r, y, .5, .3)[:N(d)])*2.0), .0008, .4)
@snd('strain', 2, gain=0.42)
def _(r, k): d = .8; return fade(rip(r, d, 24, 90, 350, 2800)*E(d,(0,0),(.5,.9),(d,.1))+bubbles(r, d, ((0,20),(.6,170),(d,30)), 200, 900)*.7+grains(r, d, ((0,30),(.6,160),(d,10)), 500, 3000, .003), .01, .08)
@snd('pop', 2, gain=.95)
def _(r, k): d = .45; y = put(np.zeros(N(d)), crackle(r, .55), .0, 1.3); put(y, thump(r, .2, 210, 70, .03, .9), .004); put(y, crackle(r, .85), .05+.03*k, .5); return fade(np.tanh(1.5*y), .0004)
@snd('tear', 4, gain=0.8)
def _(r, k):
    d = (1.05,1.0,1.7,1.15)[k]; y = rip(r, d, 34, 230-30*k, 260, 5200)*E(d,(0,.5),(.22,1.3),(.45,.5),(d,0))*1.2; put(y, crackle(r, .5), .20, 1.5); put(y, crackle(r, .7), .26, 1.); y += bubbles(r, d, ((0,120),(.25,900),(.6,320),(d,40)), 160, 1300, .028)*1.1+thump(r, d, 120, 50, .09, .8)*np.roll(np.ones(N(d)), 0)*.5+hiss(r, d, 700, 5000, (0,0),(.2,.3),(.26,1),(.6,.25),(d,0))*.8; 
    if k == 2: y += bubbles(r, d, ((0,20),(.4,700),(1.1,500),(d,60)), 110, 520, .05)*1.2; [put(y, crackle(r, .45+.1*i), .30+.07*i, .8) for i in range(4)]
    return fade(np.tanh(1.7*norm(y)), .002, .2)
@snd('spray', 3, gain=0.38)
def _(r, k): d = 1.1; return fade(hiss(r, d, 1200, 7500, (0,0),(.04,1),(.2,.35),(.35,.5),(.6,.12),(d,0))*.6+grains(r, d, ((0,20),(.15,420),(.5,160),(d,8)), 500, 5000, .004)*2+bubbles(r, d, ((0,20),(.2,130),(d,10)), 400, 1800, .012)*.7, .005, .2)
@snd('snap', 3, gain=.34)
def _(r, k): d = .16; t = T(d); f = 900+300*k; return fade(np.sin(PI2*np.cumsum(f*np.exp(-t*18)+160)/SR)*np.exp(-t*45)+grains(r, d, ((0,700),(d,0)), 900, 5000, .002))
@snd('body', 3, gain=.92)
def _(r, k): d = .75; y = thump(r, d, 92, 40, .085, 1.1, 300)*1.2+wood(r, .8, d)*.7; put(y, thump(r, .3, 120, 60, .04, 1.), .07+.03*k, .55); return fade(y+bubbles(r, d, ((0,340),(.2,90),(d,8)), 180, 900, .03)*.8, .001, .15)
@snd('limb', 3, gain=.70)
def _(r, k): d = .45; return fade(thump(r, d, 135, 62, .042, 1.1, 480)+wood(r, 1.1, d)*.5+bubbles(r, d, ((0,240),(.12,60),(d,5)), 250, 1200, .02)*.7, .001)
@snd('slide', gain=.60)
def _(r, k): d = 1.1; e = E(d,(0,0),(.15,.6),(.8,1),(d,0)); return fade((filt(r.standard_normal(N(d)), 250, 1900)*(1+.4*slow(r, N(d), 22))+bubbles(r, d, ((0,60),(.7,300),(d,30)), 250, 1100)*.9+.12*np.sin(PI2*np.cumsum(E(d,(0,330),(d,240))*(1+.05*slow(r,N(d),25)))/SR)*(1+slow(r, N(d), 35)))*e)
def drop_(r, size=1., pool=.5, d=.55):           # one drop of blood. Blood is thick: no clean ringing note like water has, but a soft heavy pat, a low dull gulp as the surface closes over it, and a few sticky specks
    n = N(d); t = T(d); z = r.standard_normal(n); on = np.minimum(1, t/.0012); hit = (filt(z, 420, 3400/size**.5, 1)*np.exp(-t/(.0042*size**.5))*1.15+filt(z, 160, 1500/size**.5, 1)*np.exp(-t/(.0055*size))*1.5+filt(z, 90, 520, 1)*np.exp(-t/(.019*size))*1.3)*on
    f0 = r.uniform(118, 150)/size**.7; body = np.sin(PI2*np.cumsum(f0*(.52+.48*np.exp(-t*34)))/SR)*np.exp(-t/(.024*size))*on*1.1
    y = hit+body; w = r.uniform(.013, .028)*size; q = T(.20); fb = r.uniform(165, 285)/size**.6; wob = 1+.10*slow(r, len(q), 60); gulp = np.sin(PI2*np.cumsum(fb*(1+.75*np.minimum(1, q/.055))*wob)/SR)*np.exp(-q/(.021*size))*np.minimum(1, q/.005); put(y, gulp+filt(r.standard_normal(len(q)), 150, 800, 1)*np.exp(-q/.03)*.5, w, .25+.75*pool)
    for _ in range(r.integers(3, 8)): m = T(.02); put(y, filt(r.standard_normal(len(m)), 500, r.uniform(2400, 5200), 1)*np.exp(-m/r.uniform(.0015, .0045))*np.minimum(1, m/.0005), .010+r.exponential(.045), r.uniform(.15, .75))
    return filt(fade(y+bubbles(r, d, ((0,0),(.03,150),(.16,45),(d,2)), 130, 480, .020)*.30*size**.5+bubbles(r, d, ((0,0),(.02,190),(.12,40),(d,2)), 520, 1500, .006)*.26, .0006, .12), hi=6200, o=1)
@snd('plip', 8, gain=0.30, wet=.22)
def _(r, k): return drop_(r, (.72,.85,1.,1.15,.92,1.35,.78,1.55)[k], (.2,.5,.8,.4,.9,.6,.3,1.)[k])
@snd('clot', 3, gain=.55, wet=.25)
def _(r, k): d = .9; y = np.zeros(N(d)); put(y, drop_(r, 2.3+.3*k, .9, .7), 0, 1.2); put(y, drop_(r, 1.1, .5, .4), .07+.03*k, .4); return fade(y+filt(r.standard_normal(N(d)), 150, 900)*E(d,(0,.5),(.06,.3),(.35,.05),(d,0))*.3+bubbles(r, d, ((0,260),(.25,70),(d,3)), 110, 420, .03)*.55, .001, .2)      # something heavier than a drop
@snd('holy', 6, gain=0.22)                       # holy water: this one is really water
def _(r, k): d = .13; t = T(d); f = 420+150*k; return fade(np.sin(PI2*(f*t+f*(3+k*.7)*t*t))*np.exp(-t*(48-3*k))*np.minimum(1,t*500)+thump(r, d, 230, 150, .008, .8, 2500)*.45)
# ---- what keeps you alive ---------------------------------------------------------------------------------
def can_(r, d=.5, b=1., g=1.):                   # a flat tin of fish: thin lid, heavy inside, so it clanks short and dull
    y = modal(r, d, [f*b*r.uniform(.97,1.03) for f in (690,1180,1930,2870,4150)], (.045,.036,.024,.015,.009), hit=.0006)*.8+thump(r, d, 210*b, 120, .020, .9, 1500)*.9
    return y*g
@snd('tin', 3, gain=.62, wet=.3)
def _(r, k):
    d = 1.25; y = np.zeros(N(d)); t = .0; g = 1.; gap = (.26,.21,.30)[k]
    for i in range(7): put(y, can_(r, .5, r.uniform(.92,1.12), g), t); t += gap; gap *= .62; g *= .60
    n = N(.30); z = filt(r.standard_normal(n), 700, 5200)*np.linspace(1,0,n)**2*.10*(1+slow(r, n, 30)*.6); put(y, z, .52+.05*k); return fade(y, .0006, .2)
@snd('beads', gain=.60, wet=.3)
def _(r, k):                                     # a string of wooden beads bursts and runs over the floor
    d = 2.3; y = np.zeros(N(d)); put(y, modal(r, .2, (1750,3100,5200), (.010,.006,.004), hit=.0003)*1.3+grains(r, .2, ((0,900),(.05,200),(.2,0)), 1500, 8000, .0015)*1.5, 0)
    for _ in range(46):
        t = .16+r.exponential(.10)+r.uniform(0,.22); gap = r.uniform(.10,.21); g = r.uniform(.25,1.); f = r.uniform(1500,3300)
        for _ in range(r.integers(4,11)):
            if t > d-.1: break
            put(y, modal(r, .05, (f,f*1.72,f*2.9), (.0055,.0032,.002), hit=.0003), t, g); t += gap; gap *= .70; g *= .68
    return fade(y, .0005, .3)
@snd('sear', gain=1.0, wet=.5)
def _(r, k):                                     # holy things against her face: a bell-bright strike, then meat on a hot iron
    d = 2.6; t = T(d); bell = sum(np.sin(PI2*f*t+i)*np.exp(-t*(1.6+.9*i))*a for i, (f, a) in enumerate(((392,1.),(784.9,.8),(1177,.55),(1571,.5),(2354,.3),(3140,.2))))
    fry = (filt(r.standard_normal(len(t)), 1800, 9500)*(.55+.45*np.abs(slow(r, len(t), 45)))+grains(r, d, ((0,1500),(1.0,700),(d,60)), 1200, 8000, .002)*1.4)*E(d,(0,0),(.02,1),(.5,.7),(1.4,.22),(d,0))
    return fade(bell*.55+fry*.75+np.pad(thump(r, .6, 120, 44, .12, 1.2, 600), (0, len(t)-N(.6)))*1.1, .001, .5)
@snd('inhale', 2, gain=.30, hrtf=0, wet=.05)
def _(r, k): d = .62; return fade(filt(r.standard_normal(N(d)), 900, 5600)*E(d,(0,0),(.12,.5),(.42,1),(.54,.3),(d,0))*(1+.12*slow(r, N(d), 24))+filt(r.standard_normal(N(d)), 2100, 2900)*E(d,(0,0),(.4,.5),(d,0)), .02, .06)
@snd('exhale', 2, gain=.42, hrtf=0, wet=.06)
def _(r, k): d = 1.15+.2*k; return fade(filt(r.standard_normal(N(d)), 320, 2900)*E(d,(0,0),(.05,1),(.3,.55),(.8,.15),(d,0))*(1+.25*slow(r, N(d), 18))+filt(r.standard_normal(N(d)), 700, 1200)*E(d,(0,0),(.06,.8),(.5,.2),(d,0)), .01, .2)
@snd('ring', gain=0.1, lp=1, hrtf=0, wet=0)
def _(r, k): t = T(5.5); return loop(sum(np.sin(PI2*f*t+i)*(1+.3*slow(r, len(t), .8)) for i, f in enumerate((3950,4310,6120)))/3+.02*filt(r.standard_normal(len(t)), 3000, 9000), .5)

# ---- your own feet, doors and switches -------------------------------------------------------------------
@snd('footwood', 6, gain=.62, wet=.3)
def _(r, k): d = .34; y = thump(r, d, 128*r.uniform(.9,1.1), 64, .024, .9, 700)+wood(r, r.uniform(.9,1.25), d)*.55+modal(r, d, (430*r.uniform(.92,1.1),870,1420,2350), (.020,.013,.008,.004))*.42; put(y, thump(r, .12, 190, 110, .012, 1.2, 1800)+modal(r, .12, (520,1150,1900), (.012,.008,.005))*.5, .070+.015*r.random(), .42); return fade(y+(k % 3 == 0)*grains(r, d, ((0,0),(.07,55),(d,0)), 300, 1600, .006)*.8, .001, .08)
@snd('foottile', 5, gain=.58, wet=.42)
def _(r, k): d = .24; y = thump(r, d, 170, 92, .014, 1.1, 1600)+modal(r, d, (620,1130,2050,3300), (.012,.009,.006,.004))*.35; put(y, hiss(r, .08, 1400, 6500, (0,0),(.008,1),(.08,0))*.5, .05+.01*r.random(), .6); return fade(y, .001, .06)
@snd('footcarpet', 5, gain=.55, wet=.12)
def _(r, k): d = .26; return fade(thump(r, d, 104, 58, .030, .8, 240)+hiss(r, d, 260, 2800, (0,0),(.02,.6),(.07,.14),(.12,.3),(d,0))*.7+modal(r, d, (310,560), (.018,.010))*.22, .004, .08)
@snd('hissing', 5, gain=.95, wet=.4)
def _(r, k):                                    # Mittens, but far too big: spit, a long rasping hiss, and something lower underneath
    d = (1.35,1.8,2.4,1.0,2.0)[k]; n = N(d); air = r.standard_normal(n); a = ((0,0),(.035,1),(.13,.45),(d*.42,.95),(d*.78,.5),(d,0)); y = norm(tract(filt(air, 900, 13000), ((0,'i'),(d*.2,'e'),(d*.5,'A'),(d,'x')), 1.12-.06*k, 2.4), 1.)*.9+filt(air, 3800, 9800)*.13
    y *= (1+.30*slow(r, n, 42)+.18*slow(r, n, 9)).clip(.05)*E(d, *a); put(y, grains(r, .09, ((0,2600),(.09,0)), 1200, 8000, .0016)*1.6, .0); low = rasp(r, d, ((0,58),(d*.4,88-6*k),(d,44)), ((0,'e'),(d*.4,'A'),(d,'o')), ((0,0),(.1,.5),(d*.5,1),(d,0)), .60, 1.1, 1.6, 3.)
    return fade(np.tanh(1.5*(norm(y, 1.)+.42*low+bubbles(r, d, ((0,10),(d*.5,60),(d,5)), 500, 1900, .012)*.22)), .002, .08)
@snd('beast', 5, gain=.95, wet=.3)
def _(r, k):                                    # her weight coming down on old boards, then the claws
    d = .62; y = thump(r, d, 96, 44, .075, 1., 420)+wood(r, .82+.05*k, d)*.7; put(y, modal(r, .12, (330,720,1240), (.022,.014,.008)), .006, .55)
    for i in range(3): put(y, modal(r, .06, (1900*r.uniform(.85,1.2),3300,5100), (.006,.004,.002), hit=.0004), .035+.022*i+r.random()*.01, .28)
    return fade(put(y, hiss(r, .22, 900, 4200, (0,0),(.05,.5),(.22,0)), .16, .16), .001, .1)
@snd('rustle', 3, gain=.55, wet=.15)
def _(r, k): d = .75; return fade(hiss(r, d, 700, 6500, (0,0),(.10,.9),(.24,.3),(.40,.75),(d,0))*(1+.5*slow(r, N(d), 28)).clip(0)*.8+thump(r, d, 120, 70, .03, .5, 500)*.25, .005, .1)
@snd('lid', 3, gain=.55, wet=.25)
def _(r, k): d = .85; y = rip(r, d, 38+8*k, 74, 280, 2300)*E(d,(0,0),(.08,.35),(.3,.5),(.42,0),(d,0))*.6; put(y, thump(r, .35, 130, 66, .035, .9, 700)+wood(r, 1.1, .35)*.6+modal(r, .35, (480,1050,1900), (.018,.011,.006))*.4, .42); return fade(y)
@snd('dooropen', 3, gain=.42, wet=.35)
def _(r, k):
    d = 1.35; y = np.zeros(N(d)); put(y, modal(r, .10, (540,1240,2300,3900), (.016,.010,.007,.004)), .0, .8); put(y, wood(r, 1.3, .2), .05, .6); f = E(d, (0,70), (.35,150-20*k), (.8,95), (d,60))*(1+.16*slow(r, N(d), 7)); x = np.diff(np.floor(np.cumsum(f)/SR), prepend=0)*(.4+.6*r.random(N(d))); q = np.zeros(N(d))
    for fc, w in ((420+60*k,.011),(980,.007),(1720,.005),(2900,.003)): t = T(.07); q += fftconvolve(x, np.sin(PI2*fc*t)*np.exp(-t/w))[:N(d)]
    return fade(y+q*E(d, (0,0),(.12,0),(.3,.55),(.75,.7),(1.1,.25),(d,0))*.55+hiss(r, d, 120, 700, (0,0),(.2,.25),(.8,.2),(d,0))*.4, .001, .2)
@snd('doorshut', 3, gain=.62, wet=.4)
def _(r, k): d = .6; y = thump(r, d, 108, 52, .055, 1., 520)+wood(r, .85+.08*k, d)*.8; put(y, modal(r, .09, (610,1380,2500), (.015,.009,.006)), .012, .7); return fade(y, .001, .12)
@snd('locked', 2, gain=.48, wet=.35)
def _(r, k):
    y = np.zeros(N(.55))
    for i, t0 in enumerate((0,.09,.17,.27)): put(y, modal(r, .12, (480+30*i,1120,2140,3600), (.020,.013,.008,.005))+thump(r, .12, 150, 90, .018, .7, 900)*.8, t0+.01*r.random(), 1-.15*i)
    return fade(y, .001, .08)
@snd('switch', 2, gain=.30, wet=.3)
def _(r, k): y = np.zeros(N(.14)); put(y, modal(r, .06, (1650,2900,4700), (.005,.004,.003)), 0, .5); put(y, modal(r, .09, (1050+120*k,2300,3900), (.009,.006,.004))+thump(r, .09, 260, 170, .008, .5, 2500)*.5, .022); return fade(y, .0005, .03)
@snd('torch', gain=.26, wet=.05, hrtf=0)
def _(r, k): y = np.zeros(N(.12)); put(y, modal(r, .05, (2300,3900,6100), (.004,.003,.002)), 0, .6); put(y, modal(r, .06, (1700,3100), (.006,.004)), .03); return fade(y, .0005, .03)
@snd('tick', 2, gain=.22, wet=.45)
def _(r, k): d = .22; return fade(modal(r, d, (980-170*k,1870-300*k,3150,5200), (.020,.012,.007,.004))+thump(r, d, 210-40*k, 140, .020, .4, 1500)*.6, .0006, .06)
@snd('fridge', gain=.075, lp=1, wet=.1)
def _(r, k): t = T(6.5); n = len(t); return loop(sum(np.sin(PI2*50*h*t+h*1.7)*g for h, g in ((1,.5),(2,1.),(3,.35),(4,.4),(6,.2),(8,.10)))*(1+.10*slow(r, n, 1.5))+filt(r.standard_normal(n), 90, 420)*.45+filt(r.standard_normal(n), 900, 2400)*.05, .5)

# ---- seven days: daytime, chores, the neighbours, weapons ------------------------------------------------
@snd('glass', 3, gain=.95, wet=.4)
def _(r, k):                                    # a pane bursts, then the pieces come down
    d = 1.9; y = np.zeros(N(d)); put(y, thump(r, .2, 220, 90, .02, 1.4, 3000), 0, 1.); put(y, grains(r, .25, ((0,3800),(.25,200)), 1800, 14000, .0015)*3, 0)
    for i in range(70):
        t0 = min(1.5, r.exponential(.28)); f = r.uniform(2100, 7800); L = r.uniform(.05,.22); t = T(L); put(y, (np.sin(PI2*f*t)+.6*np.sin(PI2*f*1.71*t)+.4*np.sin(PI2*f*2.43*t))*np.exp(-t/(L*.22)), t0, .5*r.random()**1.5*np.exp(-t0*.9))
    return fade(np.tanh(1.3*norm(y, 1.4)), .0005, .2)
@snd('gnaw', gain=.50, lp=1, wet=.3)
def _(r, k):                                    # teeth on bone
    d = 6.4; y = np.zeros(N(d)); t = .05
    while t < d-.7:
        q = r.uniform(.18,.34); put(y, filt(rip(r, q, r.uniform(26,40), r.uniform(50,95), 300, 3000), 250, 3400)*E(q,(0,0),(q*.4,1),(q,0))*1.1, t); put(y, crackle(r, r.uniform(.5,1.1)), t+q*.7, r.uniform(.2,.9)); t += q+r.uniform(.05,.35)
    return loop(y+bubbles(r, d, ((0,60),(2,160),(4,50),(d,90)), 170, 900, .03)*.7+rasp(r, d, ((0,46),(3,54),(d,46)), ((0,'o'),(3,'u'),(d,'o')), ((0,.4),(2,.9),(4,.3),(d,.5)))*.22, .5)
WS = [(1.7,((0,520),(.12,1080),(.8,1190),(1.35,980),(1.7,520)),((0,'e'),(.2,'A'),(1.2,'a'),(1.7,'e'))), (2.3,((0,640),(.1,1260),(.7,1340),(1.5,1100),(2.3,430)),((0,'a'),(.15,'A'),(1.6,'a'),(2.3,'o'))), (1.3,((0,600),(.1,1020),(.8,940),(1.3,480)),((0,'i'),(.2,'e'),(1.3,'a')))]
@snd('wscream', 3, gain=.9, env=1, wet=.42)
def _(r, k):
    d, f, v = WS[k]; a = ((0,0),(.06,1),(d*.7,.9),(d*.92,.25),(d,0)); y = voice(r, d, f, v, a, .55+.2*k, .30, 8500, .018, 1.20, 2.8, .12); z = voice(r, d, [(t,q*1.006+4) for t, q in f], v, a, 1.1, .6, 7000, .03, 1.16, 2.6, .35); return norm(room(r, norm(y+.4*z), .5, .15))
@snd('enraged', 3, gain=1., wet=.45)
def _(r, k):                                    # the last night: roar, scream and hiss at once
    d = (2.8,3.3,2.3)[k]; a = rasp(r, d, ((0,60),(.4,175),(1.5,150),(d,40)), ((0,'o'),(.35,'A'),(1.6,'a'),(d,'o')), ((0,0),(.18,1),(d*.7,1),(d,0)), .54, 1.2, 2., 3.8); b = voice(r, d, ((0,420),(.35,1480+170*k),(1.2,1220),(1.6,1580),(d,380)), ((0,'i'),(.4,'A'),(d,'e')), ((0,0),(.28,.9),(d*.72,1),(d*.93,.1),(d,0)), 1.9, .8, 7800, .07, .98, 3.4, .7)
    c = voice(r, d, ((0,300),(.5,760),(d,190)), ((0,'e'),(.5,'a'),(d,'o')), ((0,0),(.4,.8),(d*.8,.7),(d,0)), 1.6, .6, 4800, .05, 1.08, 3., .6); h = hiss(r, d, 2500, 11000, (0,0),(.2,.7),(d*.7,.5),(d,0)); return norm(np.tanh(1.5*room(r, a+b*.62+c*.4+h*.35+bubbles(r, d, ((0,30),(1,120),(d,20)), 150, 800, .03)*.4, .8, .28)))
@snd('howl', gain=.9, wet=.4)
def _(r, k): d = 1.9; return norm(rasp(r, d, ((0,160),(.15,240),(.7,120),(d,50)), ((0,'A'),(.6,'e'),(d,'u')), ((0,0),(.03,1),(.9,.7),(d,0)), .66, 1.4, 2.2, 3.4)+.5*voice(r, d, ((0,900),(.2,1250),(1,620),(d,240)), ((0,'A'),(d,'o')), ((0,0),(.03,1),(.9,.5),(d,0)), 1.8, .7, 6000, .06, .95, 3., .6))
def bird(r, y, t0, kind, g):
    if kind == 0:                                   # maya: quick chirps
        for i in range(r.integers(2,6)): q = .05+.03*r.random(); t = T(q); f = 3900+900*r.random(); put(y, np.sin(PI2*np.cumsum(f+1500*np.sin(np.pi*t/q)*r.choice([-1,1])*.6)/SR)*np.sin(np.pi*t/q)**1.4, t0+i*(.11+.03*r.random()), g)
    elif kind == 1:                                 # a longer falling whistle
        q = .42; t = T(q); put(y, np.sin(PI2*np.cumsum(3100-1250*t/q+70*np.sin(PI2*26*t))/SR)*np.sin(np.pi*t/q), t0, g*.8); put(y, np.sin(PI2*np.cumsum(2500+400*T(.2)/.2)/SR)*np.sin(np.pi*T(.2)/.2), t0+.5, g*.7)
    else:                                           # dove
        for i, (q, f) in enumerate(((.22,520),(.5,470),(.3,455))): t = T(q); put(y, np.sin(PI2*f*t+.6*np.sin(PI2*18*t))*np.sin(np.pi*t/q)**.8, t0+(0,.3,.92)[i], g*.8)
@snd('morning', gain=.16, lp=1, hrtf=0, wet=.2)
def _(r, k):
    d = 23.; y = np.zeros(N(d)); [bird(r, y, r.uniform(0,d-1.8), int(r.choice([0,0,0,1,2])), r.uniform(.12,.75)) for i in range(38)]; leaves = filt(r.standard_normal(N(d)), 500, 4200)*(.35+.3*slow(r, N(d), .3)).clip(.03)*.14; far = filt(r.standard_normal(N(d)), hi=260)*.5; return loop(y+leaves+far*.6, 1.2)
@snd('kulay', gain=.12, lp=1, hrtf=0, wet=.55)
def _(r, k):                                    # a gentle guitar figure for the daytime
    d = 25.6; y = np.zeros(N(d)+SR*2); chords = ((48,55,60,64),(45,52,57,60),(41,48,53,57),(43,50,55,59)); pat = (0,2,3,2,1,3,2,3)
    for b in range(8):
        for i, p_ in enumerate(pat):
            m = chords[b%4][p_]+(12 if p_ else 0); f = 440*2**((m-69)/12); L = int(SR/f); n = N(1.9); z = filt(r.standard_normal(L*2), hi=3600)[:L]; o = np.zeros(n); o[:L] = z
            for j in range(L, n, L): e = min(n, j+L); prev = o[j-L:j]; o[j:e] = (.5*(prev+np.roll(prev,1))*.996)[:e-j]
            put(y, norm(o, 1.)*np.minimum(1, np.arange(n)/60)*np.exp(-T(1.9)*.9), b*3.2+i*.4+r.normal()*.008, .5+.2*(i==0)+.1*r.random())
    y[:SR*2] += y[N(d):N(d)+SR*2]; return y[:N(d)]
@snd('rooster', gain=.30, wet=.5)
def _(r, k): d = 2.1; return voice(r, d, ((0,480),(.14,620),(.22,500),(.36,760),(.62,980),(1.5,900),(d,420)), ((0,'o'),(.2,'e'),(.45,'a'),(d,'u')), ((0,0),(.05,.8),(.17,.5),(.2,.05),(.26,.9),(.4,.5),(.46,1),(1.6,.8),(d,0)), .7, .15, 5200, .012, 1.25, 1.9, .1)
@snd('night', gain=.17, lp=1, hrtf=0, wet=.3)
def _(r, k):                                    # after seven: something large is breathing under the house
    d = 21.; n = N(d); t = T(d); lo = sum(g*np.sin(PI2*f*t+2.5*slow(r, n, .15)) for f, g in ((36.7,1.),(38.9,.9),(55.,.45),(58.3,.45),(77.8,.25)))*(1+.45*np.sin(PI2*t/7)); y = np.tanh(lo*.6)
    for i in range(9): q = r.uniform(2.,4.5); f = r.choice([233,247,311,330,466,494]); a = np.sin(PI2*np.cumsum(E(q,(0,f),(q,f*r.uniform(.90,1.05)))*(1+.007*np.sin(PI2*5*T(q))))/SR)*np.sin(np.pi*T(q)/q)**2; put(y, a+.4*np.roll(a,300), r.uniform(0,d-5), .10+.08*r.random())
    w = norm(tract(filt(r.standard_normal(n), 300, 6000), [(q, c) for q, c in zip(np.linspace(0,d,16), 'oaeouaxioeuaxeao')], .9, 1.6))*(.4+.6*slow(r, n, .5)).clip(0)*.30; return loop(y+w+filt(r.standard_normal(n), hi=70)*1.4, 1.)
@snd('chase', gain=.30, lp=1, hrtf=0, wet=.1)
def _(r, k):
    d = 7.2; b = .3; y = np.zeros(N(d)+SR); [put(y, thump(r, .5, 96 if i%4 else 120, 38, .07, 1., 300), i*b, 1. if i%4 == 0 else .55) for i in range(int(d/b))]; [put(y, filt(2*((np.cumsum(np.full(N(.16), f))/SR)%1)-1, 200, 2600)*np.exp(-T(.16)*16), i*b/2, .22) for i in range(int(d/b*2)) for f in ((73.4 if i%16 < 8 else 77.8),(110 if i%16 < 8 else 116.5))]
    t = T(d); s = sum(filt(2*((np.cumsum(f*(1+.01*np.sin(PI2*6.3*t+i)))/SR)%1)-1, 500, 5000) for i, f in enumerate((587.3,622.3,880.)))*(.5+.5*np.sin(PI2*t/3.6-1.5))*.10; y[:SR] += y[N(d):N(d)+SR]; return y[:N(d)]+s
@snd('chime', gain=.55, wet=.6)
def _(r, k): d = 3.4; return fade(modal(r, d, (174,349,523,698,932,1180,1760), (1.5,1.1,.7,.6,.4,.25,.12), (.7,1.,.6,.5,.35,.3,.2), hit=.001)+thump(r, d, 300, 170, .012, 1., 2500)*.4, .001, .4)
@snd('knock', 2, gain=.75, wet=.35)
def _(r, k): d = (1.3,1.0)[k]; y = np.zeros(N(d)); [put(y, thump(r, .25, 165, 95, .022, 1.2, 1400)+wood(r, 1.5, .25)*.9, t, .8+.2*r.random()) for t in ((.02,.26,.52,.86),(.02,.17,.33,.48))[k]]; return fade(y)
@snd('gun', gain=1., wet=.6)
def _(r, k): d = 1.9; n = r.standard_normal(N(d)); t = T(d); y = np.tanh(6*n*np.exp(-t*55))+filt(n, hi=900)*np.exp(-t*14)*2.4+thump(r, d, 130, 36, .11, 1.2, 300)*2; return norm(np.tanh(1.6*room(r, y, .9, .35)[:N(d)]))*E(d,(0,1),(1.2,.6),(d,0))
@snd('dry', gain=.35, wet=.1)
def _(r, k): y = np.zeros(N(.2)); put(y, modal(r, .1, (1450,2700,4600), (.010,.007,.004), hit=.0004), .01); put(y, modal(r, .1, (2100,3700), (.006,.004)), .07, .5); return y
@snd('swing', 2, gain=.55, wet=.1)
def _(r, k): d = .42; c = E(d,(0,0),(d*.45,1),(d,0)); return fade(filt(r.standard_normal(N(d)), 240, 1100)*c+filt(r.standard_normal(N(d)), 1100, 3000)*c**3*.7)
@snd('bat', 2, gain=.9, wet=.25)
def _(r, k): d = .4; return fade(modal(r, d, [f*(1-.06*k) for f in (410,1080,1720,2900)], (.040,.022,.012,.006), hit=.0005)+thump(r, d, 190, 70, .03, 1.2, 1200)*1.1, .0005)
@snd('yowl', 2, gain=.55, wet=.3)
def _(r, k): d = (.85,1.1)[k]; return voice(r, d, ((0,620),(.12,1150),(d*.6,980),(d,480)), ((0,'i'),(.2,'a'),(d*.7,'A'),(d,'e')), ((0,0),(.05,1),(d*.7,.8),(d,0)), .9, .3, 6500, .03, 1.45, 2.4, .25)
@snd('skitter', 4, gain=.62, wet=.35)
def _(r, k): d = .9; y = np.zeros(N(d)); [put(y, modal(r, .07, (r.uniform(900,1500),2600,4400), (.010,.005,.003), hit=.0004)+thump(r, .07, 180, 110, .012, .7, 900)*.6, t+r.random()*.02, r.uniform(.4,1)) for t in np.arange(.01,.78,.062)]; return fade(y)
@snd('water', gain=.16, lp=1, wet=.2)
def _(r, k): d = 5.; n = N(d); return loop(filt(r.standard_normal(n), 500, 7000)*(1+.2*slow(r, n, 8))*.6+bubbles(r, d, ((0,420),(d,420)), 400, 2400, .014)*.8, .5)
@snd('washer', gain=.20, lp=1, wet=.25)
def _(r, k): d = 4.8; t = T(d); w = .5+.5*np.sin(PI2*t/1.2); return loop(filt(r.standard_normal(N(d)), 120, 900)*(.3+.8*w)+sum(np.sin(PI2*48*h*t+h)/h for h in (1,2,3,5))*.35+bubbles(r, d, ((0,120),(d,120)), 200, 900, .03)*w*.8, .4)
@snd('scrub', gain=.26, lp=1, wet=.15)
def _(r, k): d = 3.6; t = T(d); return loop(filt(r.standard_normal(N(d)), 700, 5200)*np.abs(np.sin(PI2*t/.6))**1.4+bubbles(r, d, ((0,60),(d,60)), 500, 2200, .01)*.4, .3)
@snd('pour', gain=.45, wet=.15)
def _(r, k): d = 1.5; return fade(grains(r, d, ((0,200),(.3,1900),(1.1,1300),(d,20)), 1100, 7000, .0016)*2.2+modal(r, d, (820,1900,3100), (.05,.03,.02))*.1, .02, .2)
@snd('cloth', gain=.30, lp=1, wet=.1)
def _(r, k): d = 3.2; return loop(filt(r.standard_normal(N(d)), 500, 5200)*(.15+.85*np.abs(np.sin(PI2*T(d)/1.6))**2)*(1+.4*slow(r, N(d), 22)), .3)
@snd('phone', gain=.42, lp=1, wet=.4)
def _(r, k): d = 4.4; t = T(d); on = ((t < .85)|((t > 1.15)&(t < 2.0)))*1.; y = (np.sin(PI2*1180*t)+.8*np.sin(PI2*1420*t)+.5*np.sin(PI2*2890*t)+.3*np.sin(PI2*4100*t))*(np.sin(PI2*21*t) > 0); return loop(filt(y*on, 500, 8000)+0*t, .4)
@snd('static', gain=.15, lp=1, wet=.1)
def _(r, k): d = 4.; n = N(d); return loop(filt(r.standard_normal(n), 700, 9000)*(1+.35*slow(r, n, 6)).clip(.1)+grains(r, d, ((0,90),(d,90)), 800, 6000, .003)*2, .4)
@snd('musicbox', gain=.22, wet=.6)
def _(r, k):                                    # an original little tune, a spring winding down
    y = np.zeros(N(13)); t = .1; notes = (76,79,83,81,79,76,74,76,79,76,71,74,76,75); 
    for i, m in enumerate(notes): f = 440*2**((m-69)/12)*(1-.0045*i); L = T(1.8); put(y, (np.sin(PI2*f*L)+.35*np.sin(PI2*f*2.76*L)*np.exp(-L*9)+.2*np.sin(PI2*f*5.4*L)*np.exp(-L*22))*np.exp(-L*3.2), t, .8); t += .42*(1+.055*i)
    return fade(y[:N(t+1.6)], .001, .5)
@snd('whisper', gain=.30, lp=1, wet=.5)
def _(r, k): d = 7.; n = N(d); y = np.zeros(n); [put(y, norm(tract(filt(r.standard_normal(N(1.1)), 500, 9000), [(j*.14, c) for j, c in enumerate(r.permutation(list('aeiouxAe')))], 1.05, 1.2))*E(1.1,(0,0),(.1,1),(.3,.2),(.5,.9),(.75,.15),(.9,.7),(1.1,0)), t, r.uniform(.3,1)) for t in np.arange(.1, 5.7, .45)]; return loop(y, .5)
@snd('pickup', gain=.35, wet=.1)
def _(r, k): return fade(hiss(r, .3, 900, 6000, (0,0),(.05,.8),(.3,0))*.6+modal(r, .3, (700,1500), (.02,.012))*.5)
@snd('relief', gain=.38, hrtf=0, wet=.5)
def _(r, k): d = 2.6; t = T(d); return fade(sum(np.sin(PI2*f*t)*np.exp(-t*1.6)*np.minimum(1, t*7) for f in (261.6,329.6,392.,523.3))/3, .02, .5)
@snd('drip', gain=.50, lp=1, wet=.42)
def _(r, k):                                    # blood coming through the boards: a string lets go, hangs, lets go again, never in time. It falls into what is already there
    d = 13.; y = np.zeros(N(d)); t = .2
    while t < 12.1:
        big = r.random() < .3; put(y, drop_(r, r.uniform(1.25,1.7) if big else r.uniform(.75,1.1), r.uniform(.45,1.)), t, r.uniform(.75,1.) if big else r.uniform(.35,.75))
        if r.random() < .42: [put(y, drop_(r, r.uniform(.5,.75), .25, .3), t+dt, r.uniform(.12,.34)) for dt in np.cumsum(r.uniform(.07,.17,r.integers(1,4)))]      # the tail of the string breaks up after it
        t += r.choice([.42,.66,.95,1.35,1.9], p=[.2,.28,.26,.18,.08])*r.uniform(.85,1.15)
    ooze = bubbles(r, d, ((0,7),(d,7)), 100, 340, .035)*.16+filt(r.standard_normal(N(d)), 120, 520)*np.clip(slow(r, N(d), .9), 0, 3)*.010; return loop(y+ooze, .35)

# ---- outside the house, and the film scenes ---------------------------------------------------------------
@snd('wind', gain=.20, lp=1, hrtf=0, wet=.1)
def _(r, k):                                    # a soft morning wind in the leaves, in long gusts
    d = 21.; n = N(d); g = (.45+.42*slow(r, n, .16)).clip(.06); y = filt(r.standard_normal(n), 180, 900)*g*.8+filt(r.standard_normal(n), 1400, 6800)*g**2*.55*(1+.35*slow(r, n, 5))+filt(r.standard_normal(n), hi=140)*g*1.6; return loop(y, 1.5)
@snd('windnight', gain=.26, lp=1, hrtf=0, wet=.3)
def _(r, k):                                    # the same wind with a throat in it
    d = 19.; n = N(d); g = (.45+.45*slow(r, n, .2)).clip(.05); y = filt(r.standard_normal(n), hi=170)*g*2.4+filt(r.standard_normal(n), 300, 1200)*g*.35
    for f, a in ((262,1.),(311,.7),(415,.5),(523,.28)): c = f*(1+.05*slow(r, n, .18)); z = r.standard_normal(n); y += filt(z, f*.96, f*1.05, 2)*a*g**2*1.9*(1+.1*slow(r, n, 3))
    return loop(y, 1.5)
@snd('cricket', gain=.085, lp=1, wet=.2)
def _(r, k):
    d = 9.; y = np.zeros(N(d)); 
    for f, per, a in ((4300,.62,1.),(4720,.81,.6),(3650,1.13,.45)):
        for t0 in np.arange(.05, d-.3, per): [put(y, np.sin(PI2*f*T(.016))*np.sin(np.pi*T(.016)/.016), t0+i*.024+r.normal()*.002, a*(.7+.3*r.random())) for i in range(r.integers(5,9))]
    return y
@snd('capiz', 3, gain=.22, wet=.45)
def _(r, k): d = 2.2; y = np.zeros(N(d)); [put(y, modal(r, .7, [f*r.uniform(.97,1.03) for f in (2350,3720,5160,6900)], (.16,.10,.06,.03), hit=.0008), r.random()*1.3, .3+.7*r.random()) for i in range(7+3*k)]; return fade(y)
@snd('nightfall', gain=1., hrtf=0, wet=.45)
def _(r, k):                                    # the morning is switched off: a breath sucked in, then the floor drops
    d = 6.; y = E(d,(0,0),(.52,1),(.58,0),(d,0))**2*filt(r.standard_normal(N(d)), 300, 5200)*1.1; put(y, thump(r, 2.6, 120, 27, .62, 1.4, 260), .60, 2.2); put(y, modal(r, 4.5, (61,92,129,173,259,366,517), (1.8,1.4,1.1,.9,.6,.4,.25), (1,.8,.7,.6,.5,.4,.3)), .60, .55)
    for f in (587,622,659,932,988): q = T(4.2); put(y, np.sin(PI2*np.cumsum(f*(1+.006*slow(r, len(q), 6))*np.exp(-q*.035))/SR)*np.exp(-q*.85)*np.minimum(1,q*30), .60, .16)
    return fade(np.tanh(y*1.1), .01, .8)
@snd('drag', gain=.62, lp=1, wet=.3)
def _(r, k): d = 3.6; n = N(d); g = (.55+.45*np.sin(PI2*T(d)*.833)).clip(.1); return loop(filt(r.standard_normal(n), 130, 1500)*g*(1+.4*slow(r, n, 18))+bubbles(r, d, ((0,90),(d,90)), 200, 900)*.7*g, .5)
@snd('nails', 2, gain=.55, wet=.35)
def _(r, k): d = (1.2,.8)[k]; y = sum(rip(r, d, 60+20*i, 34+12*i, 900+350*i, 6200)*.4 for i in range(4)); return fade(y*E(d,(0,0),(.05,1),(d*.7,.7),(d,0))+.2*hiss(r, d, 2200, 7000, (0,0),(.1,1),(d,0)))
@snd('impale', gain=1., wet=.3)
def _(r, k): d = 1.3; y = hiss(r, d, 400, 4200, (0,0),(.05,.8),(.09,.1),(d,0)); put(y, thump(r, .5, 150, 52, .07, 1.3, 700), .07, 1.6); put(y, crackle(r, .45), .08, 1.4); y += bubbles(r, d, ((0,0),(.08,900),(.4,260),(d,20)), 140, 1100, .03)*1.2; return fade(np.tanh(1.5*norm(y)), .001, .2)
@snd('necksnap', gain=1., wet=.35)
def _(r, k): d = .8; y = np.zeros(N(d)); put(y, crackle(r, .3), .0, .7); [put(y, modal(r, .2, (310,720,1460,2700,4100), (.02,.014,.01,.006,.004), hit=.0006)+grains(r, .2, ((0,1600),(.2,0)), 700, 6000, .002)*.8, t, g) for t, g in ((.12,.8),(.17,1.5),(.215,.7))]; return fade(np.tanh(1.8*norm(y)), .001, .1)
@snd('tumble', gain=1., wet=.4)
def _(r, k):                                    # a body going down a wooden staircase
    d = 3.2; y = np.zeros(N(d)); [put(y, thump(r, .4, 130-10*(i%3), 48, .05, 1.1, 420)+wood(r, .9+.12*(i%4), .4)*.8, t, g) for i, (t, g) in enumerate(((.02,1.),(.34,.8),(.52,.6),(.80,.95),(1.02,.55),(1.21,.75),(1.46,.6),(1.66,.8),(1.95,1.2)))]; return fade(y+bubbles(r, d, ((0,30),(1.95,260),(d,5)), 200, 900)*.5, .001, .3)

# ---- when she hides: recordings made with ElevenLabs (tools/eleven/sfx), cut up, thickened and made wrong ------
def take(f, a, b, i=.02, o=.12):
    x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(Path(__file__).parent/f'eleven/sfx/{f}.mp3'),'-f','f32le','-ar',str(SR),'-ac','1','-'], capture_output=True, check=True).stdout, '<f4').astype(float)[N(a):N(b)]; return fade(norm(x, 1.), i, o)
def lower(x, k): return np.interp(np.arange(int(len(x)/k))*k, np.arange(len(x)), x)      # slower and deeper together
def under(x, k=.5, g=.5): y = lower(x, k)[:len(x)]; return x+np.pad(y, (0, len(x)-len(y)))*g          # the same throat an octave down, beneath it
def swell(r, x, d=.9, g=.5): e = x[:N(.6)][::-1]; ir = filt(r.standard_normal(N(d))*np.exp(-T(d)*4/d), 200, 4000); w = norm(fftconvolve(e, ir)[:N(d)][::-1])*np.linspace(0,1,N(d))**2; return np.concatenate([w*g, x])   # its own echo, arriving before it does
@snd('rattle', gain=.40, lp=1)
def _(r, k):                                    # a throat clicking behind a door, then the long breath in
    y = np.zeros(N(23.5)); t = 0.
    for x, g in ((take('rattle_3', .75, 5.0, .2, .5), 1.), (take('rattle_3', 8.1, 13.4, .5, 1.4), .75), (take('rattle_4', .25, 2.3, .05, .3), .9), (take('rattle_4', 3.3, 4.6, .03, .2), .8), (lower(take('rattle_2', .5, 3.5, .1, .5), .8), .85), (take('rattle_1', 6.0, 11.5, .8, 1.8), .8)): put(y, x, t, g); t += len(x)/SR-.25
    y = y[:int(t*SR)]; return loop(np.tanh(1.5*y)+.35*filt(lower(np.pad(y, (0, len(y))), .5)[:len(y)], 40, 900), .25)
@snd('croak', 4, gain=.72, wet=.4)
def _(r, k): f, a, b = (('rattle_3',.75,3.4),('rattle_4',.2,2.3),('rattle_4',3.3,4.7),('rattle_2',.5,3.5))[k]; return under(lower(take(f, a, b, .01, .4), .86), .5, .6)
@snd('purrbad', gain=.42, lp=1)
def _(r, k): x = take('purr_1', .6, 19.4, .1, .1); return loop(np.tanh(2.6*filt(x, 38))+.5*filt(np.abs(filt(x, 38, 400)), 120, 1400)*3, .8)   # driven, so small speakers can hear it too
@snd('wrongmeow', 6, gain=.62, wet=.5)
def _(r, k): f, a, b, g = (('meow_4',.4,5.6,1.),('meow_2',.25,5.4,.94),('meow_3',9.25,14.2,1.),('meow_5',1.25,7.4,.92),('meow_3',.1,6.6,.86),('meow_1',6.55,9.1,.9))[k]; return swell(r, under(lower(take(f, a, b, .03, .5), g), .5, .4))
@snd('teeth', 4, gain=.62, wet=.3)
def _(r, k): f, a, b = (('teeth_2',.45,3.3),('teeth_4',.45,4.6),('teeth_3',.5,4.3),('teeth_1',4.75,7.7))[k]; x = take(f, a, b, .002, .2); return np.tanh(2.*x)+.3*under(x, .5, 1.)
@snd('snuffle', 4, gain=.75, wet=.2)
def _(r, k): x = take(f'sniff_{k+1}', *((.55,4.9),(.35,4.9),(.5,4.6),(.3,5.8))[k], .02, .15); return filt(under(x, .6, .35), 70)
@snd('clawdrag', 4, gain=.5, wet=.35)
def _(r, k): x = take(f'sniff_{k+1}', *((5.8,12.0),(5.8,12.0),(5.75,9.5),(6.7,10.8))[k], .15, .4); d = len(x)/SR+.01; return under(x, .7, .5)+.25*(rip(r, d, 16, 30, 500, 3800)*E(d,(0,0),(.5,1),(d-.4,.8),(d,0)))[:len(x)]
@snd('chuckle', 4, gain=.8, wet=.45)
def _(r, k): x = lower(take(f'sniff_{k+1}', *((12.45,14.6),(12.8,14.7),(12.95,14.5),(12.15,14.7))[k], .01, .3), .84); return np.tanh(2.2*filt(x, 45))
@snd('ming', 2, gain=.85, wet=.5)
def _(r, k):                                    # "ming, ming, ming": how you call a cat here. She is calling you
    x = take(f'ming_{k+1}', 0, 30, .01, .2); return swell(r, x+.45*filt(lower(x, .8)[:len(x)], 90)+.25*hiss(r, len(x)/SR+.01, 900, 5000, (0,0),(.3,.1),(len(x)/SR,0))[:len(x)], 1.1, .6)

# ---- the gate ---------------------------------------------------------------------------------------------
@snd('hellwind', gain=.62, lp=1, wet=.4)
def _(r, k):                                    # a furnace, and very many people a long way down
    d = 9.; n = N(d); y = filt(r.standard_normal(n), 28, 260)*(1+.35*slow(r, n, .7))*1.3+filt(r.standard_normal(n), 300, 1500)*(1+.6*slow(r, n, 1.4))*.18
    for i in range(16): q = 1.6+r.random()*2.2; f = r.uniform(130, 420); w = 'aoeu'[r.integers(4)]; put(y, voice(r, q, ((0,f),(q*.4,f*r.uniform(1.05,1.5)),(q,f*.7)), ((0,'o'),(q*.4,w),(q,'u')), ((0,0),(q*.35,1),(q,0)), .5, .4, 2400, .03, r.uniform(.8,1.1)), r.random()*(d-q-.1), .05+.10*r.random())
    return loop(np.tanh(1.2*y), 1.)
@snd('gaterise', gain=1., wet=.4)
def _(r, k):                                    # stone and roots dragged up through floorboards
    d = 3.1; n = N(d); g = rip(r, d, 9, 21, 60, 900)*1.6+rip(r, d, 23, 41, 300, 3400)*.5; y = g*E(d,(0,0),(.25,.8),(.9,.55),(1.4,1),(2.6,.9),(d,0)); y += filt(r.standard_normal(n), 25, 95)*E(d,(0,0),(.4,1),(2.6,1),(d,.1))*1.6
    for i in range(26): put(y, crackle(r, r.uniform(.4,.9)), r.random()*2.7, .25+.6*r.random())
    return fade(np.tanh(1.4*norm(y)), .02, .15)
@snd('gateburst', gain=1.1, wet=.5)
def _(r, k): d = 2.8; y = thump(r, d, 88, 26, .42, 1.3, 500)*1.6; put(y, wood(r, .42, 1.2), 0, 1.4); put(y, wood(r, .66, .8), .05, 1.1); y += hiss(r, d, 90, 1800, (0,0),(.05,1),(.5,.45),(d,0))*.9+grains(r, d, ((0,900),(.3,500),(1.2,60),(d,4)), 700, 7000, .0016)*.9*E(d,(0,1),(1,.4),(d,0)); return fade(np.tanh(1.9*norm(room(r, y, .9, .35)[:N(d)])), .0008, .5)
@snd('gateslam', gain=1.15, wet=.55)
def _(r, k): d = 3.2; y = thump(r, d, 70, 23, .62, 1.2, 380)*1.8; put(y, wood(r, .36, 1.6), 0, 1.5); put(y, modal(r, 2.8, (61,143,227,391,612,905), (1.1,.9,.6,.4,.25,.14)), .004, .55); put(y, wood(r, .5, .8), .09, .8); return fade(np.tanh(2.1*norm(room(r, y, 1.1, .35)[:N(d)])), .0006, .7)
@snd('thunk', gain=.8, wet=.4)
def _(r, k): d = 1.4; y = thump(r, d, 60, 30, .3, .5, 200); put(y, wood(r, .5, .6), .01, .7); return fade(y, .002, .4)
@snd('lash', 2, gain=.95, wet=.3)
def _(r, k): d = .62; e = .17+.06*k; y = hiss(r, d, 500-120*k, 6500, (0,0),(e,1),(e+.05,.25),(d,0))*.9; put(y, grains(r, .06, ((0,2600),(.06,40)), 1500, 11000, .0010), e, 2.2); put(y, thump(r, .3, 190, 60, .03, 1., 900), e+.004, 1.1); return fade(y+bubbles(r, d, ((0,10),(e,320),(d,20)), 180, 900, .03)*.7, .002)
@snd('slither', gain=.5, lp=1, wet=.3)
def _(r, k): d = 5.; n = N(d); return loop(bubbles(r, d, ((0,90),(1.6,220),(3,80),(d,120)), 140, 900, .035)*.8+filt(r.standard_normal(n), 250, 2200)*np.clip(slow(r, n, 2.2), 0, 3)*.22, .5)
@snd('tentscream', gain=.8, wet=.5)
def _(r, k): d = 1.5; return norm(voice(r, d, ((0,210),(.12,520),(.6,430),(d,120)), ((0,'u'),(.2,'o'),(d,'u')), ((0,0),(.05,1),(.8,.6),(d,0)), 2., .8, 3000, .08, .7, 3.2, .8)+bubbles(r, d, ((0,200),(.5,260),(d,30)), 160, 700, .04)*.6)
@snd('hellcry', gain=.8, wet=.6)
def _(r, k):
    d = 1.8; y = np.zeros(N(d+.4))
    for i in range(5): f = r.uniform(180, 520); put(y, voice(r, d, ((0,f*.8),(.2,f*1.35),(d,f*.55)), ((0,'o'),(.25,'a'),(d,'u')), ((0,0),(.08+.04*i,1),(d,0)), 1.1, .4, 4200, .03, r.uniform(.85,1.1), 2.6), .05*i, .5)
    return y
@snd('fearscream', 3, gain=1.1, wet=.45)
def _(r, k):                                    # not anger any more: a cat's yowl, far too big, breaking as it goes up, with the roar going under it
    d = (3.0,2.4,3.3)[k]; top = (1240,1420,1520)[k]; w = [(0,520),(.18,top*.9),(d*.35,top),(d*.45,top*.72),(d*.55,top*1.08),(d*.8,top*.8),(d,260)]; a = voice(r, d, w, ((0,'i'),(.2,'e'),(d*.4,'A'),(d*.6,'a'),(d,'u')), ((0,0),(.06,1),(d*.42,.85),(d*.47,.35),(d*.55,1),(d*.85,.6),(d,0)), 1.5, .55, 7600, .045, 1.12, 3.2, .35)
    b = voice(r, d, [(t, f*.503+3) for t, f in w], ((0,'e'),(d*.4,'A'),(d,'o')), ((0,0),(.1,.9),(d*.8,.8),(d,0)), 2., .7, 4200, .06, .86, 3.3, .7); g = rasp(r, d, ((0,70),(.3,150),(d*.7,120),(d,42)), ((0,'o'),(.4,'A'),(d,'o')), ((0,0),(.2,.8),(d*.75,.9),(d,0)), .56, 1.2, 1.9, 3.6); return norm(np.tanh(1.5*room(r, a+b*.55+g*.60+bubbles(r, d, ((0,30),(1,90),(d,20)), 160, 800, .03)*.35, .9, .28)))

def ir():                                       # the hallway's own echo: close hard walls, long narrow tail
    r = np.random.default_rng(5); d = 1.5; t = T(d); y = np.stack([filt(r.standard_normal(len(t)), 140, 5200)*np.exp(-t*4.6)*.35+filt(r.standard_normal(len(t)), 140, 1400)*np.exp(-t*3.2)*.30 for _ in 'LR'])
    for ch in (0,1):
        for ms in (6.7,9.8,13.4,15.1,20.3,27.,36.,47.): y[ch, int((ms+ch*.9+r.random())*SR/1000)] += 2.2*np.exp(-ms/22)*r.choice([-1,1])
    y[:, :60] *= np.linspace(0,1,60); return y/np.sqrt((y**2).sum(1)).max()
def save(name, x):
    x = np.atleast_2d(x).T.astype('<f4'); p = subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac',str(x.shape[1]),'-i','-','-c:a','libvorbis','-q:a','4',str(OUT/f'{name}.ogg')], input=x.tobytes(), capture_output=True)
    if p.returncode: raise RuntimeError(p.stderr.decode())
def job(a):
    name, k = a; f, n, gain, lp, env, wet, hrtf = S[name]; x = np.asarray(f(np.random.default_rng(zlib.crc32(f'{name}{k}'.encode())), k), float); assert np.isfinite(x).all(), name; x = norm(x-x.mean() if lp else filt(x, 28), .89)
    loud = lambda q: np.sort(np.sqrt(np.add.reduceat(q*q, np.arange(0, len(q), N(.05)))/N(.05)))[-3:].mean()
    if loud(x) < .24: x = norm(np.tanh(x*min(5., .27/loud(x))*1.15), .89)      # squash spikes so short sounds have body
    fn = f'{name}{k+1}' if n > 1 else name; save(fn, x)
    w = N(.05); h = np.sqrt(np.add.reduceat(x*x, np.arange(0, len(x), w))/w); return name, k, fn, round(len(x)/SR, 3), float(np.sort(h)[-3:].mean()), [round(float(q), 2) for q in h/h.max()] if env else None
if __name__ == '__main__':
    want = sys.argv[1:] or list(S); jobs = [(n, k) for n in want for k in range(S[n][1])]; mp = OUT/'manifest.json'; man = json.loads(mp.read_text()) if sys.argv[1:] else {}
    with Pool(5) as p: res = p.map(job, jobs, chunksize=1)
    if not sys.argv[1:]: save('ir', ir())
    for n in want: man[n] = dict(files=[], gain=round(S[n][2]*(.28/np.mean([q[4] for q in res if q[0] == n]))**.75, 3), loop=S[n][3], wet=S[n][5], hrtf=S[n][6])
    for n, k, fn, L, rms, env in sorted(res): man[n]['files'].append(dict(f=fn, len=L, **({'env': env} if env else {}))); print(f'{fn:12s}{L:6.2f}s  loud {rms:.2f}')
    mp.write_text(json.dumps(man, separators=(',', ':'))); print('DONE', len(res))
