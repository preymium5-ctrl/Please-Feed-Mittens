# What stands in each room. Run by build_house.py, which provides every name used here.
def wall(room, side, u, off=0):                    # at a wall, facing into the room; +x is along the wall
    f, x0, z0, x1, z1 = ROOMS[room][:5]; K.room = room; u += SH.get(room, (0,0))[0 if side in 'NS' else 1]; x, z, r = {'N': (u, z0+W2, 0), 'S': (u, z1-W2, 180), 'W': (x0+W2, u, 90), 'E': (x1-W2, u, -90)}[side]; return at(x+np.sin(np.radians(r))*off, f*UP, z+np.cos(np.radians(r))*off, r)
def floor(room, x, z, rot=0): K.room = room; x += SH.get(room, (0,0))[0]; z += SH.get(room, (0,0))[1]; return at(x, ROOMS[room][0]*UP, z, rot)
def switch(room, side, u):
    with wall(room, side, u): box(.085, .125, .010, 0, 1.14, .005, 'plastic', 'd8d2c0', .003, 2, skip='k'); box(.022, .045, .016, 0, 1.18, .012, 'plastic', 'e2ddcd', .003); p = K.P(0, 1.2, .02); SWITCH[room] = p; spot('switch', 0, 1.2, .03)
BLACK = '26221f'
def candle(x, y, z, h=.16, r=.012, name=None): lathe([(0,0),(.040,0),(.040,.006),(.012,.014),(.014,.05),(.026,.062),(.026,.070),(0,.070)], x, y, z, 'brass', '9a7c42', 16); cyl(r, h, x, y+.07, z, 'ceramic', 'ddd4b8', 10, bev=.003); [ball(.006, x+r*np.cos(a), y+.07+h*q, z+r*np.sin(a), 'ceramic', 'ddd4b8', 6, (1,2.2,1), dens=.4) for a, q in ((.4,.86),(2.6,.72),(4.4,.9))]; name and spot(name, x, y+.07+h, z)
def flowers(x, y, z, k=1, cols=('d8d2c0','c9a7a0','8a2f2a'), n=11):
    vase(x, y, z, .62*k, '6d8088')
    for i in range(n): a = i*2.4; q = .02+.09*k*(i/n)**.6; hh = y+(.27+.12*(1-(i/n)**1.5))*k; tube([(x, y+.16*k, z), (x+q*.5*np.cos(a), hh-.06*k, z+q*.5*np.sin(a)), (x+q*np.cos(a), hh, z+q*np.sin(a))], .0025, 'leaf', '4c5e35', 4, dens=.4); ball(.021*k, x+q*np.cos(a), hh, z+q*np.sin(a), 'fabric', cols[i%len(cols)], 8, (1,.75,1), dens=.6)
def sampaguita(pts, drop=.10):                                               # a garland of jasmine buds
    p = np.array(pts, float); t = np.linspace(0, 1, 34); q = np.stack([np.interp(t, np.linspace(0, 1, len(p)), p[:, i]) for i in range(3)], -1); [ball(.0085, *a, 'fabric', 'e6e2d0', 6, (1,1.1,1), dens=.4) for a in q]; m = q[len(q)//2]; [ball(.0085, m[0], m[1]-.015*(i+1), m[2]+.004, 'fabric', 'e6e2d0' if i < 5 else 'a8872a', 6, dens=.4) for i in range(6)]
def santo(x, y, z, k=1, robe='7a2326', veil=None):                           # a dressed saint: robe, cape, crown, no hands to speak of
    with K.at(x, y, z, k=k):
        lathe([(0,0),(.115,0),(.118,.02),(.10,.03),(.095,.05),(0,.05)], 0, 0, 0, 'wood', '4a2a1a', 18); fold = lambda a, h: 1+.055*np.sin(a*9)*(1-h)
        th = np.linspace(0, 2*np.pi, 49); prof = [(.120,.05),(.108,.12),(.082,.26),(.060,.38),(.050,.44),(.066,.50),(.060,.545),(.026,.575)]; P = np.array([[(r*fold(a, i/8)*np.cos(a), h, r*.82*fold(a, i/8)*np.sin(a)) for a in th] for i, (r, h) in enumerate(prof)]); K.patch(P, unit(P*[1,0,1]+[0,.02,0]), np.stack(np.broadcast_arrays(th[None]*.1, np.array([q[1] for q in prof])[:,None]), -1), tris(8, 49), 'fabric', robe)
        Q = np.array([[(r*1.18*np.cos(a)*(1+.04*np.sin(a*11)), h, r*.98*np.sin(a)-.006) for a in np.linspace(np.pi*.98, np.pi*2.02, 30)] for r, h in prof]); K.patch(Q, unit(Q*[1,0,1]+[0,.02,0]), np.stack(np.broadcast_arrays(np.linspace(0,.4,30)[None], np.array([q[1] for q in prof])[:,None]), -1), tris(8, 30), 'fabric', veil or 'b8963e'); K.out[-1]['F'] = np.concatenate([K.out[-1]['F'], K.out[-1]['F'][:, ::-1]])
        for h in (.10, .30): tube([(.122*(1.0 if h < .2 else .66)*np.cos(a), h, .102*(1.0 if h < .2 else .68)*np.sin(a)) for a in np.linspace(.2, np.pi-.2, 14)], .005, 'brass', 'b8963e', 5, dens=.5)
        ball(.040, 0, .625, .004, 'ceramic', 'c9a487', 18, (1,1.22,1)); ball(.044, 0, .640, -.010, 'fabric', '2a1c14', 14, (1,1.1,.9)); [ball(.0058, sx*.014, .630, .041, 'plastic', '120e0c', 8) for sx in (-1, 1)]; box(.012, .003, .003, 0, .598, .040, 'plastic', '6a2a26', .001); tube([(0, .628, .043), (.001, .614, .048), (0, .611, .044)], .0035, 'ceramic', 'c9a487', 6)
        [tube([(sx*.052, .53, .012), (sx*.074, .45, .045), (sx*.030, .43, .078)], .017, 'fabric', robe, 8) or ball(.012, sx*.022, .432, .084, 'ceramic', 'c9a487', 8, (1,.8,1.2)) for sx in (-1, 1)]
        lathe([(.030,0),(.036,.012),(.030,.022),(.040,.05),(.028,.062),(.010,.085),(0,.09)], 0, .665, -.004, 'brass', 'c09a44', 16); box(.004, .05, .004, 0, .75, -.004, 'brass', 'c09a44', .001); box(.026, .004, .004, 0, .778, -.004, 'brass', 'c09a44', .001); [tube([(0, .64, -.03), (.105*np.cos(a), .64+.105*np.sin(a), -.034)], .0022, 'brass', 'c09a44', 4, dens=.4) for a in np.linspace(0, 2*np.pi, 25)[:-1]]
def glass_case(w, h, d, y): [box(.022, h, .022, sx*(w/2-.011), y, sz*(d/2-.011), 'wood', '4a2a1a', .004) for sx in (-1, 1) for sz in (-1, 1)]; [box(w, .022, .022, 0, y+q, sz*(d/2-.011), 'wood', '4a2a1a', .004) for q in (0, h-.022) for sz in (-1, 1)]; [box(.022, .022, d, sx*(w/2-.011), y+q, 0, 'wood', '4a2a1a', .004) for q in (0, h-.022) for sx in (-1, 1)]; box(w+.05, .03, d+.05, 0, y+h, 0, 'wood', '4a2a1a', .01, 2); K.quad((-w/2, y, d/2), (w,0,0), (0,h,0), 'glass', 'ffffff', n=(0,0,1), dens=.02)
def crucifix(x, y, z, k=1):
    with K.at(x, y, z, k=k):
        box(.055, .92, .028, 0, 0, .014, 'wood', '2a180f', .006); box(.54, .055, .028, 0, .60, .015, 'wood', '2a180f', .006); [lathe([(0,-.02),(.02,-.012),(.024,0),(.02,.012),(0,.02)], *q, 'brass', 'a98a44', 10) for q in ((0,.94,.014),(-.28,.627,.014),(.28,.627,.014))]
        c = 'b08a6c'; tube([(0,.17,.05),(.012,.30,.07),(-.008,.40,.058),(0,.52,.066),(0,.60,.060)], .030, 'ceramic', c, 10, taper=[.45,.75,.95,1.25,1.0]); [tube([(sx*.03,.585,.060),(sx*.13,.615,.050),(sx*.235,.645,.040)], .013, 'ceramic', c, 8, taper=[1.3,1,.8]) for sx in (-1, 1)]; ball(.031, .012, .655, .072, 'ceramic', c, 12, (.9,1.2,1)); ball(.034, .010, .668, .062, 'fabric', '2a1a12', 12); box(.10, .075, .05, 0, .345, .066, 'fabric', 'd2c6a8', .02, 2); box(.09, .035, .006, 0, .80, .03, 'card', 'd2c6a8', .001)
def altar(w=1.75, big=1):                                                   # where the family prays
    c = '4a2a1a'; hit(w, 1.0, .52, 0, 0, .27); drawers_ = round(w/.5)
    with at(0, 0, .27): box(w, .88, .48, 0, .06, 0, 'wood', c, .01, 2); box(w+.08, .045, .56, 0, .94, 0, 'wood', c, .014, 2); [box(w/drawers_-.05, .17, .02, -w/2+w/drawers_*(i+.5), .73, .245, 'wood', c, .008) or ball(.014, -w/2+w/drawers_*(i+.5), .815, .27, 'brass', '8f7440', 10) for i in range(drawers_)]; [lathe([(.05,0),(.03,.03),(.045,.09)], sx*(w/2-.07), 0, .18, 'wood', c, 10) for sx in (-1, 1)]; n_ = drawers_*2; K.quad((-w/2+.05, .16, .2415), (w-.10,0,0), (0,.52,0), 'wood', '2a180f', n=(0,0,1), dens=.5); K.quad((-w/2+.05, .16, .246), (w-.10,0,0), (0,.52,0), 'callado', '8a5a38', uv=[[0,0],[n_*.75,0],[n_*.75,1],[0,1]], n=(0,0,1), dens=.7)
    cloth(lambda u, v: ((u-.5)*(w*.80), .992 if v < .62 else .992-(v-.62)*.9, .02+v*.86*.62/.62 if v < .62 else .562+.006*np.sin(u*40)), 60, 14, w*.8, .9, 'fabric', 'ded6c0'); [ball(.012, (u-.5)*w*.80, .650-.0, .568, 'fabric', 'ded6c0', 6, (1,1.6,.6), dens=.4) for u in np.linspace(.01, .99, 30)]
    y = .985; box(w*.5, .13, .20, 0, y, .13, 'wood', c, .01, 2); K.quad((-w*.24, y+.015, .232), (w*.48,0,0), (0,.10,0), 'callado', 'b8963e', uv=[[0,0],[6,0],[6,1],[0,1]], n=(0,0,1))
    with at(0, 0, .13): glass_case(.40, .62, .20+.02, y+.13); santo(0, y+.15, 0, .70)
    crucifix(0, 1.72, 0, .92); [candle(sx*.42, y+(.13 if 0 else 0), .20, .20, .013, f'candle{(sx+3)//2}') or candle(sx*.55, y, .30, .13, .013, f'candle{(sx+7)//2}') for sx in (-1, 1)]; [flowers(sx*.70, y, .20, 1.05) for sx in (-1, 1)]
    with at(-.30, y+.006, .42, 14): box(.13, .035, .19, 0, 0, 0, 'leather', '1c1514', .006); box(.006, .002, .10, 0, .0355, 0, 'brass', 'b8963e', 0); box(.06, .002, .006, 0, .0355, -.02, 'brass', 'b8963e', 0)
    lathe([(0,0),(.035,0),(.032,.012),(.055,.03),(.058,.06),(.054,.06),(.045,.03),(0,.022)], .28, y, .43, 'brass', 'a98a44', 20); [picture_ for picture_ in ()]; sampaguita([(-.13, y+.62, .245), (-.09, y+.44, .262), (0, y+.36, .27), (.09, y+.44, .262), (.13, y+.62, .245)])
    if big:
        for sx, cell in ((-1, 12), (1, 0)):
            with at(sx*.62, 0, 0): picture(cell, .34, .42, 1.92, '7a5a2a')
        for sx in (-1, 1): tube([(sx*(w/2-.05), 2.42, .04), (sx*(w/2-.2), 2.36, .05), (sx*.3, 2.46, .05)], .006, 'fabric', 'd8d2c0', 5)
def santo_case(w=.95, black=0):                                              # a tall saint in a glass case, on a chest
    with at(0, 0, .20): drawers(w, .80, .38, 2, 2, '4a2a1a'); glass_case(.46, .98, .32, .825); santo(0, .86, 0, 1.12, *(('16130f', '0e0c0a') if black else ('33507a', 'c8b88a')))
    [candle(sx*.36, .825, .24, .12) for sx in (-1, 1)]; sampaguita([(-.15, 1.75, .372), (-.10, 1.52, .378), (0, 1.44, .38), (.10, 1.52, .378), (.15, 1.75, .372)])
# ===== furniture made for the bigger house, most of it to hide in =====
def lampy(room, P=9, *p): EXTRA.setdefault(room, []).append([*K.P(*p), P])
def drape(w, d, h, drop, col, top=None, flare=.07, fold=.022, e=.22, n=96, mat='fabric', dens=1.):   # a cloth thrown over something
    top = top or (lambda x, z: 0); th = np.linspace(0, 2*np.pi, n+1); c, s = np.cos(th), np.sin(th); X = w/2*np.sign(c)*abs(c)**e; Z = d/2*np.sign(s)*abs(s)**e; sd = R.random()*9; T = np.vectorize(top)
    P = np.array([np.stack([X*q, h+T(X*q, Z*q)+.004*np.sin(X*q*17+Z*q*11+sd), Z*q], -1) for q in (0, .2, .4, .6, .8, .93, 1.)]); N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N[N[...,1] < 0] *= -1; N[0] = (0,1,0); K.patch(P, unit(N), P[..., [0,2]], tris(len(P), n+1), mat, col, dens=dens)
    h0 = h+T(X, Z); arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Z)))]); rows = np.linspace(0, 1, 12); Q = []
    for v in rows:
        y = h0-drop*v if drop < h-.01 else h0*(1-v)+.015*v; a = v**.8; g = 1+0*th; k = fold*a*(np.sin(arc*27+sd+1.2*np.sin(arc*5+sd))+.5*np.sin(arc*11+sd*2)); r = np.stack([c/np.maximum(w/2,.01), s/np.maximum(d/2,.01)], -1); r /= np.linalg.norm(r, axis=1, keepdims=True); o = .012*min(v*8, 1)+flare*v+k; Q.append(np.stack([X+r[:,0]*o, y, Z+r[:,1]*o], -1))
    Q = np.array(Q); N = np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)); m = Q-np.array([0,.0,0]); m[...,1] = 0; N *= np.sign((N*m).sum()); N[:, 0] = N[:, -1] = N[:, 0]+N[:, -1]; K.patch(Q, unit(N), np.stack(np.broadcast_arrays(arc[None], (rows*max(drop, .1))[:, None]), -1), tris(len(Q), n+1), mat, col, dens=dens)
def sheeted(w, h, d, top=None, what='under the dust sheet', hid=1): drape(w, d, h, h, ['b3ada0','aaa598','b9b4a8'][R.integers(3)], top, .09, .030); hit(w+.08, h, d+.08); hid and hide('sheet', what, (0, min(h*.72, 1.5), d/2+.13), (0, 0, d/2+.55), (0, h*.7, d/2), spread=60)
def chest(w, h, d, col, band=BLACK): 
    box(w, h*.72, d, 0, .02, 0, 'wood', col, .012, 2); box(w+.03, h*.24, d+.03, 0, h*.74, 0, 'wood', col, .03, 3); hit(w, h, d); [box(.05, h*.99, d+.036, x, .01, 0, 'metal', band, .004) for x in (-w*.36, w*.36)]; box(.09, .11, .02, 0, h*.62, d/2+.012, 'brass', '8f7440', .006)
def trunk(w=.98, h=.62, d=.56, col='5a3a24', what='in the trunk'): chest(w, h, d, col); hide('lid', what, (0, h+.05, d/2), (0, 0, d/2+.45), (0, h*.75, d/2-.05))
def hamper(w=.72, h=.78, d=.52, what='in the linen hamper'):
    box(w, h-.08, d, 0, 0, 0, 'wicker', '9a7a4e', .03, 3); box(w+.03, .07, d+.03, 0, h-.08, 0, 'wicker', '8a6a40', .02, 2); hit(w, h, d); hide('lid', what, (0, h+.04, d/2), (0, 0, d/2+.45), (0, h*.75, d/2-.05))
    cloth(lambda u, v: (.05+(u-.5)*.34, h-.30+v*.30, d/2+.022+.008*np.sin(u*14)), 10, 5, .34, .3, 'fabric', 'b9b3a2', face=(0,0,1))
def screen_(n=4, w=.52, h=1.78, col='7d6a52', frame='3b2718', what='behind the folding screen'):
    c = np.cos(np.radians(24)); 
    for i in range(n):
        x = (i-(n-1)/2)*w*c
        with at(x, 0, 0, 24 if i%2 else -24):
            for sx in (-1, 1): box(.035, h, .028, sx*(w/2-.018), .04, 0, 'wood', frame, .006)
            for y in (.10, .62, h-.02): box(w-.07, .04, .024, 0, y, 0, 'wood', frame, .005)
            for y0, y1 in ((.14, .62), (.66, h-.02)): box(w-.07, y1-y0, .008, 0, y0, 0, 'fabric', col, 0)
            hit(w, h, .06)
    hide('slats', what, (0, 1.5, .16), (0, 0, .62), (0, 1.2, .1))
def closetbox(w, h, d, col, what, mat='wood', doors=2): cupboard(w, h, d, doors, col, mat, panels=3); box(w+.06, .06, d+.04, 0, h, 0, mat, col, .02, 2); hide('slats', what, (0, 1.5, d/2+.05), (0, 0, d/2+.46), (0, 1.15, d/2))
def prism(o, y0, y1, mat, col, sides=1, caps='tb', inset=0):               # an outline (x, z) pulled upwards
    o = np.array(o, float); c = o.mean(0); n = len(o); q = np.concatenate([o, o[:1]]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    if sides:
        t = unit(np.gradient(q, axis=0)); N = np.stack([t[:,1], 0*t[:,0], -t[:,0]], -1); m = np.stack([q[:,0]-c[0], 0*q[:,0], q[:,1]-c[1]], -1); N *= np.sign((N*m).sum()); P = np.stack([np.stack([q[:,0], np.full(n+1, y), q[:,1]], -1) for y in (y0, y1)]); K.patch(P, np.stack([N, N]), np.stack(np.broadcast_arrays(L[None], np.array([[0.],[y1-y0]])), -1), tris(2, n+1), mat, col)
    for k, y, ny in (('t', y1, 1), ('b', y0, -1)):
        if k in caps: P = np.concatenate([[[c[0], y, c[1]]], np.stack([o[:,0], np.full(n, y), o[:,1]], -1)]); K.patch(P, np.tile((0,ny,0), (n+1, 1)), P[:, [0,2]], [[0, 1+i, 1+(i+1)%n] for i in range(n)], mat, col)
def smooth(o, k=5):
    o = np.array(o, float); n = len(o); out = []
    for i in range(n):
        a, b, c, d = o[i-1], o[i], o[(i+1)%n], o[(i+2)%n]
        for t in np.arange(k)/k: out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out)
def grand():                                                               # grand piano, the player sits at +z
    c = '17120f'; curve = smooth([(-.74,-.9),(-.71,-1.18),(-.56,-1.33),(-.36,-1.30),(-.18,-1.10),(-.02,-.84),(.20,-.62),(.48,-.50),(.67,-.38),(.73,-.18)], 4)[:-6]; o = [(.74,.30),(-.74,.30),*curve,(.74,-.05)]; prism(o, .62, .92, 'wood', c, caps='b'); prism(np.array(o)*.965, .80, .80, 'brass', '8f7440', sides=0, caps='t')
    [tube([(-.60+.045*i, .815, .02), (-.66+.018*i, .815, -1.12+.028*i)], .0022, 'steel', 'b9b2a0', 4, dens=.4) for i in range(26)]
    with at(-.74, .925, 0, 0, 0, 33): prism(np.array(o)+[.74, 0], 0, .022, 'wood', c)
    tube([(.70, .92, -.12), (.44, 1.66, -.14)], .010, 'wood', c); box(1.48, .05, .28, 0, .62, .42, 'wood', c, .01, 2); box(1.30, .02, .15, 0, .67, .46, 'plastic', 'd8d0b8', .003); [box(.11, .13, .28, sx*.70, .62, .42, 'wood', c, .02, 2) for sx in (-1, 1)]; box(1.28, .14, .03, 0, .69, .36, 'wood', c, .01); box(.62, .26, .015, 0, .93, .24, 'wood', c, .008); box(.42, .28, .004, 0, .96, .255, 'card', 'cfc6aa', .001)
    k = 52; [box(.011, .014, .09, -.63+1.26*(i+1)/k, .69, .43, 'plastic', BLACK, .002, dens=.4) for i in range(k-1) if (i % 7) in (0,1,3,4,5)]
    for x, z in ((-.60,.22),(.60,.22),(-.42,-1.02)): lathe([(.03,0),(.045,.03),(.03,.07),(.045,.25),(.075,.62)], x, 0, z, 'wood', c, 14); hit(.12, .6, .12, x, 0, z)
    hit(1.48, .3, .86, 0, .62, .13); hit(1.0, .3, .5, -.24, .62, -.55); hit(.6, .3, .5, -.44, .62, -1.05); hide('under', 'under the piano', (.34, .46, -.46), (.72, 0, -.98), (.2, .7, -.5), 140); spot('grand', 0, .8, .4)
def harp():
    c = '9a7a3a'; box(.42, .10, .34, 0, 0, 0, 'wood', '6b4a22', .03, 3); tube([(0,.10,.13),(0,1.55,.24),(0,1.66,.24)], .028, 'brass', c, 12, taper=[1.3,1,1.4]); tube([(0,.10,-.10),(0,.6,-.26),(0,1.22,-.46)], .075, 'wood', '6b4a22', 12, taper=[1.4,1,.5]); tube([(0,1.22,-.46),(0,1.40,-.36),(0,1.38,-.16),(0,1.42,.02),(0,1.60,.18),(0,1.66,.24)], .028, 'brass', c, 12); [tube([(0,.22+.075*i,-.13-.0245*i),(0,1.40+(.02*i if i<4 else .0),.10-.036*i)], .0018, 'steel', 'c9c2b0', 4, dens=.4) for i in range(13)]; hit(.42, 1.6, .75, 0, 0, -.1)
def billiard():
    c = '4a2c1c'; box(2.5, .16, 1.36, 0, .60, 0, 'wood', c, .01, 2); box(2.44, .02, 1.30, 0, .755, 0, 'fabric', '2f5a3c', .002, skip='b'); hit(2.6, .85, 1.46)
    for sz in (-1, 1): [box(1.12, .07, .13, x, .765, sz*.665, 'wood', c, .02, 2) or box(1.12, .04, .04, x, .775, sz*.585, 'fabric', '2f5a3c', .014, 2) for x in (-.61, .61)]; [lathe([(.05,0),(.065,.05),(.045,.10),(.075,.35),(.05,.42),(.08,.52),(.08,.60)], x, 0, sz*.52, 'wood', c, 16) for x in (-1.1, 0, 1.1)]
    for sx in (-1, 1): box(.13, .07, 1.14, sx*1.235, .765, 0, 'wood', c, .02, 2); box(.04, .04, 1.10, sx*1.155, .775, 0, 'fabric', '2f5a3c', .014, 2)
    [ball(.028, x, .803, z, 'plastic', q, 14) for x, z, q in ((-.7,.12,'d8d2c0'),(.42,-.05,'8a2f22'),(.55,.02,'8f7a2a'),(.62,-.16,'2f4a6a'),(.71,.09,'4a2a4a'),(.30,.30,'b0602a'),(-.12,-.42,'2f5a3c'),(.95,-.38,'1a1816'),(-.95,.44,'6a2a22'))]; tube([(-.35,.86,.62),(.98,.83,-.10)], .009, 'wood', 'b08a58', 8, taper=[1.4,.6]); hide('under', 'under the billiard table', (.45, .40, .70), (.45, 0, 1.12), (.4, .62, .66))
def bar(w=1.8):
    c = '4a2c1c'; box(w, 1.04, .44, 0, 0, 0, 'wood', c, .01, 2); box(w+.14, .045, .58, 0, 1.04, .02, 'wood', '6b4730', .014, 2); hit(w+.05, 1.08, .5); [box(w/3-.10, .68, .012, x, .20, .224, 'wood', '5a3622', .009) for x in (-w/3, 0, w/3)]; tube([(-w/2,.16,.30),(w/2,.16,.30)], .017, 'brass', '8f7440'); [cyl(.032, .13, -.5+i*.10, 1.085, .06, 'glass2', 'aab0ac', 14, r2=.036) for i in range(3)]; cyl(.045, .26, .35, 1.085, 0, 'glass2', '4a2a1c', 16, r2=.04, bev=.03); cyl(.015, .09, .35, 1.34, 0, 'glass2', '4a2a1c', 10); hide('under', 'behind the bar', (0, 1.13, -.42), (0, 0, -.55), (0, 1.0, .1), spread=80)
def wicker(rot=0):
    box(.56, .06, .52, 0, .36, 0, 'wicker', 'a98a50', .025, 2); box(.48, .07, .44, 0, .42, .01, 'fabric', '7d8a6a', .03, 3, puff=.02); hit(.6, .9, .56); [tube([(sx*.23,.37,sz*.20),(sx*.27,0,sz*.24)], .020, 'wicker', '8a6a40') for sx in (-1,1) for sz in (-1,1)]
    cloth(lambda u, v: ((lambda a: (.30*np.sin(a)*(1+.10*v), .36+(.54-.24*abs(2*u-1)**2.2)*v, -.27*np.cos(a)*(1+.18*v)))((u-.5)*3.7)), 28, 6, 1.0, .5, 'wicker', 'a98a50', two=1, face=(0,0,1)); tube([((lambda a: (.33*np.sin(a), .90-.24*abs(2*u-1)**2.2, -.318*np.cos(a)))((u-.5)*3.7)) for u in np.linspace(0,1,18)], .020, 'wicker', '8a6a40')
def wheelchair():
    for sx in (-1, 1):
        for r, x, z, q in ((.30, sx*.30, -.06, .012), (.27, sx*.335, -.06, .006)): tube([(x, .30+r*np.sin(a), z+r*np.cos(a)) for a in np.linspace(0, 2*np.pi, 29)], q, 'metal', '2a2624' if q > .01 else 'a9a79c', 6)
        [tube([(sx*.30,.30,-.06),(sx*.30,.30+.29*np.sin(a),-.06+.29*np.cos(a))], .0025, 'steel', 'a9a79c', 4, dens=.4) for a in np.linspace(0, 2*np.pi, 13)[:-1]]; tube([(sx*.25,.08+.075*np.sin(a),.38+.075*np.cos(a)) for a in np.linspace(0, 2*np.pi, 15)], .011, 'metal', '2a2624', 6)
        tube([(sx*.24,.48,.26),(sx*.24,.48,-.22),(sx*.24,.98,-.30),(sx*.24,1.0,-.42)], .012, 'steel', 'a9a79c'); tube([(sx*.24,.66,-.24),(sx*.24,.68,.16),(sx*.24,.48,.24),(sx*.24,.12,.42)], .011, 'steel', 'a9a79c'); box(.05,.03,.30,sx*.24,.685,-.04,'leather','2f241d',.012,2); box(.14,.015,.13,sx*.12,.10,.46,'metal','2a2624',.004); tube([(sx*.24,.30,-.06),(sx*.24,.48,-.06)], .011, 'steel', 'a9a79c')
    box(.46,.05,.44,0,.46,.02,'leather','2f241d',.02,3,puff=.01); box(.46,.40,.03,0,.55,-.265,'leather','2f241d',.012,2); cloth(lambda u, v: ((u-.5)*.5, .53+.012*np.sin(u*13)-(0 if v < .5 else (v-.5)*.8), .05+.22*min(v,.5)*2+.02*np.sin(u*9)), 16, 10, .5, .6, 'fabric', '6d3a36', face=(0,1,1)); hit(.62,.95,.8)
def tent(r=.66, h=1.62, col='a08a4a'):
    def f(u, v): a = .32+u*(2*np.pi-.64)+np.pi/2; q = r*(1-v*.93)*(1+.05*np.cos(6*a)); return (q*np.cos(a), .02+v*h*.96, q*np.sin(a))
    cloth(f, 60, 10, 3.6, 1.7, 'fabric', col, two=1, face=(0,.4,-1)); [tube([(r*1.02*np.cos(a),0,r*1.02*np.sin(a)),(-.05*np.cos(a),h*1.08,-.05*np.sin(a))], .013, 'wood', 'b08a58') for a in np.radians((60,120,180,240,300,0))]; hit(1.15,1.5,1.05); hide('curtain', 'in the play tent', (0,.72,r*.72), (0,0,r+.42), (0,.7,.3), spread=55)
def crate(w=1.0, h=.86, d=.68, col='8f7347'):
    for y in np.arange(5)*(h/5): [box(w, h/5-.014, .02, 0, y, sz*d/2, 'wood', col, .003) for sz in (-1,1)]; [box(.02, h/5-.014, d, sx*w/2, y, 0, 'wood', col, .003) for sx in (-1,1)]
    [box(.07,h,.02,sx*(w/2-.05),0,sz*(d/2+.018),'wood','7a5f3a',.003) for sx in (-1,1) for sz in (-1,1)]; box(w-.03,.01,d-.03,0,.02,0,'wood','5a4630',0)
    with at(.10,h,-.04,9,0,2): box(w,.025,d*.8,0,0,0,'wood',col,.004)
    hit(w+.04,h,d+.04); hide('slats', 'in the crate', (0, h*.72, d/2+.04), (0,0,d/2+.45), (0,h*.7,d/2))
def big_plant(k=1.5, pot='7a4a34', n=22): plant(k, pot, n, .62); hit(.42,.5,.42)
def console(room, w=1.0, lamp=1, P=9, col='5e3a24'): table(w, .30, .80, col, turned=1); lamp and table_lamp(-w*.3, .80, 0, room, '4a5a50', P=P); vase(w*.22, .80, 0, .9, '6d3a30')
# ===== ground floor =====
# -- hallway
with floor('hall', 8.55, 7.4): flatrug(1.15, 5.0, 'runner')
with floor('hall', 8.8, 2.3): flatrug(1.7, 2.4, 'rugred')
with wall('hall', 'E', 6.6):                       # grandfather clock
    hit(.50, 2.1, .30, 0, 0, .15); c = '4a2c1c'; box(.50, .42, .28, 0, 0, .14, 'wood', c, .01, 2); box(.54, .04, .31, 0, .42, .15, 'wood', c, .014, 2)
    for sx in (-1, 1): box(.07, 1.05, .22, sx*.165, .46, .12, 'wood', c, .008); lathe([(.018,0),(.022,.04),(.014,.08),(.016,.5),(.014,.92),(.022,.97),(.018,1.02)], sx*.19, .475, .235, 'wood', c, 12)
    box(.27, 1.05, .02, 0, .46, .02, 'wood', '2c1a10', 0); box(.40, .05, .22, 0, 1.46, .12, 'wood', c, .01); box(.54, .04, .30, 0, 1.51, .15, 'wood', c, .014, 2); box(.46, .46, .26, 0, 1.55, .13, 'wood', c, .01, 2); box(.56, .05, .31, 0, 2.01, .15, 'wood', c, .02, 2); box(.34, .10, .24, 0, 2.06, .13, 'wood', c, .04, 3); ball(.035, 0, 2.21, .13, 'brass', '9a7c42', 14)
    lathe([(0,0),(.17,0),(.175,.008),(.165,.014)], 0, 0, 0, 'brass', '9a7c42', 4) if 0 else None; art(5, .34, .34, 0, 1.78, .262); [tube([(sx*.06, 1.44, .10), (sx*.06, .98+.09*sx, .10)], .003, 'brass', '9a7c42', 5) for sx in (-1, 1)]; [cyl(.022, .16, sx*.06, .82+.09*sx, .10, 'brass', '9a7c42', 14, bev=.005) for sx in (-1, 1)]; spot('clock', 0, 1.40, .15); spot('clockface', 0, 1.78, .27)
with wall('hall', 'E', 10.15, .20):                # telephone table
    drawers(.86, .78, .34, 1, 2, '6b4730', feet=.55); [box(.03, .5, .03, sx*.38, .02, .12, 'wood', '6b4730') for sx in (-1, 1)]
    box(.20, .05, .16, .20, .805, .02, 'plastic', BLACK, .02, 3); box(.16, .05, .10, .20, .85, -.01, 'plastic', BLACK, .02, 3); cyl(.05, .012, .20, .86, .055, 'plastic', 'b8b2a0', 20); tube([(.09,.93,-.01),(.13,.945,-.01),(.27,.945,-.01),(.31,.93,-.01)], .016, 'plastic', BLACK, 10); [ball(.027, .20+s*.105, .925, -.01, 'plastic', BLACK, 12) for s in (-1, 1)]; spot('phone', .2, .9, 0); table_lamp(-.24, .805, 0, 'hall', '6d3a30', P=7); note(9, .02, .805, .06, rot=12)
with wall('hall', 'E', 10.15): mirror(.6, .8, 1.25)
with wall('hall', 'N', 6.78, .02): box(1.0, .10, .03, 0, 1.65, .015, 'wood', DARK, .01); [tube([(x, 1.70, .03), (x, 1.68, .10), (x, 1.73, .13)], .009, 'brass', '9a7c42') for x in (-.4, -.13, .14, .41)]; [cloth(lambda u, v, x=x: (x+(u-.5)*.36*(1.15-.35*v)+.01*np.sin(v*7), .55+v*1.12-.05*abs(2*u-1)**2, .05+.10*np.sin(np.pi*u)**.6*(1-.3*v)+.016*np.sin(u*20+x*9)), 20, 9, .4, 1.1, 'fabric', c, .7) for x, c in ((-.13, '3a3a36'), (.41, '5a4632'))]
with wall('hall', 'N', 6.78, .22): box(.95, .04, .32, 0, .42, 0, 'wood', '6b4730', .012, 2); legs(.93, .32, .42, .045, '6b4730'); hit(.95, .46, .32); [box(.09, .075, .25, x, 0, -.02, 'leather', '2f241d', .03, 3) for x in (-.33, -.21, .08, .20)]
with floor('hall', 7.55, 10.72): lathe([(0,0),(.11,0),(.12,.45),(.13,.46),(.115,.46),(.10,.02),(0,.02)], 0, 0, 0, 'brass', '7a6236', 20); [tube([(dx, .05, 0), (dx*1.6, .78, dz), (dx*1.6, .86, dz), (dx*1.6+.05, .88, dz), (dx*1.6+.07, .82, dz)], .011, 'wood', '3b2718') for dx, dz in ((.04, .03), (-.05, .0))]; hit(.24, .6, .24)
for i, (cell, u, y, w, h) in enumerate(((0,9.6-.9,1.95,.42,.52), (1,7.75,2.45,.40,.50), (14,6.85,3.15,.44,.44), (2,5.9,3.75,.56,.42))):
    K.room = 'hall' if y < 2.6 else 'landing'
    with at(6.27+2.4, 0, u+7.6, 90): picture(cell, w, h, y)
with wall('hall', 'E', 5.55, .24): closetbox(1.0, 2.05, .44, '4a2c1c', 'in the hall cupboard')
with floor('hall', 8.55, 10.45): box(.9, .014, .55, 0, 0, 0, 'fabric', '4a3f2e', .005, skip='b')
pendant(8.55, 8.3, 0, 'hall', 40); pendant(8.7, 2.6, 0, 'hall', 34); switch('hall', 'S', 7.82)
# -- back hall
with wall('back', 'W', .80, .22): box(1.1, .04, .36, 0, .43, 0, 'wood', '7a5a3c', .012, 2); legs(1.08, .36, .43, .05, '7a5a3c'); hit(1.1, .47, .36); [lathe([(0,0),(.052,0),(.05,.05),(.052,.33),(.058,.34),(.045,.34),(.04,.05)], x, 0, z, 'plastic', '3b4a38', 14) for x, z in ((-.35,.0),(-.22,.03),(.12,-.02),(.25,.02))]
with wall('back', 'W', .80): box(1.1, .09, .025, 0, 1.6, .012, 'paint', WHITE, .008); [tube([(x, 1.645, .02), (x, 1.63, .08), (x, 1.68, .10)], .008, 'metal', BLACK) for x in (-.4,-.13,.14,.41)]; cloth(lambda u, v: (-.13+(u-.5)*.42*(1.15-.35*v), .62+v*1.02-.05*abs(2*u-1)**2, .05+.11*np.sin(np.pi*u)**.6+.015*np.sin(u*17)), 20, 9, .4, 1., 'fabric', '59604a', .7)
with floor('back', 6.62, 5.85): bucket(0, 0); K.room = 'back'; tube([(.05,.03,-.02),(-.05,1.42,.16)], .013, 'wood', '9a7a4e'); [tube([(.05,.10,-.02),(.05+np.cos(a)*.05,.05,-.02+np.sin(a)*.05),(.05+np.cos(a)*.08,.015,-.02+np.sin(a)*.08)], .006, 'fabric', 'b9b3a2', 5) for a in np.linspace(0, 6.28, 16)]
with floor('back', 9.42, 5.98): tube([(0,.24,0),(.09,1.5,.13)], .012, 'wood', '9a7a4e'); [tube([(x,.26,0),(x*1.5,.0,.02)], .010, 'wicker', 'a98a50', 5) for x in np.linspace(-.10,.10,14)]; box(.23,.05,.05,0,.22,0,'wood','6d3a30',.012)
with floor('back', 8.75, .55): box(.8, .016, .5, 0, 0, 0, 'fabric', '3d3a33', .005, skip='b')
with wall('back', 'E', 3.05): picture(8, .30, .40, 1.55, '3b2718')
dome(8.0, 3.0, 0, 'back', 26); switch('back', 'S', 9.22)
# -- kitchen
CAB = '8d9a84'; TOP = 'b0a48e'
def counter(w, sink=None):
    hit(w, .92, .62, 0, 0, .31); box(w, .10, .52, 0, 0, .27, 'paint', '3a3833', 0, skip='tbk'); box(w, .77, .57, 0, .10, .285, 'paint', CAB, .004, skip='tbk'); n = max(1, round(w/.5)); g = w/n
    for i in range(n):
        x = -w/2+g*(i+.5); box(g-.02, .13, .02, x, .73, .575, 'paint', CAB, .006); box(g-.02, .58, .02, x, .125, .575, 'paint', CAB, .006); box(g-.14, .46, .010, x, .185, .588, 'paint', CAB, .008); tube([(x-.05,.795,.585),(x-.05,.795,.612),(x+.05,.795,.612),(x+.05,.795,.585)], .005, 'brass', '8f7440', 6); ball(.014, x+(g/2-.05)*(1 if i%2 else -1)*-1, .64, .60, 'brass', '8f7440', 10)
    parts = [(-w/2, w/2)] if sink is None else [(-w/2, sink-.36), (sink+.36, w/2)]
    for a, b in parts: box(b-a, .04, .64, (a+b)/2, .87, .32, 'marble', TOP, .010, 2)
    if sink is not None: box(.72, .04, .64, sink, .87, .32, 'steel', 'b9bbb8', .01, 2, skip='t'); bowl_top(.72, .64, sink, .91, .31, .27, .17, 'steel', 'c4c6c3'); tap(sink, .91, .07, 1.2)
def upper(w, n): 
    with at(0, 1.45, .165): cupboard(w, .78, .33, n, CAB, 'paint', panels=1, y=.0001, feet=0)
with wall('kitchen', 'N', 2.03):  counter(3.92, sink=.37)
with wall('kitchen', 'N', .90): upper(1.5, 3)
with wall('kitchen', 'N', 3.62): upper(.78, 2)
with wall('kitchen', 'W', 1.72): counter(2.05)
with wall('kitchen', 'W', 1.45): upper(1.5, 3)
K.room = 'kitchen'; K.rect([.075, 3.99], [.91, 1.45], [(1.65,3.15,1.05,1.6)], lambda u, v: (u, v, .078), (0,0,1), 'tile', 'cfd0bd'); K.rect([.075, 2.75], [.91, 1.45], [], lambda u, v: (.078, v, u), (1,0,0), 'tile', 'cfd0bd')
with wall('kitchen', 'N', 4.32):                   # cooker
    hit(.62, .93, .64, 0, 0, .32); box(.60, .90, .60, 0, 0, .30, 'ceramic', 'd0cab8', .012, 2); box(.50, .42, .02, 0, .16, .605, 'ceramic', 'd0cab8', .012, 2); box(.36, .22, .008, 0, .27, .616, 'glass2', '14110f', .01); tube([(-.21,.62,.61),(-.21,.62,.645),(.21,.62,.645),(.21,.62,.61)], .009, 'steel', 'c4c6c3'); box(.60, .015, .58, 0, .90, .30, 'metal', '1d1b1a', .004); box(.60, .20, .06, 0, .91, .03, 'ceramic', 'd0cab8', .012, 2); art(15, .30, .12, 0, 1.02, .062)
    for x in (-.24,-.14,.14,.24): cyl(.022, .025, 0, 0, 0, 'plastic', BLACK, 14) if 0 else ball(.022, x, .76, .61, 'plastic', BLACK, 12)
    for x in (-.15,.15):
        for z in (.18,.43): lathe([(.10,0),(.105,.012),(.095,.012),(.09,0)], x, .915, z, 'metal', '2b2826', 20); lathe([(.05,0),(.055,.012),(.045,.012),(.04,0)], x, .915, z, 'metal', '2b2826', 16)
    lathe([(0,0),(.10,0),(.115,.02),(.115,.10),(.105,.13),(.06,.155),(.03,.16),(.03,.17),(.0,.175)], -.15, .93, .18, 'steel', '8a3a32', 24); tube([(-.24,1.04,.18),(-.23,1.16,.18),(-.15,1.20,.18),(-.07,1.16,.18),(-.06,1.04,.18)], .007, 'metal', BLACK); lathe([(0,0),(.11,0),(.125,.12),(.13,.125),(.12,.125),(.105,.01),(0,.01)], .15, .93, .43, 'steel', '9a9b98', 24); tube([(.27,1.04,.43),(.46,1.05,.46)], .010, 'metal', BLACK); spot('stove', 0, .95, .3)
    box(.62, .10, .46, 0, 1.62, .23, 'steel', '9a9b98', .01, 2); box(.30, .98, .26, 0, 1.72, .13, 'steel', '9a9b98', .01)
with wall('kitchen', 'N', 5.18):                   # fridge
    hit(.72, 1.8, .72, 0, 0, .36); box(.70, 1.74, .60, 0, .03, .31, 'ceramic', 'd6cfba', .04, 4); box(.69, .46, .06, 0, 1.29, .64, 'ceramic', 'd6cfba', .028, 4); box(.69, 1.20, .06, 0, .06, .64, 'ceramic', 'd6cfba', .028, 4); [tube([(-.27,y,.66),(-.27,y+.02,.71),(-.27,y+.20,.71),(-.27,y+.22,.66)], .010, 'steel', 'd0d2d0') for y in (1.00, 1.34)]; art(9, .20, .27, .06, 1.08, .672); art(6, .24, .24, .16, 1.52, .672); art(8, .14, .19, -.10, .78, .672); [cyl(.012, .01, 0, 0, 0, 'plastic', '8a2f2a', 10) for _ in ()]; spot('fridge', 0, 1.2, .67); spot('note', .06, 1.08, .68)
with floor('kitchen', 3.05, 2.75):                 # island
    box(1.9, .78, .66, 0, .08, 0, 'paint', CAB, .006, skip='b'); box(1.8, .08, .56, 0, 0, 0, 'paint', '3a3833', 0, skip='tb'); box(2.06, .045, .86, 0, .86, 0, 'wood', '9a6f45', .014, 2); hit(2.04, .92, .84)
    for sz in (-1, 1): [box(.56, .62, .012, x, .16, sz*.334, 'paint', CAB, .009) for x in (-.62, 0, .62)]
    box(.34, .022, .24, -.55, .905, .05, 'wood', 'b08a58', .008, 2); lathe([(0,0),(.09,0),(.15,.07),(.155,.075),(.14,.075),(.085,.012),(0,.012)], .45, .905, 0, 'ceramic', '6d8088', 26); [ball(.036, .45+np.cos(a)*.06, .955, np.sin(a)*.06, 'ceramic', c, 14) for a, c in ((0,'8a2f22'),(2,'8f7a2a'),(4,'8a2f22'))]; box(.02, .012, .20, -.52, .927, .06, 'steel', 'c4c6c3', .003); box(.022, .018, .10, -.52, .925, .20, 'wood', BLACK, .006); note(11, .02, .905, .10, .30, .22, 14)
for x in (2.5, 3.55):
    with floor('kitchen', x, 3.52, 185 if x < 3 else 172): box(.34, .04, .34, 0, .62, 0, 'wood', '7a5236', .018, 3); hit(.36,.66,.36); [tube([(sx*.13,.62,sz*.13),(sx*.18,0,sz*.18)], .015, 'wood', '7a5236') for sx in (-1,1) for sz in (-1,1)]; [box(.30,.016,.016,0,.22,sz*.165,'wood','7a5236',.004) for sz in (-1,1)]
with wall('kitchen', 'S', 1.9, .15): shelf(1.9, 1.95, .30, 5, '7a5236', None); K.room = 'kitchen'; [fill_shelf(k, 1.8, .33, .25, .06+(1.95-.06-.025)*i/5+.025) for i, k in enumerate(('boxes','cans','jars','cans','jars'))]; spot('pantry', 0, 1.1, .1)
with wall('kitchen', 'W', 4.75, .24): box(.62, .012, .42, 0, 0, 0, 'fabric', '5a4a3a', .005, skip='b'); [(lambda x: (K.at(x, .012, 0).__enter__(), cat_bowl()))(x) for x in ()]
for x, z in ((.33, 4.62), (.33, 4.90)):
    with floor('kitchen', x, z): 
        with at(y=.012, k=1.35): cat_bowl()
K.room = 'kitchen'
with floor('kitchen', .33, 4.62): spot('bowl', 0, .05, 0)
with floor('kitchen', 6.86, 3.2): lathe([(0,0),(.16,0),(.17,.52),(.175,.54),(.165,.58),(.09,.66),(0,.67)], 0, 0, 0, 'steel', '8d9088', 26); hit(.36,.7,.36)
with wall('kitchen', 'N', 1.35): [lathe([(0,0),(.10,.0),(.125,.014),(.10,.006),(0,.006)], -.22+i*.035, 1.03, .30, 'ceramic', 'd6cfba', 20) if 0 else None for i in range(5)]; box(.42, .02, .30, 0, .91, .30, 'steel', 'a9a79c', .006)
for i in range(5):
    with wall('kitchen', 'N', 1.20+i*.06):
        with at(0, .935, .30, 90, tilt=78): lathe([(0,0),(.07,0),(.115,.014),(.118,.018),(.07,.008),(0,.008)], 0, 0, -.115, 'ceramic', 'cfc8b0', 22)
with wall('kitchen', 'W', 1.0): box(.26,.20,.18,0,.91,.24,'steel','a9a79c',.03,3); box(.30,.36,.36,.75,.91,.26,'wood','9a6f45',.01); [jar(-.55+i*.14,.91,.16,1.25) for i in range(3)]
with wall('kitchen', 'E', 3.75): picture(13, .34, .46, 1.55, '3b2718')
pendant(3.05, 2.75, 0, 'kitchen', 34, r=.21, drop=.70); pendant(5.75, 4.55, 0, 'kitchen', 18, r=.17, drop=.70); switch('kitchen', 'E', 2.72)
# -- living room
with floor('living', 2.35, 8.1, 90): flatrug(3.0, 2.3, 'rugred')
with wall('living', 'W', 8.1): altar(1.75, 1); spot('altar', 0, 1.05, .30)

with floor('living', 3.62, 8.1, -90): sofa(); cushion(-.62, .47, .02, 14, '8a7a4e'); cushion(.66, .47, .0, -12, '3f4a44'); cloth(lambda u, v: (.35+u*.55, .87+.02*np.sin(u*12)-(.02+abs(v-.45)*.9*(1.0 if v > .45 else .9)) + .0, -.42+.0+(v-.45)*.42*(1 if v > .45 else .35)), 14, 16, .55, 1., 'fabric', '8f8a7a') if 0 else None
with floor('living', 2.25, 8.1, 90): table(1.15, .58, .42, '5e3a24', turned=1); box(.24,.03,.17,.2,.42,.05,'leather','6b2a25',.006); box(.22,.025,.16,.21,.45,.04,'leather','2f4a3c',.006); lathe([(0,0),(.05,0),(.055,.004),(.038,.05),(.042,.075),(.037,.075),(.03,.01),(0,.01)],-.3,.42,.1,'ceramic','d6cfba',20); art(11, .30,.40,-.05,.424,-.08,(0,1,0),(1,0,0),(0,0,-1))
with floor('living', 2.3, 9.6, 140): sofa(.92, 1, '5b5a44', .86); cushion(0,.47,.02,5,'7a3a32')
with floor('living', 1.45, 6.55, 45): sofa(.92, 1, '5b5a44', .86)
with floor('living', 3.05, 10.6): plant(1.25, n=20)
with wall('living', 'N', 2.35, .16): shelf(2.2, 2.15, .30, 6, '54351f'); spot('books', 0, 1.3, .1)
with floor('living', 7.4, 4.62, -45): cupboard(.8, .55, .45, 2, '54351f', panels=1); box(.62,.48,.42,0,.58,0,'wood','4a2f1e',.02,3); box(.44,.34,.02,-.06,.65,.21,'plastic','15130f',.03,3); box(.42,.32,.03,-.06,.66,.205,'glass2','1c211e',.06,4,puff=.012); [ball(.018,.24,.9-i*.07,.215,'plastic','8a8270',12) for i in range(2)]; [tube([(0,1.07,0),(s*.22,1.42,-.05)], .003,'steel','a9a79c',5) for s in (-1,1)]; spot('tv', 0, .8, .2)
with wall('living', 'E', 7.35):                    # upright piano
    c = '2c1a12'; hit(1.42, 1.2, .62, 0, 0, .31); box(1.42, 1.16, .34, 0, 0, .17, 'wood', c, .012, 2); box(1.42, .16, .30, 0, .60, .46, 'wood', c, .012, 2); box(1.28, .02, .15, 0, .752, .52, 'plastic', 'd8d0b8', .003); [box(.05,.60,.08,sx*.66,0,.56,'wood',c,.01) for sx in (-1,1)]; box(1.46,.03,.38,0,1.16,.18,'wood',c,.012,2); box(.80,.30,.02,0,.86,.36,'wood',c,.01); box(.5,.24,.004,0,.90,.373,'card','cfc6aa',.001)
    k = 52; [box(.011, .014, .09, -.63+1.26*(i+1)/k, .77, .49, 'plastic', BLACK, .002, dens=.4) for i in range(k-1) if (i % 7) in (0,1,3,4,5)]; table_lamp(-.5, 1.19, .17, 'living', '6d3a30', on=0); [box(w_,h_,.02,x,1.19,.2,'wood',DARK,.006) or art(cl, w_-.03, h_-.03, x, 1.19+h_/2, .212) for x, w_, h_, cl in ((.1,.13,.18,1),(.32,.18,.14,2))]; spot('piano', 0, .8, .5)
with wall('living', 'E', 7.35, .92): box(.62,.05,.32,0,.45,0,'leather','3a2a22',.02,2,puff=.01); legs(.60,.30,.45,.045,'2c1a12'); hit(.62,.5,.32)
with floor('living', 6.6, 10.4): cyl(.13,.025,0,0,0,'brass','7a6236',22,bev=.008); tube([(0,.02,0),(0,1.42,0)],.011,'brass','7a6236'); lampshade(0,1.36,0,.11,.21,.24); LAMPS['living'] = [[7.2,1.50,18.0,30]]
with floor('living', -.2, 9.4): table(.42,.42,.55,'5e3a24',turned=1,apron=.05); table_lamp(0,.55,0,'living','4a5a50',P=15)
with wall('living', 'N', 4.15): picture(3, .30, .38, 1.55)
with wall('living', 'W', 6.72): picture(13, .34, .44, 1.60)
switch('living', 'E', 9.05); pendant(6.0, 6.3, 0, 'living', 30, drop=.5)
# -- dining room
with floor('dining', 12.9, 8.85): flatrug(3.4, 2.3, 'rugblue')
with floor('dining', 12.9, 8.85):
    table(2.3, 1.02, .76, '5a3622', t=.04, turned=1); drape(2.34, 1.06, .764, .46, 'b8b19c', flare=.035, fold=.014); hide('under', 'under the dining table', (0, .36, .62), (0, 0, .98), (0, .55, .56)); [lathe([(0,0),(.045,0),(.03,.02),(.012,.05),(.018,.13),(.012,.20),(.028,.22),(.014,.225),(.012,.27),(0,.27)], x, .76, 0, 'brass', '9a7c42', 16) or cyl(.011,h,x,1.03,0,'ceramic','d6ceb6',10) for x, h in ((-.26,.17),(.26,.11))]; lathe([(0,0),(.08,0),(.16,.06),(.165,.065),(.15,.065),(.07,.012),(0,.012)],0,.76,0,'ceramic','7d8a90',28)
    for x, z in ((-.72,-.30),(0,-.30),(.72,-.30),(-.72,.30),(0,.30),(.72,.30)): lathe([(0,0),(.07,0),(.13,.014),(.133,.018),(.08,.007),(0,.007)],x,.76,z,'ceramic','d6cfba',26); [box(.012,.004,.17,x+s*.17,.76,z,'steel','c4c6c3',.001,dens=.5) for s in (-1,1)]
for x, z, r in ((12.18,8.05,0),(12.9,8.02,3),(13.62,8.05,-2),(12.18,9.65,180),(16.2,10.2,205),(13.62,9.65,181)):
    with floor('dining', x, z, r): chair()
for x, r in ((11.35,90),(14.45,-90)):
    with floor('dining', x, 8.85, r): chair()
with wall('dining', 'N', 12.0, .24): drawers(1.7, .88, .46, 3, 3, '5a3622'); table_lamp(-.6,.905,0,'dining','6d7a80',P=6); lathe([(0,0),(.09,0),(.15,.10),(.12,.16),(.06,.18),(.02,.20),(0,.21)],.1,.905,0,'ceramic','c9c2ae',26); [cyl(.03,.24,.5+i*.09,.905,0,'glass2',c,14,r2=.028,bev=.02) or cyl(.012,.08,.5+i*.09,1.14,0,'glass2',c,10) for i, c in enumerate(('2f4a2e','4a2a1c'))]
with wall('dining', 'N', 12.0): picture(4, .95, .62, 1.72, '6b4a22')
with wall('dining', 'E', 7.15, .20): cupboard(1.0, .88, .40, 2, '5a3622', panels=1); 
with wall('dining', 'E', 7.15, .17): K.room='dining'; [box(.03,1.1,.30,sx*.485,.90,0,'wood','5a3622',.006) for sx in (-1,1)]; box(.96,1.1,.012,0,.90,-.14,'wood','4a2c1c',0); [box(.95,.02,.28,0,y,0,'wood','5a3622',.004) for y in (1.22,1.54)]; box(1.08,.06,.36,0,2.0,0,'wood','5a3622',.02,3)
for i in range(4):
    for y in (.905,1.24,1.56):
        with wall('dining', 'E', 6.80+i*.235, .08):
            with at(0,y,0,tilt=74): lathe([(0,0),(.06,0),(.105,.012),(.108,.016),(.065,.006),(0,.006)],0,0,-.105,'ceramic','c9d0cc' if i%2 else 'd6cfba',22)
with wall('dining', 'W', 7.15): picture(1, .5, .62, 1.62, '6b4a22')
with wall('dining', 'W', 10.35, .28): plant(1.15, '4a5a50')
chandelier(12.9, 8.85, 0, 'dining', 58); switch('dining', 'W', 9.62)
# -- downstairs toilet
with wall('wc', 'E', 5.55, .03): toilet()
with wall('wc', 'N', 11.25): basin(); mirror(.44, .56, 1.42, 'c4beae', 'paint'); spot('mirror', 0, 1.7, .02)
with wall('wc', 'E', 5.02): tube([(-.07,.72,.02),(-.07,.72,.08),(.07,.72,.08)], .006, 'steel', 'c4c6c3'); 
with wall('wc', 'E', 5.02, .08): 
    with at(-.05,.72,0,0,0,-90): cyl(.052,.10,0,0,0,'paper','d6d0c0',18)
with wall('wc', 'S', 10.9): radiator(.75); picture(13,.24,.32,1.78,'8a8270')
with floor('wc', 11.0, 5.0): box(.95,.014,.6,0,0,0,'fabric','5a6d68',.006,skip='b')
with wall('wc', 'W', 6.0, .16): basket(0,0,0,.15,.40)
dome(11.0, 5.0, 0, 'wc', 18, .13); switch('wc', 'W', 5.24)
# -- study
with floor('study', 14.1, 5.0): flatrug(2.2, 1.6, 'rugred', '9a8a7a')
with wall('study', 'E', 5.0, .42):
    c = '4a2c1c'; box(1.6,.04,.78,0,.73,0,'wood',c,.012,2); hit(1.6,.77,.78); box(1.0,.004,.5,0,.77,.05,'leather','2f3f34',.002)
    for sx in (-1,1):
        with at(sx*.56,0,0): box(.42,.66,.70,0,.07,0,'wood',c,.005); [box(.37,.19,.02,0,.10+j*.21,.355,'wood',c,.007) or ball(.013,0,.195+j*.21,.375,'brass','8f7440',10) for j in range(3)]; box(.38,.07,.66,0,0,0,'wood','2c1a10',0)
    box(.34,.09,.30,.02,.775,.04,'metal','2b2f2c',.03,3); box(.32,.05,.14,.02,.83,-.05,'metal','2b2f2c',.02,3); tube([(-.20,.90,-.06),(.24,.90,-.06)],.017,'metal',BLACK); box(.22,.20,.003,.02,.90,-.075,'paper','d6d0c0',0); [cyl(.007,.012,-.09+j*.022+.006*i,.845-i*.012,.09+i*.024,'plastic','c9c2ae',8,dens=.3) for i in range(4) for j in range(10)]
    table_lamp(-.62,.77,-.15,'study','3f5a44',P=12); books(.30,.24,.18,.60,.77,-.20); hide('under', 'under the desk', (0, .58, .30), (0, 0, .82), (0, .6, .36)); note(9,-.33,.775,.12,.16,.22,-14); note(11,.40,.774,.18,.2,.26,9); spot('desk', 0, .85, .1)
with floor('study', 14.1, 4.3, 140): chair('4a2c1c', '3a2a22')
with wall('study', 'N', 14.35, .16): shelf(2.9, 2.3, .30, 6, '4a2c1c')
with wall('study', 'W', 5.9, .16): shelf(1.6, 2.3, .30, 6, '4a2c1c')
with wall('study', 'S', 15.55, .26): drawers(.46,1.3,.55,4,1,'5a625a','steel','steel',feet=.02,top=0)
with wall('study', 'S', 13.1, .30): lathe([(0,0),(.16,0),(.15,.03),(.03,.06),(.025,.62),(.05,.66),(0,.66)],0,0,0,'wood','4a2c1c',18); ball(.18,0,.86,0,'globe','ffffff',28); tube([(.19*np.cos(a),.86+.19*np.sin(a),0) for a in np.linspace(-1.57,1.57,14)],.007,'brass','9a7c42'); hit(.36,1.0,.36)
with wall('study', 'S', 13.1): picture(12,.6,.45,1.65)
dome(13.7, 6.0, 0, 'study', 32); switch('study', 'S', 14.92)
# -- laundry
def washer(x, drum):
    with at(x): hit(.62,.9,.62,0,0,.33); box(.60,.86,.58,0,.02,.31,'ceramic','cfcbbd',.014,2); lathe_at(0,.44,.605,drum); art(15,.30,.10,.10,.80,.603); box(.14,.07,.01,-.20,.765,.602,'plastic','b8b2a0',.004); ball(.022,.26,.80,.61,'plastic','8a8270',12)
def lathe_at(x,y,z,col):
    with at(x,y,z,tilt=90): lathe([(.21,-.02),(.215,.01),(.20,.03),(.165,.03),(.155,.015)],0,0,0,'steel','b9bbb8',32); lathe([(.155,.015),(.12,.0),(.06,-.03),(0,-.035)],0,0,0,'glass2',col,28)
with wall('laundry', 'N', 10.35): washer(0,'1a1f20'); washer(.64,'241c18'); box(1.4,.03,.62,.32,.89,.32,'wood','9a6f45',.008,2); spot('washer', 0, .5, .6); spot('dryer', .64, .5, .6)
with wall('laundry', 'N', 12.05): counter_w = 1.0; hit(.8,.9,.55,0,0,.28); box(.72,.84,.48,0,.0,.26,'ceramic','cfcbbd',.02,2,skip='t'); bowl_top(.76,.54,0,.86,.28,.27,.28); box(.76,.05,.54,0,.81,.28,'ceramic','cfcbbd',.02,2,skip='t'); tap(0,.86,.05,1.2)
with wall('laundry', 'N', 10.35, .15): box(1.3,.03,.26,.30,1.55,0,'wood','9a6f45',.006); K.room='laundry'; [box(.12,.2+.04*(i%3),.08,-.25+i*.16,1.58,0,'card',c,.006) for i, c in enumerate(('3a5a7a','a85a2a','d0c8a8','4a6a4a'))]; [cyl(.045,.22,.50+i*.12,1.58,0,'plastic',c,16,bev=.03) for i, c in enumerate(('b8c4c8','6a8aa0','b0a060'))]
with floor('laundry', 10.45, 2.95, 90): 
    with at(0,.86,0): old=K.M; box(.36,.035,1.25,0,0,0,'fabric','8a94a0',.016,3); hit(.36,.12,1.25)
    [tube([(sx*.16,0,s*.42),(-sx*.05,.85,-s*.30)],.010,'steel','a9a79c') for sx in (-1,1) for s in (1,)]; [tube([(sx*.16,0,-.42),(-sx*.05,.85,.30)],.010,'steel','a9a79c') for sx in (-1,1)]; box(.10,.03,.20,0,.895,.35,'steel','b9bbb8',.012,2); box(.09,.05,.17,0,.925,.34,'plastic','6a3a32',.02,3); hit(.36,.8,.9)
basket_c = [('b9b3a2','8fa3a0','6b3b38'),('c9c2b0','4a4a55','a98f86')]
K.room='laundry'; basket(12.25, 0, .42, .20, .36, '9a7a4e', basket_c[0]); basket(13.86, 0, 1.45, .22, .40, '8a6a40', basket_c[1]); spot_ = K.room
with floor('laundry', 11.45, .42): spot('basket', 0, .4, 0)
K.room='laundry'; tube([(10.67,2.12,3.7),(12.4,2.08,3.7),(14.13,2.12,3.7)],.004,'plastic','c9c2b0',5)
for x, w_, L_, c in ((11.35,1.15,1.45,'c8c4b8'),(13.62,.86,1.3,'b7b9b2')): cloth(lambda u, v: (x+(u-.5)*w_*(1-.05*(1-v)), 2.09-(1-v)*L_-.02*np.sin(np.pi*u), 3.7+.012*np.sin(u*16+x)*(1-v)+.03*np.sin(u*5+x*3)*(1-v)), 26, 10, w_, L_, 'fabric', c, two=1, face=(0,0,1)); [box(.02,.06,.012,x+s_*w_*.42,2.06,3.7,'wood','b08a58',.003) for s_ in (-1,1)]
dome(11.6, 2.6, 0, 'laundry', 28); switch('laundry', 'W', 2.46)
# -- storage room
with wall('storage', 'N', 14.4, .22): shelf(2.5,2.0,.40,4,'7a6a50',None,back=0); K.room='storage'; [fill_shelf(k,2.4,.42,.36,.06+(2.0-.06-.025)*i/4+.025) for i,k in enumerate(('boxes','cans','cans','boxes'))]; spot('cans', 0, 1.1, .1)
with wall('storage', 'E', 2.0, .22): shelf(2.2,2.0,.40,4,'7a6a50',None,back=0); K.room='storage'; [fill_shelf(k,2.1,.42,.36,.06+(2.0-.06-.025)*i/4+.025) for i,k in enumerate(('cans','boxes','jars','boxes'))]
with wall('storage', 'W', 4.6, .28):
    for x, r in ((-.45,4),(0,-6),(.42,3)):
        with at(x,0,0,r,-9): box(.40,.62,.17,0,0,0,'card','8a6a4a',.05,3,puff=.03); art(10,.30,.38,0,.32,.119)
    hit(1.3,.6,.3); spot('catfood', 0, .5, .1)
with wall('storage', 'S', 13.65, .10): 
    with at(0,0,0,0,-7): [box(.035,2.1,.06,sx*.2,0,.15,'wood','8f7347',.004) for sx in (-1,1)]; [box(.38,.03,.05,0,.25+i*.3,.15,'wood','8f7347',.004) for i in range(6)]
    hit(.5,2,.3,0,0,.12)
with floor('storage', 13.5, .6, 12): carton(.5,.42,.4); hit(.5,.42,.4)
dome(14.4, 3.2, 0, 'storage', 18, .10); switch('storage', 'W', 3.28)
# -- under the stairs
with floor('closet', 6.52, 6.55): carton(.42,.32,.40); hit(.42,.3,.4); K.room='closet'
with floor('closet', 7.02, 6.62): lathe([(0,0),(.15,0),(.155,.24),(.12,.30),(0,.32)],0,0,0,'metal','5a2f2a',20); tube([(0,.28,.05),(-.05,.45,.0),(-.12,.50,-.25),(-.10,.30,-.45),(-.05,.05,-.62)],.018,'plastic',BLACK); hit(.3,.35,.3)
with floor('closet', 6.45, 5.25, 20): carton(.26,.22,.24)
# ===== upstairs =====
with floor('landing', 8.55, 6.6): flatrug(1.05, 6.4, 'runner')
with wall('landing', 'E', 6.6, .19): table(.95,.32,.78,'5e3a24',turned=1); vase(.02,.78,0,1.1,'6d3a30'); table_lamp(-.32,.78,0,'landing','4a5a50',P=6); [tube([(.02,1.05,0),(.02+np.cos(a)*.05,1.3,np.sin(a)*.05),(.02+np.cos(a)*.14,1.42+.05*(i%3),np.sin(a)*.10)],.003,'wood','4a4030',5) or ball(.022,.02+np.cos(a)*.14,1.43+.05*(i%3),np.sin(a)*.10,'fabric','4a2a26',8,(1,.7,1)) for i,a in enumerate(np.linspace(0,5.4,7))]; spot('vase', 0, 1, 0)
with wall('landing', 'E', 6.6): picture(14, .5, .5, 1.95, '6b4a22')
with wall('landing', 'E', 9.6): picture(1, .42, .54, 1.62)
with wall('landing', 'E', 4.05): picture(12, .5, .38, 1.6)
with wall('landing', 'N', 7.3): picture(3, .72, .5, 1.6, '6b4a22')
with floor('landing', 9.35, 10.5, 205): chair('5e3a24', '5a2a26')
with floor('landing', 10.2, 10.62): plant(1.0)
pendant(8.55, 7.4, UP, 'landing', 34, drop=.55); pendant(8.55, 2.4, UP, 'landing', 28, drop=.55); switch('landing', 'E', 5.60)
# -- your room
with floor('sitter', 1.12, 3.35, 90): bed(1.05, 2.0, '6f7d72', two=0, side=-1); spot('bed', 0, .6, 0)
with wall('sitter', 'W', 2.45, .22): drawers(.44,.56,.38,2,1,'7a5236'); table_lamp(0,.585,-.03,'sitter','7a6a50',P=12); spot('bedside', 0, .7, 0)
with wall('sitter', 'N', 4.95, .30): table(1.15,.55,.74,'7a5236'); note(9,-.15,.74,.05,.16,.22,8); box(.22,.035,.16,.32,.74,-.05,'leather','2c2c30',.006); cyl(.04,.10,-.42,.74,-.10,'ceramic','8a5a3a',16); [tube([(-.42,.80,-.10),(-.42+dx,.93,-.10+dz)],.004,'wood',c,6) for dx,dz,c in ((.03,.01,'8a2f22'),(-.02,.02,'3a5a7a'),(.01,-.03,'8f7a2a'))]
with floor('sitter', 4.9, 1.05, 170): chair('7a5236', '6f7d72')
with wall('sitter', 'S', 3.45, .31): wardrobe(1.35, 2.05, .58, '7a5236'); spot('wardrobe', 0, 1.1, .3)
with wall('sitter', 'E', 1.72, .24): drawers(.95,.86,.42,4,1,'7a5236'); box(.20,.26,.02,-.2,.885,0,'wood',DARK,.006); art(3,.16,.22,-.2,1.015,.012)
with floor('sitter', 3.2, 3.4): flatrug(1.9, 1.3, 'rugblue')
with floor('sitter', 2.5, 1.75, 24): box(.62,.20,.42,0,0,0,'leather','5a3a24',.03,3); hit(.55,.2,.4); [box(.03,.205,.425,x,0,0,'leather','3a2418',.004) for x in (-.18,.18)]; tube([(-.07,.10,.21),(-.06,.10,.245),(.06,.10,.245),(.07,.10,.21)],.008,'leather','3a2418'); spot('suitcase', 0, .2, 0)
with wall('sitter', 'E', 1.72): picture(13,.40,.52,1.6)

dome(3.1, 3.0, UP, 'sitter', 27); switch('sitter', 'S', 4.38)
# -- owner's bedroom
with floor('master', 1.18, 8.2, 90): bed(1.7, 2.1, None, wood='4a2c1c', high=1.30, side=-1, net='d8d3c4'); spot('bed', 0, .6, 0)
for z, on in ((7.02,1),(9.38,0)):
    with wall('master', 'W', z, .22): drawers(.48,.58,.40,2,1,'4a2c1c'); table_lamp(0,.605,0,'master','6d7a80',on,P=13)
with wall('master', 'W', 8.2): picture(2,.85,.62,1.95,'6b4a22')
with floor('master', 3.3, 8.2): flatrug(2.4, 1.7,'banig')
with wall('master', 'N', 3.75, .26): drawers(1.3,.80,.46,3,2,'4a2c1c'); [box(.04,.85,.04,sx*.42,.825,-.15,'wood','4a2c1c',.01) for sx in (-1,1)]; [cyl(.022,.10+.03*i,.35+.07*i,.825,.05-.04*(i%2),'glass2',c,14,bev=.012) for i,c in enumerate(('6a4a5a','8a7a3a','3a5a5a'))]; box(.26,.09,.17,-.35,.825,.03,'wood','6b3a24',.012,2); spot('dresser', 0, .9, 0)
with wall('master', 'N', 3.75, .10): mirror(.78,.72,.90,'4a2c1c')
with wall('master', 'E', 7.4, .32): wardrobe(1.8,2.15,.60,'4a2c1c'); spot('wardrobe', 0, 1.1, .3)
with floor('master', 4.95, 5.95, -40): sofa(.86,1,'46536a',.82)
with floor('master', 3.1, 10.35, 195): chair('4a2c1c','46536a')
with wall('master', 'S', 3.75): picture(4,.40,.34,1.6)
pendant(4.2, 7.6, UP, 'master', 62, drop=.45); switch('master', 'E', 9.42)
# -- bathroom
def tub():                                         # clawfoot bath with a curtain round it
    hit(1.75,.62,.80); old=K.M; m=np.eye(4); m[0,0]=1.0; K.M=old@m; n=44; th=np.linspace(0,2*np.pi,n+1); sq=lambda a,b,e:(a*np.sign(np.cos(th))*abs(np.cos(th))**e, b*np.sign(np.sin(th))*abs(np.sin(th))**e)
    outer=[(.55,.22,.16),(.68,.29,.22),(.78,.34,.36),(.82,.355,.55),(.86,.385,.60),(.865,.39,.615),(.85,.375,.62),(.80,.335,.595),(.76,.31,.45),(.66,.25,.24),(.4,.14,.215),(.001,.001,.21)]
    P=np.array([[(x,h,z) for x,z in zip(*sq(a,b,.72))] for a,b,h in outer]); N=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); 
    for a,b,s in ((0,6,1),(5,12,-1)):
        q=P[a:b+1]; nn=np.cross(np.gradient(q,axis=0),np.gradient(q,axis=1)); c=q-np.array([0,.45,0]); nn*=np.sign((nn*c).sum(-1).mean())*s; nn[-1]=nn[-2] if b==12 else nn[-1]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q[:,0],axis=0),axis=1))]); K.patch(q,unit(nn),np.stack(np.broadcast_arrays(np.linspace(0,3.9,n+1)[None],L[:,None]),-1),tris(len(q),n+1),'ceramic','d9d5c9')
    K.M=old; [tube([(sx*.60,.20,sz*.26),(sx*.68,.12,sz*.33),(sx*.66,.05,sz*.32),(sx*.70,.015,sz*.35)],.026,'brass','7a6236',8,taper=[1,1.1,.7,1.1]) for sx in (-1,1) for sz in (-1,1)]; tube([(-.92,.0,0),(-.92,.72,0),(-.90,.78,0),(-.78,.78,0),(-.76,.70,0)],.013,'steel','c4c6c3'); [ball(.024,-.92,.70,s*.07,'steel','c4c6c3',12) for s in (-1,1)]; spot('tub', 0, .5, 0)
    ring=[(.92*np.cos(a),1.98,.46*np.sin(a)+.0) for a in np.linspace(0,2*np.pi,30)]; tube(ring,.009,'steel','c4c6c3',6); [tube([(sx*.5,1.98,.40*0+.40),(sx*.5,2.7,.40)],.004,'steel','c4c6c3',5) for sx in (-1,1)]
    def curtain(u,v): a=.10+u*1.55; r=1+.035*np.sin(u*58)*(1-.4*v); return (.92*np.cos(a)*r,.28+1.68*v,.46*np.sin(a)*r)
    cloth(curtain,90,8,1.8,1.7,'fabric','b9bdb0',face=(.5,0,1),two=1); hide('curtain', 'behind the shower curtain', (.30, 1.45, .52), (.25, 0, .85), (.2, 1.1, .45), spread=55)
with floor('bath', 7.25, .55): tub()
with wall('bath', 'E', 1.05, .03): toilet()
with wall('bath', 'W', 1.78): basin(.60); mirror(.50,.66,1.38,'c4beae','paint'); spot('mirror', 0, 1.7, .02)
with wall('bath', 'S', 6.95): tube([(-.3,1.3,.02),(-.3,1.3,.08),(.3,1.3,.08),(.3,1.3,.02)],.009,'steel','c4c6c3'); cloth(lambda u,v:(-.02+(u-.5)*.46,.72+.60*v,.095+.008*np.sin(u*15)),14,6,.46,.6,'fabric','a98f86'); radiator(.8,.5) if 0 else None
with floor('bath', 7.35, 1.35): box(.9,.016,.55,0,0,0,'fabric','7a8a80',.007,skip='b')
with wall('bath', 'E', 2.1, .16): basket(0,0,0,.17,.46,'9a7a4e',('b9b3a2','a98f86'))
dome(7.8, 2.9, UP, 'bath', 24, .13); switch('bath', 'S', 8.92)
# -- locked room: bare for now; day 6 opens it
K.room='locked'; dome(22.8,3.1,UP,'locked',12,.10)
# -- sewing room
def mannequin(col, k=1):
    lathe([(0,0),(.17,0),(.165,.025),(.03,.05),(.02,.08),(.02,.80)],0,0,0,'wood','3b2718',18); old=K.M; m=np.eye(4); m[2,2]=.68; K.M=old@m; lathe([(0,.78),(.10,.785),(.165,.84),(.178,.92),(.165,1.02),(.128,1.12),(.140,1.22),(.172,1.33),(.178,1.40),(.150,1.47),(.075,1.52),(.052,1.55),(.050,1.61),(.0,1.63)],0,0,0,'fabric',col,28); K.M=old; ball(.02,0,1.65,0,'wood','3b2718',10); hit(.36,1.65,.3)
with floor('sewing', 10.6, 6.3, 40): mannequin('9a8a72')
with floor('sewing', 12.1, 5.95, 12): mannequin('6d3a36'); lathe([(.20,.86),(.26,.62),(.33,.30),(.345,.24)],0,0,0,'fabric','4a3a44',30) if 1 else None
def rocker():
    c='4a2c1c'; box(.50,.03,.46,0,.40,0,'wood',c,.012,2); [tube([(sx*.22,.06+.10*((z)/.42)**2,z) for z in np.linspace(-.48,.44,12)],.016,'wood',c) for sx in (-1,1)]; [tube([(sx*.21,.09,sz),(sx*.21,.41,sz*.95)],.015,'wood',c) for sx in (-1,1) for sz in (-.2,.19)]
    [tube([(sx*.22,.41,-.21),(sx*.23,.85,-.29),(sx*.22,1.16,-.36)],.017,'wood',c) for sx in (-1,1)]; box(.50,.12,.025,0,1.06,-.345,'wood',c,.02,2); [tube([(x,.42,-.21),(x,.80,-.285),(x,1.08,-.345)],.008,'wood',c,6) for x in np.linspace(-.15,.15,5)]; [tube([(sx*.24,.66,-.26),(sx*.25,.66,.18)],.017,'wood',c) or tube([(sx*.24,.41,.16),(sx*.25,.66,.16)],.012,'wood',c) for sx in (-1,1)]; box(.42,.05,.40,0,.43,0,'fabric','6d3a36',.024,2,puff=.015); hit(.54,1.1,.7)
with floor('sewing', 14.6, 5.05, 62): rocker(); spot('rocker', 0, .8, 0)
with wall('sewing', 'N', 12.6, .30):               # sewing machine table
    table(1.2,.52,.74,'6b4730'); c=BLACK; box(.42,.045,.18,0,.74,0,'metal',c,.012,2); box(.09,.24,.10,.15,.78,0,'metal',c,.03,3); box(.34,.09,.09,.0,.96,0,'metal',c,.03,3); box(.07,.16,.08,-.14,.84,0,'metal',c,.02,3); tube([(-.14,.86,0),(-.14,.785,0)],.004,'steel','c4c6c3',6); cyl(.012,.05,.05,1.05,0,'fabric','8a2f2a',10)
    with at(.215,.93,0,90,90): lathe([(.045,0),(.06,.0),(.06,.018),(.045,.018)],0,0,0,'steel','c4c6c3',22)
    cloth(lambda u,v:(-.42+u*.52,.745+.012*np.sin(u*9+v*4)+.012-(0 if v>.35 else (.35-v)*1.0),.02+.24*min(v,1)*0+.25*(1-max(v,.35))),18,14,.55,.6,'fabric','7a8a90'); spot('sewing', 0, .9, 0)
with floor('sewing', 12.55, 4.75, 178): chair('6b4730','6d3a36')
with wall('sewing', 'N', 14.6, .17): shelf(1.5,2.0,.32,5,'8a6a48','towels')
with wall('sewing', 'N', 10.9, .16): shelf(1.1,1.2,.30,3,'8a6a48','boxes')
with wall('sewing', 'S', 13.6, .15): hit(1.3,1.2,.3); [cyl(.055,1.25+.1*(i%3),-.55+i*.14,0,0,'fabric',c,16,bev=.004) for i,c in enumerate(('7a3a36','4a5a50','b0a080','3f4a66','8a7a5a','5a4a5a','a07a6a','6d7a60'))]
with floor('sewing', 13.6, 4.95): flatrug(1.8,1.2,'rugblue','a89a8a')
with wall('sewing', 'W', 6.0): picture(0,.36,.46,1.6)
dome(12.9, 6.2, UP, 'sewing', 34); switch('sewing', 'W', 4.38)
# -- child's room
with wall('child', 'N', 14.75, 1.02): bed(.95,1.9,'8a5a4a',wood='c9c2ae',two=0,high=1.0,side=-1); spot('bed', 0, .6, 0); ball(.10,.12,.66,-.42,'fabric','6b4a2e',16,(1,1.15,.8)); ball(.075,.12,.82,-.42,'fabric','6b4a2e',16); [ball(.027,.12+s*.06,.89,-.42,'fabric','6b4a2e',10) for s in (-1,1)]; [ball(.036,.12+s*.10,.60+.02*s,-.33,'fabric','6b4a2e',10,(1,1,1.8)) for s in (-1,1)]; [ball(.009,.12+s*.028,.835,-.351,'plastic','0c0a09',8) for s in (-1,1)]
with wall('child', 'N', 13.85, .20): drawers(.42,.50,.36,2,1,'c9c2ae','paint'); table_lamp(0,.525,0,'child','8a5a4a',P=10)
with floor('child', 12.7, 8.7): flatrug(2.4,1.7,'rugblue','c0a080')
with floor('child', 11.0, 9.9, 125):               # rocking horse
    c='a88a5a'; [tube([(sx*.17,.03+.22*(z/.55)**2,z) for z in np.linspace(-.55,.55,14)],.020,'wood','8a3a32') for sx in (-1,1)]; [box(.32,.02,.05,0,.05,z,'wood','8a3a32',.005) for z in (-.22,.22)]; ball(.15,0,.60,0,'wood',c,18,(.8,.85,1.9)); [tube([(sx*.08,.55,sz*.20),(sx*.14,.30,sz*.27),(sx*.17,.07,sz*.30)],.026,'wood',c,8,taper=[1.2,.9,.8]) for sx in (-1,1) for sz in (-1,1)]
    tube([(0,.64,.20),(0,.78,.31),(0,.93,.36)],.07,'wood',c,12,taper=[1.2,.95,.8]); tube([(0,.97,.32),(0,.94,.42),(0,.87,.53),(0,.85,.56)],.062,'wood',c,12,taper=[.9,1.1,.8,.5]); [tube([(s*.03,1.0,.33),(s*.035,1.06,.32)],.014,'wood',c,6,taper=[1,.3]) for s in (-1,1)]; [ball(.011,s*.052,.95,.42,'plastic','0c0a09',8) for s in (-1,1)]; tube([(-.16,.92,.36),(.16,.92,.36)],.011,'wood','8a3a32'); box(.20,.035,.24,0,.715,-.02,'leather','6b2a25',.016,3); [tube([(0,.62,-.27),(dx,.50,-.36),(dx*1.5,.32,-.36)],.010,'fabric','3a2a1c',5) for dx in (-.03,0,.03)]; [tube([(0,1.01-.07*i,.30-.022*i),(.03*(-1)**i,.98-.075*i,.24-.02*i)],.012,'fabric','3a2a1c',5) for i in range(5)]; hit(.4,.9,.9); spot('horse', 0, .8, 0)
with wall('child', 'E', 7.35, .22):                # doll's house: this house
    table(.95,.42,.45,'c9c2ae',apron=.05); box(.80,.52,.34,0,.45,0,'paint','b9ad8e',.006); K.quad((-.44,.97,.21),(.88,0,0),(0,.22,-.21),'wood','6a3a30'); K.quad((-.44,.97,-.21),(.88,0,0),(0,.22,.21),'wood','6a3a30',n=(0,1,-1)); [K.patch([(sx*.40,.97,-.17),(sx*.40,.97,.17),(sx*.40,1.15,0)],[(sx,0,0)]*3,[[0,0],[.34,0],[.17,.18]],[[0,1,2]],'paint','b9ad8e') for sx in (-1,1)]
    for x in (-.27,0,.27):
        for y in (.52,.78):
            if x == 0 and y < .6: box(.10,.18,.012,0,.452,.172,'wood','5a2a26',.004); continue
            box(.13,.15,.010,x,y,.171,'paint',WHITE,.003); box(.10,.12,.010,x,y+.015,.174,'glass2','15130f',.002); box(.10,.006,.012,x,y+.072,.178,'paint',WHITE,0); box(.006,.12,.012,x,y+.015,.178,'paint',WHITE,0)
    spot('dollhouse', 0, .75, .17)
with wall('child', 'W', 6.95, .32): chest(1.05, .62, .58, '8a6a48'); spot('toybox', 0, .5, .1); hide('lid', 'in the toy box', (0, .66, .30), (0, 0, .75), (0, .45, .2))
for i,(x,z,r) in enumerate(((12.3,8.3,10),(12.43,8.36,50),(12.36,8.34,25),(12.75,8.95,70),(13.1,8.5,0),(12.05,9.0,33))):
    with floor('child', x, z, r): box(.075,.075,.075,0,.012+(.075 if i==2 else 0),0,'wood',['8a3a32','4a6a7a','b08a3a','5a7a4a','8a3a32','b08a3a'][i],.008,2)
with floor('child', 12.9, 9.05): ball(.12,0,.13,0,'plastic','8a3a32',22)
with wall('child', 'S', 12.9, .75): table(.75,.55,.50,'c9c2ae',apron=.05); art(7,.26,.26,-.12,.504,.02,(0,1,0),(-.98,0,.2),(.2,0,.98)); [tube([(.12+i*.04,.508,-.10+i*.05),(.18+i*.03,.508,-.03+i*.05)],.005,'plastic',c,6) for i,c in enumerate(('8a2f22','26221f','3a5a7a','8f7a2a'))]; spot('drawing', 0, .55, 0)
with wall('child', 'S', 12.9, 1.25):
    with at(k=.68,rot=183): chair('c9c2ae','8a5a4a')
with wall('child', 'N', 12.4): [art(c,.28,.28,x,y,.004) for c,x,y in ((6,-.75,1.45),(7,-.38,1.38),(6,.72,1.30),(7,.02,1.52))]; picture(12,.6,.45,1.95,'c9c2ae') if 0 else None; spot('drawings', 0, 1.45, .02)
with wall('child', 'N', 11.6, .22): shelf(1.3,1.0,.30,3,'c9c2ae'); ball(.08,-.35,1.12,0,'fabric','8a7a6a',14); ball(.06,-.35,1.24,0,'fabric','8a7a6a',14); [tube([(-.35+s*.03,1.28,0),(-.35+s*.045,1.42,-.01)],.016,'fabric','8a7a6a',8) for s in (-1,1)]; [ball(.007,-.35+s*.022,1.25,.054,'plastic','0c0a09',8) for s in (-1,1)]; spot('toys', 0, 1.1, 0)

pendant(12.9, 8.7, UP, 'child', 40, r=.17, drop=.42, col='8a5a4a'); switch('child', 'W', 8.86)

# ===== the rooms added when the house grew =====
with wall('back', 'W', 4.1, .26): closetbox(.95, 2.02, .48, WHITE, 'in the broom cupboard', 'paint')
with wall('kitchen', 'N', 6.42, .30): closetbox(1.0, 2.1, .56, CAB, 'in the pantry cupboard', 'paint')
with floor('kitchen', 5.95, 4.75): table(.95,.95,.74,'7a5236'); drape(.99,.99,.744,.44,'9a4a40',flare=.035,fold=.014); hide('under','under the kitchen table',(-.58,.34,0),(-.95,0,0),(-.52,.5,0),-90); lathe([(0,0),(.05,0),(.055,.004),(.038,.05),(.042,.075),(.037,.075),(.03,.01),(0,.01)],.15,.75,.1,'ceramic','d6cfba',20); vase(-.05,.75,-.1,.7,'4a6068')
for x, z, a in ((5.95,3.98,4),(6.76,4.72,-94)):
    with floor('kitchen', x, z, a): chair('7a5236','6d3a36')
with wall('laundry', 'W', 4.95, .30): hamper(.82,.80,.54,'in the laundry hamper')
with wall('laundry', 'E', 4.8, .26): closetbox(.95, 2.0, .46, WHITE, 'in the airing cupboard', 'paint')
with wall('storage', 'E', 4.15, .40): crate()
# -- cloakroom: coats you can stand behind
with wall('cloak', 'N', 14.2): box(2.2,.03,.34,0,1.84,.18,'wood','7a5a3c',.006); hanging(2.1,17,1.72,.32,1.25,['3a3a36','5a4632','59604a','2e2c30','4a3a44','6b5a3a']); hit(2.15,1.7,.30,0,0,.30); K.room='cloak'; [lathe([(0,.0),(.16,0),(.165,.008),(.09,.015),(.085,.10),(.06,.125),(0,.12)],x,1.87,.18,'fabric',c,22) for x, c in ((-.75,'3b2f26'),(-.30,'26221f'),(.62,'5a4a32'))]; hide('curtain','behind the coats',(.15,1.5,.52),(.15,0,.98),(.15,1.2,.45))
with wall('cloak', 'S', 14.2, .22): box(1.5,.04,.34,0,.44,0,'wood','7a5a3c',.012,2); legs(1.48,.34,.44,.05,'7a5a3c'); hit(1.5,.48,.34); [box(.09,.08,.26,-.6+i*.12+(i//2)*.05,0,.0,'leather',['2f241d','3a2418','26221f','5a2f2a'][(i//2)%4],.03,3) for i in range(8)]
with wall('cloak', 'S', 14.2): picture(8,.30,.40,1.55,'3b2718')
dome(14.2, 11.9, 0, 'cloak', 14, .11); switch('cloak', 'W', 12.55)
# -- downstairs corridor
for q, x, L in (('gallery',10.9,3.9),('gallery',15.1,3.9),('eastgal',19.9,4.2),('eastgal',24.1,3.2)):
    with floor(q, x, 7.1): 
        with at(rot=90): flatrug(1.0, L, 'runner')
with wall('gallery', 'S', 14.0, .17): console('gallery', 1.1, P=7)
with wall('gallery', 'S', 14.0): picture(2,.6,.44,1.72,'6b4a22')
with wall('eastgal', 'S', 18.6, .24): closetbox(1.05, 2.05, .44, '4a2c1c', 'in the hall cupboard')
with wall('gallery', 'N', 15.4): santo_case(.95)
with wall('gallery', 'N', 11.1, .22): closetbox(1.0, 2.05, .40, '5e3a24', 'in the tall cupboard')
with wall('eastgal', 'N', 21.0, .24): box(1.3,.05,.42,0,.42,0,'wood','4a2c1c',.012,2); box(1.3,.62,.04,0,.44,-.19,'wood','4a2c1c',.01); [box(.05,.68,.42,sx*.63,0,0,'wood','4a2c1c',.01) for sx in (-1,1)]; box(1.2,.06,.38,0,.46,.01,'fabric','6d3a36',.026,2,puff=.012); hit(1.3,1.0,.44)
for side, x, c, w, h in (('N',14.4,14,.44,.44),('N',16.6,1,.42,.54),('N',21.0,0,.60,.74),('S',20.6,4,.72,.48),('S',24.9,12,.52,.40),('N',25.0,13,.36,.46),('S',9.3,8,.32,.42)):
    with wall('gallery' if x < 17.4 else 'eastgal', side, x): picture(c, w, h, 1.62, '6b4a22')
with floor('eastgal', 25.5, 6.62): big_plant(1.3)
for q, x in (('gallery',11.2),('gallery',15.4),('eastgal',19.7),('eastgal',23.5)): dome(x, 7.1, 0, q, 13)
switch('gallery', 'S', 12.4); switch('eastgal', 'S', 22.4)
# -- library
def shelves(room, side, u, w, h=2.35, n=6, col='4a2f1e'):
    with wall(room, side, u, .16): shelf(w, h, .30, n, col)
shelves('library','N',2.15,3.6); shelves('library','N',6.75,2.6); shelves('library','S',2.7,4.4); shelves('library','S',7.65,1.4); shelves('library','E',8.85,1.9)
for dz, a in ((-.16,180),(.16,0)):
    with floor('library', 2.55, 8.9, 90):
        with at(0,0,dz,a): shelf(2.2,2.0,.30,5,'4a2f1e')
with floor('library', 5.35, 9.0): flatrug(3.0,2.2,'rugred','a89a8a')
with floor('library', 5.35, 9.0):
    c='4a2c1c'; box(1.7,.045,.86,0,.735,0,'wood',c,.012,2); hit(1.7,.78,.86); box(1.62,.66,.03,0,.07,-.34,'wood',c,.005); [box(.40,.66,.76,sx*.62,.07,0,'wood',c,.006) or box(.36,.07,.70,sx*.62,0,0,'wood','2c1a10',0) or [box(.34,.19,.02,sx*.62,.10+j*.21,.385,'wood',c,.007) or ball(.013,sx*.62,.195+j*.21,.40,'brass','8f7440',10) for j in range(3)] for sx in (-1,1)]
    table_lamp(-.6,.78,-.15,'library','3f5a44',P=16); books(.34,.24,.18,.58,.78,-.22); box(.26,.03,.19,.05,.78,.05,'leather','6b2a25',.006); note(11,-.25,.782,.12,.2,.26,9); hide('under','under the library desk',(0,.58,.34),(0,0,.86),(0,.6,.4))
with floor('library', 5.95, 10.35, 150): chair('4a2c1c','3a2a22')
with floor('library', 1.15, 8.5, 80): sofa(.88,1,'4a5a44',.84); cushion(0,.47,.02,8,'8a7a4e')
with floor('library', .55, 9.95 if 0 else 6.95): pass
with floor('library', 7.95, 7.85 if 0 else 11.0): pass
with floor('library', 3.95, 10.75, 0):                  # steps for the top shelves
    c='7a5a3c'; [box(.42,.03,.20,0,.24+.24*i,.18-.20*i,'wood',c,.006) for i in range(3)]; [tube([(sx*.20,0,.30),(sx*.20,.74,-.30)],.018,'wood',c) or tube([(sx*.20,0,-.32),(sx*.20,1.25,-.30)],.018,'wood',c) for sx in (-1,1)]; hit(.44,.75,.62)
pendant(5.35, 9.0, 0, 'library', 42, drop=.5); dome(1.5, 7.4, 0, 'library', 12); switch('library', 'E', 7.75)
# -- garden room
def potted(x, z, k=1.5, c='7a4a34', n=22):
    with floor('conserv', x, z): big_plant(k, c, n)
for q in ((25.5,12.5,1.7),(25.55,10.45,1.3),(25.5,8.5,1.6),(20.5,10.3,1.5),(24.3,12.55,1.35),(22.5,12.55,1.6),(24.2,8.45,1.25)): potted(*q)
with floor('conserv', 21.95, 10.45):                    # a raised bed, high enough to hide the far side
    box(1.7,.46,.52,0,0,0,'brick','9a6a54',.01); box(1.58,.03,.40,0,.45,0,'fabric','2f241b',.01); hit(1.7,1.2,.52)
    for i, k in enumerate((1.35,1.1,1.5,1.2,1.35)):
        with at(-.64+i*.32,.40,.02*(-1)**i): plant(k,'3a2a20',15,.6)
with floor('conserv', 24.1, 10.7): lathe([(0,0),(.20,0),(.18,.04),(.03,.08),(.03,.62),(.10,.68),(.40,.69),(.41,.71),(0,.715)],0,0,0,'metal','3a4038',28); hit(.7,.72,.7); cyl(.032,.07,.12,.715,.05,'ceramic','d6cfba',16); vase(-.1,.715,-.05,.7,'8a7a4a')
for x, z, a in ((23.35,10.95,70),(24.55,11.45,200)):
    with floor('conserv', x, z, a): wicker()
with wall('conserv', 'N', 21.35, .32): chest(1.3,.52,.54,'8f7a56'); cushion(-.35,.52,0,6,'7d8a6a',.40) ; hide('lid','in the garden bench',(0,.58,.27),(0,0,.74),(0,.42,.2))
with wall('conserv', 'W', 9.1, .27): closetbox(.95,1.95,.48,'7f8f7a','in the garden cupboard','paint')
with wall('conserv', 'S', 24.9, .26): pass
dome(22.9, 10.2, 0, 'conserv', 24); switch('conserv', 'W', 11.2)
# -- music room
with floor('drawing', 22.9, 15.4): flatrug(3.4,2.4,'rugred','a0a0b8')
with floor('drawing', 23.25, 15.35, -90): grand(); K.room='drawing'
with floor('drawing', 22.35, 15.35, 90): cyl(.17,.06,0,.44,0,'leather','3a2a22',24,bev=.02); lathe([(.14,0),(.05,.05),(.03,.10),(.035,.42),(.12,.44)],0,0,0,'wood','17120f',18); hit(.34,.5,.34)
with floor('drawing', 22.3, 17.42, 180): sofa(1.7,2,'5a4a66'); cushion(-.4,.47,.02,12,'8a7a4e')
with floor('drawing', 20.62, 14.55, 60): harp()
with floor('drawing', 25.30, 13.72, -45): screen_(4,.46,1.8,'7a5a62')
with wall('drawing', 'N', 23.4, .24): cupboard(1.5,.92,.42,3,'4a2c1c',panels=1); table_lamp(-.5,.925,0,'drawing','6d3a30',P=10); lathe([(0,0),(.05,0),(.055,.02),(0,.02)],.1,.925,0,'wood',DARK,16); box(.34,.14,.32,.32,.925,0,'wood','5a3622',.012,2); tube([(.42,1.07,-.10),(.50,1.24,-.12),(.44,1.38,-.02),(.32,1.42,.10)],.03,'brass','9a7c42',14,taper=[.5,.8,1.4,2.0]); lathe([(.05,0),(.08,.05),(.15,.12),(.23,.16),(.235,.165),(.15,.13)],.30,1.40,.12,'brass','9a7c42',26); cyl(.13,.006,.30,1.075,.02,'plastic',BLACK,28)
with wall('drawing', 'N', 23.4): picture(0,.7,.5,1.85,'6b4a22')
with wall('drawing', 'E', 17.5, .17): console('drawing',.8,0,col='4a2c1c')
with wall('drawing', 'W', 14.3): picture(4,.5,.4,1.6,'6b4a22')
chandelier(22.9, 15.9, 0, 'drawing', 52); switch('drawing', 'W', 17.22)
# -- games room
with floor('games', 22.85, 2.95): flatrug(3.6,2.5,'rugblue','a89a8a')
with floor('games', 22.85, 2.95): billiard()
for x in (22.2, 23.5): pendant(x, 2.95, 0, 'games', 40, r=.20, drop=.95, col='2f4a34')
with floor('games', 21.35, 4.95, 180): bar(1.7); table_lamp(.62,1.085,0,'games','6d3a30',P=6)
with wall('games', 'S', 21.35, .16): shelf(1.7,1.9,.26,4,'4a2c1c',None); K.room='games'; [cyl(.036+.006*(i%3),.22+.03*(i%4),-.72+i*.12,y,0,'glass2',c,12,r2=.034,bev=.02) or cyl(.012,.07,-.72+i*.12,y+.22+.03*(i%4),0,'glass2',c,8) for y in (.545,1.002,1.459) for i, c in enumerate(['2f4a2e','4a2a1c','5a4a2a','2a3a3a','4a2a1c','2f4a2e','6a4a2a','2a2a2a','4a3a1c','2f4a2e','4a2a1c','3a3a2a','5a2a22'][:12 if y < 1 else 9]) if R.random() < .85]
with wall('games', 'E', 4.3, .50): sofa(.92,1,'5b3a30',.86)
with wall('games', 'E', .72, .50):
    pass
with floor('games', 25.35, .66, -40): sofa(.92,1,'5b3a30',.86)
with wall('games', 'E', 3.4, .26): table(.42,.42,.55,'4a2c1c',turned=1); lathe([(0,0),(.05,0),(.055,.012),(.045,.012),(0,.006)],0,.55,0,'glass2','8a8a80',18)
with wall('games', 'N', 20.5): box(.62,1.4,.04,0,.55,.02,'wood','4a2c1c',.01); box(.62,.05,.10,0,.62,.05,'wood','4a2c1c',.008); [tube([(-.24+i*.12,.68,.07),(-.24+i*.12,2.02,.06)],.011,'wood',['b08a58','8a6a48'][i%2],8,taper=[1.4,.6]) for i in range(5)]
with wall('games', 'W', 1.5):                          # dartboard
    with at(0,1.72,.03,0,90): lathe([(0,.012),(.06,.012),(.06,.014),(.12,.014),(.17,.014),(.225,.012),(.225,-.02)],0,0,0,'fabric','4a3a2a',30); [lathe([(r-.008,.016),(r+.008,.016)],0,0,0,'fabric',c,30) for r, c in ((.17,'8a2f22'),(.105,'2f5a3c'),(.015,'8a2f22'))]
with wall('games', 'N', 24.55, .22): drawers(.95,.86,.38,4,1,'4a2c1c'); K.room='games'; box(.36,.06,.36,0,.885,0,'wood','6b4730',.01)
with wall('games', 'W', 5.1): picture(14,.44,.44,1.6)
with wall('games', 'E', 4.3): picture(1,.44,.56,1.75)
switch('games', 'W', 2.96)
# -- back stairs
with wall('backstairs', 'E', 1.55, .22): bucket(-.3,0); box(.62,.80,.34,.35,0,0,'wood','7a5a3c',.01,2,hit=1); [cyl(.04,.2+.03*i,.18+i*.15,.80,0,'plastic',c,14,bev=.02) for i, c in enumerate(('b0a060','6a8aa0','8a3a32'))]; K.room='backstairs'
with floor('backstairs', 17.6, .42, 90): hide('dark','behind the back stairs',(0,1.5,-.12),(0,0,.95),(0,1.25,.1),spread=50)
with wall('backstairs', 'N', 18.85): picture(8,.32,.42,1.6)
with floor('backstairs', 18.85, 4.0): flatrug(.85,3.0,'runner','a89a8a')
dome(18.85, 3.2, 0, 'backstairs', 16, .11); switch('backstairs', 'S', 18.2)
# ===== upstairs, the new rooms =====
for q, x in (('upcorr',2.4),('upcorr',6.8),('upcorr',11.2),('eastup',15.9),('eastup',20.0),('eastup',24.0)):
    with floor(q, x, 7.1):
        with at(rot=90): flatrug(1.0, 3.8 if x < 23 else 3.2, 'runner', 'b0a0a0')
with wall('upcorr', 'S', 6.6, .24): closetbox(1.05,2.05,.44,'4a2c1c','in the corridor cupboard')
with wall('eastup', 'S', 14.8, .17): console('eastup',1.1,P=7)
with wall('upcorr', 'N', 8.0, .22): drawers(1.0,.82,.36,3,2,'5e3a24'); table_lamp(.3,.845,0,'upcorr','6d3a30',P=6)
with wall('eastup', 'N', 21.0, .24): chair('5e3a24','5a2a26')
with wall('eastup', 'S', 18.2): santo_case(.95, 1)
for side, x, c, w, h in (('N',2.4,4,.72,.48),('N',8.0,12,.52,.40),('S',8.9,1,.40,.52),('N',14.6,0,.56,.70),('S',14.8,3,.60,.44),('S',18.2,14,.46,.46),('N',17.4,13,.34,.44),('N',21.0,2,.60,.44),('S',21.2,8,.36,.46),('N',24.9,1,.40,.50)):
    with wall('upcorr' if x < 13.6 else 'eastup', side, x): picture(c, w, h, 1.62, '6b4a22')
for q, x in (('upcorr',2.6),('upcorr',8.0),('upcorr',11.9),('eastup',16.6),('eastup',21.6)): dome(x, 7.1, UP, q, 12)
switch('upcorr', 'S', 10.02); switch('eastup', 'N', 15.25)
# -- walk-in closet
with wall('wardrobe', 'W', 9.75): hanging(2.9,26,1.72,.34,1.1); hit(2.9,1.6,.30,0,0,.30); box(3.0,.03,.38,0,1.86,.20,'wood','8a7a62',.006); K.room='wardrobe'; 
with wall('wardrobe', 'W', 9.75, .20): fill_shelf('boxes',2.9,.42,.34,1.89)
with wall('wardrobe', 'N', 1.75): hanging(2.1,18,1.72,.34,1.25,['4a4a55','6b3b38','2e2c30','5c4a62','3a4a44']); hit(2.1,1.6,.30,0,0,.30); box(2.2,.03,.38,0,1.86,.20,'wood','8a7a62',.006); hide('curtain','behind the clothes',(.2,1.5,.54),(.2,0,1.0),(.2,1.2,.45))
with wall('wardrobe', 'S', 3.0, .20): shelf(2.2,1.1,.34,3,'8a7a62',None); K.room='wardrobe'; [box(.09,.08,.26,-.95+i*.115+(i//2)*.06,y,.0,'leather',['2f241d','3a2418','26221f','5a2f2a','6a5a44'][(i//2+int(y*7))%5],.03,3) for y in (.085,.425,.765) for i in range(12)]
with wall('wardrobe', 'E', 9.4, .02): mirror(.55,1.6,.2,'4a2c1c')
with floor('wardrobe', 2.45, 9.75): drawers(.95,.86,.5,4,2,'8a7a62'); box(.24,.10,.18,-.2,.885,0,'leather','6b2a25',.012,2)
dome(2.3, 9.7, UP, 'wardrobe', 16, .12); switch('wardrobe', 'S', 1.86)
# -- owner's bathroom
with floor('ensuite', 5.45, 8.62): tub()
with wall('ensuite', 'N', 7.75, .03): toilet()
with wall('ensuite', 'S', 5.55): basin(.62); mirror(.55,.70,1.36,'8f7440','brass')
with wall('ensuite', 'S', 7.95, .20): drawers(.7,.82,.36,4,1,'c9c2ae','paint'); [cyl(.03,.10+.03*(i%2),-.2+i*.13,.845,0,'glass2',c,14,bev=.012) for i,c in enumerate(('6a8a90','8a7a3a','4a5a5a','6a4a5a'))]
with wall('ensuite', 'W', 9.75, .16): basket(0,0,0,.18,.48,'9a7a4e',('b9b3a2','8fa3a0'))
with floor('ensuite', 5.6, 9.55): box(.95,.016,.6,0,0,0,'fabric','6d5a62',.007,skip='b')
with wall('ensuite', 'E', 8.9): tube([(-.3,1.3,.02),(-.3,1.3,.08),(.3,1.3,.08),(.3,1.3,.02)],.009,'steel','c4c6c3'); cloth(lambda u,v:(.02+(u-.5)*.46,.72+.60*v,.095+.008*np.sin(u*15)),14,6,.46,.6,'fabric','6d5a62')
dome(6.4, 9.9, UP, 'ensuite', 22, .13); switch('ensuite', 'E', 10.55)
# -- guest room
with floor('guest', 7.18, 1.75, 90): bed(1.4,2.05,None,wood='5e3a24',high=1.2,side=-1,net='d8d3c4')
with wall('guest', 'W', .62, .22): drawers(.44,.56,.38,2,1,'5e3a24'); table_lamp(0,.585,-.03,'guest','7a6a50',P=11)
with wall('guest', 'S', 7.8, .31): wardrobe(1.5,2.1,.58,'5e3a24')
with wall('guest', 'E', 1.9, .24): drawers(1.1,.80,.42,3,2,'5e3a24'); mirror(.6,.62,.95) if 0 else None; vase(-.3,.825,0,.9,'8a7a4a')
with wall('guest', 'E', 1.9): mirror(.62,.70,1.05)
with floor('guest', 8.75, 1.75, 90): trunk(1.0,.56,.50,'4a3420')
with floor('guest', 9.3, 3.6): flatrug(2.4,1.7,'banig')
with floor('guest', 10.75, .85, -35): chair('5e3a24','5f7060')
with wall('guest', 'W', 1.75): picture(12,.62,.46,1.8)
with wall('guest', 'S', 9.2): picture(2,.44,.34,1.6)
with wall('guest', 'N', 7.3): picture(14,.36,.36,1.6)
pendant(8.8, 3.3, UP, 'guest', 44, drop=.45); switch('guest', 'S', 9.88)
# -- linen room
for side, z, w in (('W',1.85,2.9),('E',2.0,3.0)):
    with wall('linen', side, z, .20): shelf(w,2.25,.36,5,'9a8a70','towels')
with wall('linen', 'W', 1.85, .20): spot('towels',0,1.1,.1)
with wall('linen', 'N', 12.7, .32): hamper(.80,.80,.56)
with wall('linen', 'W', 5.4, .20): shelf(1.1,2.25,.36,5,'9a8a70','towels')
dome(12.7, 3.2, UP, 'linen', 16, .11); switch('linen', 'E', 5.25)
# -- top of the back stairs
with wall('backlanding', 'E', 1.7, .32): trunk(1.05,.60,.54,'4a3420')
with wall('backlanding', 'E', 1.7): picture(3,.5,.36,1.6)
with wall('backlanding', 'E', 4.3, .24): shelf(1.2,1.1,.34,3,'7a5a3c','boxes')
with floor('backlanding', 17.6, .42, 90): sofa(.70,1,'5b5a44',.66) if 0 else None
with wall('backlanding', 'N', 18.5): picture(13,.34,.44,1.6)
dome(18.85, 3.0, UP, 'backlanding', 14, .11); switch('backlanding', 'S', 18.2)
# -- sewing and child's room extras
with floor('sewing', 13.95 if 0 else 13.75-3.6, 12.30-4.4, 135): screen_(4,.46,1.76,'8a6a62')
with floor('child', 18.95-3.2, 15.75-7.6+.45, -90): tent()
# -- unused room: everything under sheets
with floor('dust', 22.3, 10.5, 90): sheeted(1.95,.80,.88,lambda x, z: .16*float(z < -.18))
with floor('dust', 24.35, 9.3, -25): sheeted(.62,.86,.62,lambda x, z: .24*float(z < -.10),hid=0)
with floor('dust', 24.0, 11.9, 200): sheeted(.66,.84,.66,lambda x, z: .26*float(z < -.12),hid=0)
with floor('dust', 20.42, 8.55, 90): sheeted(.62,1.95,.46,lambda x, z: .10*np.cos(x*4),'behind the tall dust sheet')
with wall('dust', 'S', 23.3, .40): sheeted(1.3,1.02,.62,lambda x, z: .05*np.sin(x*3))
with wall('dust', 'N', 22.05, .32): sheeted(1.05,.72,.50,hid=0)
with wall('dust', 'E', 8.6, .30): carton(.5,.42,.4); hit(.5,.8,.42); K.room='dust'; box(.40,.32,.34,.02,.43,0,'card','8f6f48',.004)
with wall('dust', 'E', 12.45, .35): [carton(.46,.36,.4) for _ in (0,)]; hit(.46,.36,.4)
with wall('dust', 'W', 9.7, .08):
    for i, (c, w, h) in enumerate(((0,.62,.80),(4,.80,.54),(2,.50,.38))):
        with at(.12*i-.1,h/2+.05,.05+.06*i,0,-9): art(c,w,h,0,-h/2,.012); [box(.05,h+.1,.03,sx*(w/2+.02),-h/2-.05,0,'wood','6b4a22',.008) for sx in (-1,1)]; [box(w,.05,.03,0,y,0,'wood','6b4a22',.008) for y in (-h/2-.05,h/2)]
    hit(.9,.8,.25)
dome(23.0, 10.4, UP, 'dust', 18, .11); switch('dust', 'N', 22.55)
# -- grandmother's room
with wall('granny', 'N', 23.6, 1.08): bed(1.15,2.0,'6a4a55',wood='3b2718',two=0,high=1.35,side=1); spot('bed',0,.6,0)
with wall('granny', 'N', 22.6, .22): drawers(.44,.60,.38,2,1,'3b2718'); table_lamp(0,.625,-.02,'granny','8a5a62',P=11); [cyl(.02,.06+.02*i,.10+.045*i,.625,.10,'plastic',c,12) for i, c in enumerate(('a85a2a','c8c4b0'))]
with wall('granny', 'W', 14.9, .32): wardrobe(1.6,2.15,.60,'3b2718')
with floor('granny', 25.2, 17.05, -128): rocker()
with floor('granny', 22.6, 16.75, -18): wheelchair()
with floor('granny', 22.7, 16.4): flatrug(2.6,1.8,'banig','e0d0d0')
with wall('granny', 'S', 23.3, .22): drawers(.90,.84,.40,3,2,'3b2718'); [box(w,h,.02,x,.865,-.05,'wood',DARK,.006) or art(c,w-.03,h-.03,x,.865+h/2,-.038) for x,w,h,c in ((-.28,.14,.18,1),(-.08,.18,.14,2),(.14,.12,.16,14))]
with wall('granny', 'S', 23.3): picture(1,.46,.58,1.78,'6b4a22')
with wall('granny', 'W', 16.3): picture(13,.34,.44,1.6)
with floor('granny', 20.72, 18.0 if 0 else 13.62, 0): pass
with floor('granny', 21.0, 18.05, 0): pass
pendant(22.9, 16.2, UP, 'granny', 48, drop=.42, col='6a4a55'); switch('granny', 'N', 21.95)
