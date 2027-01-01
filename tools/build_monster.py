"""Builds monster Mittens -> public/models/monster.glb.  Run: blender -b --factory-startup -P tools/build_monster.py
Sculpted in her hunched standing pose at full size (about 2.2 m). Same coordinates as build_cat.py."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sdf import *
import bmesh
SEG = {}
def seg(n, a, b): SEG[n] = (np.asarray(a, float), np.asarray(b, float))
S = [V(0,1.02,-.34), V(0,1.14,-.26), V(0,1.42,-.17), V(0,1.76,.08), V(0,1.84,.36)]
HEAD = V(0,1.86,.46)
for n,i in (('pelvis',0),('spine',1),('chest',2),('neck',3)): seg(n, S[i], S[i+1])
TAIL = [V(0,1.03,-.36),V(0,.95,-.51),V(0,.76,-.60),V(0,.55,-.60),V(0,.36,-.54),V(0,.20,-.46)]; TR = [.050,.040,.032,.026,.019,.010]
for i in range(5): seg(f'tail{i}', TAIL[i], TAIL[i+1])
A = [V(.235,1.66,.09), V(.330,1.18,.10), V(.300,.70,.24), V(.300,.575,.285)]
L = [V(.135,1.04,-.27), V(.185,.66,.02), V(.175,.30,-.22), V(.185,.03,-.02)]
FL = [.108,.088,.066]; FR = [.0225,.0190,.0160,.0112]
for s, sx in (('L',1),('R',-1)):
    m = V(sx,1,1)
    for n,i in (('armUp',0),('armLo',1),('hand',2)): seg(n+s, A[i]*m, A[i+1]*m)
    for n,i in (('legUp',0),('legLo',1),('foot',2)): seg(n+s, L[i]*m, L[i+1]*m)
    for i in range(4):                                    # fingers are modelled off to the side, posed in the game
        o = V(sx*(.70+.10*i), .30, 0); z = 0
        for j,l in enumerate(FL): seg(f'fing{s}{i}{j}', o+V(0,0,z), o+V(0,0,z+l)); z += l
HK = 1.30                                                 # the head is sculpted at one size and worn at another
JH = V(0,-.045,-.005); OPEN = 45.; RJ = rot('x', OPEN)
seg('head', HEAD, HEAD+V(0,0,.1)); seg('jaw', HEAD+JH*HK, HEAD+JH*HK+V(0,0,.1))

# ---------------------------------------------------------------- body: a heavy, hunched thing. Barrel ribs, a hump of muscle over the shoulders, arms like a gorilla
RIBC = V(0,1.545,-.035); RIBR = rot('x', 36)
def f_core(p):
    d = ell(local(p, RIBC, RIBR), V(0,0,0), (.232,.290,.222))
    d = smin(d, ell(local(p, V(0,1.770,-.045), rot('x',28)), V(0,0,0), (.215,.150,.170)), .10)       # the hump
    d = smin(d, cone(p, V(.06,1.80,.02), V(.215,1.700,.055), .115, .095), .08)
    d = smin(d, cone(p, V(0,1.38,-.150), V(0,1.17,-.235), .158, .146), .12)
    d = smin(d, ell(p, V(0,1.090,-.285), (.182,.150,.158)), .08)
    d = smin(d, ell(p, V(0,1.275,-.085), (.135,.140,.110)), .09)                     # a belly that hangs
    return smin(d, cone(p, S[3]+V(0,.0,.0), S[4]+V(0,-.01,.0), .165, .128), .10)
SPINE = []
for a, b in zip(S[:-1], S[1:]):
    t = (b-a)/np.linalg.norm(b-a); dors = V(0, t[2], -t[1])
    for k in np.arange(0, np.linalg.norm(b-a), .058):
        r = np.linspace(.02,.50,160); q = a+t*k+r[:,None]*dors; SPINE.append((q[np.argmax(f_core(q) > -.004)], dors))
WOUND = V(.225,1.475,.045)                                  # her left side is torn open down to the ribs
def f_wound(P): return ell(local(P, WOUND, RIBR@rot('z',4)), V(0,0,0), (.060,.135,.105))
def f_ribs(P):
    d = np.full(len(P), 9.)
    for i in range(5):
        y = 1.575-.047*i; pts = [V(.175-.004*i,y+.040,-.090), V(.226-.007*i,y+.012,-.010), V(.222-.010*i,y-.022,.080), V(.150-.012*i,y-.050,.158)]
        for a, b in zip(pts[:-1], pts[1:]): d = np.minimum(d, cone(P, a, b, .0125, .0115))
    return d
def f_body(P):
    p = mir(P); d = f_core(p); q = local(p, RIBC, RIBR)
    u = q[:,1]+.42*q[:,2]                                 # ribs slope down toward the front
    mask = smooth(.075,.13,p[:,0])*smooth(-.29,-.20,q[:,1])*(1-smooth(.02,.10,q[:,1]))
    d = d - .0095*mask*np.sin(u*2*math.pi/.058) + .003*mask
    for c, dr in SPINE: d = smin(d, cone(p, c-dr*.012, c+dr*.018, .024, .010), .024)   # bone pushing up through the back
    d = smin(d, ell(local(p, V(.105,1.640,.135), rot('x',18)@rot('z',14)), V(0,0,0), (.110,.085,.062)), .045)   # chest
    d = smin(d, cone(p, V(.095,1.14,-.330), V(.168,1.140,-.200), .040, .044), .05)   # hip bones
    d = smin(d, cone(p, V(.105,1.845,-.045), V(.185,1.630,-.165), .052, .040), .05)  # shoulder blades
    a = smin(cone(p, A[0], A[1], .094, .060), sph(p, A[0]+V(.012,.015,.0), .118), .07)
    a = smin(a, ell(local(p, V(.292,1.44,.128), rot('x',-2)@rot('z',11)), V(0,0,0), (.066,.150,.074)), .04)
    a = smin(a, ell(local(p, V(.300,1.40,.050), rot('x',2)@rot('z',11)), V(0,0,0), (.060,.160,.062)), .04)
    a = smin(a, cone(p, A[1]+V(.006,.0,-.018), A[1]+V(.012,-.012,-.050), .054, .024), .03)     # elbow spur
    a = smin(a, cone(p, A[1], A[2], .062, .042), .03); a = smin(a, ell(local(p, V(.330,1.040,.142), rot('x',-16)@rot('z',-3)), V(0,0,0), (.072,.165,.074)), .04)
    a = smin(a, sph(p, A[2]+V(.008,.004,-.004), .050), .025)
    for i in range(4): a = smin(a, cone(p, A[2]+V((i-1.5)*.010,-.01,.004), A[3]+V((i-1.5)*.031,-.004,.002), .0300, .0250), .014)
    a = a - .0022*np.sin(p[:,1]*95+p[:,2]*60)*smooth(1.12,1.0,p[:,1])*smooth(.70,.80,p[:,1])   # tendons
    d = smin(d, a, .06)
    b = cone(p, L[0], L[1], .138, .078); b = smin(b, ell(local(p, V(.170,.885,-.180), rot('x',-37)), V(0,0,0), (.104,.200,.128)), .06)
    b = smin(b, sph(p, L[1]+V(0,.006,.010), .080), .035); b = smin(b, cone(p, L[1], L[2], .070, .042), .04)
    b = smin(b, ell(local(p, V(.182,.520,-.100), rot('x',33)), V(0,0,0), (.066,.140,.076)), .05); b = smin(b, cone(p, L[2]+V(0,.02,-.018), L[2]+V(0,.05,-.050), .044, .022), .03)
    b = smin(b, cone(p, L[2], V(.185,.085,-.125), .046, .056), .035)
    paw = ell(p, V(.185,.055,-.060), (.082,.052,.118))
    for tx,tz in ((-.062,.030),(-.0215,.064),(.0215,.064),(.062,.030)): paw = smin(paw, ell(p, V(.185+tx,.038,tz), (.0285,.0350,.0460)), .012)
    b = smin(b, paw, .045); d = smin(d, b, .07)
    t = cone(p, TAIL[0]+V(0,0,.05), TAIL[1], .062, TR[1])
    for i in range(1,5): t = smin(t, cone(p, TAIL[i], TAIL[i+1], TR[i], TR[i+1]), .02)
    d = smin(d, t, .05)
    n = wob(P,38); d = d + .0030*n + .0016*wob(P[:,[2,0,1]],83)                                  # lumps under the skin
    d = np.minimum(sub(d, f_wound(P)+.010*wob(P,70), .010), np.maximum(f_ribs(P), f_wound(P)-.030))
    return smax(d, -(P[:,1]-.002), .010)

# ---------------------------------------------------------------- head (head space, metres): a cat's skull with the skin pulled over it too tight
def arc(n, w, z0, dz, y0, lift, mx=100):
    out = []
    for a in np.linspace(-1, 1, n):
        r = math.radians(a*mx); out.append(V(w*math.sin(r), y0+lift*abs(a)**2.5, z0+dz*math.cos(r)))
    return out
UP = arc(25, .0740, .014, .164, -.0560, .036, 108); LOW = arc(25, .0650, .012, .158, -.0930, .058, 108)
def jaw_l(p): return (p-JH) @ RJ + JH
def jaw_w(q): return RJ @ (np.asarray(q)-JH) + JH
EYE = V(.0480,.0300,.0790); EYER = .0105
def f_mouth(p):
    a = ell(p, V(0,-.0740,.0680), (.0620,.0270,.1110)); b = ell(jaw_l(p), V(0,-.0740,.0650), (.0550,.0250,.1060))
    c = ell(local(p, JH, rot('x',OPEN*.5)), V(0,-.012,.0760), (.0670,.0520,.0980))
    return smin(smin(a, b, .02), c, .02)
def ear(p, base, R, L_, w, thick):
    q = local(p, base, R)*V(1,1,1/thick); d = cone(q, V(0,-.01,0), V(0,L_,0), w, .004)*thick
    return sub(d, cone(q+V(0,-.005,-w*.62), V(0,0,0), V(0,L_*.92,0), w*.80, .002)*thick, .004)
def f_skin(p): return ell(local(p, EYE+V(.002,.004,.018), rot('z',24)), V(0,0,0), (.0310,.0190,.034))              # the pits her eyes sit in
def f_head(P):
    p = mir(P)
    d = ell(p, V(0,.040,-.034), (.104,.086,.120))
    d = smin(d, cone(p, V(0,.030,.040), V(0,-.012,.142), .074, .042), .05)
    d = smin(d, ell(local(p, V(.026,-.030,.146), rot('y',24)), V(0,0,0), (.036,.029,.042)), .022)     # the pads her whiskers grew from
    d = smin(d, cone(p, V(.074,-.006,.058), V(.098,.022,-.030), .025, .022), .030)                   # cheekbones
    d = smin(d, cone(p, V(.010,.048,.122), V(.070,.082,.062), .0190, .0110), .034)                   # brow, low in the middle
    d = smin(d, cone(p, V(0,.100,.020), V(0,.044,.122), .020, .013), .035)
    d = smin(d, ell(p, V(0,-.036,.074), (.074,.026,.098)), .022)
    for i in range(12,24): d = smin(d, cone(p, UP[i], UP[i+1], .0135, .0135), .016)
    d = smin(d, cone(p, V(0,.005,-.085), V(0,-.030,-.150), .112, .110), .06)
    q = jaw_l(p); j = ell(q, V(0,-.1020,.062), (.063,.022,.113))
    for i in range(12,24): j = smin(j, cone(q, LOW[i], LOW[i+1], .0125, .0125), .014)
    j = smin(j, ell(q, V(0,-.112,.160), (.030,.020,.024)), .02)
    d = smin(d, j, .020)
    d = sub(d, ell(local(p, V(.088,-.030,.012), rot('y',10)), V(0,0,0), (.016,.030,.036)), .020)      # hollow cheeks
    d = sub(d, f_mouth(p), .007)
    d = sub(d, f_skin(p), .012)
    d = smin(d, sub(sph(p, EYE, EYER+.0032), ell(p, EYE+V(.004,-.001,.012), (.0125,.0060,.014)), .003), .006)
    d = sub(d, sph(p, EYE, EYER-.001), .001)
    nz = smin(cone(p, V(0,-.004,.180), V(.0115,.004,.175), .0105, .0070), sph(p, V(0,-.0135,.1780), .0085), .008); d = smin(d, nz, .007)     # nose
    d = sub(d, cone(p, V(.0090,-.0060,.196), V(.0150,.0010,.172), .0052, .0036), .003); d = sub(d, cone(p, V(0,-.020,.194), V(0,-.052,.182), .0030, .0034), .004)
    # the snarl: folds between the nose and the eyes, and cracks in the skin
    fold = np.exp(-((p[:,2]-.118)/.034)**2)*np.exp(-((p[:,1]-.030)/.040)**2); d = d + .0026*fold*np.sin(p[:,2]*300+p[:,1]*210+p[:,0]*120)
    fold = np.exp(-((p[:,0]-.066)/.020)**2)*np.exp(-((p[:,1]+.012)/.026)**2)*(p[:,2]>.02); d = d + .0018*fold*np.sin(p[:,1]*420-p[:,2]*140)
    d = d + .0010*wob(P,75) + .0006*wob(P[:,[1,2,0]],170)
    e = ear(p, V(.070,.112,-.030), rot('y',30)@rot('z',-38)@rot('x',-28), .150, .046, .42)
    for c, r in ((V(.172,.176,-.084),.022),(V(.120,.190,-.080),.012),(V(-.140,.150,-.070),.014),(V(-.190,.215,-.115),.034)): e = sub(e, sph(P, c, r), .002)
    return smin(d, e, .018)

make_rig(SEG)
SKIN = V(.058,.052,.052); COAT = V(.0100,.0095,.0105); PALE = V(.560,.440,.390); BLOOD = V(.115,.0035,.0045); FLESH = V(.200,.018,.020)
def fbm(p, s): return wob(p,s)*.5+wob(p[:,[1,2,0]]+.3,s*2.1)*.3+wob(p[:,[2,0,1]]+.7,s*4.3)*.2

# body mesh
v, f = surface_nets(f_body, V(-.50,-.01,-.72), V(.50,2.14,.56), .0072)
ob, p = decimated('MBody', v, f, 40000); q = mir(p); nrm = vnormals(ob)
W = {}
for n,(a,b) in SEG.items():
    if n in ('head','jaw') or n[:4]=='fing': continue
    core = n in ('pelvis','spine','chest','neck'); W[n] = (seg_dist(p,a,b)-(.165 if core else .066 if n[:5]=='armUp' else .085 if n[:5]=='legUp' else .03 if n[:5] in ('armLo','legLo') else 0), .040 if core else .018)
dm = np.min([d for d,_ in W.values()], 0); WW = {}
for n,(d,s) in W.items():
    x = np.exp(-(d-dm)/s)
    if n[-1] in 'LR': x = x*((p[:,0]>0) if n[-1]=='L' else (p[:,0]<=0))
    if n[:4]=='tail': x = x*(p[:,2]<-.355)
    WW[n] = x
back = smooth(-.2,.55,-nrm[:,2]*.75+nrm[:,1]*.65)
up = smooth(1.15,1.60,p[:,1]); ridge = (1-smooth(.04,.16,q[:,0]))*back*smooth(.95,1.20,p[:,1])
shag = smooth(.0,.6,-nrm[:,1]*.7-nrm[:,2]*.7)                                              # the underside of the arms and thighs hangs in rags
mane = np.clip(np.maximum(ridge*.8, up*(.35+.65*back)*(1-smooth(.26,.34,q[:,0]))), 0, 1); mane = np.maximum(mane, smooth(.20,.30,p[:,2])*(p[:,1]>1.6)*(.12+.88*smooth(.05,.12,q[:,0])))
mane = np.maximum(mane, .62*shag*((q[:,0]>.22)*(p[:,1]>.95)*(p[:,1]<1.62)+(p[:,1]>.50)*(p[:,1]<1.02)*(q[:,0]<.30)*(p[:,2]<.02)>0))
wn = f_wound(p)+.010*wob(p,70); open_ = 1-smooth(-.004,.014,wn); torn = 1-smooth(.0,.050,wn+fbm(p,45)*.03); ribs = 1-smooth(.0008,.0035,f_ribs(p))
fur = .36+.64*mane; hand = 1-smooth(.62,.90,p[:,1]); hand = hand*(q[:,0]>.24)*(p[:,2]>.12); fur = fur*(1-hand*.85)*(1-torn)
bony = np.exp(-(np.min([np.linalg.norm(q-c,axis=1) for c in (A[1],A[2],L[1],L[2])],0)/.075)**2)
q2 = local(q, RIBC, RIBR); belly = smooth(.2,.8,nrm[:,2])*(1-smooth(1.45,1.66,p[:,1]))*(p[:,1]>1.0); fur = fur*(1-.5*bony)*(1-.55*belly)
bare = smooth(.10,.24,wob(p,17)+.35*fbm(p,60))*(1-mane*.8); fur = fur*(1-.8*bare)                # patches where the fur has fallen out
col = mix(np.tile(COAT,(len(p),1)), SKIN, np.clip(.30+.45*bony+.40*belly+.6*hand-.6*mane+.5*bare+fbm(p,31)*.4,0,1))
col = mix(col, V(.105,.040,.040), np.clip(bare*.7+fbm(p,26)*.5,0,1)*(1-mane)*.7)
col = mix(col, V(.090,.0060,.0065), torn); col = mix(col, V(.150,.0080,.0085)*1.0, open_); col = mix(col, V(.44,.33,.20), ribs*open_*.92); col = mix(col, V(.10,.008,.008), ribs*open_*smooth(-.1,.5,fbm(p,90))*.6)
front = smooth(.05,.65,nrm[:,2]-.2*nrm[:,1])*(1-smooth(.09,.21,q[:,0]+fbm(p,34)*.09))*smooth(1.10,1.60,p[:,1])
under = (1-smooth(.0,.09,np.linalg.norm((p-WOUND+V(.03,.17,0))*V(1.2,.42,1),axis=1)+fbm(p,40)*.05-.03))*(p[:,0]>0)
blood = np.clip(front*.85+hand*.62+torn*.45*(1-ribs*.7)+under*.7, 0, 1)
ao = hollow(f_body, p, nrm, (.02,.05,.11)); col = col*(.22+.78*ao[:,None]**1.3)*(1+.35*wob(p,190))[:,None]
nb, kb = finish(ob, col, fur, WW, blood); body = (p, nrm, mane*(1-torn), nb, kb)

# head mesh
v, f = surface_nets(f_head, V(-.215,-.240,-.270), V(.215,.250,.210), .0027)
ob, p = decimated('MHead', v*HK+HEAD, f, 42000); h = (p-HEAD)/HK; q = mir(h); nrm = vnormals(ob)
fm = f_mouth(q); cav = 1-smooth(.0015,.0065,np.abs(fm)); n1 = fbm(h,60); n2 = fbm(h,140); n3 = wob(h,24)
half = local(q, JH, rot('x',OPEN*.5)); wj = (1-smooth(-.016,.016,half[:,1]))*smooth(-.035,.020,half[:,2])
isear = smooth(.120,.150,h[:,1]+.25*np.clip(q[:,0]-.06,0,None)); jq = jaw_l(q)
facez = h[:,2]-.004-.55*np.clip(q[:,0]-.070,0,None)+n1*.024-.50*np.clip(h[:,1]-.080,0,None)
face = smooth(-.014,.016,facez)*(1-isear)*(1-wj); jawf = wj*smooth(.020,.070,jq[:,2]+n1*.02); bald = np.maximum(face, jawf)
sock = f_skin(q); de = np.linalg.norm(q-EYE,axis=1)
bone_ = V(.445,.375,.315); ao = hollow(f_head, h, nrm, (.005,.013,.032))
col = mix(np.tile(COAT,(len(p),1)), bone_, bald)
col = mix(col, V(.36,.235,.215), np.clip(.45+n3*1.1+n1*.7,0,1)*bald*.70)                      # blotches
col = mix(col, V(.150,.120,.150), np.clip(n3*1.6-.15+n2*.5,0,1)*bald*.85)                       # bruises
vein = np.abs(np.sin(h[:,0]*95+np.sin(h[:,1]*70+h[:,2]*40)*1.9+n1*3)); col = mix(col, V(.20,.085,.120), (1-smooth(.0,.20,vein))*bald*smooth(-.02,.05,h[:,1]+.02*n3)*.80)
crack = np.abs(np.sin(h[:,1]*80+h[:,2]*46+np.sin(h[:,0]*130)*1.5+n1*4)); col = mix(col, V(.10,.030,.028), (1-smooth(.0,.09,crack))*bald*smooth(-.1,.25,n3+n1*.5)*.80)
col = mix(col, V(.20,.050,.055), (1-smooth(.004,.030,sock+n1*.012))*bald*.80); col = mix(col, V(.020,.006,.008), (1-smooth(-.006,.008,sock))*bald); col = mix(col, V(.008,.003,.003), 1-smooth(EYER,EYER+.005,de))
dirt = np.clip((1-ao)*1.5+n1*.5-.05,0,1)*bald; col = mix(col, V(.075,.030,.028), dirt*.92); grime = np.clip(1-smooth(.0,.060,facez+n1*.03),0,1)*bald; col = mix(col, V(.070,.040,.036), grime*.65)
nose = 1-smooth(0,.005,np.minimum(cone(q, V(0,-.004,.180), V(.0115,.004,.175), .0125, .0085), sph(q, V(0,-.0135,.1780), .0100))); col = mix(col, V(.085,.022,.024), nose*.95)
col = mix(col, V(.012,.003,.003), 1-smooth(.0040,.0070,seg_dist(q,V(.0090,-.0060,.196),V(.0150,.0010,.172)))); col = mix(col, V(.05,.010,.010), 1-smooth(.0026,.0050,seg_dist(q,V(0,-.020,.194),V(0,-.052,.182))))
pore = np.min([np.linalg.norm(q-V(x,y,z),axis=1) for x,y,z in ((.028,-.018,.186),(.038,-.024,.179),(.032,-.032,.188),(.044,-.036,.176),(.050,-.026,.166))],0); col = mix(col, V(.03,.008,.008), (1-smooth(.0014,.0034,pore))*(1-cav))   # where her whiskers were
rim = 1-smooth(.004,.030,np.abs(fm)+n1*.014); col = mix(col, V(.21,.028,.028), rim*(1-cav)*.90); col = mix(col, FLESH*V(.75,.6,.6), cav)
col = col*(1+.30*n2)[:,None]*(.35+.65*ao)[:,None]; col = mix(col, V(.060,.020,.022), isear*smooth(.1,.6,nrm[:,2])*.7)
fur = (1-bald)*(1-cav); fur = fur*np.where(isear>.5,.22,1.)*np.clip(.45+.55*(1-smooth(-.06,.03,h[:,2])),0,1)
tear_ = np.exp(-((q[:,0]-.047-.10*np.clip(.02-h[:,1],0,None))/.0055)**2)*smooth(.022,.010,h[:,1])*(h[:,1]>-.05)*(h[:,2]>.03)       # something has run down from her eyes
blood = np.clip((1-smooth(.006,.066,np.abs(fm)+n1*.022))*(1-smooth(-.050,.004,h[:,1])*.80*(1-wj)) + jawf*.78 + tear_*.62, 0, 1)*(1-cav*.4)*(1-isear)
manH = (1-bald)*(1-isear)*(1-smooth(-.02,.045,h[:,2]))*(1-cav)
nh, kh = finish(ob, col, fur, {'head': 1-wj, 'jaw': wj}, blood); head = (p, nrm, manH, nh, kh)

# ---------------------------------------------------------------- hard parts: teeth, claws, tongue, flesh strings
rng = np.random.default_rng(7); VS, FS, WS, CC, BB = [], [], [], [], []
def tube(pts, rad, n=8):
    vs, fs = [], []; pts = np.array(pts)
    for i,c in enumerate(pts):
        t = pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; t /= np.linalg.norm(t); s = np.cross(t, V(.31,.2,1.) if abs(t[2])<.8 else V(1,.2,.1)); s /= np.linalg.norm(s); u = np.cross(t, s)
        for j in range(n): a = 2*math.pi*j/n; vs.append(c+(s*math.cos(a)+u*math.sin(a))*rad[i])
    for i in range(len(pts)-1):
        for j in range(n): a=i*n+j; b=i*n+(j+1)%n; fs.append((a,b,b+n,a+n))
    fs.append(tuple(range(n))[::-1]); fs.append(tuple(range((len(pts)-1)*n,len(pts)*n))); return vs, fs
def push(vs, fs, w, cols, bl):
    o = len(VS); VS.extend(vs); FS.extend(tuple(i+o for i in f) for f in fs); WS.extend(w); CC.extend(cols); BB.extend(bl)
def tooth(base, d, ln, r, bend, to, w, c0=V(.30,.10,.06), c1=V(.70,.58,.38), bl=.75):
    d = d/np.linalg.norm(d); ks = np.linspace(0,1,7); pts = [to(base+d*ln*k+bend*k*k) for k in ks]; vs, fs = tube(pts, [r*(1-k)**.75+.0003 for k in ks])
    push(vs, fs, [w]*len(vs), [c0*(1-min(1,(i//8)/2.5))+c1*min(1,(i//8)/2.5) for i in range(len(vs))], [bl*(1-(i//8)/6.) for i in range(len(vs))])
hw = lambda x: np.asarray(x)*HK+HEAD
ups = arc(27, .0650, .016, .157, -.0530, .028, 105); los = arc(25, .0570, .012, .152, -.0970, .050, 103); TIPS = []
for i,b in enumerate(ups):                                 # two long fangs, then a crowd of needles that do not match
    k = abs(i-13); ln = {3:.066,2:.020,5:.040,7:.036,9:.028}.get(k, rng.uniform(.018,.034)); r = .0038+.062*max(0,ln-.015); d = V(rng.uniform(-.16,.16)+b[0]*1.6,-1,rng.uniform(-.05,.22))
    tooth(b, d, ln, r, V(0,0,-.16*ln), hw, {'head':1.})
    if k in (3,7,0): TIPS.append(('head', hw(b+d/np.linalg.norm(d)*ln)))
    if k > 3 and rng.random() < .6: d = V(rng.uniform(-.3,.3),-1,rng.uniform(-.2,.2)); tooth(b*V(.84,1,.90)+V(0,.004,0), d, rng.uniform(.012,.020), .0032, V(0,0,0), hw, {'head':1.})      # and a second row behind
for i,b in enumerate(los):
    k = abs(i-12); ln = {3:.062,5:.042,7:.034,1:.026}.get(k, rng.uniform(.016,.029)); r = .0034+.060*max(0,ln-.013); d = V(rng.uniform(-.16,.16)+b[0]*1.6,1,rng.uniform(-.05,.18))
    tooth(b+V(0,-.002,0), d, ln, r, V(0,0,-.16*ln), lambda x: hw(jaw_w(x)), {'jaw':1.})
    if k > 2 and rng.random() < .5: d = V(rng.uniform(-.3,.3),1,rng.uniform(-.2,.2)); tooth(b*V(.84,1,.90), d, rng.uniform(.010,.018), .0030, V(0,0,0), lambda x: hw(jaw_w(x)), {'jaw':1.})
for x in (-.022,0,.024): TIPS.append(('jaw', hw(jaw_w(V(x,-.128,.158)))))
for sx in (1,-1):                                          # torn cheek: strings of flesh from the upper to the lower jaw
    for a0,b0,r in ((22,22,.0050),(21,21,.0036),(20,21,.0026),(19,20,.0020)):
        u = UP[a0]*V(sx,1,1)+V(0,-.006,0); l = jaw_w(LOW[b0]*V(sx,1,1)+V(0,.008,0)); ks = np.linspace(0,1,9)
        vs, fs = tube([hw(u*(1-k)+l*k+V(-sx*.006*math.sin(k*math.pi),0,-.010*math.sin(k*math.pi))) for k in ks], [r*(1-.62*math.sin(k*math.pi)) for k in ks])
        push(vs, fs, [{'head':1-ks[i//8],'jaw':ks[i//8]} for i in range(len(vs))], [V(.24,.020,.022)]*len(vs), [.7]*len(vs))
ks = np.linspace(0,1,12); tp = [hw(jaw_w(V(.009*math.sin(k*5),-.080+.026*math.sin(k*3.0)-.016*k,.000+.164*k))) for k in ks]
vs, fs = tube(tp, [.029*(1-k**3.2)**.5*(.75+.25*math.sin(k*3))+.0015 for k in ks], 8); push(vs, fs, [{'jaw':1.}]*len(vs), [V(.17,.022,.026)]*len(vs), [.45]*len(vs))
for s,sx in (('L',1),('R',-1)):
    for tx,tz in ((-.062,.030),(-.0215,.064),(.0215,.064),(.062,.030)):
        tooth(V(sx*(.185+tx),.044,tz+.030), V(0,.10,1), .078, .0110, V(0,-.050,0), lambda x: x, {'foot'+s:1.}, V(.030,.022,.020), V(.012,.009,.009), .25)
def hard(name, VS, FS, WS, CC, BB, fur=0.):
    me = bpy.data.meshes.new(name); me.from_pydata(B2(np.array(VS)).tolist(), [], FS); me.update(); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ks = sorted({k for w in WS for k in w}); finish(ob, np.array(CC), np.full(len(VS), fur), {k: np.array([w.get(k,0.) for w in WS]) for k in ks}, np.array(BB)); return ob
hard('Teeth', VS, FS, WS, CC, BB)

# ---------------------------------------------------------------- mane: long loose hairs over the shell fur
VS, FS, WS, CC, BB = [], [], [], [], []
def hairs(src, count, lmin, lmax, wd=.0026):
    p, nrm, m, names, keep = src; pr = np.maximum(m,0)**1.5; pr = pr/pr.sum()
    for i in rng.choice(len(p), count, p=pr):
        ln = rng.uniform(lmin,lmax)*(.45+.55*m[i]); d = nrm[i]*.42+V(rng.normal(0,.20),rng.normal(0,.16)-.52,-.38+rng.normal(0,.18)); d /= np.linalg.norm(d)
        side = np.cross(d, V(0,1,0)+rng.normal(0,.3,3)); side /= np.linalg.norm(side); w = {names[k]: keep[i,k] for k in np.nonzero(keep[i])[0]}; o = len(VS); c = COAT*rng.uniform(.45,1.9)
        for j in range(5):
            k = j/4; c0 = p[i]-nrm[i]*.004+d*ln*k+V(0,-.55*ln*k*k,0); ww = wd*(1-k)+.0002; VS.extend((c0-side*ww, c0+side*ww)); WS.extend((w,w)); CC.extend((c,c)); BB.extend((0,0))
        for j in range(4): a = o+j*2; FS.append((a,a+1,a+3,a+2))
hairs(body, 5200, .080, .200); hairs(body, 1300, .150, .300, .0050); hairs(head, 1700, .060, .170)
me = bpy.data.meshes.new('Mane'); me.from_pydata(B2(np.array(VS)).tolist(), [], FS); me.update(); ob = bpy.data.objects.new('Mane', me); bpy.context.collection.objects.link(ob)
ks = sorted({k for w in WS for k in w}); finish(ob, np.array(CC), np.zeros(len(VS)), {k: np.array([w.get(k,0.) for w in WS]) for k in ks}, np.array(BB))

# ---------------------------------------------------------------- fingers
CLAW = .098; T = sum(FL); parts = []
def f_dig(P):
    z = 0; d = np.full(len(P),1e3)
    for j,l in enumerate(FL): d = smin(d, cone(P,V(0,0,z),V(0,0,z+l),FR[j]*.80,FR[j+1]*.80),.006); d = smin(d, sph(P,V(0,.0016,z),FR[j]*1.02),.009); z += l
    a = V(0,.001,z-.010); d = smin(d, cone(P,a,a+V(0,-.008,CLAW*.55),FR[-1]*.92,FR[-1]*.55),.003); return smin(d, cone(P,a+V(0,-.008,CLAW*.55),a+V(0,-.040,CLAW),FR[-1]*.55,.0006),.003)
DV, DF = surface_nets(f_dig, V(-.032,-.054,-.032), V(.032,.032,T+CLAW+.008), .0024)
for s in 'LR':
    for i in range(4):
        o = SEG[f'fing{s}{i}0'][0]; ob, p = decimated(f'F{s}{i}', DV+o, DF, 1700); h = p-o; ed = np.cumsum([0]+FL)
        t = smooth(T-.012,T+.004,h[:,2]); kn = np.max([1-smooth(.004,.018,np.abs(h[:,2]-z)) for z in ed[:-1]],0)
        col = mix(np.tile(V(.120,.092,.086),(len(p),1)), V(.200,.110,.098), kn*.6); col = mix(col, V(.014,.010,.010), t); w = {}
        for j in range(3): w[f'fing{s}{i}{j}'] = (smooth(ed[j]-.008,ed[j]+.008,h[:,2]) if j else 1.)*((1-smooth(ed[j+1]-.008,ed[j+1]+.008,h[:,2])) if j<2 else np.ones(len(p)))+1e-9
        finish(ob, col, .10*(1-t)*(1-kn)*(1-smooth(.02,.10,h[:,2])), w, np.clip(.25+.75*smooth(.08,T,h[:,2]),0,1)); parts.append(ob)
    TIPS.append((f'fing{s}12', SEG[f'fing{s}12'][1]+V(0,-.038,CLAW-.012))); TIPS.append((f'fing{s}22', SEG[f'fing{s}22'][1]+V(0,-.038,CLAW-.012)))
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); parts[0].name = 'Fingers'
export('monster', {'seg': {k:[a.tolist(),b.tolist()] for k,(a,b) in SEG.items()}, 'eye': (EYE*HK).tolist(), 'eyeR': EYER*HK, 'jawHinge': (JH*HK).tolist(), 'jawOpen': OPEN, 'fingers': FL, 'drips': [[b, p.tolist()] for b,p in TIPS]})
