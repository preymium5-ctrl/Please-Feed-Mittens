"""Every surface in the house, painted from nothing: python tools/build_textures.py [name ...]
Writes colour (name.jpg) and bump (name_n.jpg) to art/house/out/tex. Most are pale so the house can tint them."""
import sys, zlib, json, numpy as np
from pathlib import Path
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
OUT = Path(__file__).parent.parent/'art/house/out/tex'; T = {}
def tex(f): T[f.__name__.strip('_')] = f; return f
def cloud(r, n, beta=1.6, lo=1, hi=1e9, ax=1., ay=1.):                       # tileable noise; ax, ay stretch it
    f = np.hypot(np.fft.fftfreq(n)[:,None]*n*ay, np.fft.rfftfreq(n)[None]*n*ax); a = np.where((f >= lo) & (f < hi), np.maximum(f, 1)**-beta, 0); x = np.fft.irfft2(np.fft.rfft2(r.standard_normal((n, n)))*a, s=(n, n)); return (x-x.mean())/x.std()
def rgb(v, c=(1,1,1)): return np.asarray(v)[..., None]*np.array(c)
def blur(x, s): return gf(x, s, mode='wrap')
def save(name, c, h=None, k=1.):
    Image.fromarray((np.clip(c, 0, 1)*255).astype('u1')).save(OUT/f'{name}.jpg', quality=90)
    if h is not None: gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k; n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n*.5+.5)*255).astype('u1')).save(OUT/f'{name}_n.jpg', quality=92)
def grain(r, n, k=1.):                                                       # long fibres with the arched figure of a sawn log; runs along x
    w = cloud(r, n, 1.9, 1, 60, 5., 1.); y = np.linspace(0, 1, n, 0)[:,None]; ring = np.sin(2*np.pi*(y*7+w*1.15)); ring = np.sign(ring)*np.abs(ring)**.7; pore = np.minimum(cloud(r, n, .35, 40, 900, 14., 1.), 0); return .42*ring+.38*cloud(r, n, .9, 6, 500, 12., 1.)+.42*pore+.22*cloud(r, n, 1.8, 1, 12)
@tex
def plank(r):
    n = 1024; rows = 14; c = np.zeros((n, n, 3)); h = np.zeros((n, n)); G = [grain(r, n) for _ in range(3)]
    for i in range(rows):
        a, b = round(i*n/rows), round((i+1)*n/rows); cut = sorted(((r.random()+np.array([0, .5+r.uniform(-.08,.08)])) % 1*n).astype(int)); g = np.roll(G[i % 3], r.integers(n), 1)[a:b]
        for (p, q) in ((cut[0], cut[1]), (cut[1], cut[0]+n)):
            ix = np.arange(p, q) % n; t = r.uniform(.72, 1.06); v = t*(.80+.085*np.roll(g, r.integers(n), 1)[:, ix]); hue = r.uniform(-.03, .03); c[a:b, ix] = v[..., None]*np.array([1+hue, .97, .93-hue]); h[a:b, ix] = .012*g[:, ix]+r.uniform(-.02, .02)
            d = np.minimum(np.arange(q-p), np.arange(q-p)[::-1]); e = np.minimum(np.arange(b-a), np.arange(b-a)[::-1])[:,None]; gap = np.minimum(np.minimum(d[None], e)/2.2, 1); c[a:b, ix] *= (.22+.78*gap)[..., None]; h[a:b, ix] -= .3*(1-gap)
    wear = cloud(r, n, 1.8, 1, 30); c *= (1-.05*wear.clip(0, 2))[..., None]; scr = blur((cloud(r, n, .2, 30, 500, .02, 1.) > 2.7)*1., .6); c += scr[..., None]*.08; save('plank', c, h, 6)
@tex
def wood(r): n = 1024; g = grain(r, n); save('wood', rgb(.78+.13*g, (1, .96, .92)), g*.02, 4)
@tex
def paint(r): n = 512; a = cloud(r, n, 1.7, 1, 40); s = cloud(r, n, .5, 20, 250, .15, 1.); chip = blur((cloud(r, n, 1.3, 6, 200) > 3.0)*1., .7); save('paint', rgb(.90+.025*a+.012*s)*(1-.45*chip[..., None]), s*.012+a*.01-chip*.12, 4)
@tex
def plaster(r): n = 1024; a = cloud(r, n, 1.9, 1, 20); f = cloud(r, n, .7, 20, 400); st = cloud(r, n, 2.2, 1, 12); save('plaster', rgb(.86+.025*a+.018*f, (1,.99,.96))*(1-.03*np.clip(st-1, 0, 1.5))[..., None], f*.02+a*.03, 5)
def paper(name, r, pat, k=.16, n=1024): a = cloud(r, n, 1.9, 1, 14); f = cloud(r, n, .4, 60, 500, 1., .4); fade = 1-.5*np.clip(cloud(r, n, 1.7, 2, 40), 0, 1.6)/1.6; v = .90-k*pat*fade; st = np.clip(cloud(r, n, 2.2, 1, 10)-.9, 0, 2); save(name, rgb(v+.015*a+.012*f, (1,.985,.95))*(1-.03*st[..., None]*np.array([.6,.8,1.2])), pat*.03+f*.010, 4)
def draw(n, f, s=3): im = Image.new('L', (n*s, n*s)); f(ImageDraw.Draw(im), n*s); return np.asarray(im.resize((n, n), Image.LANCZOS), float)/255
def ring_(d, N, pts, **k):                                                    # draw a shape on all sides of the tile so it repeats
    for ox in (-N, 0, N):
        for oy in (-N, 0, N): d.polygon([(x+ox, y+oy) for x, y in pts], **k)
def damask(N, d, cx, cy, s, fill=255):
    t = np.linspace(0, 2*np.pi, 260)
    def blob(fx, fy, f=fill): ring_(d, N, [(cx+s*a, cy+s*b) for a, b in zip(fx, fy)], fill=f)
    blob(.30*np.sin(t)*(1+.45*np.cos(3*t)), .62*np.cos(t)-.10); blob(.20*np.sin(t)*(1+.4*np.cos(3*t)), .44*np.cos(t)-.10, 0); blob(.10*np.sin(t), .28*np.cos(t)-.10)
    for sx in (-1, 1):
        for a0, r0, L in ((.35, .30, .42), (1.15, .34, .40), (2.1, .36, .44), (2.75, .42, .34)):
            u = np.linspace(0, 1, 40); an = a0+u*1.5; w = .075*np.sin(np.pi*u)**.7; x = (r0+u*.16*L)*np.sin(an)+.13; y = -(r0+u*L*.55)*np.cos(an); nx, ny = np.gradient(y), -np.gradient(x); q = np.hypot(nx, ny); blob(np.r_[x+nx/q*w, (x-nx/q*w)[::-1]]*sx, np.r_[y+ny/q*w, (y-ny/q*w)[::-1]])
@tex
def wphall(r): paper('wphall', r, np.maximum(draw(1024, lambda d, N: [damask(N, d, (i%2*.5+(.25 if i>1 else 0))*N, (.25+.5*(i>1))*N, N*.235) for i in range(4)]+[ring_(d, N, [((i%2*.5+(0 if i>1 else .25))*N+a*N*.022, (.25+.5*(i>1))*N+b*N*.034) for a, b in ((0,-1),(1,0),(0,1),(-1,0))], fill=170) for i in range(4)]), 0), .20)
@tex
def wpliving(r): paper('wpliving', r, np.maximum(draw(1024, lambda d, N: [damask(N, d, (i%2*.5+(.25 if i>1 else 0))*N, (.25+.5*(i>1))*N, N*.25) for i in range(4)]+[ring_(d, N, [((i%2*.5+(0 if i>1 else .25))*N+a*N*.022, (.25+.5*(i>1))*N+b*N*.034) for a, b in ((0,-1),(1,0),(0,1),(-1,0))], fill=170) for i in range(4)]), .25*(np.sin(np.arange(1024)/1024*2*np.pi*64)[None]*.5+.5)), .34)
@tex
def wpmaster(r): paper('wpmaster', r, draw(1024, lambda d, N: [(d.rectangle([i*N/4, 0, i*N/4+N/9, N], fill=130), d.rectangle([i*N/4+N/7.6, 0, i*N/4+N/7.1, N], fill=200), damask(N, d, i*N/4+N/18, (.25+.5*(i%2))*N, N*.085)) for i in range(4)]), .24)
@tex
def wpsitter(r):
    def f(d, N):
        for i in range(16):
            x, y = ((i%4)+.5*((i//4)%2)+.25)*N/4, (i//4+.5)*N/4; a0 = r.random()*6
            for k in range(6): a = a0+k*np.pi/3; q = N*.022; ring_(d, N, [(x+np.cos(a)*q+np.cos(t)*q*.72, y+np.sin(a)*q+np.sin(t)*q*.72) for t in np.linspace(0, 6.28, 24)], fill=230)
            ring_(d, N, [(x+np.cos(t)*N*.011, y+np.sin(t)*N*.011) for t in np.linspace(0, 6.28, 20)], fill=60)
            for s in (-1, 1): u = np.linspace(0, 1, 20); px = x+s*N*.075*u; py = y+N*(.03+.055*u**1.5); w = N*.012*np.sin(np.pi*u); ring_(d, N, [*zip(px, py-w), *zip(px[::-1], (py+w)[::-1])], fill=170)
    paper('wpsitter', r, draw(1024, f), .22)
@tex
def wpchild(r):
    def f(d, N):
        for i in range(12):
            x, y = ((i%4)+.5*((i//4)%2)+.25)*N/4, (i//4+.5)*N/3; q = N*.034
            if i % 3: ring_(d, N, [(x+q*(1 if j%2 == 0 else .42)*np.sin(j*np.pi/5+i), y-q*(1 if j%2 == 0 else .42)*np.cos(j*np.pi/5+i)) for j in range(10)], fill=200)
            else: ring_(d, N, [(x+np.cos(t)*q*1.2, y+np.sin(t)*q*1.2) for t in np.linspace(1.1, 5.2, 30)]+[(x+q*.55+np.cos(t)*q*.98, y+np.sin(t)*q*.98) for t in np.linspace(4.95, 1.35, 30)], fill=220)
    paper('wpchild', r, draw(1024, f), .26)
@tex
def wpstudy(r): paper('wpstudy', r, draw(1024, lambda d, N: [damask(N, d, (i%4+.5*((i//4)%2)+.25)*N/4, (i//4+.5)*N/4, N*.105) for i in range(16)]), .26)
def tiles(name, r, n, nx, ny, g, col, off=0, bump=5, dirt=.35, vary=.04, rough=.01):
    y, x = np.mgrid[:n, :n]/n; j = (y*ny).astype(int); xx = (x*nx+off*(j%2)) % nx; i = xx.astype(int); u, w = (xx-i)/nx*n, (y*ny-j)/ny*n; e = np.minimum(np.minimum(u, n/nx-u), np.minimum(w, n/ny-w)); k = np.clip((e-g)/2.5, 0, 1); c = col(i, j)*(1+vary*r.standard_normal((ny, nx))[j, i])[..., None]+.012*cloud(r, n, 1., 4, 300)[..., None]; gr = .42*(1-dirt*np.clip(cloud(r, n, 1.6, 1, 30), 0, 1)); st = np.clip(cloud(r, n, 2., 1, 16)-.8, 0, 2); c = (c*k[..., None]+rgb(gr, (1,.95,.85))*(1-k[..., None]))*(1-.14*st)[..., None]; save(name, c, np.clip((e-g)/5, 0, 1)*.5+rough*cloud(r, n, .8, 4, 300), bump)
@tex
def checker(r): tiles('checker', r, 1024, 4, 4, 1.2, lambda i, j: np.where(((i+j)%2)[..., None], np.array([.80,.77,.68]), np.array([.23,.25,.24])), vary=.05, dirt=.7)
@tex
def tile(r): tiles('tile', r, 1024, 6, 12, 2.2, lambda i, j: np.ones(i.shape+(3,))*np.array([.90,.90,.86]), off=.5, vary=.025)
@tex
def slate(r):
    n = 1024; tiles('slate', r, n, 3, 3, 4, lambda i, j: np.ones(i.shape+(3,))*np.array([.66,.67,.66]), off=.5, vary=.14, rough=.10, bump=6)
@tex
def brick(r): n = 512; tiles('brick', r, n, 4, 12, 4.5, lambda i, j: np.ones(i.shape+(3,))*np.array([.88,.80,.76]), off=.5, vary=.14, rough=.06, bump=8)
@tex
def hexa(r):
    n = 1024; k = 12; y, x = np.mgrid[:n, :n]/n*k; H = 12/14; pts = np.array([(i+.5*(j%2), j*H) for j in range(-1, 16) for i in range(-1, k+2)]); d1 = np.full((n, n), 9.); d2 = d1.copy(); idx = np.zeros((n, n), int)
    for m, (px, py) in enumerate(pts): d = np.hypot(x-px, y-py); b = d < d1; d2 = np.where(b, d1, np.minimum(d2, d)); idx = np.where(b, m, idx); d1 = np.where(b, d, d1)
    e = d2-d1; q = np.clip((e-.07)/.05, 0, 1); ij = np.round(np.stack([pts[idx,0]%k, pts[idx,1]/H%14], -1)*2).astype(int); dark = (ij[...,0]%6 == 0) & ((ij[...,1]//2)%3 == 0); c = np.where(dark[..., None], np.array([.20,.24,.26]), np.array([.86,.85,.79])); st = np.clip(cloud(r, n, 1.9, 1, 16)-.5, 0, 2); save('hexa', (c*q[..., None]+.36*(1-q[..., None]))*(1-.15*st)[..., None]+.01*cloud(r, n, 1, 4, 300)[..., None], np.clip(e/.25, 0, 1)*.5, 6)
@tex
def carpet(r): n = 512; f = cloud(r, n, .2, 40, 256); a = cloud(r, n, 1.7, 1, 20); save('carpet', rgb(.78+.09*f+.035*a), f*.09, 5)
@tex
def fabric(r): n = 512; y, x = np.mgrid[:n, :n]/n*2*np.pi; w = np.sin(x*64)*np.sin(y*64); s = cloud(r, n, .6, 10, 250, .08, 1.)+cloud(r, n, .6, 10, 250, 1., .08); a = cloud(r, n, 1.7, 1, 16); save('fabric', rgb(.84+.04*w+.035*s+.03*a), w*.06+s*.03, 5)
@tex
def leather(r): n = 512; a = cloud(r, n, .9, 14, 120); b = cloud(r, n, 1.7, 1, 16); h = -np.abs(a); save('leather', rgb(.86+.05*h+.05*b), h*.06, 5)
@tex
def marble(r): n = 1024; w = cloud(r, n, 1.8, 1, 60); v = np.exp(-np.abs(cloud(r, n, 1.7, 2, 90)+.5*w)*9); f = cloud(r, n, .3, 80, 500); save('marble', rgb(.84+.03*w-.20*v+.03*f, (1,.98,.95)))
@tex
def card(r): n = 512; f = cloud(r, n, .5, 10, 250, .1, 1.); a = cloud(r, n, 1.7, 1, 14); save('card', rgb(.85+.025*f+.05*a), f*.015, 4)
@tex
def metal(r): n = 512; s = cloud(r, n, .5, 8, 250, .04, 1.); a = cloud(r, n, 1.7, 1, 30); save('metal', rgb(.82+.05*s+.06*a), s*.006, 4)
@tex
def wicker(r): n = 512; y, x = np.mgrid[:n, :n]/n; k = 14; j = (y*k*2).astype(int); w = np.sin((x*k+.5*(j%2))*2*np.pi); v = np.sin((y*k*2%1)*np.pi)**.6; h = v*(.62+.38*w); save('wicker', rgb(.30+.62*h+.05*cloud(r, n, .8, 8, 200)), h*.5, 5)
@tex
def leaf(r): n = 256; y, x = np.mgrid[:n, :n]/n; v = np.exp(-np.abs(x-.5)*60)+.4*np.exp(-np.abs(((y+np.abs(x-.5)*.8)*9)%1-.5)*14); save('leaf', rgb(.78+.18*v+.06*cloud(r, n, 1.4)), v*.05, 4)
def rug(name, r, base, mid, line, w, h):
    n = 1024; yy, xx = np.mgrid[:n, :n]; u = (xx/n-.5)*2; v = (yy/n-.5)*2; e = np.minimum((1-abs(u))*w/2, (1-abs(v))*h/2); c = np.ones((n, n, 3))*np.array(base); q = lambda m, col: c.__setitem__(m, col)
    q((e > .12) & (e < .30), mid); q((abs(e-.12) < .012) | (abs(e-.30) < .012) | (abs(e-.36) < .006), line); X, Y = u*w/2, v*h/2
    bd = (e > .15) & (e < .27); q(bd & (np.sin((X+Y)*42)*np.sin((X-Y)*42) > .45), line)
    fld = e > .40; m = np.abs(np.sin(X*9)*np.cos(Y*9)); q(fld & (abs(m-.5) < .05), line); q(fld & (m > .86), mid)
    if min(w, h) > 1.2: g = np.hypot(X/(w*.27), Y/(h*.27))+.06*np.cos(8*np.arctan2(Y/h, X/w)); q(g < 1, mid); q(abs(g-1) < .05, line); q(g < .55, base); q(abs(g-.55) < .04, line); q(g < .2, line)
    f = cloud(r, n, .2, 60, 500); a = cloud(r, n, 1.7, 1, 12); rows = np.sin(yy/n*2*np.pi*170); save(name, gf(c, (.8, .8, 0))*(1+.07*f+.10*a+.03*rows)[..., None], f*.05+rows*.05, 5)
@tex
def rugred(r): rug('rugred', r, (.36,.10,.08), (.12,.11,.15), (.62,.50,.32), 3., 2.3)
@tex
def rugblue(r): rug('rugblue', r, (.17,.22,.30), (.36,.15,.12), (.62,.55,.42), 3.4, 2.3)
@tex
def runner(r): rug('runner', r, (.33,.09,.08), (.10,.13,.12), (.60,.48,.30), 1.15, 5.)
@tex
def globe(r): n = 512; a = cloud(r, n, 1.5, 2, 90); land = a > .35; edge = np.exp(-np.abs(a-.35)*14); c = np.where(land[..., None], np.array([.72,.62,.40]), np.array([.42,.50,.47])); y, x = np.mgrid[:n, :n]; g = ((x%43 < 1) | (y%43 < 1)); save('globe', c*(1-.35*edge-.15*g)[..., None])
# ---- the ancestral house: tiles, boards, lime and shell ---------------------------------------------------
def machuca(name, r, pal, f, n=1536, k=6):                                    # cement tiles, 20 cm, each with an inlaid pattern
    y, x = np.mgrid[:n, :n]/n*k; i, j = x.astype(int), y.astype(int); u, v = (x-i)*2-1, (y-j)*2-1; idx = f(u, v, i, j); P = np.array([[int(p[q:q+2], 16)/255 for q in (0, 2, 4)] for p in pal]); c = np.zeros((n, n, 3)); w = .018*cloud(r, n, 1.2, 8, 200)
    for q in range(len(pal)): c += gf((idx == q)*1., .8)[..., None]*P[q]
    e = np.minimum(1-abs(u), 1-abs(v))*n/k/2; g = np.clip((e-1.6)/1.6, 0, 1); tone = 1+.055*r.standard_normal((k, k))[j, i]; wear = np.clip(cloud(r, n, 1.7, 1, 40), 0, 2); st = np.clip(cloud(r, n, 2., 1, 12)-.7, 0, 2); sc = blur((cloud(r, n, .2, 30, 500, .05, 1.) > 2.9)*1., .7)
    c = c*(tone+w)[..., None]; grey = c.mean(-1, keepdims=True); c = c+(np.array([.62,.58,.50])*(.6+.5*grey)-c)*(.17*wear)[..., None]; c = c*(1-.13*st)[..., None]+.05*sc[..., None]; chip = blur((cloud(r, n, 1.2, 8, 200) > 3.1)*1., .8); c = c*(1-.35*chip)[..., None]; c = c*g[..., None]+np.array([.20,.18,.15])*(1-g[..., None]); save(name, c, np.clip(e/3.5, 0, 1)*.4+.012*cloud(r, n, .9, 4, 300)-chip*.3, 5)
@tex
def machuca_(r):
    def f(u, v, i, j):
        R, a = np.hypot(u, v), np.arctan2(v, u); q = np.zeros(u.shape, int); cr = np.hypot(1-abs(u), 1-abs(v)); q[cr < .78] = 1; q[cr < .66] = 0; q[cr < .50] = 2; q[cr < .40] = 3; q[cr < .16] = 1
        s = R*(1+.0*a); star = .62-.22*abs(((a/np.pi*4) % 2)-1)*1.6; m = R < star; q[m] = 1; q[R < star-.12] = 0; petal = (R < .40*abs(np.cos(2*a))**.55+.03); q[petal] = 2; q[(R < .26*abs(np.cos(2*a))**.7)] = 3; q[R < .10] = 1; q[(abs(u) < .035) & (R > .60) & (R < .95)] = 2; q[(abs(v) < .035) & (R > .60) & (R < .95)] = 2; return q
    machuca('machuca', r, ('cbb98f', '6e2a22', '2f2c2a', 'a9782f'), f)
@tex
def machucb(r):
    def f(u, v, i, j):
        q = np.where((abs(u)+abs(v)) < 1, 0, 1); cr = np.minimum.reduce([np.hypot(u-sx, v-sy) for sx in (-1, 1) for sy in (-1, 1)]); lens = np.zeros(u.shape, bool)
        for sx, sy in ((0,1),(0,-1),(1,0),(-1,0)): lens |= (np.hypot(u-sx*0-(sy != 0)*0, v) < 0)
        A = [np.hypot(u-sx, v-sy) < 1.36 for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))]; lens = (A[0] & A[1]) | (A[1] & A[2]) | (A[2] & A[3]) | (A[3] & A[0]); B = [np.hypot(u-sx, v-sy) < 1.27 for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))]; inn = (B[0] & B[1]) | (B[1] & B[2]) | (B[2] & B[3]) | (B[3] & B[0]); q = np.zeros(u.shape, int); q[lens] = 1; q[inn] = 2; R = np.hypot(u, v); q[(abs(u)+abs(v) < .34)] = 3; q[(abs(u)+abs(v) < .17)] = 0; q[cr < .20] = 3; q[cr < .09] = 0; return q
    machuca('machucb', r, ('c4bfa6', '2f3a36', '55705f', '8f4a32'), f)
@tex
def narra(r):                                                                 # wide boards of two woods, waxed for a hundred years
    n = 2048; rows = 9; c = np.zeros((n, n, 3)); h = np.zeros((n, n)); G = [grain(r, n) for _ in range(3)]
    for i in range(rows):
        a, b = round(i*n/rows), round((i+1)*n/rows); dark = i % 2; cut = [r.integers(n)]; g = np.roll(G[i % 3], r.integers(n), 1)[a:b] if i % 3 != 2 else np.roll(G[2], r.integers(n), 0)[a:b]; ix = np.arange(cut[0], cut[0]+n) % n; t = r.uniform(.92, 1.06); v = t*((.40 if dark else .60)+(.055 if dark else .080)*np.roll(g, r.integers(n), 1)); base = np.array([1., .77, .60]) if dark else np.array([1., .83, .63]); c[a:b] = v[..., None]*base; h[a:b] = .012*g
        d = np.minimum(np.arange(n), np.arange(n)[::-1]); e = np.minimum(np.arange(b-a), np.arange(b-a)[::-1])[:, None]; gap = np.minimum(np.minimum(d[None], e)/3., 1); seam = np.zeros((b-a, n)); seam[:, ix] = 1-gap; c[a:b] *= (1-.80*seam)[..., None]; h[a:b] -= .4*seam
        for s in (18, n-18):
            for yy in (.22, .78): cy, cx = a+int((b-a)*yy), (cut[0]+s) % n; c[cy-4:cy+4, max(cx-4, 0):cx+4] *= .35
    wear = cloud(r, n, 1.8, 1, 24); c *= (1+.05*wear.clip(-2, 2))[..., None]; scr = blur((cloud(r, n, .2, 30, 700, .03, 1.) > 2.8)*1., .7); c += scr[..., None]*.07; save('narra', c, h, 7)
def boards(r, n, k, bead=1):                                                  # upright tongue and groove: shade, height
    x = np.arange(n)/n*k; u = (x % 1); e = np.minimum(u, 1-u)/k*n; g = np.exp(-(e/2.6)**2); b = np.exp(-((u/k*n-13)/2.6)**2)*bead; tone = .025*r.standard_normal(k)[x.astype(int) % k]; return np.tile(1+tone-.62*g-.22*b, (n, 1)), np.tile(-.55*g-.22*b, (n, 1))
def stencil(N, H, f, s=2): im = Image.new('L', (N*s, H*s)); f(ImageDraw.Draw(im), N*s, H*s); return np.asarray(im.resize((N, H), Image.LANCZOS), float)/255
def leafy(d, x, y, L, a, w, fill=255): u = np.linspace(0, 1, 18); q = w*np.sin(np.pi*u**.8); c, s = np.cos(a), np.sin(a); d.polygon([*[(x+c*L*p-s*k, y+s*L*p+c*k) for p, k in zip(u, q)], *[(x+c*L*p+s*k, y+s*L*p-c*k) for p, k in zip(u[::-1], q[::-1])]], fill=fill)
def anahaw(d, N, H, m, fill=255):                                             # a running stencil: fan palms and scrolls between two lines
    for i in range(-1, m+1):
        x = (i+.5)*N/m; w = N/m
        for a in np.radians(np.linspace(-160, -20, 9)): leafy(d, x, H*.74, H*.46, a, H*.035, fill)
        d.ellipse([x-H*.05, H*.70, x+H*.05, H*.80], fill=fill); t = np.linspace(0, 4.4, 60)
        for s in (-1, 1): d.line([(x+s*(w*.5-H*.17*np.exp(-q*.35)*np.cos(q)), H*.55+H*.20*np.exp(-q*.35)*np.sin(q)) for q in t], fill=fill, width=max(2, int(H*.03))); leafy(d, x+s*w*.24, H*.80, H*.24, -np.pi/2+s*.8, H*.03, fill)
        d.ellipse([x+w*.5-H*.035, H*.22, x+w*.5+H*.035, H*.29], fill=fill)
    for y in (.05, .92): d.rectangle([0, H*y, N, H*(y+.03)], fill=fill)
def aged(r, n, c, chip=2.6): a = cloud(r, n, 1.8, 1, 20); drip = np.clip(cloud(r, n, 1.9, 1, 60, 1., .12)-1., 0, 2); ch = blur((cloud(r, n, 1.35, 5, 260) > chip)*1., .8); return c*(1+.025*a+.012*cloud(r, n, .6, 20, 500)-.07*drip)[..., None], ch
@tex
def tabla(r):                                                                 # a whole painted board wall, 2.7 m high, stencilled under the ceiling
    n = 2048; s, h = boards(r, n, 18); c = np.ones((n, n, 3))*np.array([.90,.895,.87]); H = int(n*.125); m = np.zeros((n, n)); y0 = int(n*.035); m[y0:y0+H] = stencil(n, H, lambda d, N, h_: anahaw(d, N, h_, 8)); fade = 1-.45*np.clip(cloud(r, n, 1.6, 2, 60), 0, 1.6)/1.6; m = m*fade; c = c*(1-m[..., None])+m[..., None]*np.array([.50,.27,.20])*1.1; band = np.zeros((n, n)); band[int(n*.655):int(n*.662)] = 1; band[int(n*.670):int(n*.673)] = 1; c = c*(1-.6*band[..., None]*(1-np.array([.45,.35,.30]))); c, ch = aged(r, n, c, 2.45); low = np.clip((np.arange(n)/n-.90)/.1, 0, 1)[:, None]; ch = np.clip(ch+blur((cloud(r, n, 1.35, 5, 260)+low*2.4 > 3.0)*1., .8), 0, 1); wood = np.array([.46,.36,.27])*(1+.12*grain(r, n).T)[..., None]; c = c*(1-ch[..., None])+wood*ch[..., None]; save('tabla', c*s[..., None], h*.5-ch*.12, 5)
@tex
def lime(r):                                                                  # lime wash over soft stone, the stone showing where it has fallen away
    n = 2048; y, x = np.mgrid[:n, :n]/n; j = (y*9).astype(int); xx = x*5+.5*(j % 2); i = xx.astype(int) % 5; u, v = (xx % 1), (y*9) % 1; e = np.minimum(np.minimum(u, 1-u)*n/5, np.minimum(v, 1-v)*n/9); stone = np.array([.60,.52,.41])*(1+.10*r.standard_normal((9, 5))[j % 9, i]+.10*cloud(r, n, 1.0, 6, 300))[..., None]; stone *= (.62+.38*np.clip((e-3)/5, 0, 1))[..., None]; q = cloud(r, n, 1.75, 1.5, 60)+.35*cloud(r, n, .9, 10, 200); low = np.clip((y-.72)/.28, 0, 1); gone = blur(((q+low*.9) > 2.15)*1., 1.2); lip = blur(gone, 5)*(1-gone); c = np.ones((n, n, 3))*np.array([.89,.875,.835]); H = int(n*.09); m = np.zeros((n, n)); y0 = int(n*.045)
    def key(d, N, h_):
        for k in range(20): X = k*N/20; w = N/20; d.polygon([(X+w*.5, h_*.18), (X+w*.86, h_*.5), (X+w*.5, h_*.82), (X+w*.14, h_*.5)], fill=235); d.polygon([(X+w*.5, h_*.34), (X+w*.68, h_*.5), (X+w*.5, h_*.66), (X+w*.32, h_*.5)], fill=0); d.ellipse([X-h_*.09, h_*.41, X+h_*.09, h_*.59], fill=235)
        d.rectangle([0, 0, N, h_*.06], fill=235); d.rectangle([0, h_*.94, N, h_], fill=235)
    m[y0:y0+H] = stencil(n, H, key); m *= 1-.5*np.clip(cloud(r, n, 1.6, 2, 60), 0, 1.6)/1.6; c = c*(1-m[..., None])+m[..., None]*np.array([.44,.23,.17]); c, _ = aged(r, n, c); damp = np.clip(cloud(r, n, 2., 1, 14)+low*1.5-1.2, 0, 2); c *= (1-damp[..., None]*np.array([.07,.09,.13])); c = c*(1-.25*lip[..., None]); c = c*(1-gone[..., None])+stone*gone[..., None]; save('lime', c, .02*cloud(r, n, 1., 6, 300)-gone*.5+gone*np.clip((e-3)/6, 0, 1)*.3+.05*gone*cloud(r, n, .9, 10, 300), 5)
@tex
def adobe(r):                                                                 # bare cut stone, brushed with lime
    n = 1024; y, x = np.mgrid[:n, :n]/n; j = (y*7).astype(int); xx = x*4+.5*(j % 2); i = xx.astype(int) % 4; u, v = (xx % 1), (y*7) % 1; e = np.minimum(np.minimum(u, 1-u)*n/4, np.minimum(v, 1-v)*n/7)+1.6*cloud(r, n, 1.2, 4, 100); k = np.clip((e-3)/4, 0, 1); pit = blur((cloud(r, n, .9, 12, 250) > 1.9)*1., .8); c = np.array([.80,.74,.64])*(1+.07*r.standard_normal((8, 4))[j % 7, i]+.06*cloud(r, n, 1.2, 3, 200)-.35*pit)[..., None]; w = np.clip(cloud(r, n, 1.7, 1, 40)*.5+.35, 0, .8)[..., None]; c = c*(1-w)+np.array([.90,.88,.83])*w; save('adobe', c*(.70+.30*k)[..., None], k*.4-pit*.25+.06*cloud(r, n, .9, 6, 300), 6)
@tex
def mural(r):                                                                 # a painted wall: false panels, garlands, an urn; 2.7 m square, three panels
    n = 2048; s, h = boards(r, n, 12, 0); s = 1-(1-s)*.5; c = np.ones((n, n, 3))*np.array([.90,.885,.84]); W = n/3; lay = lambda f: np.asarray((lambda im: (f(ImageDraw.Draw(im)), im.resize((n, n), Image.LANCZOS))[1])(Image.new('L', (n*2, n*2))), float)/255; Q = 2
    def frame(d, a, w, f=255): [d.rounded_rectangle([(i*W+a)*Q, (n*.17+a)*Q, ((i+1)*W-a)*Q, (n*.965-a)*Q], radius=int(W*.10*Q), outline=f, width=int(w*Q)) for i in range(3)]
    fill = lay(lambda d: [d.rounded_rectangle([(i*W+52)*Q, (n*.17+52)*Q, ((i+1)*W-52)*Q, (n*.965-52)*Q], radius=int(W*.10*Q), fill=255) for i in range(3)]); c = c*(1-fill[..., None]*(1-np.array([.90,.95,.99])*.97)); shade = lay(lambda d: frame(d, 44, 9)); lite = lay(lambda d: frame(d, 36, 5)); line = lay(lambda d: frame(d, 74, 4))
    def swag(d):
        for i in range(3):
            x0, x1 = (i*W+110)*Q, ((i+1)*W-110)*Q
            for q in np.linspace(0, 1, 34): x = x0+(x1-x0)*q; y = (n*.235+n*.055*(1-(2*q-1)**2))*Q; leafy(d, x, y, 46*Q, 1.2+2*q+.6*np.sin(q*31), 8*Q, 255); leafy(d, x, y, 40*Q, -1.9+2*q*.6, 7*Q, 200)
            for x in (x0, x1): [leafy(d, x+np.sin(k*2.1)*10*Q, (n*.235)*Q+k*22*Q, 42*Q, 1.57+.7*(-1)**k, 7*Q, 235) for k in range(9)]
            X = (i+.5)*W*Q; [leafy(d, X, n*.80*Q, L*Q, np.radians(a), 13*Q, 255) for a, L in ((-90,170),(-60,140),(-120,140),(-35,105),(-145,105),(-75,150),(-105,150))]; d.polygon([(X-44*Q, n*.80*Q), (X+44*Q, n*.80*Q), (X+22*Q, n*.87*Q), (X+34*Q, n*.89*Q), (X-34*Q, n*.89*Q), (X-22*Q, n*.87*Q)], fill=190)
    def rose(d):
        for i in range(3):
            for q in (0, .25, .5, .75, 1): x = ((i*W+110)+(W-220)*q)*Q; y = (n*.235+n*.055*(1-(2*q-1)**2))*Q; [d.ellipse([x+np.cos(a)*15*Q-15*Q, y+np.sin(a)*15*Q-15*Q, x+np.cos(a)*15*Q+15*Q, y+np.sin(a)*15*Q+15*Q], fill=255) for a in np.linspace(0, 6.28, 7)[:-1]]
            X = (i+.5)*W*Q; [d.ellipse([X+a*Q-17*Q, n*.80*Q-b*Q-17*Q, X+a*Q+17*Q, n*.80*Q-b*Q+17*Q], fill=255) for a, b in ((0,176),(-72,132),(72,132),(-92,66),(92,66),(-40,152),(40,152))]
    old = 1-.55*np.clip(cloud(r, n, 1.6, 2, 60), 0, 1.6)/1.6; mix = lambda c, m, col, k=1.: c*(1-(m*old*k)[..., None])+(m*old*k)[..., None]*np.array(col); c = mix(c, shade, (.46,.38,.30)); c = mix(c, lite, (.98,.95,.86)); c = mix(c, line, (.60,.47,.24)); c = mix(c, lay(swag), (.36,.44,.33), .85); c = mix(c, lay(rose), (.62,.29,.26), .9); H = int(n*.10); m = np.zeros((n, n)); y0 = int(n*.035); m[y0:y0+H] = stencil(n, H, lambda d, N, h_: anahaw(d, N, h_, 10)); c = mix(c, m, (.42,.28,.20)); c, ch = aged(r, n, c, 2.7); c = c*(1-ch[..., None])+np.array([.50,.40,.30])*ch[..., None]; crk = np.exp(-np.abs(cloud(r, n, 1.2, 6, 120))*34)*.16; save('mural', c*(s-crk)[..., None], h*.25-ch*.1-crk*.6, 5)
@tex
def kisame(r): n = 1024; s, h = boards(r, n, 14); c = np.ones((n, n, 3))*np.array([.89,.885,.85]); c, ch = aged(r, n, c, 2.7); c = c*(1-ch[..., None])+np.array([.45,.36,.28])*ch[..., None]; stn = np.clip(cloud(r, n, 2.1, 1, 8)-1.1, 0, 2); ring = np.exp(-np.abs(stn-.25)*18)*(stn > .02); save('kisame', c*s[..., None]*(1-(.10*stn+.10*ring)[..., None]*np.array([.6,.9,1.3])), h*.5, 5)
@tex
def tin(r):                                                                   # stamped metal ceiling
    n = 1024; k = 2; y, x = np.mgrid[:n, :n]/n*k; u, v = (x % 1)*2-1, (y % 1)*2-1; R = np.hypot(u, v); a = np.arctan2(v, u); e = np.minimum(1-abs(u), 1-abs(v)); h = .35*np.exp(-((e-.07)/.03)**2)+.22*np.exp(-((e-.16)/.018)**2)+.40*np.exp(-((R-(.50+.09*np.cos(8*a)))/.05)**2)+.45*np.clip(1-abs(R-.27*abs(np.cos(4*a))**.6)/.10, 0, 1)*(R < .42)+.6*np.exp(-(R/.08)**2); cr = np.hypot(1-abs(u), 1-abs(v)); h += .35*np.exp(-((cr-.30)/.035)**2); c = np.ones((n, n, 3))*np.array([.87,.86,.81])*(1+.22*(h-blur(h, 6)))[..., None]; c, ch = aged(r, n, c, 2.55); rust = np.clip(cloud(r, n, 1.7, 1, 90)-1.35, 0, 1)[..., None]; c = c*(1-ch[..., None]*.6)*(1-rust)+rust*np.array([.46,.27,.16]); save('tin', c, blur(h, 1)*2.2, 7)
@tex
def solihiya(r):                                                              # woven cane, the open six-way weave
    n = 512; k = 12; y, x = np.mgrid[:n, :n]/n*k; w = lambda t, q: np.clip(1-abs((t % 1)-.5)/q, 0, 1)**.5; a = np.maximum(w(x, .16), w(y, .16)); d1 = w((x+y)/1.0, .11); d2 = w((x-y)/1.0, .11); h = np.maximum(a, .85*np.maximum(d1, d2)); hole = np.clip(1-h*3, 0, 1); c = np.array([.84,.68,.44])*(.62+.42*h+.05*cloud(r, n, .8, 8, 200))[..., None]; save('solihiya', c*(1-.86*hole)[..., None], h*.5, 5)
@tex
def inabel(r):                                                                # hand-loomed cotton, bands of small diamonds
    n = 1024; y, x = np.mgrid[:n, :n]/n; c = np.ones((n, n, 3))*np.array([.88,.85,.77]); q = (x*4) % 1; red, ind, och = np.array([.50,.15,.13]), np.array([.17,.21,.34]), np.array([.66,.46,.20]); put = lambda m, col: c.__setitem__(m, col); put((q > .10) & (q < .34), red); put((q > .355) & (q < .375), ind); put((q > .065) & (q < .085), ind); put((q > .56) & (q < .74), ind); put((q > .755) & (q < .775), och); put((q > .525) & (q < .545), och)
    dm = lambda q0, w, k: (np.abs((q-q0)/w)+np.abs(((y*k) % 1)-.5)*2 < .92); put(dm(.22, .11, 16), och); put(dm(.22, .06, 16), red); put(dm(.65, .08, 22), np.array([.80,.76,.66])); put(dm(.65, .04, 22), ind); w = np.sin(x*2*np.pi*170)*np.sin(y*2*np.pi*170); f = cloud(r, n, .6, 20, 500, .1, 1.); save('inabel', c*(1+.09*w+.05*f+.04*cloud(r, n, 1.7, 1, 12))[..., None], w*.06+f*.02, 5)
@tex
def capiz(r):                                                                 # window-pane oyster shell in a wooden grid, 9 cm panes
    n = 1024; k = 8; y, x = np.mgrid[:n, :n]/n*k; i, j = x.astype(int), y.astype(int); u, v = (x-i)*2-1, (y-j)*2-1; e = np.minimum(1-abs(u), 1-abs(v)); th = r.random((k, k))[j, i]*6.28; ox, oy = np.cos(th)*.5, np.sin(th)*.5; R = np.hypot(u-ox, v-oy); rings = .5+.5*np.sin(R*22+2.2*cloud(r, n, 1.5, 2, 60)+th*3); tone = .74+.10*r.standard_normal((k, k))[j, i]; shell = (tone+.10*rings+.05*cloud(r, n, 1., 4, 200))[..., None]*np.stack([1.+.04*np.sin(th+R*4), .97+0*R, .88+.05*np.cos(th+R*3)], -1); gone = (r.random((k, k)) < .03)[j, i]; shell = np.where(gone[..., None], .05, shell); fr = np.clip((e-.085)/.015, 0, 1); c = shell*fr[..., None]+np.array([.20,.125,.08])*(1-fr[..., None])*(1+.2*grain(r, n))[..., None]; save('capiz', c, (1-fr)*.8+.03*rings*fr, 6)
@tex
def callado(r):                                                               # carved fretwork; black is cut away in the game
    n = 1024
    def f(d, N):
        d.rectangle([0, 0, N, N], fill=0)
        for ox in (-1, 0, 1):
            X = N*(.5+ox); t = np.linspace(0, 7.4, 120)
            for s in (-1, 1):
                for sy, y0 in ((1, .30), (-1, .70)): d.line([(X+s*(N*.27-N*.19*np.exp(-q*.27)*np.cos(q)), N*y0-sy*N*.19*np.exp(-q*.27)*np.sin(q)) for q in t], fill=255, width=int(N*.045), joint='curve')
                [leafy(d, X+s*N*.05, N*.5, N*L, np.radians(a) if s > 0 else np.pi-np.radians(a), N*.036) for a, L in ((0,.42),(28,.30),(-28,.30),(58,.32),(-58,.32))]
            leafy(d, X, N*.5, N*.46, np.pi/2, N*.05); leafy(d, X, N*.5, N*.46, -np.pi/2, N*.05); d.ellipse([X-N*.085, N*.415, X+N*.085, N*.585], fill=255); d.ellipse([X-N*.035, N*.465, X+N*.035, N*.535], fill=0); d.rectangle([X+N*.485, 0, X+N*.515, N], fill=255)
        for y in (0, .955): d.rectangle([0, N*y, N, N*(y+.045)], fill=255)
    m = draw(n, f, 2); g = grain(r, n); ed = np.clip(gf(m, 7), 0, 1); c = rgb((.70+.10*g)*(.62+.38*ed), (1,.95,.90)); save('callado', c*m[..., None], gf(m, 3)*1.2+g*.02, 6)
F = lambda f, s: ImageFont.truetype('C:/Windows/Fonts/'+f, s)
@tex
def banig(r):                                                                 # a sleeping mat of dyed palm strips
    n = 1024; k = 96; y, x = np.mgrid[:n, :n]/n*k; i, j = x.astype(int), y.astype(int); u, v = x-i, y-j; over = (i+j) % 2; h = np.where(over, np.sin(u*np.pi), np.sin(v*np.pi)); dye = np.array([[.80,.68,.44],[.52,.12,.20],[.20,.36,.24],[.74,.50,.14],[.26,.16,.34]]); a, b = (i-k//2), (j-k//2); e = np.minimum(np.minimum(i, k-1-i), np.minimum(j, k-1-j)); d = (abs(a)+abs(b)); q = np.zeros((n, n), int); m = ((abs(((i+6)%24)-12)+abs(((j+6)%24)-12))); q[m < 11] = 1; q[m < 9] = 0; q[m < 7] = 2; q[m < 5] = 3; q[m < 2] = 1; q[e < 10] = 0; q[(e < 9) & (e > 2) & (((i+j) % 8) < 3)] = 1; q[(e < 9) & (e > 2) & (((i-j) % 8) < 2)] = 4; q[e == 10] = 1; q[e < 2] = 2; c = dye[q]*(.62+.40*h+.05*r.standard_normal((k, k))[j, i])[..., None]; fade = np.clip(cloud(r, n, 1.8, 1, 12), 0, 2)*.10; save('banig', c*(1-fade[..., None])+fade[..., None]*np.array([.7,.6,.42]), h*.3, 5)
@tex
def label(r):                                                                 # tins of food
    im = Image.new('RGB', (512, 512), (150, 46, 36)); d = ImageDraw.Draw(im); d.rectangle([0, 150, 512, 370], fill=(222, 208, 170))
    for x in (0, 256): d.text((x+128, 215), 'CAT FOOD', font=F('georgiab.ttf', 42), fill=(60, 26, 20), anchor='mm'); d.text((x+128, 300), 'whole meat in jelly', font=F('georgiai.ttf', 22), fill=(60, 26, 20), anchor='mm'); d.ellipse([x+108, 70, x+148, 104], fill=(222,208,170)); d.polygon([(x+110,80),(x+112,56),(x+126,72)], fill=(222,208,170)); d.polygon([(x+146,80),(x+144,56),(x+130,72)], fill=(222,208,170))
    c = np.asarray(im, float)/255; save('label', c*(1+.05*cloud(r, 512, 1.6, 1, 60))[..., None])
@tex
def art(r):
    S = 512; at = Image.new('RGB', (2048, 2048)); N = lambda: cloud(r, S, 1.3, 2, 200)
    def oil(im, k=.10): a = np.asarray(im.filter(ImageFilter.GaussianBlur(2)), float)/255; b = N(); a = a*(1+k*b[..., None])*np.array([1.,.93,.78]); y, x = np.mgrid[:S, :S]/S-.5; a *= (1-1.1*np.clip(np.hypot(x, y)-.30, 0, 1))[..., None]; cr = np.exp(-np.abs(cloud(r, S, 1.1, 10, 120))*26)*.12; return Image.fromarray(((a-cr[..., None]).clip(0, 1)*255).astype('u1'))
    def person(d, x, y, s, cloth, hair, dress=0, face=(176,140,112)):
        d.ellipse([x-1.5*s, y+.9*s, x+1.5*s, y+5*s], fill=cloth); d.polygon([(x-.36*s, y+.4*s), (x+.36*s, y+.4*s), (x+.5*s, y+1.5*s), (x-.5*s, y+1.5*s)], fill=tuple(int(c*.8) for c in face)); d.ellipse([x-.80*s, y-1.05*s, x+.80*s, y+(.95 if dress else .35)*s], fill=hair); d.ellipse([x-.60*s, y-.75*s, x+.60*s, y+.80*s], fill=face)
        if dress: d.polygon([(x-.5*s,y+1.4*s),(x+.5*s,y+1.4*s),(x,y+2.3*s)], fill=(205,195,170)); [d.polygon([(x+q*1.05*s,y+1.75*s),(x+q*1.35*s,y+.55*s),(x+q*2.25*s,y+.75*s),(x+q*2.35*s,y+2.15*s),(x+q*1.35*s,y+2.55*s)], fill=(196,178,146), outline=(120,100,80)) for q in (-1,1)]
        else: d.polygon([(x-.4*s,y+1.2*s),(x+.4*s,y+1.2*s),(x,y+2.4*s)], fill=(205,198,180)); d.rectangle([x-.30*s,y+1.4*s,x-.24*s,y+4.8*s], fill=(150,142,120)); d.rectangle([x+.24*s,y+1.4*s,x+.30*s,y+4.8*s], fill=(150,142,120)); d.polygon([(x-.1*s,y+1.4*s),(x+.1*s,y+1.4*s),(x+.12*s,y+2.6*s),(x-.12*s,y+2.6*s)], fill=(60,24,22))
    def smear(im, x, y, s):                                                    # the face has been rubbed out
        a = np.asarray(im, float); yy, xx = np.mgrid[:S, :S]; m = np.exp(-((xx-x)**2/(2*(.55*s)**2)+(yy-y)**2/(2*(.62*s)**2))**2)[..., None]; sw = gf(a, (3, 30, 0)); q = cloud(r, S, 1.4, 3, 90, .15, 1.)[..., None]*22; return Image.fromarray((a*(1-m)+(sw*.82+q)*m).clip(0, 255).astype('u1'))
    def blank(c): return Image.new('RGB', (S, S), c)
    P = []
    im = blank((46,40,34)); person(ImageDraw.Draw(im), 256, 210, 105, (54,28,30), (38,26,20), 1); P.append(oil(smear(im, 256, 212, 105)))
    im = blank((38,40,38)); person(ImageDraw.Draw(im), 256, 210, 108, (188,176,146), (44,38,34)); P.append(oil(smear(im, 256, 212, 108)))
    im = blank((92,84,68)); d = ImageDraw.Draw(im); d.rectangle([0, 360, 512, 512], fill=(58,50,40)); person(d, 170, 190, 58, (30,32,38), (44,36,30)); person(d, 330, 200, 55, (96,84,76), (52,36,26), 1); person(d, 250, 300, 40, (120,104,84), (60,44,30), 1)
    for x, y, s in ((170,192,58),(330,202,55),(250,302,40)): im = smear(im, x, y, s)
    a = np.asarray(im.convert('L'), float); d = ImageDraw.Draw(im := Image.fromarray(np.stack([a*1.0, a*.9, a*.72], -1).clip(0, 255).astype('u1'))); d.ellipse([424, 150, 462, 196], fill=(16,13,11)); d.polygon([(420,190),(466,190),(478,512),(408,512)], fill=(16,13,11)); d.line([(422,230),(396,330),(330,372)], fill=(16,13,11), width=9); [d.ellipse([x-2, 168, x+2, 172], fill=(150,140,118)) for x in (436, 450)]; P.append(oil(im, .06))
    im = blank((92,96,92)); d = ImageDraw.Draw(im); [d.rectangle([0, y, 512, y+4], fill=(70+y//6, 78+y//7, 84+y//10)) for y in range(0, 330, 4)]; d.polygon([(0,350),(150,290),(340,300),(512,360),(512,512),(0,512)], fill=(46,50,34)); d.rectangle([225,205,335,305], fill=(34,30,28)); d.polygon([(212,208),(280,150),(348,208)], fill=(24,20,20)); d.rectangle([246,232,262,254], fill=(196,160,82)); d.rectangle([300,268,316,305], fill=(18,15,14))
    for x, h in ((90,150),(420,170),(460,120)): d.line([(x,340),(x+4,340-h)], fill=(22,20,18), width=7); [d.line([(x+2,340-h*q),(x+s*h*.32,340-h*q-h*.30)], fill=(22,20,18), width=3) for q in (.45,.6,.75,.9) for s in (-1,1)]
    P.append(oil(im))
    im = blank((84,58,34)); d = ImageDraw.Draw(im); [d.rectangle([x,40,x+74,190], fill=(40,30,24)) or d.rectangle([x+6,46,x+68,186], fill=(112,122,124) if i == 2 else (58,46,34)) for i, x in enumerate((30,128,219,310,408))]; d.rectangle([0,0,512,34], fill=(58,38,22)); [d.line([(256,120),(x,0)], fill=(58,38,22), width=5) for x in (-60,60,170,342,452,572)]
    col = ((124,44,34),(60,78,96),(150,112,48),(70,86,58),(120,70,88),(84,60,42)); xs = (34,78,118,160,200,256,312,350,392,434,478,56,456)
    for i, x in enumerate(xs): q = 34 if x == 256 else 26; yy = 236 if x == 256 else 246+(i*13)%22; x += (0 if x == 256 else (i*7)%9-4); d.ellipse([x-q,yy+q*.7,x+q,yy+q*4], fill=(150,44,36) if x == 256 else col[i%6]); x == 256 and d.ellipse([x-34,yy-36,x+34,yy+32], outline=(222,184,96), width=5); d.ellipse([x-q*.62,yy-q*.75,x+q*.62,yy+q*.62], fill=(52,34,24)); d.ellipse([x-q*.44,yy-q*.52,x+q*.44,yy+q*.60], fill=(172,130,98)); d.polygon([(x-q*.36,yy+q*.26),(x+q*.36,yy+q*.26),(x,yy+q*.86)], fill=(64,42,28))
    d.rectangle([14,328,498,402], fill=(206,196,168)); [d.line([(x,330),(x+(x-256)*.05,402)], fill=(176,164,136), width=3) for x in range(30,500,26)]; [d.ellipse([x-13,322,x+13,332], fill=(190,150,80)) for x in range(50,480,44)]; [d.rectangle([x-4,306,x+4,326], fill=(120,60,40)) for x in (96,190,322,416)]; d.rectangle([0,402,512,512], fill=(58,38,24)); [d.ellipse([x-20,424,x+20,446], fill=(164,122,92)) for x in (60,130,226,286,380,450)]; P.append(oil(im, .12))
    im = blank((205,192,158)); d = ImageDraw.Draw(im); d.rectangle([0,0,511,511], outline=(60,40,26), width=14); d.ellipse([34,34,478,478], fill=(222,212,182), outline=(48,34,24), width=6)
    for i, t in enumerate(('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')): a = np.radians(i*30); d.text((256+178*np.sin(a), 256-178*np.cos(a)), t, font=F('georgia.ttf', 44), fill=(28,20,16), anchor='mm')
    [d.line([(256+212*np.sin(q), 256-212*np.cos(q)), (256+(202 if i%5 else 192)*np.sin(q), 256-(202 if i%5 else 192)*np.cos(q))], fill=(28,20,16), width=3) for i in range(60) for q in [np.radians(i*6)]]; q = np.radians(97); d.line([(256,256),(256+105*np.sin(q),256-105*np.cos(q))], fill=(18,14,12), width=13); q = np.radians(84); d.line([(256,256),(256+168*np.sin(q),256-168*np.cos(q))], fill=(18,14,12), width=8); d.ellipse([242,242,270,270], fill=(18,14,12)); P.append(im)
    def wax(d, pts, c, w=7, k=3):
        for _ in range(k): d.line([(x+r.normal(0, 3), y+r.normal(0, 3)) for x, y in pts], fill=c, width=w, joint='curve')
    def circ(x, y, a, b=None): return [(x+a*np.cos(t), y+(b or a)*np.sin(t)) for t in np.linspace(0, 6.6, 26)]
    def scrib(d, x0, y0, x1, y1, c, n=30): wax(d, [(x0+(x1-x0)*(i%2)+r.normal(0,5), y0+(y1-y0)*i/n) for i in range(n)], c, 8, 2)
    im = blank((226,220,204)); d = ImageDraw.Draw(im); wax(d, [(60,250),(60,430),(230,430),(230,250),(145,160),(60,250)], (140,60,44)); wax(d, circ(420,80,34), (206,166,40)); [wax(d, [(x,430),(x+6,408)], (70,120,60), 6, 1) for x in range(10,500,18)]
    for x, h, c in ((280,90,(60,80,130)),(330,80,(170,70,90)),(372,55,(200,140,40))): wax(d, circ(x,430-h,15), c); wax(d, [(x,430-h+15),(x,430-h*.35),(x-14,430)], c); wax(d, [(x,430-h*.35),(x+14,430)], c); wax(d, [(x-20,430-h*.62),(x+20,430-h*.62)], c)
    b = (24,22,22); scrib(d, 440, 150, 474, 330, b, 46); wax(d, circ(457,128,26,30), b); scrib(d, 440, 108, 474, 148, b, 16); wax(d, [(442,190),(404,300),(396,400)], b, 8); wax(d, [(472,190),(496,310),(492,410)], b, 8); wax(d, [(448,330),(444,430)], b, 8); wax(d, [(466,330),(470,430)], b, 8); [d.ellipse([x-4,122,x+4,130], fill=(235,230,214)) for x in (448,466)]; P.append(im)
    im = blank((222,216,198)); d = ImageDraw.Draw(im); scrib(d,170,250,350,420,b,50); wax(d, circ(260,190,86,74), b, 9, 5); scrib(d,190,130,330,250,b,34); wax(d, [(186,150),(176,76),(232,118)], b, 9, 4); wax(d, [(334,150),(346,76),(290,118)], b, 9, 4); wax(d, [(350,390),(440,360),(450,250),(420,220)], b, 9, 4); [d.ellipse([x-13,162,x+13,190], fill=(232,226,120)) for x in (226,294)]; [d.ellipse([x-3,166,x+3,188], fill=b) for x in (226,294)]; wax(d, [(190,212),(222,240),(260,248),(300,240),(332,212)], (176,30,26), 9, 3); [wax(d, [(x,226+8*(i%2)),(x+7,252)], (235,230,214), 5, 1) for i, x in enumerate(range(204,320,15))]; d.text((256,465), 'miTTeNs', font=F('inkfree.ttf',64), fill=(176,30,26), anchor='mm'); P.append(im)
    im = blank((226,220,202)); d = ImageDraw.Draw(im); d.rectangle([0,0,512,190], fill=(90,104,96)); d.polygon([(0,190),(130,90),(240,160),(360,70),(512,190)], fill=(58,70,62)); d.text((256,222),'NOVEMBER',font=F('georgiab.ttf',40),fill=(120,40,34),anchor='mm')
    for i in range(30): x, y = 50+(i%7)*68, 275+(i//7)*48; d.text((x,y),str(i+1),font=F('georgia.ttf',26),fill=(40,34,30),anchor='mm'); i in range(3,10) and wax(d, [(x-18,y-16),(x+18,y+16)], (150,34,28), 4, 1)
    P.append(im)
    im = blank((232,224,196)); d = ImageDraw.Draw(im); f = F('segoepr.ttf', 33); [d.line([(0,y),(512,y)], fill=(190,196,196), width=1) for y in range(66,512,50)]; [d.text((34,y), t, font=f, fill=(34,32,60)) for y, t in zip(range(22,480,50), ('Father, thank you','for coming.','','Something walks here','at night. A month now.','','Please do not tell the','children why you came.','                     - R.'))]; P.append(im)
    im = blank((146,46,36)); d = ImageDraw.Draw(im); d.rectangle([30,150,482,400], fill=(224,210,172)); d.text((256,95),'GOOD CAT',font=F('georgiab.ttf',74),fill=(228,214,176),anchor='mm'); d.polygon([(170,380),(176,268),(188,206),(214,240),(256,232),(298,240),(324,206),(336,268),(342,380)], fill=(28,24,22)); [d.ellipse([x-13,276,x+13,300], fill=(214,190,70)) for x in (220,292)]; [d.ellipse([x-3,277,x+3,299], fill=(16,14,12)) for x in (220,292)]; d.text((256,450),'dry food  10 kg',font=F('georgiai.ttf',36),fill=(228,214,176),anchor='mm'); P.append(im)
    im = blank((206,200,182)); d = ImageDraw.Draw(im); d.text((256,50),'Ang Balita',font=F('georgiab.ttf',50),fill=(30,28,26),anchor='mm'); d.line([(20,88),(492,88)],fill=(30,28,26),width=3); d.text((256,125),'PARISH PRIEST MISSING',font=F('georgiab.ttf',33),fill=(30,28,26),anchor='mm'); d.rectangle([24,160,250,330],fill=(110,106,98)); d.ellipse([106,190,168,264],fill=(150,144,130)); d.ellipse([70,262,204,400],fill=(66,62,58)); d.rectangle([24,330,250,402],fill=(206,200,182)); [d.line([(x,y),(x+w,y)],fill=(120,116,106),width=4) for x in (24,268) for y in range(170 if x>100 else 345,500,13) for w in [(224 if (y*7)%5 else 150)]]; P.append(im)
    im = blank((120,88,40)); d = ImageDraw.Draw(im); [d.line([(256,190),(256+420*np.cos(q),190+420*np.sin(q))], fill=(158,122,60), width=5) for q in np.linspace(0,6.28,49)]; d.ellipse([136,66,376,306], fill=(196,154,74), outline=(110,74,30), width=6); [d.ellipse([256+108*np.cos(q)-7,186+108*np.sin(q)-7,256+108*np.cos(q)+7,186+108*np.sin(q)+7], fill=(230,200,120)) for q in np.linspace(0,6.28,25)]
    d.polygon([(256,96),(330,150),(352,262),(430,360),(456,512),(56,512),(82,360),(160,262),(182,150)], fill=(34,48,84)); d.polygon([(256,280),(330,330),(346,512),(166,512),(182,330)], fill=(120,38,34)); d.ellipse([200,122,312,274], fill=(70,50,38)); d.ellipse([208,128,304,268], fill=(186,144,108)); [d.ellipse([x-13,188,x+13,199], fill=(48,32,24)) for x in (234,278)]; d.line([(256,196),(252,226),(260,228)], fill=(130,90,64), width=4); d.line([(242,244),(270,244)], fill=(130,54,46), width=5); [d.line([(x,200),(x+(x-256)*.10,256)], fill=(112,20,18), width=4) for x in (232,240,274,281)]
    d.ellipse([222,366,290,442], fill=(150,30,28)); d.polygon([(224,410),(288,410),(256,466)], fill=(150,30,28)); [d.line([(x,y),(256,408)], fill=(210,208,200), width=5) for x,y in ((170,330),(342,330),(150,410),(362,410),(190,476),(322,476),(256,320))]; d.rectangle([0,0,511,511], outline=(80,54,24), width=16); P.append(oil(im,.10))
    im = blank((222,212,184)); d = ImageDraw.Draw(im); d.line([(256,470),(250,120)],fill=(74,86,48),width=6)
    for i in range(7):
        for s in (-1,1): u = np.linspace(0,1,20); y0 = 440-i*46; L = 120-i*12; px = 254+s*L*u; py = y0-60*u-14*np.sin(np.pi*u); w = 17*np.sin(np.pi*u); d.polygon([*zip(px,py-w),*zip(px[::-1],(py+w)[::-1])],fill=(84+i*6,98+i*4,56))
    [d.ellipse([250+34*np.cos(q)-20,100+34*np.sin(q)-20,250+34*np.cos(q)+20,100+34*np.sin(q)+20],fill=(150,74,62)) for q in np.linspace(0,6.28,8)[:-1]]; d.ellipse([234,84,266,116],fill=(196,156,70)); d.text((256,490),'Atropa belladonna',font=F('georgiai.ttf',24),fill=(60,50,40),anchor='mm'); P.append(im)
    im = blank((70,58,44)); d = ImageDraw.Draw(im); d.rectangle([0,380,512,512],fill=(48,36,28)); d.ellipse([150,230,362,480],fill=(17,15,15)); d.ellipse([176,120,336,264],fill=(17,15,15)); d.polygon([(184,170),(176,76),(238,130)],fill=(17,15,15)); d.polygon([(328,170),(336,76),(274,130)],fill=(17,15,15)); [d.ellipse([x-15,176,x+15,204],fill=(196,176,84)) for x in (226,286)]; [d.ellipse([x-3,178,x+3,202],fill=(10,9,9)) for x in (226,286)]; P.append(oil(im,.07))
    im = blank((206,200,182)); d = ImageDraw.Draw(im); d.rectangle([10,10,502,502],outline=(120,114,100),width=5); d.ellipse([80,130,300,350],outline=(50,48,44),width=8); d.line([(190,240),(190,150)],fill=(140,40,34),width=10); [d.text((190+140*np.sin(np.radians(q)),240-140*np.cos(np.radians(q))),str(i*10),font=F('arial.ttf',28),fill=(50,48,44),anchor='mm') for i,q in enumerate(range(0,360,45))]; [d.ellipse([370,y,420,y+50],fill=(60,58,54)) for y in (140,240,340)]; P.append(im)
    for i, im in enumerate(P): at.paste(im, ((i%4)*S, (i//4)*S))
    c = np.asarray(at, float)/255; save('art', c)
def job(n): T[n](np.random.default_rng(zlib.crc32(n.encode()))); return n, float((np.asarray(Image.open(OUT/f'{n}.jpg').convert('RGB'), float)/255)@[.3,.6,.1]@np.ones(1) if 0 else ((np.asarray(Image.open(OUT/f'{n}.jpg').convert('L'), float)/255)**2.2).mean())
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); want = sys.argv[1:] or list(T); mp = OUT/'light.json'; lum = json.loads(mp.read_text()) if mp.exists() else {}
    with Pool(5) as p: lum |= dict(p.imap_unordered(job, want))
    mp.write_text(json.dumps(lum)); print({k: round(v, 2) for k, v in lum.items()}, sum(f.stat().st_size for f in OUT.glob('*.jpg'))/1e6, 'MB')
