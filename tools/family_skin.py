"""Restyles the avatars' textures as the household: Filipino skin and hair, their own clothes. Used by build_family.py.
Writes <name>_head.jpg, _body.jpg (colour), _headn.jpg, _bodyn.jpg (normals), _headm.jpg, _bodym.jpg (R skin, G roughness, B wet or shiny), _hair.png"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, zoom
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RB = ROOT+'/art/rocketbox/'; OUT = ROOT+'/public/models/'; N = 2048
CODE = {'Male_Adult_14':'m012','Female_Adult_03':'f003','Sports_Male_04':'m026','Female_Child_01':'cf001','Male_Child_01':'cm001','Male_Adult_09':'m017','Female_Adult_09':'f009','Male_Adult_11':'m001'}
lin = lambda x: np.where(x<=.04045, x/12.92, ((x+.055)/1.055)**2.4); srgb = lambda x: np.where(x<=.0031308, x*12.92, 1.055*np.clip(x,0,None)**(1/2.4)-.055)
S = lambda *c: lin(np.array(c)/255.)
sm = lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mix = lambda a,b,k: a+(b-a)*k[...,None]; LU = np.array([.2126,.7152,.0722])
yy, xx = np.mgrid[0:N,0:N].astype(np.float32)/N
def img(m, k): return np.asarray(Image.open(f'{RB}{m}/{CODE[m]}_{k}.tga').convert('RGB').resize((N,N)) if True else 0, np.float32)/255
def poly(P, blur=0):                                    # soft mask of polygons given in tenths of the sheet
    im = Image.new('L',(N,N)); d = ImageDraw.Draw(im); [d.polygon([(x*N/10,y*N/10) for x,y in p], fill=255) for p in P]; a = np.asarray(im,np.float32)/255; return gaussian_filter(a,blur) if blur else a
def blob(x, y, rx, ry, a=.5): return 1-sm(a,1,np.sqrt(((xx-x)/rx)**2+((yy-y)/ry)**2))
FLIP = lambda P: [(10-x,y) for x,y in P]
WHO = {   # skin: average colour of the cheek; hair: colour it is brought to; hl: hairline on the left half of the sheet (x,y in tenths), mirrored
 'ronnie':  dict(skin=S(170,118,86), hair=S(30,27,26), hl=[(0,0),(3.75,0),(3.2,1.0),(3.05,2.0),(3.2,2.9),(2.5,3.1),(1.95,3.4),(1.9,4.4),(1.4,4.7),(0,4.3)]),
 'tesia':   dict(skin=S(190,137,103), hair=S(26,21,20), hl=None),
 'michael': dict(skin=S(168,117,85), hair=S(24,20,19), hl=[(0,0),(5,0),(5,1.2),(3.9,1.3),(3.6,2.0),(3.35,2.9),(3.05,3.3),(3.0,4.0),(2.6,3.0),(2.0,3.4),(1.9,4.6),(0,4.6)]),
 'lisa':    dict(skin=S(196,146,112), hair=S(27,21,19), hl=[(0,0),(5,0),(5,1.42),(4.3,1.72),(3.65,2.3),(3.2,2.95),(2.6,2.95),(2.0,3.2),(1.75,3.75),(1.3,4.0),(0,4.05)]),
 'randy':   dict(skin=S(172,120,88), hair=S(25,20,19), hl=[(0,0),(5,0),(5,1.8),(3.8,1.75),(3.45,2.3),(3.3,3.3),(3.0,3.2),(2.5,3.0),(2.0,3.4),(1.95,4.8),(0,4.9)]),
 'roberto': dict(skin=S(166,113,80), hair=S(25,21,20), hl=None),
 'nena':    dict(skin=S(176,126,95), hair=S(150,145,140), hl=[(0,0),(5,0),(5,1.2),(3.95,1.3),(3.6,1.8),(3.2,2.6),(3.0,3.0),(2.6,3.0),(2.0,3.2),(2.0,4.0),(1.3,4.6),(0,4.8)]),
 'you':     dict(skin=S(186,135,102), hair=S(26,22,21), hl=[(0,0),(5,0),(5,1.25),(4.2,1.4),(3.5,1.15),(3.45,2.0),(3.1,3.2),(2.7,3.0),(2.0,3.2),(1.95,4.05),(0,4.05)]),
}
def hue(c):                                             # rough skin test on sRGB
    mx, mn = c.max(-1), c.min(-1); d = mx-mn+1e-5; h = 60*(c[...,1]-c[...,2])/d; return (c[...,0]>=c[...,1])*(c[...,1]>=c[...,2])*sm(2,8,h)*(1-sm(34,40,h))*sm(.12,.2,d/(mx+1e-5))*(1-sm(.68,.78,d/(mx+1e-5)))*sm(.22,.38,mx)
def tone(L, k, want, soft=.9):                          # bring the average of the masked pixels to a colour, keep the detail
    w = k**3; m = (L*w[...,None]).sum((0,1))/w.sum(); return want*(np.clip(L,1e-4,None)/m)**soft
def patch(L, x0, y0, x1, y1, dx, dy, f=26):             # paint something out with a piece from beside it, matched in brightness
    a = lambda v: int(v*N); m = poly([[(x0*10,y0*10),(x1*10,y0*10),(x1*10,y1*10),(x0*10,y1*10)]], f/2); s = np.roll(L,(-a(dy),-a(dx)),(0,1)); lo = lambda q: gaussian_filter(q,(60,60,0)); ring = np.clip(poly([[((x0-.02)*10,(y0-.02)*10),((x1+.02)*10,(y0-.02)*10),((x1+.02)*10,(y1+.02)*10),((x0-.02)*10,(y1+.02)*10)]])-m,0,1)
    g = (L*ring[...,None]).sum((0,1))/((s*ring[...,None]).sum((0,1))+1e-6); return mix(L, s*g, m)
def fold(L, r=40): y = L@LU; return y/(gaussian_filter(y,r)+1e-4)      # creases without the colour
def dye(L, k, c, con=1.0, ref=None): y = L@LU; w = k**2; m = ref or (y*w).sum()/w.sum(); return mix(L, np.asarray(c)*(np.clip(y/m,.02,4)**con)[...,None], k)
def text(t, x, y, size, turn=0, font='impact.ttf', gap=0):
    f = ImageFont.truetype('C:/Windows/Fonts/'+font, int(size*N)); b = f.getbbox(t); im = Image.new('L',(b[2]+40,b[3]+40)); ImageDraw.Draw(im).text((20,20),t,255,f); im = im.rotate(turn,expand=True); W = Image.new('L',(N,N)); W.paste(im,(int(x*N-im.width/2),int(y*N-im.height/2))); return gaussian_filter(np.asarray(W,np.float32)/255,.8)
def worn(k, a=.35, s=3, seed=3): r = np.random.default_rng(seed); n = gaussian_filter(r.random((N,N)),s); n = (n-n.mean())/n.std(); return k*(1-a*sm(.6,1.6,n))
def flowers(area, step, r, seed=5):                     # scattered five-petal flowers: (petals, hearts)
    rng = np.random.default_rng(seed); im, ce = Image.new('L',(N,N)), Image.new('L',(N,N)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(ce); g = int(1/step)
    for i in range(g+1):
        for j in range(g+1):
            x, y = ((i+rng.uniform(-.32,.32)+.5*(j%2))*step*N, (j+rng.uniform(-.32,.32))*step*N); R = r*N*rng.uniform(.6,1.2); a0 = rng.uniform(0,6)
            for a in range(5): cx, cy = x+np.cos(a0+a*1.2566)*R*.62, y+np.sin(a0+a*1.2566)*R*.62; q = R*.46; d.ellipse((cx-q,cy-q,cx+q,cy+q),fill=255)
            q = R*.26; e.ellipse((x-q,y-q,x+q,y+q),fill=255)
    return gaussian_filter(np.asarray(im,np.float32)/255,1.1)*area, gaussian_filter(np.asarray(ce,np.float32)/255,1.)*area
def head(name, m):
    C = WHO[name]; c = img(m,'head_color'); L = lin(c); Y = L@LU; isl = np.maximum(poly([[(0,5.9),(1.0,6.0),(1.4,7.1),(2.1,8.0),(2.05,10),(0,10)]]) , 0); eyeI = poly([[(1.95,8.4),(2.7,8.3),(3.6,9.2),(3.4,10),(1.95,10)]]); isl = isl*(1-eyeI); keep = np.maximum(isl,eyeI)
    if name in ('ronnie','michael','randy','you'): keep = np.maximum(poly([[(0,6.0),(1.0,6.0),(1.4,7.1),(2.1,8.0),(2.05,10),(0,10)]]), eyeI)
    face = np.maximum(blob(.5,.33,.2,.24,.55), 0); cheek = (blob(.42,.43,.05,.035)+blob(.58,.43,.05,.035))*(c.max(-1)>.3)
    # hair: dark or painted-over area, matted by how dark each strand is
    ref = (Y*cheek).sum()/cheek.sum(); dark = 1-sm(ref*.16, ref*.50, gaussian_filter(Y,1.2))
    if C['hl']: P = [C['hl'],FLIP(C['hl'])]; hard = poly(P,16); wide = np.clip(gaussian_filter(poly(P),34)*2.2,0,1); hair = np.maximum(hard if name=='lisa' else hard*np.maximum(dark,.85*sm(.75,1,hard)), dark*wide)
    else: hair = dark*(1-poly([[(2.5,3.0),(3.6,3.05),(3.6,3.35),(6.4,3.35),(6.4,3.05),(7.5,3.0),(7.5,6),(2.5,6)]],6)*.0)
    lower = poly([{'lisa':[(5,9.4),(5.4,8.3),(6.1,7.45),(7.0,6.95),(8.2,6.6),(9,6.25),(10,6.3),(10,10),(5,10)],'nena':[(5.0,9),(5.3,8.45),(6.1,7.75),(6.6,7.4),(7.4,7.2),(8,6.95),(10,7.2),(10,10),(5,10)]}[name]]) if name in ('lisa','nena') else np.zeros((N,N),np.float32)
    eyes = blob(.43,.283,.036,.017)+blob(.57,.283,.036,.017); mouth = blob(.5,.408,.055,.022,.6); nose = blob(.483,.352,.016,.010)+blob(.517,.352,.016,.010); feat = np.clip(eyes+mouth*.6+nose,0,1)
    if not C['hl']: hair = hair*(1-np.clip(feat*1.6,0,1))
    if name == 'ronnie': hair = hair*(1-blob(.12,.1,.05,.06)*.4)
    hair = np.clip(np.maximum(hair*(1-keep), lower*(1-keep)),0,1); tie = np.zeros((N,N),np.float32)
    if name == 'lisa': tie = np.maximum(poly([[(5.1,9.15),(7.4,9.15),(7.4,10),(5.1,10)],[(7.2,8.6),(8.1,8.2),(8.9,9.5),(8.7,10),(8.0,10)]],3), poly([[(0,1.6),(.62,1.7),(.62,2.5),(0,2.6)],[(9.4,1.6),(10,1.6),(10,2.6),(9.4,2.5)]],2))*(c[...,2]>c[...,1]*.93)
    sk = tone(L, cheek, C['skin'], .92); lip = mouth*sm(.004,.03,(c[...,0]-c[...,1])-gaussian_filter(c[...,0]-c[...,1],60)); sk = mix(sk, C['skin']*np.array([.72,.42,.40])*(Y/ref)[...,None]**.8, np.clip(lip,0,1)*(.75 if name in ('tesia','lisa','nena') else .45))
    brow = np.clip((1-sm(.62,.92,Y/(gaussian_filter(Y,22)+1e-4)))*(blob(.43,.243,.055,.018,.6)+blob(.57,.243,.055,.018,.6)),0,1); sk = mix(sk, C['hair']*1.3 if name!='nena' else S(90,84,80), brow*(.9 if name in ('lisa','you','nena') else .7))
    age = {'nena':1.0,'tesia':.30,'ronnie':.25}.get(name,0)
    if age: o = lin(img('Male_Adult_14','head_color')); q = fold(o,26); q = gaussian_filter(np.clip(q,.45,1.5),1.2); a = face*(1-np.clip(eyes*1.5+brow+mouth,0,1))*age; sk = sk*(1+(q-1)*a*(1.15 if name!='ronnie' else .5))[...,None]; sk = mix(sk, sk*np.array([.80,.72,.72]), a*(blob(.425,.312,.045,.016)+blob(.575,.312,.045,.016))*.7)
    # hair: keep the strands, change the colour
    if name == 'nena': Y = np.where(blob(.665,.075,.03,.055,.7)>.02, gaussian_filter(Y,(3,14)).clip(0,.03), Y)
    hy = gaussian_filter(Y,30); k = np.clip(Y/(np.maximum(hy,.004)),.15,3.2)**.9
    if name == 'nena': base = C['hair']*(k**.8)[...,None]*np.clip(hy/.03,.55,1.35)[...,None]; r = gaussian_filter(np.random.default_rng(2).random((N//4,N//4)),(30,5)); r = zoom((r-r.mean())/r.std(),4,order=1); base = mix(base, S(82,76,72)*k[...,None], sm(-.2,1.8,r)*.55)
    else: base = C['hair']*k[...,None]*np.clip((hy/max((hy*hair).sum()/hair.sum(),1e-4))**.35,.6,1.5)[...,None]
    if name == 'ronnie': r = gaussian_filter(np.random.default_rng(4).random((N,N)),(5,.8)); r = (r-r.mean())/r.std(); base = mix(base, S(150,146,142)*k[...,None], sm(.6,2.4,r)*.55*np.clip(poly([[(1.9,2.4),(3.3,2.4),(3.3,3.3),(1.9,4.5)],[(6.7,2.4),(8.1,2.4),(8.1,4.5),(6.7,3.3)]],40)+.25,0,1))
    out = mix(sk, base, hair); out = mix(out, S(150,40,60)*(Y/.5)[...,None], tie)
    if name in ('ronnie','roberto'):                    # a moustache, and a day's stubble
        rng = np.random.default_rng(8); im = Image.new('L',(N,N)); d = ImageDraw.Draw(im); n = 1500 if name=='ronnie' else 420
        for _ in range(n): t = rng.uniform(-1,1); x = .5+t*.066; y = .379+.013*abs(t)**1.6+rng.uniform(-.0085,.0085)*(1-.55*abs(t)); l = rng.uniform(.008,.015); d.line((x*N,y*N,(x+np.sign(t)*l*(.35+.75*abs(t)))*N,(y+l*(.75-.3*abs(t)))*N),fill=int(rng.uniform(150,255)),width=2)
        k_ = gaussian_filter(np.asarray(im,np.float32)/255,.9); out = mix(out, C['hair']*(.55+.5*k_[...,None]), np.clip(k_*1.35,0,1)*(1-blob(.5,.41,.05,.012,.7))*(.96 if name=='ronnie' else .75)); st = blob(.5,.445,.15,.06,.4)*(1-lip); out = mix(out, out*np.array([.72,.76,.80]), st*.55)
        mous = k_
    else: mous = np.zeros((N,N),np.float32)
    # eyes: dark brown iris, slightly yellowed white
    ix, iy = .2645, .9320; rr = np.sqrt((xx-ix)**2+(yy-iy)**2); ey = L.copy(); ir = 1-sm(.0165,.0195,rr); pu = 1-sm(.0062,.0078,rr); ey = mix(ey, S(74,44,24)*(np.clip(Y/.12,.25,2.2))[...,None], ir*(1-pu)); ey = mix(ey, ey*np.array([1,.955,.86])*.92, 1-ir); out = mix(out, ey, eyeI); teeth = sm(.10,.26,Y)*(1-sm(.12,.35,(c[...,0]-c[...,2])/(c[...,0]+1e-3))); out = mix(out, L*np.array([1.05,.80,.72])*.8+teeth[...,None]*L*np.array([1.0,.86,.62]), isl)
    if name == 'you':                                   # the priest's collar: black cloth round the neck, a white tab in front
        ln = .560-.045*np.abs(xx-.5)*2; band = sm(ln-.002,ln+.002,yy)*(1-keep); out = mix(out, S(22,22,24)*(.85+.3*fold(L,12))[...,None], band); tab = band*(1-sm(.030,.032,np.abs(xx-.5)))*(1-sm(ln+.062,ln+.065,yy)); out = mix(out, S(226,222,210), tab); hair = np.maximum(hair*(1-band),0)
    else: band = np.zeros((N,N),np.float32)
    sp = img(m,'head_specular').max(-1); wet = np.clip(eyeI*(rr<.055)+isl*.6+eyes*.3+lip*.35,0,1); skin = np.clip((1-hair)*(1-keep)*(1-band)*(1-mous*.8)*(1-tie),0,1); rough = .60-np.clip(sp,0,.5)*.55; rough = rough*(1-hair)+(.80 if name!='nena' else .7)*hair; rough = np.where(eyeI*(rr<.055)>.5,.10,rough); rough = rough*(1-isl)+.78*isl; rough = np.maximum(rough,band*.9)
    nm = img(m,'head_normal'); 
    if age>.2 and name!='ronnie': o = img('Male_Adult_14','head_normal'); nm = nm+(o-np.array([.5,.5,1]))*(face*age*.9*(1-np.clip(eyes,0,1)))[...,None]
    return out, nm, np.stack([skin,np.clip(rough,.05,1),wet],-1)
SKINAT = {   # where bare skin can be on the body sheet (tenths)
 'ronnie':[[(0,8.2),(2.35,8.2),(2.3,10),(0,10)]], 'tesia':[[(0,0),(3.2,0),(3.2,3.1),(10,2.6),(10,5.3),(0,5.3)],[(6.8,0),(10,0),(10,3),(6.8,3)]], 'michael':[[(0,1.85),(3.05,1.85),(3.05,4.4),(0,4.4)],[(0,4.6),(3.2,4.6),(3,7),(2.4,10),(0,10)],[(3.6,2.7),(5,2.7),(5,6.2),(3.6,6.2)]], 'lisa':[[(0,0),(2.1,0),(2.1,2.8),(0,2.8)]], 'randy':[[(0,8.3),(2.3,8.3),(2.2,10),(0,10)]],
 'roberto':[[(0,5.7),(3.1,5.7),(2.3,10),(0,10)]], 'nena':[[(0,0),(2.3,0),(2.1,2.75),(0,2.75)],[(1.75,1.7),(3.1,1.7),(3.1,2.8),(1.75,2.8)],[(4.5,4.4),(5.5,4.4),(5.5,6),(4.5,6)]], 'you':[[(0,5.75),(3.1,5.75),(2.3,10),(0,10)]]}
def body(name, m):
    C = WHO[name]; c = img(m,'body_color'); L = lin(c)
    if name == 'roberto': L = patch(L,.075,.72,.135,.86,.10,0); L = patch(L,.90,.72,.95,.86,-.10,0) if False else L; L = patch(L,.53,.755,.62,.85,-.12,0,20); L = patch(L,.43,.525,.60,.70,0,.17,30)
    if name == 'tesia': L = patch(L,.255,.355,.33,.445,.11,.0,16)
    if name == 'randy': L = patch(L,.425,.535,.575,.695,0,.165,30)
    if name == 'lisa': L = patch(L,.56,.70,.615,.745,-.10,0,12)
    c = srgb(L); Y = L@LU; P = SKINAT[name]; al = np.clip(gaussian_filter(poly(P+[FLIP(p) for p in P]),4),0,1); skin = gaussian_filter(hue(c),1.5)*al; skin = sm(.25,.6,skin)
    core = skin*(gaussian_filter(skin,12)>.92); out = L.copy(); sk = tone(L, core+1e-6, C['skin']*.96, .92); blk = c.max(-1)<.02; top = poly([[(2.9,0),(7.1,0),(7.1,10),(2.9,10)]]); Z = lambda *q: poly([list(q)],2); both = lambda *q: poly([list(q),FLIP(q)],2)
    rough = np.full((N,N),.90,np.float32)
    if name == 'ronnie':                                # a pale short polo, brown trousers, worn
        sh = np.maximum(poly([[(3.0,1.4),(7.0,1.4),(7.0,9.2),(3.0,9.2)]],2), both((0,4.4),(3.4,4.2),(3.4,8.4),(0,8.4))*(1-skin)); leather = both((2.3,6.6),(4.0,6.4),(4.0,10),(1.9,10))*(1-poly([[(3.05,1.4),(6.95,1.4),(6.95,8.9),(3.05,8.9)]])); sh = sh*(1-leather*(hue(c)>.02)*(Y<.12)); st = sm(.35,.6,np.sin(xx*N*.098)*.5+.5)*poly([[(3.0,1.4),(7.0,1.4),(7.0,9.2),(3.0,9.2)]]); out = dye(out, sh, S(196,190,168), 1.15); out = mix(out, out*np.array([.62,.72,.82]), st*sh*.45); tr = both((0,0),(3.0,0),(3.0,4.2),(0,4.35))*(1-sh); out = dye(out, tr*(Y>.03), S(84,66,50), 1.0)
    if name == 'tesia':                                 # a house dress over leggings: red with cream flowers
        pur = sm(.02,.10,np.minimum(c[...,0],c[...,2])-c[...,1]); out = dye(out, pur, S(150,38,52), 1.0); f, h = flowers(pur,.046,.0125); sh = np.clip(fold(L,30),.3,1.6)[...,None]; out = mix(out, S(232,214,176)*sh*.9, worn(f,.25)); out = mix(out, S(214,150,40)*sh, h)
    if name == 'michael':                               # his team shirt, number 18
        blu = sm(.02,.12,c[...,2]-c[...,0])*poly([[(3.0,0),(7.0,0),(7.0,9),(3.0,9)]]); d = blu*(1-sm(.05,.085,Y/(1e-4+1))*0); out = mix(out, out*np.array([.8,.9,.95]), blu); out = mix(out, S(205,150,35), worn(text('18',.5,.665,.135),.4)); out = mix(out, S(205,150,35), worn(text('18',.5,.20,.15,180),.4)); out = mix(out, S(205,150,35), worn(text('BARANGAY',.5,.588,.021,0,'arialbd.ttf'),.4)); wh = both((0,0),(3.05,0),(3.05,1.93),(0,1.93)); out = dye(out, wh, S(26,52,108), .8)
        edge = np.exp(-((yy-.178)/.0035)**2)+np.exp(-((yy-.168)/.0016)**2); out = mix(out, S(205,150,35), np.clip(edge,0,1)*wh)
    if name == 'lisa':                                  # a washed lilac shirt over white sleeves, a heart
        mag = sm(.08,.25,np.minimum(c[...,0],c[...,2])-c[...,1])*top; out = dye(out, mag, S(176,170,192), 1.1); hx, hy = (xx-.5)/.040, -(yy-.635)/.040; ht = 1-sm(-.03,.05,(hx**2+hy**2-1)**3-hx**2*hy**3); out = mix(out, S(186,58,84)*np.clip(fold(L,30),.5,1.4)[...,None], worn(ht,.45)); sl = both((0,2.6),(3.4,2.6),(3.4,5.3),(0,5.3))*(1-mag); out = mix(out, out*np.array([.86,.84,.80]), sl); jn = both((0,5.3),(3.4,5.3),(3.4,10),(0,10)); out = mix(out, out*np.array([.42,.46,.56]), jn)
    if name == 'randy':
        blu = sm(.05,.16,c[...,2]-c[...,0]); jn = both((0,0),(3.0,0),(3.0,4.35),(0,4.35)); sh = blu*(1-jn); sh = np.maximum(sh, poly([[(3.3,.2),(6.8,.2),(6.8,8.6),(3.3,8.6)]],2)); out = dye(out, sh, S(168,44,34), 1.0); k = worn(text('TAGU-',.5,.60,.036,0,'ariblk.ttf')+text('TAGUAN',.5,.64,.036,0,'ariblk.ttf'),.5,2.2); out = mix(out, S(228,214,180), k); out = mix(out, out*np.array([.62,.66,.74]), jn)
    if name == 'roberto':                               # cleaner: a faded teal work shirt with a pocket, work trousers
        jn = both((0,0),(3.1,0),(3.1,4.45),(0,4.45)); sh = np.maximum(poly([[(3.2,.2),(6.8,.2),(6.8,8.8),(3.2,8.8)]],2), both((0,4.45),(3.1,4.45),(3.1,5.9),(0,5.9))*(1-skin))*(1-jn); out = dye(out, sh, S(58,92,92), .85); dirt = gaussian_filter(np.random.default_rng(6).random((N,N)),50); dirt = (dirt-dirt.mean())/dirt.std(); out = mix(out, out*np.array([.72,.66,.58]), sm(.2,1.6,dirt)*.6)
        px, py, w_, h_ = .565, .615, .040, .045; bx = np.maximum(np.abs(xx-px)/w_, np.abs(yy-py)/h_); ln = np.exp(-((bx-1)/.035)**2)+np.exp(-((bx-.90)/.02)**2)*.6*(np.sin((xx+yy)*N*.5)>0); out = mix(out, out*.45, np.clip(ln,0,1)*sh); out = mix(out, out*np.array([.62,.66,.72]), jn)
    if name == 'nena':                                  # a teal house coat with small flowers
        br = poly([[(0,2.6),(3.4,2.6),(3.4,0),(6.8,0),(6.8,2.6),(10,2.6),(10,5.3),(6.95,5.3),(7.0,9.3),(3.0,9.3),(3.0,5.3),(0,5.3)]],2)*(1-both((0,0),(2.5,0),(3.4,1.0),(3.4,2.6),(0,2.6)))*(1-skin); lt = sm(.10,.2,Y)*poly([[(4.2,5.8),(5.8,5.8),(5.8,9.3),(4.2,9.3)]]); br = br*(1-lt); out = dye(out, br, S(52,92,98), 1.0); f, h = flowers(br,.036,.0085,9); out = mix(out, S(206,186,150)*np.clip(fold(L,30),.3,1.5)[...,None], worn(f,.3)*.85); out = mix(out, S(150,60,50), h*.8)
    if name == 'you':                                   # clerical black
        sho = both((2.2,6.9),(3.7,6.9),(4.6,8.6),(4.6,10),(1.9,10))*(1-poly([[(3.3,0),(6.7,0),(6.7,8.55),(3.3,8.55)]])); al2 = (1-skin)*(1-sho); jn = both((0,0),(3.1,0),(3.1,4.45),(0,4.45)); f = np.clip(fold(L,34),.35,1.7); out = mix(out, S(30,30,33)*(f**1.3)[...,None], al2*(1-jn)); out = mix(out, S(24,24,27)*(np.clip(fold(L,34),.55,1.4)**.9)[...,None], jn); out = dye(out, sho, S(34,28,25), .9); rough = np.where(sho>.5,.45,rough)
    out = mix(out, sk, skin); palm = 0
    sp = img(m,'body_specular').max(-1); shoe = both((2.3,6.8),(4.4,6.8),(4.4,10),(1.9,10))*(1-skin) if name in ('ronnie','randy','michael','roberto') else both((1.5,0),(3.4,0),(3.4,2.8),(1.5,2.8))*(1-skin) if name in ('tesia','nena','lisa') else np.zeros((N,N)); shoe = shoe*(1-poly([[(3.35,0),(6.65,0),(6.65,10),(3.35,10)]])); rough = np.where(shoe>.5,.62,rough); rough = rough*(1-skin)+(.62-np.clip(sp,0,.5)*.4)*skin
    return out, img(m,'body_normal'), np.stack([skin,np.clip(rough-.25*np.clip(sp-.25,0,1),.2,1),np.zeros((N,N))],-1), blk
def pad(a, empty, n=6):                                 # let colours run past the edges of each piece so seams stay clean
    from scipy.ndimage import distance_transform_edt
    e = empty; _, (i,j) = distance_transform_edt(e, return_indices=True); return a[i,j]
def save(a, path, size, q=88): im = Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); im = im.resize((size,size),Image.LANCZOS); im.save(path, quality=q, subsampling=0 if 'n.jpg' in path or 'm.jpg' in path else 1, optimize=True)
def tex(name):
    from build_family import WHO as M; m = M[name]; h, hn, hm = head(name, m); c = img(m,'head_color'); e = c.max(-1)<.012; h = pad(h,e); hm = pad(hm,e); b, bn, bm, be = body(name, m); b = pad(b,be); bm = pad(bm,be)
    save(srgb(h), OUT+name+'_head.jpg', 1536, 90); save(srgb(b), OUT+name+'_body.jpg', 1536, 88); save(hn, OUT+name+'_headn.jpg', 1024, 86); save(bn, OUT+name+'_bodyn.jpg', 1024, 86); save(hm, OUT+name+'_headm.jpg', 768, 88); save(bm, OUT+name+'_bodym.jpg', 768, 88)
    p = f'{RB}{m}/{CODE[m]}_opacity_color.tga'
    if os.path.exists(p):
        a = np.asarray(Image.open(p).convert('RGBA').resize((1024,1024),Image.LANCZOS),np.float32)/255; L = lin(a[...,:3]); y = L@LU; hy = gaussian_filter(y*a[...,3],12)/(gaussian_filter(a[...,3],12)+1e-3); k = np.clip(y/(hy+.003),.2,2.6); C = WHO[name]; col = C['hair']*k[...,None]; from scipy.ndimage import distance_transform_edt; lash = np.zeros((1024,1024)); _, (i,j) = distance_transform_edt(a[...,3]<.5, return_indices=True); col = col[i,j]
        Image.fromarray((np.clip(np.dstack([srgb(col),a[...,3]]),0,1)*255+.5).astype(np.uint8)).save(OUT+name+'_hair.png', optimize=True)
    print(name, 'textures', flush=True)
