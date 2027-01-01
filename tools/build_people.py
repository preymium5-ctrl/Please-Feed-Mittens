"""Builds one member of the household -> public/models/<name>.glb.  Run: blender -b --factory-startup -P tools/build_people.py -- <name>
Same skeleton and part names as Roberto (tools/build_roberto.py), so src/roberto.js can move any of them. Height is set in the game by scaling."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from folk import *
S1, S2 = V(.470,.272,.185), V(.385,.212,.140)                      # skin
PEOPLE = {   # w chest width, b belly, bust, hip; top, trousers, how far they reach (y), hair style, face numbers
 'ronnie':  dict(w=1.04,b=1.16,bust=0,hip=1.0,skin=S2,top=V(.62,.60,.54),sleeve=0,bot=V(.055,.075,.050),leg=.47,hair='short',hc=V(.030,.028,.027),jaw=1.04,nose=1.08,tash=1,shoe=V(.03,.05,.12)),
 'tesia':   dict(w=.88,b=.96,bust=1,hip=1.06,skin=S1,top=V(.40,.075,.110),sleeve=.10,bot=V(.40,.075,.110),leg=2,skirt=.40,hair='bun',hc=V(.020,.014,.012),jaw=.90,nose=.86,tash=0,shoe=V(.35,.07,.10),flower=V(.62,.50,.22)),
 'michael': dict(w=.96,b=.84,bust=0,hip=.93,skin=S2,top=V(.030,.110,.330),sleeve=0,bot=V(.030,.110,.330),leg=.50,hair='fade',hc=V(.012,.011,.011),jaw=.97,nose=.98,tash=0,shoe=V(.06,.06,.06),trim=V(.62,.42,.05)),
 'lisa':    dict(w=.84,b=.80,bust=0,hip=.95,skin=S1,top=V(.36,.38,.42),sleeve=.128,bot=V(.045,.060,.105),leg=.10,hair='long',hc=V(.014,.010,.009),jaw=.88,nose=.82,tash=0,shoe=V(.40,.38,.36)),
 'randy':   dict(w=.84,b=.86,bust=0,hip=.92,skin=S2,top=V(.42,.055,.035),sleeve=.128,bot=V(.080,.085,.100),leg=.48,hair='bowl',hc=V(.014,.012,.011),jaw=.90,nose=.80,tash=0,shoe=V(.05,.16,.30)),
 'nena':    dict(w=1.0,b=1.14,bust=1.1,hip=1.14,skin=S2,top=V(.090,.200,.230),sleeve=.10,bot=V(.090,.200,.230),leg=2,skirt=.34,hair='curlers',hc=V(.120,.110,.105),jaw=1.0,nose=1.02,tash=0,shoe=V(.30,.06,.05),flower=V(.60,.52,.30)),
 'you':     dict(w=.94,b=.90,bust=0,hip=.96,skin=S1,top=V(.075,.165,.150),sleeve=.128,bot=V(.040,.055,.095),leg=.10,hair='short',hc=V(.014,.012,.011),jaw=.95,nose=.9,tash=0,shoe=V(.35,.33,.30)),
}
NAME = sys.argv[sys.argv.index('--')+1]; C = PEOPLE[NAME]; SKINC = C['skin']; SK = C.get('skirt')
SEG = {}
def seg(n, a, b): SEG[n] = (np.asarray(a, float), np.asarray(b, float))
PV, WS, CK, NB, HD = V(0,.92,0), V(0,1.05,0), V(0,1.435,-.015), V(0,1.51,-.005), V(0,1.605,.015)
A = [V(.180,1.375,-.015), V(.262,1.115,-.025), V(.322,.878,.015), V(.342,.790,.035)]
L = [V(.092,.890,0), V(.108,.490,.012), V(.113,.090,-.020), V(.128,.030,.130)]
seg('pelvis',PV,WS); seg('torso',WS,CK); seg('neck',CK,NB); seg('head',HD,HD+V(0,0,.1)); JH = V(0,-.030,-.010)*FACES[NAME].get('HK',1.); seg('rjaw',HD+JH,HD+JH+V(0,0,.1))
for s,sx in (('L',1),('R',-1)):
    m = V(sx,1,1)
    for n,i in (('armUp',0),('armLo',1),('hand',2)): seg(n+s, A[i]*m, A[i+1]*m)
    for n,i in (('legUp',0),('legLo',1),('foot',2)): seg(n+s, L[i]*m, L[i+1]*m)
u = lambda a: a/np.linalg.norm(a)
AX = u(A[3]-A[2]); XH = u(V(1,0,0)-AX*AX[0]); YH = np.cross(AX, XH); HR = np.stack([XH,YH,AX],1)
FB = [(V(0,.0325,.084),.036,.032),(V(0,.0110,.089),.040,.035),(V(0,-.0105,.086),.037,.032),(V(0,-.0315,.077),.029,.026)]
DIG = [(b, b+u(V(0,b[1]*1.6,.55))*l0, b+u(V(0,b[1]*1.6,.55))*(l0+l1)) for b,l0,l1 in FB]
tb = V(-.004,.027,.026); td = u(V(-.22,.66,.70)); DIG.append((tb, tb+td*.038, tb+td*.038+u(V(-.20,.45,.86))*.030))
hw = lambda q: A[2]+HR@q
for s_,sx in (('L',1),('R',-1)):
    for i,d in enumerate(DIG):
        for j in (0,1): seg(f'fg{s_}{i}{j}', hw(d[j])*V(sx,1,1), hw(d[j+1])*V(sx,1,1))
FACE = Face(NAME, C['hc']); DRESS = SK is not None; rng = np.random.default_rng(11)
def shoulders(p, w): return smin(cone(p, V(0,1.398,-.020), V(.168,1.376,-.015), .070*(.4+.6*w), .0490), cone(p, V(.022,1.462,-.026), V(.120,1.408,-.022), .034, .040*(.4+.6*w)), .05)
def f_torso(P):
    p = mir(P); w, b = C['w'], C['b']; d = ell(p, V(0,1.262,-.012), (.156*w,.190,.106*(.5+.5*w))); d = smin(d, ell(p, V(0,1.090,.008+.016*b), (.138*(.4*w+.6*b),.130,.106*b)), .06)
    d = smin(d, ell(p, V(.070*w,1.300,.052), (.070,.052,.046)), .04)                       # chest
    if C['bust']: k = C['bust']; d = smin(d, ell(p, V(.064*w,1.262,.068), (.055,.052,.032+.018*k)), .045)
    d = smin(d, cone(p, V(.070,1.350,-.075), V(.085,1.230,-.082), .034, .026), .05)          # shoulder blades
    d = smin(d, shoulders(p, w), .045); d = smin(d, cone(p, V(0,1.415,-.022), V(0,1.456,-.013), .064*NECK.get(NAME,1.), .0555*NECK.get(NAME,1.)), .028)
    if not DRESS:                                      # a shirt worn outside: it hangs from the belly over the trousers
        k = np.clip((1.06-P[:,1])/.15,0,1); r = np.sqrt((P[:,0]/1.24)**2+((P[:,2]-.006)*1.0)**2); hem = r-(.112*(.45*b+.55*C['hip'])+.012+.012*k+.0035*k*np.sin(np.arctan2(P[:,2],P[:,0])*7+1)); d = smin(d, smax(hem, P[:,1]-1.06, .05), .05)
    cl = fold(P, (.35,1,.3), 26, .0060)*smooth(1.40,1.22,P[:,1])+fold(P, (-.6,.8,.1), 34, .0035, 17)*np.exp(-((p[:,0]-.13)/.05)**2)
    if C['sleeve'] == 0: cl = cl*(1-smooth(1.30,1.36,P[:,1]))
    d = d+cl; return smax(d, HEM(P)-P[:,1], .003)
def HEM(P): return np.full(len(P),.985) if DRESS else .912+.006*np.sin(np.arctan2(P[:,2],P[:,0])*3)
def f_pelvis(P):
    p = mir(P); h = C['hip']; d = ell(p, V(0,.940,.004), (.144*h,.140,.112*(.4+.6*C['b']))); d = smin(d, ell(p, V(.058*h,.895,-.052), (.080,.080,.070)), .04); d = smin(d, cone(p, V(.080,.90,0), V(.088,.860,.0), .086*h, .080), .03)
    return smax(smax(d+fold(P,(.8,.6,.2),30,.0040), P[:,1]-1.035, .012), -(P[:,1]-.775), .008)
def skr(k, a): k = np.asarray(k,float); return (.132+.010*C['b']+.052*np.minimum(k*3.2,1)**.8+.060*k)*C['hip']+(.015*k**1.2)*np.sin(a*8+np.sin(a*3)*1.2)+.008*k*np.sin(a*3+1)+.004*np.minimum(k*6,1)*np.sin(a*26)*(1-k)      # gathered at the waist, wide at the hem
def f_skirt(P):
    k = np.clip((1.005-P[:,1])/(1.005-SK),0,1); a = np.arctan2(P[:,2],P[:,0]); d = np.abs(np.sqrt(P[:,0]**2+((P[:,2]-.006)*1.16)**2)-skr(k,a))-.0055; return smax(smax(d, P[:,1]-1.005, .004), SK-P[:,1], .003)
def f_foot(p):                                          # a bare foot on a rubber slipper, or a shoe
    if C['leg'] < .3 and not DRESS:
        d = smin(ell(p, V(.115,.048,-.030), (.038,.044,.052)), ell(p, V(.124,.034,.066), (.043,.031,.084)), .035); d = d-.0025*np.maximum(0,np.sin(p[:,2]*230))*(p[:,1]>.05)*(p[:,2]>.0)*(p[:,2]<.07)*(np.abs(p[:,0]-.122)<.020); return smin(d, smax(ell(p, V(.120,.012,.030), (.052,.026,.142)), p[:,1]-.022, .003), .003)
    d = smin(ell(p, V(.114,.046,-.034), (.030,.036,.040)), ell(p, V(.121,.044,.045), (.036,.022,.070)), .035); d = smin(d, sph(p, V(.080,.080,-.020), .010), .02)
    for x,z,r,l in ((.098,.130,.0125,.012),(.1155,.128,.0092,.013),(.1295,.121,.0085,.011),(.142,.111,.0080,.009),(.153,.099,.0078,.007)): d = smin(d, cone(p, V(x*.75+.121*.25,.036,z-.036), V(x,.032,z+l*.5), r, r*.95), .008)
    so = smax(ell(p, V(.122,.010,.034), (.050,.060,.142)), np.abs(p[:,1]-.0125)-.0095, .003); st = np.minimum(cone(p, V(.108,.026,.092), V(.086,.036,.022), .0050, .0062), cone(p, V(.110,.026,.092), V(.156,.034,.026), .0050, .0062)); st = np.minimum(st, cone(p, V(.109,.020,.094), V(.109,.034,.088), .0040, .0045)); return np.minimum(np.minimum(d, so), smin(st, d+.0016, .001))
def f_leg(P):
    p = mir(P); bare = C['leg'] >= .3; t = .90 if bare else 1.; d = smin(cone(p, L[0]-V(0,.02,0), L[1], .080*t, .050*t), cone(p, L[1], L[2], .047*t, .034 if bare else .044), .03)
    if bare: d = smin(d, ell(p, V(.112,.365,-.020), (.043,.105,.046)), .04); d = smin(d, sph(p, L[1]+V(0,.0,.012), .044), .02); d = smin(d, cone(p, V(.113,.30,.012), V(.113,.12,.004), .022, .020), .02)
    if C['leg'] < 1:                                    # trousers: straight cut, creased at the knee and where they land on the shoe
        k = smooth(.9,.45,p[:,1]); c = smin(cone(p, L[0]-V(0,.02,0), L[1], .087, .072 if bare else .064), cone(p, L[1], L[2], .066, .060 if NAME!='lisa' else .050), .02); c = c+fold(p,(.5,1,-.3),30,.0065)*(.35+.65*np.exp(-((p[:,1]-.48)/.09)**2)+.8*np.exp(-((p[:,1]-.14)/.06)**2)+.6*smooth(.74,.84,p[:,1]))
        e = p[:,1]-C['leg']; c = c-.0030*(np.abs(e-.012)<.011); c = smax(smax(c, -e, .002), -(smax(c+.006, -(e+.02), .002)), .001) if bare else smax(c, -e, .003); d = np.minimum(d, c)
    d = smin(d, f_foot(p), .010); d = smin(d, sph(p, L[0]+V(.002,0,0), .0845*(.96 if bare else 1)), .02); return smax(d, -(P[:,1]-.001), .003)
AD = u(A[1]-A[0]); PF = 1.25 if DRESS else 1.               # a dress has puffed sleeves, a shirt does not
def sleeve(p):
    if not C['sleeve']: return np.full(len(p), 9.)
    t = (p-A[0])@AD; L_ = C['sleeve']; ax = np.linalg.norm((p-A[0])-np.clip(t,-.02,L_+.02)[:,None]*AD, axis=1); k = np.clip(t/L_,0,1); an = np.arctan2(p[:,2]-A[0][2], (p-A[0])@np.cross(V(0,0,1),AD)); r = .0530+.0085*k*(1 if not DRESS else 0)+(.012*np.sin(np.pi*np.clip(k*.9+.12,0,1))*(PF>1))+.0022*k*np.sin(an*5+1)+(.0016*np.sin(an*17)*smooth(.55,1,k) if DRESS else 0)
    out = np.minimum(ax-r, 9); d = smax(out, t-L_, .002); d = smax(d, -t-.045, .02); d = d+fold(p,(.9,.6,.3),40,.0034)*(1-smooth(.85,1.,k)); return smax(d, -smax(ax-(r-.0045), .02-(t-L_+.040), .002), .001)      # hollow at the cuff
def f_arm(P):
    p = mir(P); w = C['w']; k = .86 if w < .9 else 1.05 if w > 1.02 else .96; d = smin(cone(p, A[0], A[1], .046*k, .036*k), cone(p, A[1], A[2], .0355*k, .0235*k), .02); d = smin(d, sph(p, A[0]+V(-.004,0,0), .0495), .02)
    d = smin(d, ell(local(p, A[0]*.52+A[1]*.48+V(.002,0,.012), HRU), V(0,0,0), (.032*k,.040*k,.085)), .03); d = smin(d, ell(local(p, A[0]*.55+A[1]*.45+V(0,0,-.012), HRU), V(0,0,0), (.030*k,.034*k,.090)), .03)     # biceps, triceps
    d = smin(d, ell(local(p, A[1]*.72+A[2]*.28+V(.006,0,.004), HRL), V(0,0,0), (.036*k,.039*k,.075)), .03); d = smin(d, sph(p, A[1]+V(.002,0,-.026*k), .0155), .016)      # forearm, elbow
    d = smin(d, sph(p, A[2]+V(.012,.010,-.010), .0105), .014); d = smin(d, sph(p, A[2]+AX*.012, .0225*k+.0005), .01); return np.minimum(d, sleeve(p))
def frame(z): z = u(z); x = u(V(1,0,0)-z*z[0]); return np.stack([x, np.cross(z,x), z],1)
HRU, HRL = frame(A[1]-A[0]), frame(A[2]-A[1])
def f_hand(P):
    q = local(mir(P), A[2], HR); d = ell(q, V(0,.001,.046), (.0155,.0390,.049)); d = smin(d, cone(q, V(0,0,-.030), V(0,0,.030), .0250, .0230), .02); d = smin(d, ell(q, V(-.006,.022,.034), (.0140,.0180,.028)), .012); d = smax(d, -(q[:,2]+.024), .003)
    for i,(a,b,c) in enumerate(DIG):
        r = (.0102,.0091,.0078) if i<4 else (.0125,.0108,.0090); f = smin(cone(q,a-(b-a)*.35,b,r[0],r[1]), cone(q,b,c,r[1],r[2]), .003); f = smin(f, sph(q,b,r[1]*1.09), .003); d = smin(d, f, .0045 if i<4 else .010)
    return d
make_rig(SEG)
def inside(p, *fs): return np.clip(np.max([1-smooth(-.011,-.005,f(p)) for f in fs],0),0,1)
def soak(p, m, *fs): d = np.min([f(p) for f in fs],0); return np.maximum(m, .62*(1-smooth(.0,.085,d+wob(p,60)*.02)))
f_headw = lambda P: FACE.f(P-HD)
SKIN_ = [None]
def part(name, f, lo, hi, h, tris, paint, W, es=(.006,.016,.040)):
    v, fc = surface_nets(f, lo, hi, h); ob, p = decimated(name, v, fc, tris); n = vnormals(ob); SKIN_[0] = np.zeros(len(p)); col, fur, m = paint(p) if name != 'Head' else paint(p, n)
    if name != 'Head': col = col*(.38+.62*hollow(f, p, n, es)**1.15)[:,None]
    r = finish(ob, col, fur, W(p), m*.9, 1-.5*np.clip(SKIN_[0],0,1)); return p, n, r
def cloth(p, base):                                 # flowers on a daster, stripes on a jersey
    col = np.tile(base,(len(p),1))*(.90+.20*n01(p,24))[:,None]; SKIN_[0] = np.ones(len(p))
    if 'flower' in C:
        g = p*V(17,17,17); i = np.floor(g); o = g-i-.5; r = np.abs(np.sin(i@V(12.9,78.2,37.7))*43758.5)%1; a = np.arctan2(o[:,1],o[:,0]+o[:,2]); rad = np.linalg.norm(o,axis=1); k = (1-smooth(.24,.34,rad*(1+.25*np.cos(a*5))))*(r>.45); col = mix(col, C['flower'], k*.85)
    return col
SEVEN = {'1':'cf','8':'abcdefg','0':'abcdef','2':'abged'}
def digits(p, t, y, w, h):                          # a number on the chest, drawn as bars
    out = np.zeros(len(p)); th = .0075
    for i,ch in enumerate(t):
        cx = (i-(len(t)-1)/2)*(w+.022); X = p[:,0]-cx; Y = p[:,1]-y; hw_ = w/2; hv = lambda x0,x1,y0,y1: (X>x0-th)*(X<x1+th)*(Y>y0-th)*(Y<y1+th)
        for k in SEVEN[ch]: out = np.maximum(out, {'a':hv(-hw_,hw_,h,h),'g':hv(-hw_,hw_,0,0),'d':hv(-hw_,hw_,-h,-h),'f':hv(-hw_,-hw_,0,h) if ch!='1' else hv(hw_,hw_,0,h),'b':hv(hw_,hw_,0,h),'e':hv(-hw_,-hw_,-h,0),'c':hv(hw_,hw_,-h,0)}[k]*1.)
    return out*(p[:,2]>0)
def p_torso(p):
    q = mir(p); col = cloth(p, C['top']); neck = np.linalg.norm((p-V(0,1.452,.012))*V(1,1.15,1),axis=1)
    if C['sleeve'] == 0:                            # sando or jersey: bare shoulders, scooped neck
        strap = smooth(.096,.105,q[:,0])*smooth(1.285,1.300,p[:,1]); sk = np.maximum(strap, 1-smooth(.103,.111,neck)); edge = np.exp(-((q[:,0]-.099)/.005)**2)*(p[:,1]>1.29)
        if 'trim' in C: col = mix(col, C['trim'], np.clip(edge+np.exp(-((neck-.110)/.005)**2)+(np.abs(q[:,0]-.118)<.010)*(p[:,1]<1.28),0,1)); num = digits(p, '18', 1.225, .040, .052); col = mix(col, V(.62,.60,.55), num*1.)
    else: sk = 1-smooth(.066 if 'flower' not in C else .092,.070 if 'flower' not in C else .097,neck)
    if NAME == 'randy': col = mix(col, V(.60,.56,.45), ((np.abs(p[:,1]-1.22)<.020))*1.)
    if NAME == 'lisa': col = mix(col, V(.42,.10,.16), (np.linalg.norm(q[:,:2]-V(.016,1.262),axis=1)<.021)*(p[:,2]>0)*1.+((np.abs(p[:,0])+np.abs(p[:,1]-1.244)*1.0<.033)&(p[:,1]<1.262)&(p[:,2]>0))*1.>0)
    if C['sleeve']: cr = np.abs(neck-(.0695 if 'flower' not in C else .096)); col = mix(col, C['top']*(.72 if NAME != 'randy' else V(.3,.3,.3)), (1-smooth(.0045,.006,cr-.004)))
    if not DRESS: col = mix(col, C['top']*.62, np.exp(-((p[:,1]-HEM(p)-.017)/.0014)**2)*.8)
    if NAME == 'ronnie': col = col*(1-.10*(np.sin(np.arctan2(p[:,0],p[:,2])*95)>.3))[:,None]; col = mix(col, V(.40,.33,.20), np.clip(n01(p,18)-.62,0,1)*1.1)
    sk = np.clip(sk,0,1); SKIN_[0] = SKIN_[0]*(1-sk); col = mix(col, SKINC*(.92+.16*n01(p,60))[:,None], sk); m = soak(p, inside(p, f_arm, f_pelvis, f_headw), f_arm, f_pelvis, f_headw); return col, np.zeros(len(p)), m
def p_pelvis(p): return cloth(p, C['bot']), np.zeros(len(p)), soak(p, inside(p, f_torso, f_leg), f_torso, f_leg)
def p_skirt(p): return cloth(p, C['bot']), np.zeros(len(p)), np.zeros(len(p))
def p_leg(p):
    q = mir(p); col = np.tile(SKINC,(len(p),1))*(.90+.20*n01(p,48))[:,None]; kn = np.exp(-(np.linalg.norm(q-L[1]-V(0,0,.045),axis=1)/.035)**2); col = mix(col, SKINC*V(.66,.56,.55), kn*.7)
    if C['leg'] < 1:
        k = smooth(C['leg']-.003,C['leg']-.001,p[:,1]); cc = cloth(p, C['bot']); SKIN_[0] = k; side = np.exp(-(((np.arctan2(p[:,2]-.0,q[:,0]-.110)))/.10)**2)*(q[:,0]>.12)
        if NAME == 'lisa' or NAME == 'you': cc = cc*(.8+.75*np.exp(-((p[:,1]-.56)/.16)**2)*smooth(-.01,.05,p[:,2])+.25*n01(p,70))[:,None]      # worn denim
        cc = mix(cc, C.get('trim', C['bot']*1.7), side*(.85 if 'trim' in C else .35)); col = mix(col, cc, k); col = mix(col, C['bot']*.55, np.exp(-((p[:,1]-C['leg']-.023)/.0016)**2)*k*.8)
    if C['leg'] < .3: col = mix(col, C['shoe'], (1-smooth(.075,.082,p[:,1]))*(ell(q,V(.120,.040,.030),(.056,.052,.140))<.004))
    else:
        st = np.minimum(cone(q, V(.108,.026,.092), V(.086,.036,.022), .0050, .0062), cone(q, V(.110,.026,.092), V(.156,.034,.026), .0050, .0062)); st = np.minimum(st, cone(q, V(.109,.020,.094), V(.109,.034,.088), .0040, .0045)); k = 1-smooth(.0012,.0026,st); col = mix(col, C['shoe'], k); SKIN_[0] = np.maximum(SKIN_[0]*(p[:,1]>.1), k*.6)
        for x,z in ((.098,.1415),(.1155,.1385),(.1295,.1300),(.142,.1185),(.153,.1050)): nl = np.linalg.norm((q-V(x,.040,z))*V(1,1.2,.9),axis=1); col = mix(col, V(.55,.33,.27) if NAME not in ('tesia','nena') else V(.42,.03,.05), (1-smooth(.0050,.0068,nl))*.85)
    sl = 1-smooth(.0205,.0225,p[:,1]); col = mix(col, C['shoe']*.8, sl); SKIN_[0] = np.maximum(SKIN_[0], sl*.6); return col, np.zeros(len(p)), soak(p, inside(p, f_pelvis), f_pelvis)
def p_arm(p):
    q = mir(p); col = np.tile(SKINC,(len(p),1))*(.90+.20*n01(p,48))[:,None]; el = np.exp(-(np.linalg.norm(q-A[1]-V(0,0,-.035),axis=1)/.022)**2); col = mix(col, SKINC*V(.68,.55,.54), el*.75)
    if C['sleeve']: k = np.maximum(1-smooth(.0006,.0018,sleeve(q)), ((q-A[0])@AD<C['sleeve']*.55)*1.); cc = cloth(p, C['top']); cc = mix(cc, C['top']*.6, np.exp(-(((q-A[0])@AD-C['sleeve']+.016)/.0014)**2)*.8); col = mix(col, cc, k); SKIN_[0] = k
    return col, np.zeros(len(p)), soak(p, inside(p, f_torso), f_torso)
def p_hand(p):
    q = local(mir(p), A[2], HR); col = np.tile(SKINC,(len(p),1))*(.90+.20*n01(p,75))[:,None]; palm = 1-smooth(-.012,.002,q[:,0]); col = mix(col, SKINC*V(1.25,1.12,1.10), palm)
    for i,(a,b,c) in enumerate(DIG): e = c+u(c-b)*.003; d = np.linalg.norm((q-e-V(.0065,0,0) if i<4 else q-e-V(.004,.005,0))*V(1.2,1,.75),axis=1); col = mix(col, V(.60,.36,.29), (1-smooth(.0045,.0062,d))*.8); kn = np.linalg.norm(q-b-V(.007,0,0),axis=1); col = mix(col, SKINC*.72, (1-smooth(.003,.010,kn))*.5)
    return col, np.zeros(len(p)), np.zeros(len(p))
def p_head(p, n):
    h = p-HD; col, fur, hr = FACE.paint(h, n, SKINC); m = inside(p, f_torso)*(h[:,1]<-.135); HAIR[0] = hr; return col, fur*(1-m), m
HAIR = [None]
one = lambda n: (lambda p: {n: np.ones(len(p))})
def chain(names, sig):
    def W(p): d = [seg_dist(p,*SEG[n]) for n in names]; m = np.min(d,0); return {n: np.exp(-(x-m)/sig) for n,x in zip(names,d)}
    return W
def whead(p): return FACE.weights(p, HD)
def wskirt(p): k = smooth(.92,.50,p[:,1])*.80; s = smooth(-.07,.07,p[:,0]); return {'pelvis':1-k,'legUpL':k*s,'legUpR':k*(1-s)}
part('Torso', f_torso, V(-.31,.88,-.18), V(.31,1.56,.23), .0042, 60000, p_torso, one('torso'))
part('Pelvis', f_pelvis, V(-.23,.76,-.19), V(.23,1.06,.19), .0062, 3500, p_pelvis, one('pelvis'))
if SK:
    vs, fs, o = [], [], 0
    for off,na,ny in ((0,240,96),(-.006,72,20)):      # outside, then a coarser lining
        a = np.arange(na)/na*2*np.pi
        for i in range(ny): k = i/(ny-1); y = 1.005+(SK-1.005)*k; rr = skr(k,a)+off; vs.append(np.column_stack([rr*np.cos(a), np.full(na,y)+.005*np.sin(a*8)*k, rr*np.sin(a)/1.16+.006]))
        for i in range(ny-1):
            for j in range(na): A_, B_, C_, D_ = o+i*na+j, o+i*na+(j+1)%na, o+(i+1)*na+(j+1)%na, o+(i+1)*na+j; fs.append((A_,B_,C_,D_) if off == 0 else (A_,D_,C_,B_))
        o += na*ny
    vs = np.concatenate(vs)
    ob, p = decimated('Skirt', vs, np.array(fs), 10**6); n = vnormals(ob); col, fur, m = p_skirt(p); a = np.arctan2(p[:,2],p[:,0]); k = np.clip((1.005-p[:,1])/(1.005-SK),0,1); gv = np.sin(a*8+np.sin(a*3)*1.2); col = col*(.80+.20*gv*np.minimum(k*3,1))[:,None]; col = mix(col, C['bot']*.62, np.exp(-((p[:,1]-SK-.020)/.0020)**2)*.8+(1-smooth(.02,.045,1.005-p[:,1]))*.55); ins = (n[:,0]*p[:,0]+n[:,2]*p[:,2]<0)*1.; col = mix(col, C['bot']*.35, ins*.8); finish(ob, col, fur, wskirt(p), m, np.full(len(p),.5))
hd = part('Head', f_headw, HD+V(-.125,-.262,-.190), HD+V(.125,.185,.150), .0018, 34000, p_head, whead); strands(NAME, FACE, HD, (hd[0], hd[1], HAIR[0], *hd[2]), {'long':5000,'curlers':1800,'bun':2400}.get(FACE.F['hair'],4200), rng)
for s,sx in (('L',1),('R',-1)):
    fl = lambda lo, hi: (lo,hi) if sx>0 else (V(-hi[0],lo[1],lo[2]),V(-lo[0],hi[1],hi[2]))
    part('Leg'+s, f_leg, *fl(V(.02,-.01,-.13), V(.21,.99,.20)), .0044, 9000, p_leg, chain([n+s for n in('legUp','legLo','foot')], .016))
    part('Arm'+s, f_arm, *fl(V(.09,.78,-.11), V(.42,1.46,.13)), .0032, 7000, p_arm, chain([n+s for n in('armUp','armLo','hand')], .012))
    def wg(p, s=s, sx=sx):
        q = local(p*V(sx,1,1), A[2], HR); W = {'hand'+s: (seg_dist(q,V(0,0,-.03),V(0,0,.060))-.018)}
        for i,(x,y,z) in enumerate(DIG): W[f'fg{s}{i}0'] = seg_dist(q,x+(y-x)*.12,y); W[f'fg{s}{i}1'] = seg_dist(q,y,z)
        m = np.min(list(W.values()),0); return {k: np.exp(-(x-m)/.0028) for k,x in W.items()}
    part('Glove'+s, f_hand, *fl(V(.27,.60,-.09), V(.42,.93,.16)), .0021, 7000, p_hand, wg)
def bone(name, b, a, e, r):
    d = u(e-a); L_ = np.linalg.norm(e-a); f = lambda P: smax(smin(cone(P,a,e,r,r*.9), sph(P,a+d*L_*.12,r*1.1), .01)+.0012*np.sin(P[:,0]*900)*np.sin(P[:,2]*800), ((P-a)@d)-L_+.012*np.sin(P[:,0]*420+P[:,2]*510), .002)
    lo = np.minimum(a,e)-r*1.6; hi = np.maximum(a,e)+r*1.6; v, fc = surface_nets(f, lo, hi, .0032); ob, p = decimated(name, v, fc, 300); t = np.clip(((p-a)@d)/L_,0,1); finish(ob, mix(np.tile(V(.62,.52,.38),(len(p),1)), V(.20,.02,.02), np.clip(1.1-t*1.3,0,1)), np.zeros(len(p)), {b: np.ones(len(p))}, .55*np.ones(len(p)))
if NAME == 'you':
    bone('BoneSpine','torso', V(0,1.02,-.045), V(0,.905,-.040), .019); bone('BoneNeck','torso', V(0,1.44,-.030), V(0,1.525,-.026), .0150)
    for s,sx in (('L',1),('R',-1)): m = V(sx,1,1); bone('BoneLeg'+s,'legUp'+s, V(.095,.82,0)*m, V(.090,.915,0)*m, .0150); bone('BoneArm'+s,'armUp'+s, (A[0]+u(A[1]-A[0])*.085)*m, (A[0]-u(A[1]-A[0])*.020)*m, .0120)
export(NAME, {'seg': {k:[a.tolist(),b.tolist()] for k,(a,b) in SEG.items()}, 'eye': (FACE.EYE*FACE.K).tolist(), 'eyeR': RE*FACE.K, 'jawHinge': (FACE.JH*FACE.K).tolist(), 'skin': SKINC.tolist()})
