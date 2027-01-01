"""Modelling kit for the house: rounded boxes, turned shapes, tubes and cloth, each unwrapped as it is made.
Every surface carries metres-true texture coordinates and its own patch of the baked-light map. Game space: x east, y up, z south."""
import numpy as np
from contextlib import contextmanager
def lin(h):
    c = np.array([int(h[i:i+2], 16) for i in (0, 2, 4)])/255; return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def unit(a): return a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def tris(h, w): i = np.arange(h*w).reshape(h, w); a, b, c, d = i[:-1,:-1], i[:-1,1:], i[1:,1:], i[1:,:-1]; return np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
class Kit:
    def __init__(s, tile): s.tile = tile; s.M = np.eye(4); s.room = None; s.out = []; s.hits = []; s.r = np.random.default_rng(7); s.dens = 1.; s.dyn = None; s.solid_y = True
    @contextmanager
    def at(s, x=0, y=0, z=0, rot=0, tilt=0, roll=0, k=1):          # rot turns the front (+z) towards +x at 90
        a, b, c = np.radians([rot, tilt, roll]); Ry = np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); Rx = np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]); Rz = np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])
        m = np.eye(4); m[:3,:3] = Ry@Rx@Rz*k; m[:3,3] = (x, y, z); old = s.M; s.M = old@m
        try: yield s
        finally: s.M = old
    def P(s, *p): return (s.M@np.array([*p, 1.]))[:3]
    # one patch = one piece of light map
    def patch(s, P, N, ST, F, mat, col='ffffff', uv=None, dens=1.):
        P = np.asarray(P, float).reshape(-1, 3); N = np.asarray(N, float).reshape(-1, 3); ST = np.asarray(ST, float).reshape(-1, 2); F = np.asarray(F, int); k = np.linalg.norm(s.M[:3,0]); ST = (ST-ST.min(0))*k; size = ST.max(0)
        P = P@s.M[:3,:3].T+s.M[:3,3]; N = unit(N@s.M[:3,:3].T); c = np.cross(P[F[:,1]]-P[F[:,0]], P[F[:,2]]-P[F[:,0]]); area = np.linalg.norm(c, axis=1); F = F[area > 1e-10]; c = c[area > 1e-10]; bad = (c*N[F].sum(1)).sum(1) < 0; F[bad] = F[bad][:, ::-1]
        if uv is None:
            t = s.tile.get(mat, 1.); uv = ST/t if size[0] >= size[1] or mat not in GRAIN else ST[:, ::-1]/t
            if mat in GRAIN: uv = uv+s.r.random(2)
        s.out.append(dict(P=P, N=N, ST=ST, uv=np.asarray(uv, float).reshape(-1, 2), F=F, mat=mat, col=lin(col) if isinstance(col, str) else np.asarray(col), room=s.room, size=size, dens=dens*s.dens, dyn=s.dyn))
    def quad(s, o, u, v, mat, col='ffffff', uv=None, dens=1., n=None):              # corner + two edges
        o, u, v = map(lambda q: np.array(q, float), (o, u, v)); n = np.cross(u, v) if n is None else np.array(n, float); a, b = np.linalg.norm(u), np.linalg.norm(v); s.patch([o, o+u, o+u+v, o+v], [unit(n)]*4, [[0,0],[a,0],[a,b],[0,b]], [[0,1,2],[0,2,3]], mat, col, uv, dens)
    def box(s, w, h, d, x=0, y=0, z=0, mat='wood', col='ffffff', r=.006, seg=1, skip='', hit=0, puff=0, dens=1.):  # x, z centre; y underside
        r = min(r, w/2.001, h/2.001, d/2.001); H = np.array([w, h, d])/2; C = np.array([x, y+h/2, z]); th = np.radians(np.linspace(0, 45, seg+1)) if r > 0 else np.array([0.])
        if hit: s.hit(w, h, d, x, y, z)
        for ax, sg, name in ((0,1,'r'),(0,-1,'l'),(1,1,'t'),(1,-1,'b'),(2,1,'f'),(2,-1,'k')):
            if name in skip: continue
            a, b = [(2,1),(0,2),(0,1)][ax]; line = lambda q: (np.concatenate([np.full(seg+1, -(H[q]-r)), np.full(seg+1, H[q]-r)]), np.concatenate([-th[::-1], th])) if r > 0 else (np.array([-H[q], H[q]]), np.zeros(2))
            (ia, ta), (ib, tb) = line(a), line(b)
            if puff:                                                     # extra rows so soft things can bulge
                m = np.linspace(-1, 1, 7)[1:-1]; k = len(ia)//2; ia = np.concatenate([ia[:k], m*(H[a]-r), ia[k:]]); ta = np.concatenate([ta[:k], m*0, ta[k:]]); k = len(ib)//2; ib = np.concatenate([ib[:k], m*(H[b]-r), ib[k:]]); tb = np.concatenate([tb[:k], m*0, tb[k:]])
            A, B = np.meshgrid(ia, ib); TA, TB = np.meshgrid(ta, tb); D = np.zeros(A.shape+(3,)); D[..., a] = np.tan(TA); D[..., b] = np.tan(TB); D[..., ax] = 1; D = unit(D); Q = np.zeros_like(D); Q[..., a] = A; Q[..., b] = B; Q[..., ax] = H[ax]-r; p = Q+D*r; n = D.copy()
            if puff: e = (1-(A/H[a])**2)*(1-(B/H[b])**2); p[..., ax] += puff*e; n[..., a] += puff*2*A/H[a]**2*(1-(B/H[b])**2); n[..., b] += puff*2*B/H[b]**2*(1-(A/H[a])**2)
            p[..., ax] *= sg; n[..., ax] *= sg; s.patch(p+C, n, np.stack([A+r*TA, B+r*TB], -1), tris(*A.shape), mat, col, dens=dens)
    def rect(s, us, vs, holes, f, n, mat, col='ffffff', dens=1.):        # a wall or floor with openings cut out; f(u,v) -> point
        us = sorted({*us, *[q for h in holes for q in h[:2]]}); vs = sorted({*vs, *[q for h in holes for q in h[2:]]}); A, B = np.meshgrid(us, vs); F = tris(*A.shape); c = np.stack([A, B], -1).reshape(-1, 2)[F]; mid = np.stack([(c[..., i].max(1)+c[..., i].min(1))/2 for i in (0, 1)], -1); ok = np.ones(len(F), bool)
        for a, b, c0, d in holes: ok &= ~((mid[:,0] > a) & (mid[:,0] < b) & (mid[:,1] > c0) & (mid[:,1] < d))
        P = np.array([f(u, w) for u, w in zip(A.ravel(), B.ravel())]); t = s.tile.get(mat, 1.); s.patch(P, np.tile(n, (len(P), 1)), np.stack([A, B], -1), F[ok], mat, col, uv=np.stack([A, B], -1)/t, dens=dens)
    def lathe(s, prof, x=0, y=0, z=0, mat='wood', col='ffffff', n=16, dens=1., sharp=42, sweep=360):
        p = np.array(prof, float); d = np.diff(p, axis=0); ang = np.degrees(np.arctan2(d[:,1], d[:,0])); cut = [0]+[i for i in range(1, len(p)-1) if abs((ang[i]-ang[i-1]+180) % 360-180) > sharp]+[len(p)-1]; th = np.radians(np.linspace(0, sweep, n+1))
        for a, b in zip(cut[:-1], cut[1:]):
            q = p[a:b+1]; t = unit(np.diff(q, axis=0)); nn = np.stack([t[:,1], -t[:,0]], -1); m = unit(np.concatenate([nn[:1], nn[:-1]+nn[1:], nn[-1:]])); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); R, TH = np.meshgrid(q[:,0], th, indexing='ij'); Y = np.repeat(q[:,1:2], n+1, 1); c, si = np.cos(TH), np.sin(TH); P = np.stack([R*c+x, Y+y, R*si+z], -1); N = np.stack([m[:,:1]*c, np.repeat(m[:,1:2], n+1, 1), m[:,:1]*si], -1)
            flat = np.ptp(q[:,1]) < .35*np.ptp(q[:,0]); ST = np.stack([R*c, R*si], -1) if flat else np.stack([TH*max(q[:,0].max(), .004), np.repeat(L[:,None], n+1, 1)], -1); s.patch(P, N, ST, tris(len(q), n+1), mat, col, dens=dens)
    def cyl(s, r, h, x=0, y=0, z=0, mat='wood', col='ffffff', n=16, r2=None, bev=0, dens=1.):
        r2 = r if r2 is None else r2; e = min(bev, r2*.9, h/2); s.lathe([(0, 0), (r, 0), *([(r2, h-e), (r2-e*.3, h-e*.3), (r2-e, h)] if e else [(r2, h)]), (0, h)], x, y, z, mat, col, n, dens)
    def tube(s, pts, r, mat='metal', col='ffffff', n=8, dens=1., taper=None):
        p = np.array(pts, float); t = unit(np.gradient(p, axis=0)); u = np.cross(t[0], [0,1,0] if abs(t[0][1]) < .9 else [1,0,0]); U = []
        for q in t: u = unit(u-q*np.dot(u, q)); U.append(u)
        U = np.array(U); W = np.cross(t, U); th = np.linspace(0, 2*np.pi, n+1); rr = r*(np.ones(len(p)) if taper is None else np.array(taper)); N = U[:,None]*np.cos(th)[None,:,None]+W[:,None]*np.sin(th)[None,:,None]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); s.patch(p[:,None]+N*rr[:,None,None], N, np.stack(np.broadcast_arrays(L[:,None], th[None]*r), -1), tris(len(p), n+1), mat, col, dens=dens)
    def cloth(s, f, nu, nv, w, h, mat='fabric', col='ffffff', dens=1., uv=None, two=0, face=(0,.6,1)):    # f(u,v) in 0..1 -> point; `face` is the side that catches the light, two=1 makes both
        U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); P = np.array([f(a, b) for a, b in zip(U.ravel(), V.ravel())]).reshape(nv, nu, 3); N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); N *= 1. if (N@np.array(face, float)).sum() >= 0 else -1.
        for sg in ((1, -1) if two else (1,)): s.patch(P+N*sg*.002*two, N*sg, np.stack([U*w, V*h], -1), tris(nv, nu), mat, col, dens=dens, uv=uv)
    def ball(s, r, x=0, y=0, z=0, mat='fabric', col='ffffff', n=14, k=(1,1,1), dens=1.):
        a = np.linspace(-np.pi/2, np.pi/2, max(5, n//2)); prof = [(max(np.cos(q)*r*k[0], 0), np.sin(q)*r*k[1]) for q in a]
        if k[2] == k[0]: s.lathe(prof, x, y, z, mat, col, n, dens, sharp=100)
        else:
            old = s.M; m = np.eye(4); m[:3,3] = (x, y, z); m[2,2] = k[2]/k[0]; s.M = old@m; s.lathe(prof, 0, 0, 0, mat, col, n, dens, sharp=100); s.M = old
    def hit(s, w, h, d, x=0, y=0, z=0):                                  # something you bump into
        c = np.array([s.P(x+i*w/2, y+j*h, z+k*d/2) for i in (-1,1) for j in (0,1) for k in (-1,1)]); s.hits.append([*c.min(0), *c.max(0)])
GRAIN = {'wood', 'paint', 'leather', 'fabric', 'marble', 'card', 'metal', 'brass', 'steel'}
def pack(sizes, side, dens, pad=2, lo=2):                                # shelves of patches; returns pixel spots or None if they do not fit
    wh = np.maximum(np.ceil(sizes*dens[:, None]), lo).astype(int); rot = wh[:,1] > wh[:,0]; wh[rot] = wh[rot][:, ::-1]; order = np.lexsort((-wh[:,0], -wh[:,1])); spot = np.zeros((len(wh), 2), int); x = y = row = 0; shelves = []
    if wh.max() > side-2*pad: return None
    for i in order:
        w, h = wh[i]+2*pad
        for sh in shelves:                                               # fill the ends of earlier shelves first
            if sh[0]+w <= side and h <= sh[2]: spot[i] = (sh[0]+pad, sh[1]+pad); sh[0] += w; break
        else:
            if y+h > side: return None
            shelves.append([w, y, h]); spot[i] = (pad, y+pad); y += h
    return spot, wh, rot
