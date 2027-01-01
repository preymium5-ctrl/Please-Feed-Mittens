"""Builds normal Mittens -> public/models/mittens.glb.  Run: blender -b --factory-startup -P tools/build_cat.py
Coordinates: x side, y up, z forward (metres). The monster is in build_monster.py."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sdf import *
# ---------------------------------------------------------------- rig: every bone is a segment a->b
HEAD = V(0, .338, .232)
SEG = {}
def seg(n, a, b): SEG[n] = (np.asarray(a, float), np.asarray(b, float))
seg('pelvis', V(0,.240,-.185), V(0,.236,-.085)); seg('spine', V(0,.236,-.085), V(0,.236,.020))
seg('chest', V(0,.236,.020), V(0,.246,.125));    seg('neck', V(0,.246,.125), V(0,.318,.205))
TAIL = [V(0,.252,-.195),V(0,.262,-.258),V(0,.240,-.328),V(0,.216,-.396),V(0,.222,-.462),V(0,.262,-.512)]
TR = [.0155,.0125,.0115,.011,.0105,.0085]
for i in range(5): seg(f'tail{i}', TAIL[i], TAIL[i+1])
F = [V(.040,.208,.105),V(.047,.135,.072),V(.044,.046,.098),V(.044,.016,.128)]
B = [V(.038,.215,-.140),V(.054,.136,-.092),V(.048,.068,-.180),V(.048,.016,-.140)]
for s, sx in (('L',1),('R',-1)):
    m = V(sx,1,1)
    for n,i in (('armUp',0),('armLo',1),('hand',2)): seg(n+s, F[i]*m, F[i+1]*m)
    for n,i in (('legUp',0),('legLo',1),('foot',2)): seg(n+s, B[i]*m, B[i+1]*m)
seg('head', HEAD, HEAD+V(0,0,.05))

# ---------------------------------------------------------------- body
def f_body(P):
    p = mir(P)
    d = ell(p, V(0,.226,.070), (.050,.062,.092))
    d = smin(d, ell(p, V(0,.224,-.045), (.045,.050,.100)), .030)
    d = smin(d, ell(p, V(0,.234,-.140), (.045,.053,.062)), .030)
    d = smin(d, cone(p, V(0,.248,.115), V(0,.322,.212), .050, .039), .035)
    f = smin(cone(p,F[0],F[1],.031,.0215), cone(p,F[1],F[2],.0205,.0158), .010)
    paw = ell(p, V(.044,.0165,.114), (.0180,.0150,.0230))
    for tx,tz in ((-.0125,.127),(-.0045,.1335),(.0045,.1335),(.0125,.127)): paw = smin(paw, sph(p, V(.044+tx,.0100,tz), .0074), .003)
    f = smin(f, paw, .012); d = smin(d, f, .022)
    b = smin(cone(p,B[0],B[1],.042,.0260), cone(p,B[1],B[2],.0215,.0140), .014)
    b = smin(b, cone(p,B[2],V(.048,.020,-.160),.0140,.0140), .008)
    paw = ell(p, V(.048,.0155,-.146), (.0165,.0140,.0270))
    for tx,tz in ((-.0115,-.128),(-.004,-.1215),(.004,-.1215),(.0115,-.128)): paw = smin(paw, sph(p, V(.048+tx,.0095,tz), .0070), .003)
    b = smin(b, paw, .012); d = smin(d, b, .022)
    t = cone(p,TAIL[0]+V(0,-.004,.02),TAIL[1],TR[0],TR[1])
    for i in range(1,5): t = smin(t, cone(p,TAIL[i],TAIL[i+1],TR[i],TR[i+1]), .004)
    d = smin(d, t, .016)
    return smax(d, -(P[:,1]-.0015), .004)

# ---------------------------------------------------------------- heads (head space)
def ear(p, base, R, L, w, thick, hollow=.80):
    q = local(p, base, R); q = q * V(1, 1, 1/thick)
    d = cone(q, V(0,-.004,0), V(0,L,0), w, .0022) * thick
    q2 = q + V(0,-.002,-w*.62)
    return sub(d, cone(q2, V(0,0,0), V(0,L*.90,0), w*hollow, .001) * thick, .0015)
EYE_N = V(.0205,.0070,.0330); EYE_NR = .0128
def f_headN(P):
    p = mir(P)
    d = ell(p, V(0,.003,-.004), (.0450,.0410,.0480))
    d = smin(d, ell(p, V(.0240,-.0120,.0080), (.0230,.0210,.0260)), .018)
    d = smin(d, cone(p, V(0,.013,.032), V(0,-.004,.0545), .0125, .0072), .014)
    d = smin(d, ell(p, V(.0095,-.0140,.0455), (.0125,.0100,.0130)), .007)
    d = smin(d, ell(p, V(0,-.0250,.0385), (.0120,.0085,.0130)), .006)
    d = smin(d, sph(p, EYE_N, EYE_NR+.0022), .009)
    d = sub(d, ell(local(p, EYE_N+V(.0012,.0002,.0090), rot('z',14)@rot('y',14)), V(0,0,0), (.0122,.0092,.0130)), .0018)
    d = sub(d, sph(p, EYE_N, EYE_NR-.0012), .0010)
    d = smin(d, ell(p, V(0,-.0035,.0585), (.0050,.0036,.0036)), .0025)
    d = smin(d, ear(p, V(.0275,.0330,-.0060), rot('y',22)@rot('z',-20)@rot('x',4), .0390, .0215, .50), .009)
    return d
make_rig(SEG)
BLACK = V(.0085,.0088,.0105); WHITE = V(.72,.69,.64); PINK = V(.42,.13,.13)

# body
v, f = surface_nets(f_body, V(-.095,-.004,-.535), V(.095,.365,.265), .0020)
ob, p = decimated('Body', v, f, 17000)
q = mir(p); w = wob(p, 170)*.007
sock = np.maximum((1-smooth(.046,.056,p[:,1]+w))*(p[:,2]>0), (1-smooth(.034,.044,p[:,1]+w))*(p[:,2]<=0)*(p[:,2]>-.20))
bib = (1-smooth(.018,.028,q[:,0]+w))*smooth(.112,.132,p[:,2]+w)*smooth(.16,.19,p[:,1])*(1-smooth(.300,.320,p[:,1]))*(1-smooth(-.020,-.004,p[:,1]-.246-.9*(p[:,2]-.125)+w))
tip = 1-smooth(-.500,-.488,p[:,2]+w)
col = mix(np.tile(BLACK,(len(p),1)), WHITE, np.clip(sock+bib+tip,0,1))
legy = smooth(.03,.17,p[:,1]); fur = np.where(p[:,2]<-.21, .85, .34+.66*legy)
W = {}
def add(n, sig, bias=0.):
    if n == 'head': return
    a,b = SEG[n]; W[n] = (seg_dist(p,a,b)+bias, sig)
for n in ('pelvis','spine','chest','neck'): add(n, .010, -.022)
for i in range(5): add(f'tail{i}', .004, 0)
for n in ('armUp','armLo','hand','legUp','legLo','foot'):
    for s in 'LR': add(n+s, .004, -.004 if n in('armUp','legUp') else 0)
dmin = np.min([d for d,_ in W.values()], 0)
WW = {}
for n,(d,s) in W.items():
    x = np.exp(-((d-dmin)/s))
    if n[-1]=='L': x = x*(p[:,0]>0)
    if n[-1]=='R': x = x*(p[:,0]<=0)
    if n[:4]=='tail': x = x*smooth(-.185,-.205,p[:,2]) if False else x*(p[:,2]<-.180)
    WW[n] = x
finish(ob, col, fur, WW)

# normal head
v, f = surface_nets(f_headN, V(-.070,-.050,-.062), V(.070,.090,.070), .0010)
ob, p = decimated('HeadNormal', v+HEAD, f, 13000); h = p-HEAD; q = mir(h); w = wob(h,260)*.003
muz = np.maximum(1-smooth(.0,.004,ell(q,V(.006,-.0175,.044),(.0175,.0130,.0190))+w), (1-smooth(.002,.0055,q[:,0]+w*.6))*smooth(.030,.036,h[:,2])*(1-smooth(.012,.030,h[:,1])))
col = mix(np.tile(BLACK,(len(p),1)), WHITE, np.clip(muz,0,1))
nose = 1-smooth(0,.0012,ell(q,V(0,-.0032,.0590),(.0052,.0038,.0040))); col = mix(col, PINK, nose)
ml = np.minimum(seg_dist(q,V(0,-.0070,.0600),V(0,-.0165,.0580)), seg_dist(q,V(0,-.0165,.0580),V(.0140,-.0215,.0500)))
line = 1-smooth(.0006,.0018,ml); col = mix(col, V(.03,.01,.01), line)
de = sph(q,EYE_N,EYE_NR); rim = 1-smooth(.0004,.0022,de); col = mix(col, V(.008,.006,.006), rim)
eq = local(q, V(.0275,.0330,-.0060), rot('y',22)@rot('z',-20)@rot('x',4))
nrm = np.empty(len(p)*3); ob.data.vertices.foreach_get('normal', nrm); nrm = G2(nrm.reshape(-1,3))
isear = smooth(.004,.012,eq[:,1]); inner = isear*smooth(.1,.5,nrm[:,2])*(1-smooth(.010,.016,np.abs(eq[:,0])))
col = mix(col, V(.16,.055,.05), inner*.8)
fur = .42*(1-smooth(.015,.05,h[:,2])*.62); fur = fur*(1-isear*.6)*(1-inner*.75)*(1-nose)*(1-line*.8)*(1-rim)
fur = np.maximum(fur, .75*smooth(.030,.044,q[:,0])*(1-smooth(.0,.012,h[:,1]))*(1-smooth(.02,.03,h[:,2])))
finish(ob, col, fur, {'head': np.ones(len(p))})

export('mittens', {'seg': {k:[a.tolist(),b.tolist()] for k,(a,b) in SEG.items()}, 'eyeN': EYE_N.tolist(), 'eyeNR': EYE_NR})
