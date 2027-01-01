"""What every person in the house shares: a face you can tell from the next one, hair with a real hairline, cloth that folds, skin that is not one colour.
Used by build_people.py and build_roberto.py. A face is a dict: j jaw, ch chin, ck cheekbones, fat cheeks, nw nose width, nl nose length, lp lips, br brow, age 0..1, op how open the eyes are, tilt of the eyes."""
from sdf import *
FACES = {
 'ronnie':  dict(j=1.07,ch=1.15,ck=1.0,fat=1.14,nw=1.16,nl=1.00,lp=.86,br=1.25,age=1.0,op=.0040,tilt=-3,hair='dad',tash=1,stub=.85),
 'tesia':   dict(j=.93,ch=.92,ck=1.08,fat=1.02,nw=.94,nl=.86,lp=1.16,br=.55,age=.45,op=.0047,tilt=5,hair='bun',lash=1,lipc=V(.40,.075,.080),ring=1),
 'michael': dict(j=1.00,ch=1.05,ck=1.08,fat=.82,nw=1.04,nl=.98,lp=1.12,br=1.05,age=0,op=.0044,tilt=3,hair='fade',stub=.25),
 'lisa':    dict(j=.90,ch=.88,ck=.98,fat=1.04,nw=.90,nl=.78,lp=1.10,br=.55,age=0,op=.0050,tilt=5,hair='long',lash=1,lipc=V(.42,.125,.115)),
 'randy':   dict(j=.95,ch=.86,ck=.85,fat=1.24,nw=.90,nl=.70,lp=1.02,br=.50,age=0,op=.0052,tilt=3,hair='bowl',HK=1.075),
 'nena':    dict(j=1.05,ch=.95,ck=1.0,fat=1.30,nw=1.10,nl=.92,lp=.88,br=.70,age=1.0,op=.0041,tilt=2,hair='curlers',lash=.6,lipc=V(.44,.055,.075),ring=1),
 'roberto': dict(j=1.03,ch=1.05,ck=1.12,fat=.90,nw=1.22,nl=1.18,lp=.88,br=1.30,age=.85,op=.0042,tilt=-2,hair='cap',tash=1.2,stub=.9),
 'you':     dict(j=.98,ch=1.0,ck=1.0,fat=.95,nw=1.0,nl=.95,lp=1.0,br=.9,age=0,op=.0046,tilt=2,hair='short'),
}
RE = .0125; LOBE = V(.0755,-.0285,-.006)
def n01(p, s): return .5+.5*(wob(p,s)*.6+wob(p[:,[1,2,0]]+.37,s*2.07)*.4)
NECK = {'ronnie':1.12,'roberto':1.08,'nena':1.02,'tesia':.90,'lisa':.84,'randy':.86}      # how thick
class Face:
    def __init__(self, name, hc):
        self.F = F = FACES[name]; self.name = name; self.hc = hc; self.K = F.get('HK',1.); self.EYE = V(.0315,.0085,.0708); self.JH = V(0,-.030,-.010)
    # ---- the head without its hair
    def skull(self, p):
        F = self.F; j = F['j']; d = ell(p, V(0,.036,-.014), (.0745,.0900,.0940)); return smin(d, ell(p, V(0,-.026,.018), (.0600*(.5+.5*j),.080,.0650)), .035)
    def slit(self, p): F = self.F; return ell(local(p, self.EYE+V(0,-.0004,.0105), rot('z',F['tilt'])), V(0,0,0), (.0126,F['op']*1.05,.0145))
    def mouth(self, p): return ell(p, V(0,-.0665,.0660), (.0225,.0056,.0330))
    def teeth(self, p):
        d = np.full(len(p), 9.)
        for y in (-.0598,-.0738):
            for i in range(4): a, b = (math.radians(15*k) for k in (i,i+1)); d = np.minimum(d, cone(p, V(.0170*math.sin(a),y,.0580+.0225*math.cos(a)), V(.0170*math.sin(b),y,.0580+.0225*math.cos(b)), .0036, .0036))
        return d
    def lips(self, p):
        l = self.F['lp']; a = smin(cone(p, V(.0050,-.0560,.0915), V(.0235,-.0625,.0775), .0050*l, .0016), sph(p, V(0,-.0578,.0922), .0040*l), .005)
        return np.minimum(a, smin(cone(p, V(0,-.0752,.0890), V(.0215,-.0690,.0770), .0060*l, .0018), ell(p, V(.006,-.0752,.0885), (.0080,.0056*l,.0062)), .004))
    def tash(self, p): t = self.F.get('tash',0); return cone(p, V(.003,-.0470,.0960), V(.0300+.004*t,-.0585,.0790), .0070*t, .0034*t) if t else np.full(len(p),9.)
    def brow(self, p):
        t = .55+.45*self.F['br']; return np.minimum(cone(p, V(.0120,.0300,.0865), V(.0300,.0355,.0820), .0042*t, .0040*t), cone(p, V(.0300,.0355,.0820), V(.0500,.0275,.0655), .0040*t, .0018*t))
    def ear(self, p):
        q = local(p, V(.0770,.0005,-.0140), rot('y',-22)@rot('x',-8)); d = ell(q, V(0,0,0), (.0075,.0300,.0190)); d = sub(d, ell(q, V(.0085,.0010,.0020), (.0070,.0225,.0125)), .003)
        d = smin(d, ell(q, V(.0010,-.0005,-.0040), (.0055,.0165,.0050)), .003); d = sub(d, ell(q, V(.0070,-.0040,.0060), (.0062,.0085,.0055)), .002); d = smin(d, ell(q, V(.0010,-.0050,.0145), (.0045,.0055,.0040)), .003); return smin(d, ell(p, LOBE+V(-.001,0,0), (.0058,.0085,.0075)), .006)
    def bare(self, P):
        p = mir(P); F = self.F; j, ag, nw, nl, ft = F['j'], F['age'], F['nw'], F['nl'], F['fat']; d = self.skull(p)
        d = smin(d, cone(p, V(.0470*j,-.0520,.006), V(.0170*j,-.1010,.0540), .0170, .0150), .030); d = smin(d, ell(p, V(0,-.1030,.0600), (.0190*F['ch'],.0140,.0155*F['ch'])), .020)
        d = smin(d, ell(p, V(.0440,-.0130,.0500), (.0205*F['ck'],.0140,.0200)), .024); d = smin(d, sph(p, V(.0345,-.0430,.0500), .0225*ft), .030)
        d = smin(d, cone(p, V(.0110,.0275,.0785), V(.0450,.0265,.0620), .0076*(.6+.4*F['br']), .0066), .016); d = sub(d, sph(p, V(.0315,.0070,.0960), .0165), .014)
        d = smin(d, cone(p, V(0,.0170,.0770), V(0,-.0180,.0815+.0135*nl), .0060*nw, .0082*nw), .013); d = smin(d, sph(p, V(0,-.0265,.0850+.0145*nl), .0096*nw), .009)
        d = smin(d, ell(p, V(.0116*nw,-.0300,.0835+.0065*nl), (.0068*nw,.0064,.0090)), .005); d = sub(d, ell(p, V(.0064*nw,-.0368,.0875+.0085*nl), (.0036*nw,.0030,.0052)), .002)
        d = sub(d, cone(p, V(0,-.0400,.0985), V(0,-.0510,.0985), .0024, .0030), .005)
        d = smin(d, self.lips(p), .0045); d = sub(d, cone(p, V(0,-.0870,.0905), V(.0110,-.0855,.0880), .0036, .0020), .008)                  # the dip under the lip
        d = smin(d, sub(sph(p, self.EYE, RE+.0027), self.slit(p), .0014), .0050); d = sub(d, sph(p, self.EYE, RE-.0006), .0008)
        d = d+.0009*np.exp(-((p[:,1]-.0188+9*(p[:,0]-.0315)**2)/.0013)**2)*(np.abs(p[:,0]-.0315)<.0135)*(p[:,2]>.05)                                                    # fold of the eyelid
        if ag > 0:
            d = sub(d, cone(p, V(.0160*nw,-.0300,.0920), V(.0300,-.0600,.0800), .0026*ag, .0016*ag), .007); d = sub(d, cone(p, V(.0180,-.0080,.0865), V(.0400,-.0095,.0760), .0018*ag, .0010*ag), .005)
            d = d + .0007*ag*np.sin(p[:,1]*600+np.sin(p[:,0]*75+.6)*1.3+wob(p,40)*2)*smooth(.046,.058,p[:,1])*(1-smooth(.070,.082,p[:,1]))*(p[:,2]>.05)*(1-smooth(.022,.046,p[:,0])); d = sub(d, cone(p, V(.0055,.0300,.0935), V(.0050,.0180,.0915), .0014*ag, .0008), .003)
            for a in (-22,4,30): e = V(.0505,.0085,.0600); d = sub(d, cone(p, e, e+V(.010*math.cos(math.radians(a)),.012*math.sin(math.radians(a)),-.010), .0010*ag, .0004), .002)
        if F.get('tash'): d = smin(d, self.tash(p), .004)
        d = smin(d, self.ear(p), .005); d = smin(d, sub(self.brow(p), np.full(len(p), -1.), .001), .003) if 0 else d
        d = sub(d, self.mouth(p), .0016); d = np.minimum(d, self.teeth(p))
        nk = NECK.get(self.name,1.); n = cone(p, V(0,-.050,-.022), V(0,-.178,-.028), .0465*nk, .0520*nk); n = smin(n, cone(p, V(.0480*nk,-.045,-.030), V(.0140,-.165,.0190*nk), .0095, .0085), .022)
        if self.name in ('ronnie','roberto','michael','you'): n = smin(n, sph(p, V(0,-.118,.0190*nk), .0095), .016)
        if self.name in ('ronnie','nena'): n = smin(n, ell(p, V(0,-.098,.022), (.034,.017,.030)), .03)
        if self.name in ('nena','ronnie'): n = n + .0012*np.sin(p[:,1]*330+np.sin(p[:,0]*50))
        n = n+1.1*np.clip(-.140-p[:,1],0,1)                                  # its end tucks in under the collar bones
        return smin(d, n, .026)
    # ---- hair: how far inside the hairline a point is, then how thick it grows there
    def line(self, q):
        a = np.arctan2(q[:,0], q[:,2]+.012); st = self.F['hair']; ax = [0,.45,.80,1.02,1.18,1.32,1.52,1.62,1.95,2.25,2.65,3.15]
        y = {'dad':[.092,.104,.094,.062,.022,-.010,.004,.034,.022,-.020,-.050,-.058],'bowl':[.050,.046,.043,.034,.020,.004,.010,.030,.014,-.022,-.056,-.064],'fade':[.080,.079,.074,.056,.022,-.006,.006,.036,.026,-.012,-.040,-.046],
             'long':[.090,.082,.068,.044,.010,-.022,-.040,-.060,-.090,-.12,-.14,-.14],'bun':[.084,.078,.068,.048,.022,.002,.014,.034,.018,-.022,-.052,-.058],'curlers':[.080,.076,.068,.050,.022,.000,.010,.034,.018,-.022,-.050,-.056],'cap':[.12,.12,.11,.060,.026,-.012,.002,.034,.022,-.016,-.046,-.054]}.get(st,[.080,.078,.070,.050,.020,-.008,.004,.034,.022,-.018,-.046,-.052])
        jag = .0030*np.sin(a*41+np.sin(a*17)*2)+.0022*np.sin(a*83)+(.0060*np.sin(a*23+1.3) if st=='bowl' else 0); return q[:,1]-np.interp(a, ax, y)-jag
    def hair(self, P):
        q = mir(P); st = self.F['hair']; H = self.line(q); top = smooth(.040,.100,q[:,1]); ang = np.arctan2(P[:,0]+.012, P[:,2]+.030); r = np.sqrt(P[:,0]**2+(P[:,2]+.03)**2)
        T0, T1 = {'dad':(.0045,.0085),'fade':(.0012,.0190),'bowl':(.0090,.0150),'long':(.0085,.0120),'bun':(.0055,.0080),'curlers':(.0050,.0075),'cap':(.0050,.004)}.get(st,(.0055,.0140)); t = T0+(T1-T0)*top
        if st in ('fade','short'): t = t+top*(.0052*np.sin(ang*9+P[:,2]*70)+.0040*wob(P,95)+.010*smooth(-.02,.07,P[:,2]))
        if st == 'dad': t = t+top*.006*smooth(-.03,.03,P[:,0])*np.sin(P[:,0]*60+P[:,2]*30)
        lock = np.abs(np.sin(ang*19+np.sin(ang*7)*1.7+r*30+P[:,1]*(9 if st in('long','bowl') else 24))); g = .0030*lock*(1.15 if st in ('bowl','long') else .8 if st != 'fade' else .5)
        edge = smooth(0,.022 if st not in ('bowl','long') else .010,H); d = self.skull(q)-(t+g)*edge+.0035*(1-smooth(-.004,.004,H))
        if st == 'bun': d = smin(d, ell(q, V(0,.012,-.1240), (.043,.040,.030))+.0026*np.sin(np.arctan2(q[:,1]-.012,q[:,0])*3+np.linalg.norm(q[:,:2]-V(0,.012),axis=1)*420), .012); d = d+.0022*np.exp(-(P[:,0]/.0022)**2)*smooth(.06,.09,q[:,1])*(P[:,2]>-.03)
        if st == 'long':
            d = d+.0040*np.exp(-(P[:,0]/.0026)**2)*smooth(.06,.09,q[:,1])*(P[:,2]>-.05); c = ell(q, V(0,-.075,-.058), (.086,.165,.036)); s = ell(local(q, V(.0725,-.060,-.018), rot('z',4)), V(0,0,0), (.0165,.150,.036)); s = smin(s, cone(q, V(.040,.078,.052), V(.0735,.004,.026), .0095, .0085), .02); k = smin(c, s, .025)
            d = smin(d, k-.0030*np.abs(np.sin(np.arctan2(q[:,0],q[:,2]+.02)*17+np.sin(q[:,1]*22)*.9)), .02)
        if st == 'curlers':
            for a, b in self.rollers(): d = smin(d, cone(q, a, b, .0150, .0150)+.0010*np.abs(np.sin(q[:,0]*420)), .004)
        return d
    def rollers(self): return [(V(0,y,z),V(.020,y-.002,z)) for y,z in ((.128,.052),(.144,.012),(.143,-.030),(.126,-.070),(.094,-.104))]+[(V(.044,.118,.034),V(.062,.096,.030)),(V(.046,.126,-.012),V(.066,.104,-.014)),(V(.045,.112,-.056),V(.064,.090,-.056))]
    def f(self, P):                                       # head space, metres, as worn
        P = P/self.K; d = smin(self.bare(P), self.hair(P), .0025)
        if self.F.get('ring'): d = np.minimum(d, sph(mir(P), LOBE+V(.004,-.009,.001), .0036))
        return d*self.K
    def paint(self, P, n, SK):
        """head space -> colour, fur, how much is hair"""
        F = self.F; h = P/self.K; q = mir(h); ag = F['age']; N = len(h); fine = n01(h,210); mid = n01(h,55); col = np.tile(SK,(N,1))*(.90+.20*mid)[:,None]
        G = lambda c, s: np.exp(-(np.linalg.norm(q-V(*c),axis=1)/s)**2)
        col = mix(col, SK*V(1.22,.80,.74), np.clip(G((.040,-.024,.066),.023)*.75+G((0,-.027,.100),.017)*.85+(1-smooth(.0,.006,self.ear(q)))*.55+G((0,-.103,.072),.018)*.35,0,1)*.80)      # blood near the surface: cheeks, nose, ears, chin
        col = mix(col, SK*V(1.10,1.08,.92), np.clip(G((0,.060,.075),.035),0,1)*.6)
        col = mix(col, SK*V(.74,.66,.70), np.clip(np.exp(-((np.linalg.norm(q-self.EYE,axis=1)-RE-.002)/.0065)**2)*(.25+.40*ag)+G((.026,-.008,.082),.011)*(.15+.5*ag),0,1))
        stub = (1-smooth(-.062,-.036,h[:,1]+.25*np.clip(q[:,0]-.03,0,None)))*smooth(-.02,.03,h[:,2])*(h[:,1]>-.118)*F.get('stub',0); stub = np.maximum(stub, F.get('stub',0)*np.exp(-((h[:,1]+.047)/.007)**2)*(q[:,0]<.028)*(h[:,2]>.06)); col = mix(col, SK*V(.50,.50,.56), stub*.55)
        if self.name in ('nena','ronnie','roberto'): sp = np.clip(np.sin(h[:,0]*330+mid*9)*np.sin(h[:,1]*290)*np.sin(h[:,2]*310+mid*7)*3-1.9,0,1); col = mix(col, SK*V(.58,.46,.42), sp*.6*(h[:,2]>0))
        for x,y,z,r in {'tesia':((.021,-.049,.090,.0016),),'lisa':((-.034,-.036,.074,.0014),),'ronnie':((.043,-.020,.070,.0021),),'michael':((.018,.052,.086,.0013),),'nena':((-.024,-.043,.086,.0026),)}.get(self.name,()): col = mix(col, V(.050,.022,.016), 1-smooth(r*.6,r*1.3,np.linalg.norm(h-V(x,y,z),axis=1)*np.where(1,1.,1.)))
        lp = 1-smooth(-.0006,.0022,self.lips(q)); lc = F.get('lipc', SK*V(.92,.56,.56)); col = mix(col, lc*(.85+.3*fine)[:,None], lp*(.92 if 'lipc' in F else .75))
        fm = self.mouth(q); cav = 1-smooth(.0002,.0018,np.abs(fm)); inm = (1-smooth(-.0005,.0012,fm)); col = mix(col, V(.085,.012,.012), np.maximum(cav*(1-lp*.6), inm)); te = 1-smooth(.0002,.0014,self.teeth(q)); ga = smooth(.0010,.0028,np.abs(h[:,1]+.0668)); col = mix(col, V(.62,.55,.42), te); 
        ao = hollow(lambda x: self.bare(x), h, n, (.003,.008,.018)); col = col*(.40+.60*ao[:,None]**1.2); col = col*(1+.10*(fine-.5))[:,None]
        sl = self.slit(q); ed = np.exp(-((sl)/.0016)**2)*(np.linalg.norm(q-self.EYE,axis=1)<RE+.0040); col = mix(col, V(.020,.012,.010), ed*np.where(q[:,1]>self.EYE[1]-.001,.55+.45*F.get('lash',0),.20+.25*F.get('lash',0)))
        # hair
        fh = self.hair(h); fb = self.bare(h); H = self.line(q); hr = 1-smooth(.0002,.0030,fh-np.minimum(fb,.004)*0); hr = hr*smooth(-.002,.006,H) if F['hair'] not in ('long','bun','curlers') else hr
        if F['hair'] in ('fade','cap','dad','short'): hr = hr*(1-.85*(1-smooth(-.050,.040,q[:,1]))*(F['hair']=='fade'))
        br = 1-smooth(.0004,.0022,self.brow(q)); br = br*(.84+.16*np.sin(q[:,0]*900+q[:,1]*500)); mo = (1-smooth(.0004,.0030,self.tash(q)))*(1-lp*.6)
        strand = .62+.76*np.abs(np.sin(np.arctan2(h[:,0]+.012,h[:,2]+.030)*70+h[:,1]*40+np.sin(h[:,1]*90)*1.2)); hc = np.tile(self.hc,(N,1))*strand[:,None]
        if self.name in ('ronnie','roberto','nena'): grey = np.clip(smooth(.05,-.03,h[:,1])*.75*(q[:,0]>.045)+(.55 if self.name=='nena' else 0)+n01(h,160)*.25-.10,0,1); hc = mix(hc, V(.24,.235,.23)*strand[:,None], grey)
        if F['hair']=='curlers':
            k = np.min([cone(q, a, b, .0158, .0158) for a, b in self.rollers()],0); kk = 1-smooth(.0,.0015,k); hc = mix(hc, V(.58,.17,.27), kk*(.65+.35*np.sign(np.sin(q[:,0]*420+q[:,1]*120)))); hr = np.maximum(hr*(1-kk), kk*0); col = mix(col, V(.58,.17,.27)*(.75+.35*fine)[:,None], kk)
        aoh = hollow(self.hair, h, n, (.004,.010)); hc = hc*(.35+.65*aoh)[:,None]; hair = np.clip(hr*2.2+br*F['br']**.3*.92+mo,0,1); col = mix(col, hc, hair)
        if F.get('ring'): col = mix(col, V(.62,.40,.08), 1-smooth(.0,.0012,sph(q, LOBE+V(.004,-.009,.001), .0036)))
        fur = np.clip(hr*{'long':.45,'bun':.35,'curlers':.35,'fade':.75,'cap':.45}.get(F['hair'],.62)+mo*.50+br*.07+stub*.03,0,1)*(1-cav)*(1-te); return col, fur, hr
    def weights(self, p, HD):
        h = (p-HD)/self.K; b = .0050+.45*np.clip(np.abs(h[:,0])-.0185,0,.05); j = (1-smooth(0,1,(h[:,1]+.0670+b)/(2*b)))*smooth(-.010,.030,h[:,2])*(h[:,1]>-.135)*(self.hair(h)>.003); nk = (1-smooth(-.115,-.070,h[:,1]))*(1-j)*(self.hair(h)>.003); return {'head':(1-j)*(1-nk),'rjaw':j,'neck':nk}
# loose strands over the hair, so its outline is not a helmet
def strands(name, face, HD, ob_pts, count, rng):
    p, n, hr, names, keep = ob_pts; st = face.F['hair']; h = (p-HD)/face.K; VS, FS, WS, CC = [], [], [], []; pr = np.clip(hr,0,1)**2*np.where(h[:,1]<-.16,.2,1.); pr = pr/pr.sum(); lmin, lmax, stand, down = {'fade':(.010,.022,.70,.05),'short':(.012,.026,.45,.25),'dad':(.012,.030,.06,.35),'bowl':(.018,.036,.10,.6),'long':(.04,.09,.022,.6),'bun':(.016,.034,.05,.05),'curlers':(.010,.024,.14,.15),'cap':(.008,.016,.10,.6)}[st]
    if st == 'long': pr = pr*(1-(h[:,2]>.015)*(np.abs(h[:,0])<.050)*(h[:,1]<.085)); pr = pr/pr.sum()
    for i in rng.choice(len(p), count, p=pr):
        ln = rng.uniform(lmin,lmax); x,y,z = h[i]; comb = {'fade':V(x*4,.35,.55),'short':V(x*4,-.1,.7),'dad':V(x*6+.3,-.35,-.8),'bowl':V(x*5,-1,.9 if z>.0 else -.4),'long':V(np.sign(x)*(.30 if y>.05 else .02),-1,-.25 if y>.05 else 0),'bun':V(0,-.15 if y>.03 else .1,-1),'curlers':V(0,-.4,-.8),'cap':V(0,-1,-.3)}[st]
        nn = n[i]; d = comb-nn*(comb@nn); d /= np.linalg.norm(d)+1e-9; d = d+nn*(stand*rng.uniform(.3,1.4)+.04)+rng.normal(0,.045 if st in ('long','bun') else .08,3); d /= np.linalg.norm(d); side = np.cross(d, nn+rng.normal(0,.2,3)); side /= np.linalg.norm(side); w = {names[k]: keep[i,k] for k in np.nonzero(keep[i])[0]}; o = len(VS)
        g = .55*(name in ('nena',))+(.35*(h[i,1]<.02) if name in ('ronnie','roberto') else 0); c = (face.hc*(1-g)+V(.25,.245,.24)*g)*rng.uniform(.45,1.5)
        for j in range(4):
            k = j/3; c0 = p[i]-nn*.0012+d*ln*k-nn*(stand*.35*ln*k*k)+V(0,-.30*down*ln*k*k,0); ww = .00058*(1-k*.85); VS.extend((c0-side*ww, c0+side*ww)); WS.extend((w,w)); CC.extend((c,c))
        for j in range(3): a = o+j*2; FS.append((a,a+1,a+3,a+2))
    me = bpy.data.meshes.new('Strands'); me.from_pydata(B2(np.array(VS)).tolist(), [], FS); me.update(); ob = bpy.data.objects.new('Strands', me); bpy.context.collection.objects.link(ob); ks = sorted({k for w in WS for k in w}); finish(ob, np.array(CC), np.zeros(len(VS)), {k: np.array([w.get(k,0.) for w in WS]) for k in ks}, np.zeros(len(VS)))
# cloth: folds that start somewhere and run out, not ripples
def fold(p, d, k, a, s=13.):
    d = np.asarray(d,float); d = d/np.linalg.norm(d); t = p@d*k+2.3*wob(p,s)+1.4*wob(p[:,[2,0,1]]+.21,s*1.9); return -a*(1-np.abs(np.sin(t)))**2*(.35+.65*n01(p+.13,s*1.3))
