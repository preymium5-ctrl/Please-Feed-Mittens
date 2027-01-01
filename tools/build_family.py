"""Turns the Rocketbox avatars (MIT, art/rocketbox) into the household -> public/models/<name>.glb, <name>_rig.json, <name>_*.jpg|png
python tools/build_family.py [names] [--geo|--tex]     (first: sh tools/rocketbox_dump.sh)
The body is moved onto the game's skeleton (same joints as before, so every animation still fits), split into parts, and each cut is closed with flesh."""
import sys, os, json, struct, numpy as np
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RB = ROOT+'/art/rocketbox/'; OUT = ROOT+'/public/models/'
WHO = {'ronnie':'Male_Adult_14','tesia':'Female_Adult_03','michael':'Sports_Male_04','lisa':'Female_Child_01','randy':'Male_Child_01','roberto':'Male_Adult_09','nena':'Female_Adult_09','you':'Male_Adult_11'}
V = lambda *a: np.array(a, float); u = lambda a: a/np.linalg.norm(a)
A0 = [V(.180,1.375,-.015), V(.262,1.115,-.025), V(.322,.878,.015), V(.342,.790,.035)]
L0 = [V(.092,.890,0), V(.108,.490,.012), V(.113,.090,-.020), V(.128,.030,.130)]
PV, WS, CK, NB, HD = V(0,.92,0), V(0,1.05,0), V(0,1.435,-.015), V(0,1.51,-.005), V(0,1.605,.015)
MORPH = {'open':['AK_25_JawOpen'],'blink':['AK_09_EyeBlinkLeft','AK_10_EyeBlinkRight'],'wide':['AK_21_EyeWideLeft','AK_22_EyeWideRight'],'up':['AK_03_BrowInnerUp','AK_04_BrowOuterUpLeft','AK_05_BrowOuterUpRight'],'down':['AK_01_BrowDownLeft','AK_02_BrowDownRight'],
         'sad':['AK_30_MouthFrownLeft','AK_31_MouthFrownRight'],'grim':['AK_46_MouthStretchLeft','AK_47_MouthStretchRight'],'smile':['AK_44_MouthSmileLeft','AK_45_MouthSmileRight'],'round':['AA_VI_13_O'],
         'aa':['AA_VI_10_aa'],'ee':['AA_VI_11_E'],'ii':['AA_VI_12_I'],'oo':['AA_VI_14_U'],'pp':['AA_VI_01_PP'],'ff':['AA_VI_02_FF'],'ss':['AA_VI_07_SS'],'nn':['AA_VI_04_DD']}      # speech: a e i u, lips shut, teeth on lip, teeth together, tongue up
smooth = lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def swing(a, b):                                     # shortest rotation a -> b
    a, b = u(a), u(b); c = a@b; k = np.cross(a,b); K = np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+K+K@K/(1+c)
def rotate(p, ax, an): c, s = np.cos(an)[:,None], np.sin(an)[:,None]; return p*c+np.cross(ax,p)*s+ax*(p@ax)[:,None]*(1-c)
def stretch(d, along, r): d = u(d); return np.eye(3)*r+np.outer(d,d)*(along-r)
def weld(p, tol=1e-5): _, i = np.unique(np.round(p/tol).astype(np.int64), axis=0, return_inverse=True); return i.ravel()
def normals(p, t, w):                                # smooth across texture seams
    f = np.cross(p[t[:,1]]-p[t[:,0]], p[t[:,2]]-p[t[:,0]]); n = np.zeros((w.max()+1,3)); [np.add.at(n, w[t[:,k]], f) for k in range(3)]; n = n[w]; return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def refine(d, a=.62):                                # each triangle into four, bulged by its normals so outlines are round
    p, t = d['p'], d['t']; n = normals(p, t, weld(p)); e = np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); q, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel()+len(p); m = len(t); i, j = q.T
    mid = (p[i]+p[j])/2; pr = lambda x,k: x-n[k]*((x-p[k])*n[k]).sum(1)[:,None]; flat = d['flat'][i]|d['flat'][j]; mid = np.where(flat[:,None], mid, mid*(1-a)+a*(pr(mid,i)+pr(mid,j))/2)
    o = {k: (np.concatenate([x, mid]) if k == 'p' else np.concatenate([x,(x[i]+x[j])/2])) for k,x in d.items() if k in ('p','uv','W','pm')}; o['flat'] = np.concatenate([d['flat'],flat]); o['M'] = np.concatenate([d['M'],(d['M'][:,i]+d['M'][:,j])/2],1)
    a_,b_,c_ = inv[:m],inv[m:2*m],inv[2*m:]; o['t'] = np.concatenate([np.stack([t[:,0],a_,c_],1),np.stack([a_,t[:,1],b_],1),np.stack([c_,b_,t[:,2]],1),np.stack([a_,b_,c_],1)]); o['mat'] = np.tile(d['mat'],4); return o
def load(name):
    z = np.load(RB+f'_raw/{WHO[name]}.npz', allow_pickle=False); mats = [str(m).split('_')[-1] for m in z['mats']]; tl = z['tl'].ravel(); vi = z['tri'].ravel(); key = np.column_stack([vi, np.round(z['uv'][tl]*1e5)]).astype(np.int64); q, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    src = vi[first]; keys = [str(k) for k in z['keys']]; M = np.stack([sum(z['morph'][keys.index(k)] for k in ks) for ks in MORPH.values()]).astype(float)
    mat = np.array([{'body':0,'head':1,'opacity':2}[mats[i]] for i in z['mi']]); flat = np.zeros(len(src),bool); flat[inv.ravel().reshape(-1,3)[mat==2].ravel()] = True
    return dict(p=z['v'][src].astype(float), uv=z['uv'][tl][first].astype(float), W=z['W'][src].astype(float), M=M[:,src], t=inv.ravel().reshape(-1,3), mat=mat, flat=flat), [str(g) for g in z['groups']], {str(b):h for b,h in zip(z['bones'],z['heads'])}
def fit(name):
    d, G, J = load(name); d = refine(d); B = lambda n: J['Bip01 '+n]; g = {n:i for i,n in enumerate(G)}; p0 = d['p']; W = d['W']/d['W'].sum(1)[:,None]
    hipS, shS = B('L Thigh'), B('L UpperArm'); s = .89/hipS[1]; ky = (1.375-.89)/(shS[1]-hipS[1]); sw = {'randy':.170,'michael':.190}.get(name, float(np.clip(s*shS[0], .163, .196))); dz = -.015-s*shS[2]; A = [a+V(sw-.18,0,0) for a in A0]
    fy = lambda y: np.where(y<hipS[1], .89+(y-hipS[1])*s, np.where(y<shS[1], .89+(y-hipS[1])*ky, 1.375+(y-shS[1])*s)); lean = lambda y: dz*smooth(hipS[1], shS[1], y)
    trunk = lambda q: np.column_stack([q[:,0]*s, fy(q[:,1]), q[:,2]*s+lean(q[:,1])]); P = np.zeros_like(p0); used = np.zeros(len(p0)); T = {}
    def put(names, q):
        for n in names:
            if 'Bip01 '+n in g: k = W[:,g['Bip01 '+n]]; P[:] += q*k[:,None]; used[:] += k
    arm = lambda n: any(k in n for k in ('UpperArm','Forearm','Hand','Finger')); leg = lambda n: any(k in n for k in ('Thigh','Calf','Foot','Toe')); body = [n[6:] for n in G if n.startswith('Bip01 ') and not arm(n) and not leg(n) and 'Clavicle' not in n]
    put(body, trunk(p0)); seg = {'pelvis':(PV,WS),'torso':(WS,CK),'neck':(CK,NB),'head':(HD,HD+V(0,0,.1))}; lin = {}
    for S,sx in (('L',1),('R',-1)):
        m = V(sx,1,1); a = [B(f'{S} UpperArm'), B(f'{S} Forearm'), B(f'{S} Hand')]; t = [x*m for x in A]; kn = [B(f'{S} Finger{i}') for i in (1,2,3,4)]; md = np.mean(kn,0)
        put([f'{S} Clavicle'], trunk(p0)+V(sx*(sw-s*shS[0]),0,0)*smooth(0,1,np.clip(np.abs(p0[:,0])/shS[0],0,1))[:,None])
        R1 = swing(a[1]-a[0], t[1]-t[0]); M1 = R1@stretch(a[1]-a[0], np.linalg.norm(t[1]-t[0])/np.linalg.norm(a[1]-a[0]), s); put([f'{S} UpperArm'], (p0-a[0])@M1.T+t[0])
        R2 = swing(R1@(a[2]-a[1]), t[2]-t[1])@R1; M2 = R2@stretch(a[2]-a[1], np.linalg.norm(t[2]-t[1])/np.linalg.norm(a[2]-a[1]), s)
        AX = u((A0[3]-A0[2])*m); XH = u(V(sx,0,0)-AX*AX[0]*sx); YH = np.cross(AX,XH)*sx; ax = u(md-a[2]); yy = kn[0]-kn[3]; yy = u(yy-ax*(ax@yy)); xx = np.cross(yy,ax)*sx; R3 = np.stack([XH,YH,AX],1)@np.stack([xx,yy,ax],1).T; hs = .093/np.linalg.norm(md-a[2]); hs = .5*hs+.5*s; H = lambda q: (q-a[2])@R3.T*hs+t[2]
        fd = u(t[2]-t[1]); x2 = R2@xx; x3 = R3@xx; pj = lambda q: u(q-fd*(fd@q)); an = np.arctan2(np.cross(pj(x2),pj(x3))@fd, pj(x2)@pj(x3)); k = np.clip(((p0-a[1])@u(a[2]-a[1]))/np.linalg.norm(a[2]-a[1]),0,1); put([f'{S} Forearm'], rotate((p0-a[1])@M2.T, fd, an*k)+t[1]); put([f'{S} Hand'], H(p0))
        seg['armUp'+S],seg['armLo'+S],seg['hand'+S] = (t[0],t[1]),(t[1],t[2]),(t[2],t[3]); loc = lambda q: (H(q[None])[0]-t[2])@np.stack([XH,YH,AX],1)
        for i,f in enumerate((1,2,3,4,0)):                 # fingers straightened, the way the game expects an open hand
            j = [B(f'{S} Finger{f}'), B(f'{S} Finger{f}1'), B(f'{S} Finger{f}2')]; j0 = H(j[0][None])[0]; HF = np.stack([XH,YH,AX],1)
            if f: q = loc(j[0]); want = HF@u(V(0, q[1]*1.0, .55*.093/.093*.9+.0)*V(1,.9,1)); want2 = want
            else: want = HF@u(V(-.22,.66,.70)); want2 = HF@u(V(-.20,.45,.86))
            d1, d2 = R3@(j[1]-j[0]), R3@(j[2]-j[1]); Q1 = swing(d1, want)@R3; Q2 = swing(swing(d1,want)@d2, want2)@Q1; j1 = j0+Q1@(j[1]-j[0])*hs; j2 = j1+Q2@(j[2]-j[1])*hs; end = j2+u(j2-j1)*np.linalg.norm(j2-j1)*.9
            Q3 = Q2; put([f'{S} Finger{f}'], (p0-j[0])@Q1.T*hs+j0); put([f'{S} Finger{f}1'], (p0-j[1])@Q2.T*hs+j1); put([f'{S} Finger{f}2'], (p0-j[2])@Q3.T*hs+j2); seg[f'fg{S}{i}0'] = (j0,j1); seg[f'fg{S}{i}1'] = (j1,end)
        l = [B(f'{S} Thigh'),B(f'{S} Calf'),B(f'{S} Foot'),B(f'{S} Toe0')]; t = [x*m for x in L0]
        R1 = swing(l[1]-l[0],t[1]-t[0]); put([f'{S} Thigh'], (p0-l[0])@(R1@stretch(l[1]-l[0],np.linalg.norm(t[1]-t[0])/np.linalg.norm(l[1]-l[0]),s)).T+t[0]); R2 = swing(l[2]-l[1],t[2]-t[1]); put([f'{S} Calf'], (p0-l[1])@(R2@stretch(l[2]-l[1],np.linalg.norm(t[2]-t[1])/np.linalg.norm(l[2]-l[1]),s)).T+t[1])
        yw = np.arctan2(l[3][0]-l[2][0], l[3][2]-l[2][2]); a_ = V(0,1,0); ft = W[:,g[f'Bip01 {S} Foot']]+W[:,g[f'Bip01 {S} Toe0']]; q = rotate((p0-l[2])*s, a_, np.full(len(p0), sx*.14-yw))+t[2]; q[:,1] += .001-q[ft>.6][:,1].min(); put([f'{S} Foot',f'{S} Toe0'], q)
        seg['legUp'+S],seg['legLo'+S],seg['foot'+S] = (t[0],t[1]),(t[1],t[2]),(t[2],t[3])
    P += p0*0; bad = used < .999; assert bad.sum() == 0, (name, bad.sum(), used.min())
    eye = {S: trunk(B(S+'Eye')[None])[0] for S in 'LR'}
    for S in 'LR': seg['eye'+S] = (eye[S], eye[S]+V(0,0,.1))
    # weights onto the game's bones
    def to(n):
        n = n[6:]
        if n in ('LEye','REye'): return 'eye'+n[0]
        if n == 'Pelvis': return 'pelvis'
        if n.startswith('Spine') or 'Clavicle' in n: return 'torso'
        if n == 'Neck': return 'neck'
        S = n[0]
        for a,b in (('UpperArm','armUp'),('Forearm','armLo'),('Hand','hand'),('Thigh','legUp'),('Calf','legLo'),('Foot','foot'),('Toe0','foot')):
            if n == f'{S} {a}': return b+S
        if ' Finger' in n: f = n.split('Finger')[1]; return f"fg{S}{(int(f[0])-1)%5}{int(len(f)>1)}"
        return 'head'
    names = list(seg); N = np.zeros((len(P),len(names)))
    for i,n in enumerate(G):
        if n.startswith('Bip01 '): N[:,names.index(to(n))] += W[:,i]
    return d, P, d['M']*s, N, names, seg, sw, eye
PARTS = ['Torso','Pelvis','Head','ArmL','ArmR','LegL','LegR','Hair']
def split(d, P, N, names):                             # which part each triangle belongs to
    t = d['t']; idx = lambda f: [i for i,n in enumerate(names) if f(n)]; own = lambda f: N[:,idx(f)].sum(1)[t].mean(1)
    aL, aR, lL, lR = (own(lambda n,S=S: n in ('armUp'+S,'armLo'+S,'hand'+S) or n.startswith('fg'+S)) for S in 'LR'), None, None, None
    aL, aR = list(aL); lL, lR = [own(lambda n,S=S: n in ('legUp'+S,'legLo'+S,'foot'+S)) for S in 'LR']; w = weld(P); r = np.arange(w.max()+1)      # shells: shirt, trousers, shoes...
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.concatenate([w[t[:,[0,1]]],w[t[:,[1,2]]]]); nc, lab = connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(r),len(r))),False); c = lab[w[t[:,0]]]; part = np.zeros(len(t),int); low = own(lambda n: n=='pelvis' or n.startswith(('leg','foot'))); y = P[t].mean(1)[:,1]; info = []
    for k in range(nc):
        m = c == k; hasleg = (np.maximum(lL,lR)[m]>.6).mean(); top = P[t[m]].reshape(-1,3)[:,1].max()
        part[m] = np.where(low[m]>.5,1,0) if m.sum()>3000 else 1 if top<1.08 else 0; info.append((int(m.sum()), round(float(hasleg),2), round(float(P[t[m]].reshape(-1,3)[:,1].min()),2), round(float(top),2)))
    part[aL>.52] = 3; part[aR>.52] = 4; lo = part==1; part[lo&(lL>.55)] = 5; part[lo&(lR>.55)] = 6; part[d['mat']==1] = 2; part[d['mat']==2] = 7; return part, w, sorted(info)[::-1][:9]
def loops(t, w):                                       # open edges of a set of triangles, chained
    e = np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); a = w[e]; ln = np.sort(a,1); _, inv, cnt = np.unique(ln, axis=0, return_inverse=True, return_counts=True); b = e[cnt[inv.ravel()]==1]; nx = {}
    for i,j in b: nx.setdefault(w[i],[]).append((i,j))
    out = []
    while nx:
        k0 = next(iter(nx)); L = []; k = k0
        while k in nx: i,j = nx[k].pop(); (nx.pop(k) if not nx[k] else 0); L.append(i); k = w[j]
        out.append(np.array(L))
    return out
def cap(P, n_out, L, depth, rings=7):                  # a plug of flesh over a loop, sunk a little, dense enough to be ragged
    q = P[L]; seglen = np.linalg.norm(q-np.roll(q,-1,0),axis=1); c = q.mean(0); k = np.cumsum(np.r_[0,seglen]); m = max(24,min(72,int(k[-1]/.011))); s = np.linspace(0,k[-1],m,endpoint=False); Q = np.r_[q,q[:1]]; ring = np.stack([np.interp(s,k,Q[:,i]) for i in range(3)],1); vs = [ring]
    for r in range(1,rings): f = 1-r/rings; vs.append(c+(ring-c)*f-n_out*depth*(1-f*f))
    vs.append((c-n_out*depth)[None]); vs = np.concatenate(vs); F = []
    for r in range(rings-1):
        for i in range(m): a,b = r*m+i, r*m+(i+1)%m; F += [(a,b,b+m),(a,b+m,a+m)]
    o = (rings-1)*m; F += [(o+i,o+(i+1)%m,len(vs)-1) for i in range(m)]; F = np.array(F); fn = np.cross(vs[F[:,1]]-vs[F[:,0]],vs[F[:,2]]-vs[F[:,0]]).sum(0); return vs, (F if fn@n_out>0 else F[:,::-1])
def oldbones(name, sw):                                # the broken bones from the previous model
    p = ROOT+f'/art/old/round5/models/{name}.glb'; b = open(p,'rb').read(); n = struct.unpack('<I',b[12:16])[0]; J = json.loads(b[20:20+n]); D = b[28+n:]; out = {}
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; o = v.get('byteOffset',0)+a.get('byteOffset',0); c = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; ty = {5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']]; return np.frombuffer(D,ty,a['count']*c,o).reshape(-1,c)
    for m in J['nodes']:
        if m.get('mesh') is not None and m['name'].startswith('Bone'):
            q = J['meshes'][m['mesh']]['primitives'][0]; v = acc(q['attributes']['POSITION']).astype(float).copy(); S = m['name'][-1]
            if m['name'].startswith('BoneArm'): v[:,0] += (sw-.18)*(1 if S == 'L' else -1)
            out[m['name']] = (v, acc(q['attributes']['NORMAL']).astype(float), acc(q['indices']).reshape(-1,3).astype(int), {'BoneSpine':'torso','BoneNeck':'torso'}.get(m['name'], {'BoneLeg':'legUp','BoneArm':'armUp'}.get(m['name'][:-1],'')+S))
    return out
def glb(path, meshes, names):
    J = {'asset':{'version':'2.0','generator':'build_family.py'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'skins':[],'buffers':[{}]}; buf = bytearray()
    def acc(a, ty, ct, tgt=None, mm=False):
        while len(buf)%4: buf.append(0)
        J['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':a.nbytes,**({'target':tgt} if tgt else {})}); buf.extend(a.tobytes()); x = {'bufferView':len(J['bufferViews'])-1,'componentType':ct,'count':len(a),'type':ty}
        if mm: x['min'] = a.min(0).tolist(); x['max'] = a.max(0).tolist()
        J['accessors'].append(x); return len(J['accessors'])-1
    for n in names: J['nodes'].append({'name':n})
    ib = np.tile(np.eye(4,dtype=np.float32).T.ravel(),(len(names),1)); J['skins'].append({'joints':list(range(len(names))),'inverseBindMatrices':acc(ib,'MAT4',5126)})
    for n,m in meshes.items():
        f = lambda k: m[k].astype(np.float32); W = m['W']; o = np.argsort(-W,1)[:,:4]; w = np.take_along_axis(W,o,1); w = w/w.sum(1)[:,None]; o = np.where(w>0,o,0)
        at = {'POSITION':acc(f('p'),'VEC3',5126,34962,True),'NORMAL':acc(f('n'),'VEC3',5126,34962),'TEXCOORD_0':acc(f('uv'),'VEC2',5126,34962),'JOINTS_0':acc(o.astype(np.uint8),'VEC4',5121,34962),'WEIGHTS_0':acc(w.astype(np.float32),'VEC4',5126,34962),'_BLOOD':acc(f('blood'),'SCALAR',5126,34962),'_KIND':acc(f('kind'),'SCALAR',5126,34962)}
        q = {'attributes':at,'indices':acc(m['t'].astype(np.uint32).ravel(),'SCALAR',5125,34963)}; me = {'name':n,'primitives':[q]}
        if 'M' in m: q['targets'] = [{'POSITION':acc(x.astype(np.float32),'VEC3',5126,34962,True),'NORMAL':acc(y.astype(np.float32),'VEC3',5126,34962)} for x,y in zip(m['M'],m['MN'])]; me['weights'] = [0]*len(m['M']); me['extras'] = {'targetNames':list(MORPH)}
        J['meshes'].append(me); J['nodes'].append({'name':n,'mesh':len(J['meshes'])-1,'skin':0}); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    J['scenes'][0]['nodes'] += list(range(len(names))); 
    while len(buf)%4: buf.append(0)
    J['buffers'][0]['byteLength'] = len(buf); j = json.dumps(J,separators=(',',':')).encode(); j += b' '*(-len(j)%4); open(path,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(j)+8+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+bytes(buf))
def geo(name):
    d, P, M, N, names, seg, sw, eye = fit(name); t = d['t']; part, w, info = split(d, P, N, names); nn = normals(P, t, w); hair = d['mat']==2
    hv = np.unique(t[hair]) if hair.any() else np.array([],int)
    if len(hv): c = HD+V(0,.03,-.02); hn = P[hv]-c; hn /= np.linalg.norm(hn,axis=1)[:,None]; nn[hv] = hn; P[hv] += hn*(.0032*smooth(-.10,.0,P[hv][:,1]-HD[1]))[:,None]*(np.linalg.norm(P[hv]-V(0,eye['L'][1],eye['L'][2]),axis=1)>.062)[:,None]
    MN = [normals(P+m, t, w)-nn for m in M]; meshes = {}; cuts = []; torn = name in ('roberto','you'); allp = P
    pts = {i: P[np.unique(t[part==i])] for i in range(7) if (part==i).any()}; near = {0:(2,3,4,1),1:(0,5,6),2:(0,),3:(0,),4:(0,),5:(1,),6:(1,)}
    for i,pn in enumerate(PARTS):
        f = t[part==i]
        if not len(f): continue
        ids, r = np.unique(f, return_inverse=True); ft = r.reshape(-1,3); m = dict(p=P[ids], n=nn[ids], uv=np.column_stack([d['uv'][ids][:,0], 1-d['uv'][ids][:,1]]), W=N[ids], t=ft, blood=np.zeros(len(ids)), kind=np.zeros(len(ids)))
        if i in near:                                  # blood soaks in from where a part meets its neighbour
            dist = np.min([cKDTree(pts[j]).query(m['p'])[0] for j in near[i] if j in pts],0); m['blood'] = .62*(1-smooth(0,.085,dist+.012*np.sin(m['p']@V(91,67,83))))
        if name == 'you' and i == 0:                   # seen only through your own eyes: no collar standing up around an empty neck
            y = m['p'][:,1]; hi = np.maximum(y-1.415,0); m['p'][:,1] = y-hi*.88; k = smooth(1.40,1.44,y)[:,None]*(np.abs(m['p'][:,0])<.14)[:,None]; q = m['n']*(1-k)+V(0,1,.25)*k; m['n'] = q/np.linalg.norm(q,axis=1)[:,None]
        if i < 7:
            wl = w[ids]; cen = m['p'].mean(0); C = []
            for L in loops(ft, wl):
                q = m['p'][L]; per = np.linalg.norm(q-np.roll(q,-1,0),axis=1).sum(); c = q.mean(0)
                if per < .16: continue
                if i in (3,4): S = 1 if i==3 else -1; ax = -u(A0[1]-A0[0])*V(S,1,1); ok = c[1]>1.24 and per>.22
                elif i in (5,6): ax = V(0,1,0); ok = c[1]>.70
                elif i == 2: ax = V(0,-1,0); ok = c[1]<1.52 and per>.25
                elif i == 1: ax = V(0,1,0) if c[1]>.93 else V(np.sign(c[0])*.3,-1,0); ok = True
                else: ax = V(0,1,0) if c[1]>1.36 and abs(c[0])<.05 else V(0,-1,0) if abs(c[0])<.06 else V(np.sign(c[0]),.15,0); ok = True
                if ok and torn: C.append((L,u(ax),-.008 if name == 'you' and i == 0 and ax[1] > .9 else .012 if i not in(0,1) or abs(c[0])>.05 else .035))
            for L,ax,dp in C:
                v, F = cap(m['p'], ax, L, dp); o = len(m['p']); near_ = L[cKDTree(m['p'][L]).query(v)[1]]; no = normals(v,F,np.arange(len(v)))
                for k,x in (('p',v),('n',no),('uv',m['uv'][near_]),('W',m['W'][near_]),('blood',np.ones(len(v))),('kind',np.ones(len(v)))): m[k] = np.concatenate([m[k],x])
                if name == 'you' and i == 0 and ax[1] > .9:                    # you look down past your own neck: it is closed with the black cloth, not with flesh
                    ch = int(np.argmin(np.linalg.norm(m['p'][:len(ids)]-V(.06,1.34,.12),axis=1))); m['uv'][o:] = m['uv'][ch]; m['kind'][o:] = 0; m['blood'][o:] = 0; q = np.linalg.norm(m['p'][:o]-m['p'][L].mean(0),axis=1) < .13; m['blood'][:o][q] = 0; m['uv'][:o][q] = m['uv'][ch]
                m['t'] = np.concatenate([m['t'],F+o]); cuts.append((pn,np.round(v[-1],2).tolist()))
        if pn in ('Head','Hair'):
            pad = len(m['p'])-len(ids); z = np.zeros((pad,3)); m['M'] = [np.concatenate([x[ids],z]) for x in M]; m['MN'] = [np.concatenate([x[ids],z]) for x in MN]
        meshes[pn] = m
    if torn:
        for n,(v,no,f,b) in oldbones(name, sw).items(): W = np.zeros((len(v),len(names))); W[:,names.index(b)] = 1; meshes[n] = dict(p=v,n=no,uv=np.zeros((len(v),2)),W=W,t=f,blood=np.full(len(v),.55),kind=np.full(len(v),2.))
    glb(OUT+name+'.glb', meshes, names); T = meshes['Torso']['p']; fr = T[(np.abs(T[:,0]-.070)<.03)&(np.abs(T[:,1]-1.265)<.035)&(T[:,2]>0)]; tag = [.070, 1.265, float(fr[:,2].max())+.004]
    json.dump({'seg':{k:[np.round(a,5).tolist(),np.round(b,5).tolist()] for k,(a,b) in seg.items()},'eye':np.round(eye['L']-HD,5).tolist(),'sw':round(sw,4),'tag':tag,'top':round(float(P[:,1].max()),4),'hair':bool(hair.any())}, open(OUT+name+'_rig.json','w'),indent=1)
    print(name, 'sw %.3f top %.3f eye'%(sw,P[:,1].max()), np.round(eye['L'],3), {k:len(m['t']) for k,m in meshes.items()}, 'shells', info, 'caps', cuts if torn else '')
if __name__ == '__main__':
    a = sys.argv[1:]; who = [x for x in a if x in WHO] or list(WHO)
    for n in who:
        if '--tex' not in a: geo(n)
        if '--geo' not in a: import family_skin; family_skin.tex(n)
