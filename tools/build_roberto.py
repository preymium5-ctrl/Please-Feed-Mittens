"""Builds Roberto the cleaner -> public/models/roberto.glb.  Run: blender -b --factory-startup -P tools/build_roberto.py
He is made of separate closed parts. Wherever a part sits inside its neighbour it is painted as flesh, so nothing shows until he is pulled apart."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from folk import *
SEG = {}
def seg(n, a, b): SEG[n] = (np.asarray(a, float), np.asarray(b, float))
PV, WS, CK, NB, HD = V(0,.92,0), V(0,1.05,0), V(0,1.435,-.015), V(0,1.51,-.005), V(0,1.605,.015)
A = [V(.180,1.375,-.015), V(.262,1.115,-.025), V(.322,.878,.015), V(.342,.790,.035)]
L = [V(.092,.890,0), V(.108,.490,.012), V(.113,.090,-.020), V(.128,.030,.130)]
seg('pelvis',PV,WS); seg('torso',WS,CK); seg('neck',CK,NB); seg('head',HD,HD+V(0,0,.1)); JH = V(0,-.030,-.010); seg('rjaw',HD+JH,HD+JH+V(0,0,.1))
for s,sx in (('L',1),('R',-1)):
    m = V(sx,1,1)
    for n,i in (('armUp',0),('armLo',1),('hand',2)): seg(n+s, A[i]*m, A[i+1]*m)
    for n,i in (('legUp',0),('legLo',1),('foot',2)): seg(n+s, L[i]*m, L[i+1]*m)
u = lambda a: a/np.linalg.norm(a)
AX = u(A[3]-A[2]); XH = u(V(1,0,0)-AX*AX[0]); YH = np.cross(AX, XH); HR = np.stack([XH,YH,AX],1)    # hand frame: back of hand, thumb side, fingers
FB = [(V(0,.0325,.084),.036,.032),(V(0,.0110,.089),.040,.035),(V(0,-.0105,.086),.037,.032),(V(0,-.0315,.077),.029,.026)]
DIG = [(b, b+u(V(0,b[1]*1.6,.55))*l0, b+u(V(0,b[1]*1.6,.55))*(l0+l1)) for b,l0,l1 in FB]
tb = V(-.004,.027,.026); td = u(V(-.22,.66,.70)); DIG.append((tb, tb+td*.038, tb+td*.038+u(V(-.20,.45,.86))*.030))
hw = lambda q: A[2]+HR@q
for s_,sx in (('L',1),('R',-1)):
    for i,d in enumerate(DIG):
        for j in (0,1): seg(f'fg{s_}{i}{j}', hw(d[j])*V(sx,1,1), hw(d[j+1])*V(sx,1,1))
def wr(p, k, a): return a*np.sin(p[:,1]*k+np.sin(p[:,0]*31)*1.6+p[:,2]*22)      # cloth folds
def cloth(p, e=.0022):                              # overalls: bib, straps, waist
    x = np.abs(p[:,0]); s = lambda a, y: smooth(a-e, a+e, y)
    bib = (1-s(.100,x))*(1-s(1.316,p[:,1]))*(p[:,2]>-.02); strap = s(.060,x)*(1-s(.094,x))*(p[:,1]>1.05); return np.maximum(np.maximum(bib,strap), 1-s(1.121,p[:,1]))
def neckr(p): return np.sqrt((p[:,0]*1.02)**2+(p[:,2]+.017)**2)
def band(p): return smax(smax(np.abs(neckr(p)-.0665+.05*(p[:,1]-1.44))-.0042, p[:,1]-(1.459-.16*p[:,2]), .004), 1.405-p[:,1], .003)      # the shirt's collar
def f_torso(P):
    p = mir(P); d = ell(p, V(0,1.262,-.012), (.158,.190,.106)); d = smin(d, ell(p, V(0,1.085,.026), (.146,.130,.122)), .06); d = smin(d, ell(p, V(.070,1.300,.050), (.070,.052,.046)), .04); d = smin(d, cone(p, V(.070,1.350,-.075), V(.085,1.230,-.082), .034, .026), .05)
    d = smin(d, smin(cone(p, V(0,1.398,-.020), V(.168,1.376,-.015), .070, .0495), cone(p, V(.022,1.462,-.026), V(.120,1.408,-.022), .034, .040), .05), .045); d = smin(d, cone(p, V(0,1.405,-.022), V(0,1.436,-.018), .060, .047), .02); d = smin(d, band(p), .008)
    c = cloth(P); d = d+(fold(P,(.35,1,.3),26,.0055)*smooth(1.42,1.25,P[:,1])+fold(P,(-.6,.8,.1),34,.0040,17)*np.exp(-((p[:,0]-.13)/.05)**2))*(1-.45*c)-.0055*c
    bag = smax(np.abs(P[:,0]-.0)-.062, np.abs(P[:,1]-1.215)-.045, .004); return smax(d-.0022*(bag<0)*(P[:,2]>0), -(P[:,1]-.985), .004)
def f_pelvis(P):
    p = mir(P); d = ell(p, V(0,.940,.006), (.148,.140,.118)); d = smin(d, cone(p, V(.080,.90,0), V(.088,.860,.0), .086, .080), .03); d = smin(d, ell(p, V(.058,.895,-.052), (.082,.082,.072)), .04); d = d + fold(P,(.8,.6,.2),30,.0045)
    return smax(smax(d, P[:,1]-1.035, .012), -(P[:,1]-.775), .008)
def f_leg(P):
    p = mir(P); d = smin(cone(p, L[0]-V(0,.02,0), L[1], .081, .057), cone(p, L[1], L[2], .057, .053), .03); d = d + fold(p,(.5,1,-.3),30,.0075)*(.35+.65*np.exp(-((p[:,1]-.48)/.09)**2)+.9*np.exp(-((p[:,1]-.16)/.07)**2)+.6*smooth(.74,.84,p[:,1]))
    d = smin(d, ell(p, V(.114,.118,-.018), (.058,.022,.060)), .012)
    sh = smin(ell(p, V(.115,.045,-.030), (.041,.043,.055)), ell(p, V(.124,.034,.070), (.045,.036,.085)), .035); d = smin(d, sh, .006)
    d = smin(d, smax(ell(p, V(.120,.012,.030), (.050,.022,.138)), P[:,1]-.020, .003), .004)
    d = smin(d, sph(p, L[0]+V(.002,0,0), .0845), .02); return smax(d, -(P[:,1]-.001), .004)
def f_arm(P):
    p = mir(P); d = smin(cone(p, A[0], A[1], .046, .040), cone(p, A[1], A[2], .039, .0265), .02)
    d = smin(d, sph(p, A[2]+AX*.012, .024), .01)
    d = smin(d, sph(p, A[1]+V(.002,0,-.024), .0160), .016); D = u(A[1]-A[0]); s = smin(sph(p, A[0], .0530), cone(p, A[0], A[0]+D*.125, .0530, .0600), .01)+fold(p,(.9,.6,.3),40,.0040); s = smax(s, (p-A[0])@D-.128, .003); s = smax(s, -smax(cone(p, A[0]+D*.09, A[0]+D*.16, .0545, .0550), .095-(p-A[0])@D, .002), .001)
    return smin(smax(d, .03-(p-A[0])@D, .006), s, .0015)
def f_glove(P):
    q = local(mir(P), A[2], HR)
    d = ell(q, V(0,.001,.046), (.0165,.0405,.050)); d = smin(d, cone(q, V(0,0,-.020), V(0,0,.030), .0275, .024), .02); d = smin(d, ell(q, V(-.006,.022,.034), (.0150,.0190,.028)), .012)
    d = smin(d, sub(cone(q, V(0,0,-.082), V(0,0,-.012), .0455, .0335), cone(q, V(0,0,-.125), V(0,0,-.066), .0425, .0370), .003), .008)
    d = smax(d, -(q[:,2]+.078), .003)
    for i,(a,b,c) in enumerate(DIG):
        r = (.0112,.0100,.0088) if i<4 else (.0135,.0118,.0100); f = smin(cone(q,a-(b-a)*.35,b,r[0],r[1]), cone(q,b,c,r[1],r[2]), .003); f = smin(f, sph(q,b,r[1]*1.08), .003); d = smin(d, f, .0045 if i<4 else .010)
    return d + .0007*np.sin(q[:,2]*420)*(1-smooth(-.012,.0,q[:,2]))
FACE = Face('roberto', V(.026,.023,.022)); JH = FACE.JH; rng = np.random.default_rng(5)
def cap(p):                                             # a worn cloth cap: soft crown that sags to one side, a stitched peak
    k = smooth(.075,.135,p[:,1]); d = ell(p, V(.004,.076,-.018), (.0880,.0560,.1060)); d = smin(d, ell(p, V(.012,.108,-.022), (.0820,.0300,.0930)), .03); d = d+fold(p,(.5,.3,1),70,.0035,30)*k-.0016*(np.abs(p[:,1]-.074)<.009)
    pk = np.abs(p[:,1]-(.070-.9*np.clip(p[:,2]-.075,0,None)**1.35-1.6*p[:,0]**2))-.0032; pk = smax(pk, np.sqrt(p[:,0]**2+((p[:,2]-.040)*.86)**2)-.0860, .003); pk = smax(pk, .060-p[:,2], .01)
    return smin(smax(d, .060-p[:,1], .004), pk, .004)
def f_head(P): return smin(FACE.f(P), cap(P), .0015)
make_rig(SEG)
SHIRT, NAVY, SKINC, FLESH, GLOVE = V(.42,.39,.33), V(.018,.050,.075), V(.385,.212,.140), V(.16,.008,.010), V(.62,.40,.020)
def inside(p, *fs): return np.clip(np.max([1-smooth(-.011,-.005,f(p)) for f in fs],0),0,1)
def soak(p, m, *fs): d = np.min([f(p) for f in fs],0); return np.maximum(m, .62*(1-smooth(.0,.085,d+wob(p,60)*.02)))
def flesh(col, m, p): return col                       # the game turns these areas to flesh when the part is torn
f_headw = lambda P: f_head(P-HD)
def part(name, f, lo, hi, h, tris, paint, W):
    v, fc = surface_nets(f, lo, hi, h); ob, p = decimated(name, v, fc, tris); n = vnormals(ob); KIND[0] = np.ones(len(p)); col, fur, m = paint(p, n)
    if name != 'Head': col = col*(.38+.62*hollow(f, p, n, (.006,.016,.040))**1.15)[:,None]
    return p, n, finish(ob, col, fur, W(p), m*.9, 1-.5*np.clip(KIND[0],0,1))
P0 = lambda p: p
KIND = [None]; HAIR = [None]
def p_torso(p, n):
    q = mir(p); col = np.tile(SHIRT,(len(p),1))*(1+.10*np.sign(np.sin(p[:,0]*210)))[:,None]; bib = (1-smooth(.098,.101,q[:,0]))*(1-smooth(1.315,1.318,p[:,1]))*(p[:,2]>-.02); col = mix(col, NAVY, cloth(p, .0010)); col = mix(col, SKINC*.9, (neckr(p)<.0612)*(p[:,1]>1.425)*1.); col = mix(col, SHIRT*.62, np.exp(-((p[:,1]-(1.459-.16*p[:,2])+.0075)/.0011)**2)*(neckr(p)>.0665)*.8)
    btn = np.min([np.linalg.norm(q[:,:2]-c[:2],axis=1) for c in (V(.0785,1.300,0),)],0); col = mix(col, V(.55,.42,.16), (1-smooth(.0085,.0100,btn))*(p[:,2]>0)); hem = np.exp(-((p[:,1]-1.306)/.0025)**2)*bib; col = mix(col, V(.10,.14,.17), hem*.7)
    sm = np.minimum(np.abs(np.abs(P0(p)[:,0])-.062)+9*(np.abs(p[:,1]-1.215)>.047), np.minimum(np.abs(p[:,1]-1.170),np.abs(p[:,1]-1.258))+9*(np.abs(p[:,0])>.064)); col = mix(col, V(.16,.20,.22), (1-smooth(.0010,.0022,sm))*(p[:,2]>0)*.8); col = col*(.86+.28*n01(p,22))[:,None]; m = soak(p, inside(p, f_arm, f_pelvis, f_headw), f_arm, f_pelvis, f_headw); return flesh(col, m, p), np.zeros(len(p)), m
def p_pelvis(p, n): m = soak(p, inside(p, f_torso, f_leg), f_torso, f_leg); return flesh(np.tile(NAVY,(len(p),1))*(.86+.28*n01(p,22))[:,None], m, p), np.zeros(len(p)), m
def p_leg(p, n):
    q = mir(p); col = np.tile(NAVY,(len(p),1))*(.82+.32*n01(p,22))[:,None]; kn = np.exp(-(np.linalg.norm((q-V(.108,.500,.055))*V(1,.7,1),axis=1)/.045)**2); col = mix(col, V(.085,.105,.105), kn*(.4+.6*n01(p,90))); sh = 1-smooth(.092,.098,p[:,1]+.0); col = mix(col, V(.012,.011,.011), sh*(ell(mir(p),V(.114,.118,-.018),(.060,.024,.062))>0)); col = mix(col, V(.20,.18,.15), 1-smooth(.018,.021,p[:,1]))
    m = soak(p, inside(p, f_pelvis), f_pelvis); return flesh(col, m, p), np.zeros(len(p)), m
def p_arm(p, n):
    q = mir(p); col = np.tile(SKINC,(len(p),1))*(.90+.20*n01(p,48))[:,None]; g = np.zeros(len(p)); D = u(A[1]-A[0]); sl = (1-smooth(.1275,.1290,(q-A[0])@D))*smooth(-.004,-.002,smooth(0,1,0)*0-.0+(np.linalg.norm(np.cross(q-A[0],D),axis=1)-.050)); sl = np.maximum(sl,((q-A[0])@D<.115)*1.); col = mix(col, SHIRT*(1+.10*np.sign(np.sin(p[:,0]*210)))[:,None], np.clip(sl,0,1)); KIND[0] = np.clip(sl,0,1); m = soak(p, inside(p, f_torso), f_torso)
    return flesh(col, m, p), .10*(1-g)*(1-m)*(1-sl)*(q[:,1]<1.2), m
def p_glove(p, n): q = local(mir(p), A[2], HR); return np.tile(GLOVE,(len(p),1))*(1+.10*wob(p,120))[:,None]*(1-.25*(1-smooth(-.02,.02,q[:,2]))*0)[:,None], np.zeros(len(p)), np.zeros(len(p))
def p_head(p, n):
    h = p-HD; col, fur, hr = FACE.paint(h, n, SKINC); c = 1-smooth(.0004,.0020,cap(h)); hr = hr*(1-c); fur = fur*(1-c); cc = np.tile(NAVY*1.35,(len(p),1))*(.75+.40*n01(h,60))[:,None]; bd = 1-smooth(.0070,.0085,np.abs(h[:,1]-.074)); cc = mix(cc, V(.13,.090,.030), bd*(h[:,2]<.10)); cc = mix(cc, V(.10,.12,.12), np.clip(n01(h,40)-.55,0,1)*1.3); cc = cc*(.40+.60*hollow(cap,h,n,(.004,.012)))[:,None]; col = mix(col, cc, c)
    KIND[0] = c; HAIR[0] = hr; m = inside(p, f_torso)*(h[:,1]<-.135); return flesh(col, m, p), fur*(1-m), m
one = lambda n: (lambda p: {n: np.ones(len(p))})
def chain(names, sig):
    def W(p): d = [seg_dist(p,*SEG[n]) for n in names]; m = np.min(d,0); return {n: np.exp(-(x-m)/sig) for n,x in zip(names,d)}
    return W
def whead(p): return FACE.weights(p, HD)
part('Torso', f_torso, V(-.31,.97,-.15), V(.31,1.56,.18), .0036, 34000, p_torso, one('torso'))
part('Pelvis', f_pelvis, V(-.21,.76,-.15), V(.21,1.06,.15), .0050, 5000, p_pelvis, one('pelvis'))
hd = part('Head', f_headw, HD+V(-.125,-.262,-.145), HD+V(.125,.165,.190), .0018, 34000, p_head, whead); strands('roberto', FACE, HD, (hd[0], hd[1], HAIR[0], *hd[2]), 1600, rng)
for s,sx in (('L',1),('R',-1)):
    lo, hi = (V(.02,-.01,-.13), V(.20,.99,.20)); a, b = (lo,hi) if sx>0 else (V(-hi[0],lo[1],lo[2]),V(-lo[0],hi[1],hi[2])); part('Leg'+s, f_leg, a, b, .0050, 6000, p_leg, chain([n+s for n in('legUp','legLo','foot')], .016))
    lo, hi = (V(.09,.68,-.11), V(.42,1.46,.13)); a, b = (lo,hi) if sx>0 else (V(-hi[0],lo[1],lo[2]),V(-lo[0],hi[1],hi[2])); part('Arm'+s, f_arm, a, b, .0032, 9000, p_arm, chain([n+s for n in('armUp','armLo','hand')], .012))
    lo, hi = (V(.27,.60,-.09), V(.42,.99,.16)); a, b = (lo,hi) if sx>0 else (V(-hi[0],lo[1],lo[2]),V(-lo[0],hi[1],hi[2]))
    def wg(p, s=s, sx=sx):
        q = local(p*V(sx,1,1), A[2], HR); W = {'hand'+s: (seg_dist(q,V(0,0,-.03),V(0,0,.060))-.018)}
        for i,(x,y,z) in enumerate(DIG): W[f'fg{s}{i}0'] = seg_dist(q,x+(y-x)*.12,y); W[f'fg{s}{i}1'] = seg_dist(q,y,z)
        m = np.min(list(W.values()),0); return {k: np.exp(-(x-m)/.0028) for k,x in W.items()}
    part('Glove'+s, f_glove, a, b, .0021, 11000, p_glove, wg)
# broken bones, hidden inside the neighbouring part until it is gone
def bone(name, b, a, e, r):
    d = u(e-a); L_ = np.linalg.norm(e-a); f = lambda P: smax(smin(cone(P,a,e,r,r*.9), sph(P,a+d*L_*.12,r*1.1), .01)+.0012*np.sin(P[:,0]*900)*np.sin(P[:,2]*800), ((P-a)@d)-L_+.012*np.sin(P[:,0]*420+P[:,2]*510), .002)
    lo = np.minimum(a,e)-r*1.6; hi = np.maximum(a,e)+r*1.6; v, fc = surface_nets(f, lo, hi, .0032); ob, p = decimated(name, v, fc, 500); t = np.clip(((p-a)@d)/L_,0,1); finish(ob, mix(np.tile(V(.62,.52,.38),(len(p),1)), V(.20,.02,.02), np.clip(1.1-t*1.3,0,1)), np.zeros(len(p)), {b: np.ones(len(p))}, .55*np.ones(len(p)))
bone('BoneSpine','torso', V(0,1.02,-.045), V(0,.905,-.040), .019); bone('BoneNeck','torso', V(0,1.44,-.030), V(0,1.525,-.026), .0150)
for s,sx in (('L',1),('R',-1)): m = V(sx,1,1); bone('BoneLeg'+s,'legUp'+s, V(.095,.82,0)*m, V(.090,.915,0)*m, .0150); bone('BoneArm'+s,'armUp'+s, (A[0]+u(A[1]-A[0])*.085)*m, (A[0]-u(A[1]-A[0])*.020)*m, .0120)
export('roberto', {'seg': {k:[a.tolist(),b.tolist()] for k,(a,b) in SEG.items()}, 'eye': FACE.EYE.tolist(), 'eyeR': RE, 'jawHinge': JH.tolist(), 'skin': SKINC.tolist()})
