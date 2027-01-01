"""The house: python tools/build_house.py   (then bake_house.py in Blender for the light, see the end of this file)
Two floors, 34 rooms, two staircases. Game space: x east, y up, z south (front door), metres. The upper floor starts at y = 3."""
import json, sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from kit import Kit, lin, pack, unit, tris
ROOT = Path(__file__).parent.parent; W2 = .07; CH = 2.7; UP = 3.; LM = 3072
TILE = dict(plank=2., wood=1.4, paint=1.6, plaster=2., wphall=.95, wpliving=1.0, wpmaster=.7, wpsitter=.6, wpchild=.8, wpstudy=.8, checker=1.2, tile=.9, hexa=.6, slate=1.6, carpet=1., fabric=.5, leather=.7, metal=.8, steel=.8, brass=.5, marble=1.2, brick=1., card=.7, wicker=.35, leaf=.3, ceramic=1., machuca=1.2, machucb=1.2, narra=2.5, tabla=2.7, lime=2.7, adobe=2., mural=2.7, kisame=1.8, tin=1.2, solihiya=.24, inabel=.62, capiz=.72, callado=1.)
K = Kit(TILE); at = K.at; box = K.box; cyl = K.cyl; lathe = K.lathe; tube = K.tube; cloth = K.cloth; ball = K.ball; hit = K.hit; R = K.r
# room: floor, x0, z0, x1, z1, wall, wall tint, floor material, floor tint, lower-wall panel, name
ROOMS = dict(
 hall=(0,8.6,8.0,13,18.6,'lime','dcc590','machuca','ffffff','wood','Hallway'), gallery=(0,8.6,6.2,17.4,8.0,'lime','cfc09c','machuca','f0e6dc','wood','Downstairs corridor'), eastgal=(0,17.4,6.2,26,8.0,'lime','cfc09c','machuca','f0e6dc','wood','East corridor'), back=(0,7.2,0,10.6,6.2,'adobe','d0c4a8','slate','9a9a94','','Back hall'), kitchen=(0,0,0,7.2,6.2,'lime','c3cba0','machucb','ffffff','','Kitchen'),
 living=(0,0,11.6,8.6,18.6,'mural','dfe0c6','narra','a86c42','','Living room'), library=(0,0,6.2,8.6,11.6,'tabla','6d8066','narra','955c38','wood','Library'), dining=(0,13,13.0,20,18.6,'mural','e8d3a8','machuca','e4e8e2','','Dining room'), wc=(0,13,8.0,15.4,10.8,'lime','a9bdb2','hexa','ffffff','tile','Downstairs toilet'), cloak=(0,13,10.8,15.4,13.0,'tabla','a09a7c','slate','8b8780','','Cloakroom'),
 study=(0,15.4,8.0,20,13.0,'tabla','94694a','narra','8a5432','wood','Study'), conserv=(0,20,8.0,26,13.0,'adobe','c6cdb4','machucb','f2efe6','','Garden room'), drawing=(0,20,13.0,26,18.6,'mural','e6c6bd','narra','9c6440','','Music room'), laundry=(0,10.6,0,14.2,6.2,'lime','c2c9bd','machucb','dcdcd2','tile','Laundry'), storage=(0,14.2,0,17,6.2,'adobe','b0a68f','slate','8b8780','','Storage room'),
 backstairs=(0,17,0,19.6,6.2,'lime','b9ae90','plank','7a5a3e','paint','Back stairs'), games=(0,19.6,0,26,6.2,'tabla','7f9a80','narra','8a5432','wood','Games room'), closet=(0,8.67,12.55,9.7,14.55,'adobe','9a8f78','plank','7a5a3e','','Under the stairs'),
 landing=(1,8.6,8.0,13,18.6,'tabla','a3b89c','narra','a86c42','wood','Upstairs landing'), upcorr=(1,0,6.2,13.6,8.0,'tabla','c0b48e','narra','a06640','wood','Upstairs corridor'), eastup=(1,13.6,6.2,26,8.0,'tabla','c0b48e','narra','a06640','wood','Upstairs east corridor'), master=(1,0,11.6,8.6,18.6,'mural','b9c8dc','narra','955c3a','','Ronnie and Tesia’s room'), wardrobe=(1,0,8.0,4.4,11.6,'tabla','b4aa94','narra','8a5636','','Walk-in closet'), ensuite=(1,4.4,8.0,8.6,11.6,'lime','b9b0ba','hexa','ffffff','tile','Their bathroom'),
 sitter=(1,0,0,6,6.2,'tabla','d2bd90','narra','a86c42','','Your room'), guest=(1,6,0,11.6,6.2,'tabla','9cb6a4','narra','955c3a','','Guest room'), linen=(1,11.6,0,13.8,6.2,'tabla','c4bca6','plank','9c714c','','Linen room'), bath=(1,13.8,0,17,6.2,'lime','a6c0ba','hexa','ffffff','tile','Bathroom'), backlanding=(1,17,0,19.6,6.2,'lime','b9ae90','plank','7a5a3e','paint','Top of the back stairs'), locked=(1,19.6,0,26,6.2,'tabla','6f6a60','plank','6d5038','','Locked room'),
 sewing=(1,13,8.0,20,13.0,'tabla','c79f97','narra','a06640','','Sewing room'), child=(1,13,13.0,20,18.6,'wpchild','cdb469','narra','a06a44','','Randy’s room'), dust=(1,20,8.0,26,13.0,'tabla','98947f','plank','6d5038','','Unused room'), granny=(1,20,13.0,26,18.6,'tabla','b88d8f','narra','8a5432','','Lola’s room'))
SH = dict(hall=(2.4,7.6), landing=(2.4,7.6), back=(1.,0), living=(.6,7.6), dining=(3.2,7.6), wc=(3.2,4.4), study=(4.,4.4), laundry=(.8,0), storage=(1.2,0), closet=(2.4,7.6), master=(0,7.6), bath=(7.6,0), sewing=(3.6,4.4), child=(3.2,7.6))   # rooms furnished in the first, smaller plan keep their numbers and move by this
CEIL = {**{r: ('tin','d2d2c4') for r in ('living','dining','drawing','master','library')}, **{r: ('plaster','cfcabd') for r in ('wc','bath','ensuite','closet','laundry')}}; HEAD = 2.62   # how high the carving over an open arch goes
RID = {n: i for i, n in enumerate(ROOMS)}; TRIM = {r: 'wood' for r in ('hall','landing','dining','study','library','gallery','eastgal','upcorr','eastup','drawing','games')}; DARK = '6b4730'; WHITE = 'cfc8b6'; CORR = {'hall','landing','gallery','upcorr','eastgal','eastup','backstairs','backlanding'}
# doors: floor, axis the wall runs along, wall line, centre, width, kind, rooms on the low and high side
DOORS = [(0,'z',8.6,17.65,1.4,'arch','living','hall'), (0,'z',13,16.2,1.6,'arch','hall','dining'), (0,'x',8.0,11.2,1.8,'arch','gallery','hall'), (0,'z',8.6,7.1,.85,'leaf','library','gallery'), (0,'z',8.6,10.6,.9,'leaf','library','hall'), (0,'x',6.2,4.6,.9,'leaf','kitchen','library'), (0,'x',11.6,6.1,1.2,'arch','library','living'),
 (0,'z',7.2,2.05,.85,'leaf','kitchen','back'), (0,'x',6.2,9.55,.85,'leaf','back','gallery'), (0,'z',10.6,1.8,.85,'leaf','back','laundry'), (0,'x',6.2,12.6,.85,'leaf','laundry','gallery'), (0,'z',14.2,2.7,.85,'leaf','laundry','storage'), (0,'z',17,5.5,.8,'leaf','storage','backstairs'), (0,'x',6.2,18.85,.85,'leaf','backstairs','eastgal'), (0,'z',19.6,3.6,.85,'leaf','backstairs','games'), (0,'x',6.2,23.6,1.0,'leaf','games','eastgal'),
 (0,'z',13,9.1,.8,'leaf','hall','wc'), (0,'z',13,11.9,.85,'leaf','hall','cloak'), (0,'z',15.4,11.9,.8,'leaf','cloak','study'), (0,'x',8.0,16.0,.85,'leaf','gallery','study'), (0,'x',13.0,18.3,.85,'leaf','study','dining'), (0,'z',20,11.9,.85,'leaf','study','conserv'), (0,'x',8.0,23.2,1.2,'arch','eastgal','conserv'), (0,'z',17.4,7.1,1.3,'arch','gallery','eastgal'), (0,'x',13.0,21.3,1.0,'leaf','conserv','drawing'), (0,'z',20,16.4,1.2,'arch','dining','drawing'),
 (0,'x',18.6,10.95,1.0,'front','hall',None), (0,'x',0,9.75,.9,'backdoor',None,'back'), (0,'z',9.7,13.02,.7,'closet','closet','hall'),
 (1,'x',8.0,11.2,1.8,'arch','upcorr','landing'), (1,'x',6.2,5.1,.85,'leaf','sitter','upcorr'), (1,'z',6,4.7,.8,'leaf','sitter','guest'), (1,'x',6.2,10.5,.85,'leaf','guest','upcorr'), (1,'z',11.6,4.2,.8,'leaf','guest','linen'), (1,'x',6.2,12.7,.8,'leaf','linen','upcorr'), (1,'z',13.8,4.6,.8,'leaf','linen','bath'), (1,'x',6.2,15.9,.85,'leaf','bath','eastup'), (1,'x',6.2,18.85,.85,'leaf','backlanding','eastup'), (1,'x',6.2,23.0,.85,'locked','locked','eastup'), (1,'z',13.6,7.1,1.3,'arch','upcorr','eastup'),
 (1,'x',8.0,3.5,.85,'leaf','upcorr','wardrobe'), (1,'x',11.6,1.2,.8,'leaf','wardrobe','master'), (1,'z',4.4,10.9,.8,'leaf','wardrobe','ensuite'), (1,'x',11.6,6.9,.85,'leaf','ensuite','master'), (1,'z',8.6,9.9,.85,'leaf','ensuite','landing'), (1,'z',8.6,17.65,.85,'leaf','master','landing'),
 (1,'z',13,9.4,.85,'leaf','landing','sewing'), (1,'z',13,15.8,.85,'leaf','landing','child'), (1,'x',13.0,19.35,.8,'leaf','sewing','child'), (1,'z',20,11.7,.85,'leaf','sewing','dust'), (1,'x',8.0,23.2,.9,'leaf','eastup','dust'), (1,'x',13.0,21.3,.85,'leaf','dust','granny'), (1,'z',20,17.4,.85,'leaf','child','granny')]
# windows: room, side, centre, width, sill, head, curtain colour, how closed the curtain is
WINS = [('kitchen','N',2.4,1.3,1.12,2.2,'b9a77c',.22), ('kitchen','W',3.9,1.1,.9,2.2,'b9a77c',.3), ('back','N',8.0,.7,1.2,2.1,'',0), ('library','W',8.0,1.65,.6,2.3,'4a4f3a',.34), ('library','W',10.2,1.65,.6,2.3,'4a4f3a',.34), ('living','S',2.0,1.65,.6,2.3,'5a2a26',.34), ('living','S',5.3,1.65,.6,2.3,'5a2a26',.34), ('living','W',13.0,1.2,.6,2.3,'5a2a26',.34),
 ('dining','S',14.7,1.65,.6,2.3,'4c5a45',.32), ('dining','S',17.9,1.65,.6,2.3,'4c5a45',.32), ('drawing','S',21.6,1.65,.6,2.3,'4a3a55',.34), ('drawing','S',24.4,1.65,.6,2.3,'4a3a55',.34), ('drawing','E',15.6,1.65,.6,2.3,'4a3a55',.34), ('conserv','E',9.4,1.6,.45,2.35,'',0), ('conserv','E',11.5,1.6,.45,2.35,'',0), ('eastgal','E',7.1,1.0,.6,2.3,'5a4a35',.34), ('laundry','N',12.2,1.0,1.25,2.15,'',0), ('games','E',2.0,1.3,.75,2.25,'3f4a38',.32), ('games','N',22.8,1.3,.75,2.25,'3f4a38',.32),
 ('landing','S',10.7,1.65,.6,2.3,'8d8672',.34), ('upcorr','W',7.1,1.0,.6,2.3,'6d5a4a',.36), ('eastup','E',7.1,1.0,.6,2.3,'6d5a4a',.36), ('master','S',1.9,1.65,.6,2.3,'46536a',.38), ('master','S',5.6,1.65,.6,2.3,'46536a',.36), ('master','W',13.0,1.2,.6,2.3,'46536a',.36), ('ensuite','N',0,0,0,0,'',0), ('sitter','N',3.0,1.3,.75,2.25,'94805c',.3), ('sitter','W',1.0,1.0,.75,2.25,'94805c',.3), ('guest','N',8.8,1.4,.6,2.3,'5f7060',.34), ('bath','N',16.4,.8,1.25,2.15,'',0),
 ('child','S',14.6,1.3,.75,2.25,'a08a4a',.3), ('child','S',18.0,1.3,.75,2.25,'a08a4a',.3), ('dust','E',10.4,1.65,.6,2.3,'7a776c',.4), ('granny','S',22.0,1.65,.6,2.3,'6a4a55',.36), ('granny','S',24.6,1.3,.6,2.3,'6a4a55',.36), ('granny','E',15.8,1.3,.6,2.3,'6a4a55',.36)]
WINS = [w for w in WINS if w[3]]; NOHIDE = {('kitchen','W',3.9)}
LAMPS = {}; SWITCH = {}; SPOTS = []; EXTRA = {}; HIDES = []; SOFT = []
def ydoor(k): return 2.25 if k == 'arch' else 1.9 if k == 'closet' else 2.05
def holes(room, side):
    f, x0, z0, x1, z1 = ROOMS[room][:5]; ax, line = {'N': ('x', z0), 'S': ('x', z1), 'W': ('z', x0), 'E': ('z', x1)}[side]; out = []
    for fl, a, l, c, w, k, lo, hi in DOORS:
        if fl == f and a == ax and abs(l-line) < .01 and room in (lo, hi): out.append((c-w/2, c+w/2, 0, HEAD if k == 'arch' else ydoor(k), 'd'))
    for r, s_, c, w, y0, y1, *_ in WINS:
        if r == room and s_ == side: out.append((c-w/2, c+w/2, y0, y1, 'w'))
    return out
# ---- walls, floors, ceilings, trim -----------------------------------------------------------------------
MAIN, BACK = (2.4, 7.6), (10.8, -4.1)                                       # both staircases are the same model, moved by this
void_ = lambda d: (6.27+d[0], 7.3+d[0], 4.95+d[1], 9.2+d[1]); VOIDS = dict(hall=void_(MAIN), landing=void_(MAIN), backstairs=void_(BACK), backlanding=void_(BACK))
def shell(room):
    f, x0, z0, x1, z1, wall, wc, fl, fc, pan, _ = ROOMS[room]; Y = f*UP; K.room = room; tr = TRIM.get(room, 'paint'); tc = DARK if tr == 'wood' else WHITE
    if room == 'closet': return under_stairs(MAIN, 'hall', 1)
    a, b, c, d = x0+W2, x1-W2, z0+W2, z1-W2; void = [VOIDS[room]] if room in VOIDS and f else []
    K.rect([a, b], [c, d], void, lambda u, v: (u, Y, v), (0,1,0), fl, fc); K.rect([a, b], [c, d], [VOIDS[room]] if room in VOIDS and not f else [], lambda u, v: (u, Y+CH, v), (0,-1,0), *CEIL.get(room, ('kisame','c9ccb8')), .6)
    for side, u0, u1, n, pt in (('N',a,b,(0,0,1),lambda u,v:(u,Y+v,c)), ('S',a,b,(0,0,-1),lambda u,v:(u,Y+v,d)), ('W',c,d,(1,0,0),lambda u,v:(a,Y+v,u)), ('E',c,d,(-1,0,0),lambda u,v:(b,Y+v,u))):
        H = holes(room, side); hs = [h[:4] for h in H]; low = {'wood': .95, 'paint': 1.0, 'tile': 1.3}.get(pan, 0); clip = lambda y0, y1: [(p, q, max(r, y0), min(t, y1)) for p, q, r, t in hs if min(t, y1) > max(r, y0)]
        if low: K.rect([u0, u1], [0, low], clip(0, low), pt, n, 'tile' if pan == 'tile' else tr if pan == 'wood' else 'paint', 'd8dcd2' if pan == 'tile' else tc if pan == 'wood' else 'a9ac98')
        K.rect([u0, u1], [low, CH], clip(low, CH), pt, n, wall, wc)
        V = np.array(n, float); rot = {'N': 0, 'S': 180, 'W': 90, 'E': -90}[side]
        def strip(p, q, y, h, t, m=tr, col=tc, r=.006):
            if q-p > .03: o = pt((p+q)/2, y); K_at = K.at(o[0], o[1], o[2], rot); K_at.__enter__(); box(q-p, h, t, 0, 0, t/2, m, col, r, skip='k', dens=.8); K_at.__exit__(None, None, None)
        gaps = lambda y: [(p-.09, q+.09) for p, q, r0, t in hs if r0 <= y < t]
        def run(y, h, t, **k):
            p = u0
            for g0, g1 in sorted(gaps(y))+[(u1, u1)]: strip(p, min(g0, u1), y, h, t, **k); p = g1
        run(0, .13, .018); strip(u0, u1, CH-.07, .07, .05, 'paint' if tr == 'paint' else tr, tc, .02)
        if low: run(low-.02, .05, .03, **(dict(m='ceramic', col='7f9790') if pan == 'tile' else {}))
        if pan == 'wood':                                                 # raised panels
            run(low-.12, .1, .012); n_ = max(1, round((u1-u0)/.62)); g = gaps(.4)
            for i in range(n_+1):
                q = u0+(u1-u0)*i/n_; lo, hi = max(u0, q-.045), min(u1, q+.045)
                if not any(hi > g0 and lo < g1 for g0, g1 in g): strip(lo, hi, .13, low-.25, .012)
        # things you cannot walk through
        p = u0-W2
        for g0, g1, r0, t, k in sorted([h for h in H if h[4] == 'd'])+[(u1+W2, 0, 0, 0, '')]:
            if g0-p > .01: o = pt((p+g0)/2, 0); hx, hz = (g0-p, W2*2) if side in 'NS' else (W2*2, g0-p); hit(hx, CH, hz, o[0]-V[0]*W2, Y, o[2]-V[2]*W2)
            p = g1
def openings():
    for f, a, line, c, w, k, lo, hi in DOORS:
        Y = f*UP; h = HEAD if k == 'arch' else ydoor(k); K.room = hi or lo; m = TRIM.get(K.room, 'paint'); base = (c, Y, line, 0) if a == 'x' else (line, Y, c, 90)
        n0 = len(K.out)
        with at(*base):
            tcol = lambda r: DARK if TRIM.get(r) == 'wood' else WHITE
            for sx in (-1, 1): box(.03, h, .15, sx*(w/2-.015 if k != 'arch' else w/2-.01), 0, 0, m, tcol(K.room), .004, skip='bt')
            box(w, .03, .15, 0, h-.03, 0, m, tcol(K.room), .004)
            if k == 'arch':                                               # a carved transom you can see through
                box(w-.05, .05, .10, 0, 2.17, 0, m, tcol(K.room), .012); n_ = max(2, round(w/.40)); [K.quad((-sg*(w/2-.03), 2.22, sg*.014), (sg*(w-.06),0,0), (0,.37,0), 'callado', 'a8794e', uv=[[0,0],[n_,0],[n_,1],[0,1]], n=(0,0,sg), dens=.6) for sg in (-1, 1)]
                for sx in (-1, 1): K.quad((sx*(w/2-.03), 1.80, .014), (-sx*.36,0,0), (0,.37,0), 'callado', 'a8794e', uv=[[.5,0],[1.,0],[1.,1],[.5,1]] if 0 else [[0,1],[.5,1],[.5,.0],[0,.0]], n=(0,0,1), dens=.6) if 0 else tube([(sx*(w/2-.03), 1.86, 0), (sx*(w/2-.05), 2.02, 0), (sx*(w/2-.13), 2.12, 0), (sx*(w/2-.30), 2.165, 0)], .016, m, tcol(K.room), 7)
            if hi and lo: [q.update(also=lo) for q in K.out[n0:]]          # the frame is seen from both rooms
            for side, r in ((-1, lo), (1, hi)):
                if a == 'z': side = side                                   # local +z is the high side for both directions after the turn
                if not r: continue
                K.room = r; m_ = TRIM.get(r, 'paint'); q = tcol(r); zc = side*(W2+.011) if k != 'closet' else side*(.035)
                for sx in (-1, 1): box(.085, h+.085, .022, sx*(w/2+.04), 0, zc, m_, q, .008)
                box(w+.24, .10, .032, 0, h+.0, zc+side*.004, m_, q, .01)
                if k in ('leaf', 'front', 'locked') and (TRIM.get(r) == 'wood' or r in ('living','master','granny','sitter','guest','sewing','library')):   # carving over the door
                    ww = w+.10; K.quad((-side*ww/2, 2.20, side*(W2+.004)), (side*ww,0,0), (0,.28,0), 'wood', '2b1c12', n=(0,0,side), dens=.4); n_ = max(2, round(ww/.30)); K.quad((-side*ww/2, 2.20, side*(W2+.016)), (side*ww,0,0), (0,.28,0), 'callado', 'a8794e' if m_ == 'wood' else 'd2c8b0', uv=[[0,0],[n_,0],[n_,1],[0,1]], n=(0,0,side), dens=.6); [box(ww+.08, .035, .03, 0, y, side*(W2+.012), m_, q, .008) for y in (2.17, 2.48)]
            K.room = hi or lo
            n0 = len(K.out)
            if k != 'closet': box(w, .012, .145, 0, 0, 0, 'wood', '4d3423', .004, skip='b')
            if hi and lo: [q.update(also=lo) for q in K.out[n0:]]
INABEL = dict(landing='e8e0cc', sitter='efe6d0', guest='dfe6da', upcorr='e8e0cc', eastup='e8e0cc', kitchen='f0ead8', granny='d8c4c0')
def windows():
    for room, side, c, w, y0, y1, cc, closed in WINS:
        f, x0, z0, x1, z1 = ROOMS[room][:5]; K.room = room; m = TRIM.get(room, 'paint'); q = DARK if m == 'wood' else WHITE; h = y1-y0; base = {'N': (c, z0+W2, 0), 'S': (c, z1-W2, 180), 'W': (x0+W2, c, 90), 'E': (x1-W2, c, -90)}[side]
        with at(base[0], f*UP, base[1], base[2]):                          # local +z looks into the room
            D = .17; g = -.10
            for sx in (-1, 1): K.quad((sx*w/2, y0, 0), (0,0,-D), (0,h,0), m, q, n=(-sx,0,0)); box(.085, h+.06, .024, sx*(w/2+.035), y0-.02, .012, m, q, .008, skip='k')
            K.quad((-w/2, y1, 0), (w,0,0), (0,0,-D), m, q, n=(0,-1,0)); K.quad((-w/2, y0, 0), (w,0,0), (0,0,-D), m, q, n=(0,1,0)); box(w+.25, .1, .034, 0, y1, .017, m, q, .01, skip='k'); box(w+.26, .035, .13, 0, y0-.037, -.014 if cc else .055, m, q, .012); box(w+.16, .08, .02, 0, y0-.115, .01, m, q, .006, skip='k')
            for sx in (-1, 1): box(.05, h, .045, sx*(w/2-.025), y0, g, m, q, .006)
            for yy in (y0, y1-.05): box(w-.1, .05, .045, 0, yy, g, m, q, .006)
            hang_ = .27 if h > 1.3 else .20; iw = w-.10; pane = lambda x0, x1, ya, yb, z: K.quad((x0, ya, z), (x1-x0,0,0), (0,yb-ya,0), 'capiz', 'ffffff', uv=(lambda nx, ny, ox: [[ox/8,0],[(ox+nx)/8,0],[(ox+nx)/8,ny/8],[ox/8,ny/8]])(max(1, round((x1-x0)/.09)), max(1, round((yb-ya)/.09)), R.integers(8)), n=(0,0,1), dens=.6)
            pane(-iw/2, iw/2, y1-.05-hang_, y1-.05, g+.004); box(iw, .045, .05, 0, y1-.05-hang_-.03, g+.006, m, q, .008)   # shell over the top, shell shutters slid to the sides
            sw = iw*(.165 if cc else .16); yb = y1-.08-hang_
            for sx in (-1, 1):
                x0, x1 = sorted((sx*iw/2, sx*(iw/2-sw))); pane(x0, x1, y0+.05, yb, g+.026); [box(.032, yb-y0-.05, .03, x, y0+.05, g+.028, m, q, .005) for x in (x0+.016, x1-.016)]; [box(sw, .032, .03, (x0+x1)/2, y, g+.028, m, q, .005) for y in (y0+.05, yb-.032)]
            if f == 0 and cc: [tube([(x, y0+.03, g-.035), (x, y0+(yb-y0)*.42, g-.035), (x, yb+.02, g-.035)], .0065, 'metal', '1f1c1a', 5, dens=.5) for x in np.linspace(-(iw/2-sw), iw/2-sw, 6)[1:-1]]; tube([(-iw/2, y0+(yb-y0)*.42, g-.035), (iw/2, y0+(yb-y0)*.42, g-.035)], .0065, 'metal', '1f1c1a', 5, dens=.5)
            K.quad((-w/2, y0, g-.05), (w,0,0), (0,h,0), 'glass', 'ffffff', uv=[[0,0],[w,0],[w,h],[0,h]], n=(0,0,1), dens=.02)
            if .55 < y0 < .7:                                               # the little window under the window, with its turned bars
                K.quad((-w/2+.02, .13, .003), (w-.04,0,0), (0,y0-.27,0), 'wood', '2a1b12', n=(0,0,1), dens=.4); [box(w, .035, .05, 0, y, .02, m, q, .008) for y in (.12, y0-.15)]; nb = round(w/.13); [lathe([(.010,0),(.019,.03),(.010,.06),(.022,.15),(.012,.24),(.018,.27),(.010,.295)], -w/2+w*(i+.5)/nb, .155, .022, m, q, 8, dens=.6) for i in range(nb)]
            if cc:                                                         # curtains on a rail
                top = y1+.17; bot = .03 if y0 < .7 else y0-.22; tube([(-w/2-.28, top, .10), (w/2+.28, top, .10)], .011, 'brass', '8f7440')
                for sx in (-1, 1):
                    ball(.022, sx*(w/2+.29), top, .10, 'brass', '8f7440', 10); wid = (w/2+.2)*closed*1.6; s0 = R.random()*6
                    def fold(u, v, sx=sx, wid=wid, s0=s0): k = 1-.16*np.sin(v*np.pi)**2; x = sx*(w/2+.24-u*wid*k); return (x, bot+(top-bot)*v, .10+.034*np.sin(u*wid*46+s0+.5*np.sin(v*3+s0))*(1-.35*v)+.012*np.sin(u*9+v*5+s0))
                    cloth(fold, 56, 10, wid*1.6, top-bot, 'inabel' if room in INABEL else 'fabric', INABEL.get(room, cc))
                hang = .16
                if y0 < .7 and (room, side, c) not in NOHIDE: hide('curtain', 'behind the curtain', (w/2+.10, 1.55, .21), (w/2-.05, 0, .62), (w/2+.12, 1.2, .16))
                cloth(lambda u, v: ((u-.5)*(w+.5), top-.02-hang*(1-v)-.03*abs(np.sin(u*9.4)), .145+.018*np.sin(u*(w+.5)*40)), 70, 4, w+.8, hang, 'inabel' if room in INABEL else 'fabric', INABEL.get(room, cc))
# ---- the staircase ---------------------------------------------------------------------------------------
RISE, RUN, Z0, NT = .1875, .27, 9.0, 15; ramp = lambda z: RISE*(1+(Z0-z)/RUN)
def stairs(shift, lo_, up_, door):
    with at(shift[0], 0, shift[1]): stairs_(lo_, up_, door)
def stairs_(lo_, up_, door):
    wc = ROOMS[up_][5:7]
    xa, xb = 6.27, 7.3; K.room = lo_
    for i in range(NT+1):
        z = Z0-i*RUN; y = i*RISE
        K.quad((xa, y, z), (xb-xa,0,0), (0,RISE,0), 'paint', 'b9b09b', n=(0,0,1))
        if i < NT:
            box(xb-xa+.035, .035, RUN+.03, (xa+xb)/2+.0175, y+RISE-.035, z-RUN/2+.015, 'wood', '8a5c3a', .012, 2)
            box(.68, .010, RUN+.02, (xa+xb)/2, y+RISE, z-RUN/2+.016, 'carpet', '5e2320', .004, skip='b'); box(.68, RISE-.036, .010, (xa+xb)/2, y+.001, z+.005, 'carpet', '5e2320', .003, skip='k'); tube([(xa+.12, y+RISE+.012, z-RUN+.012), (xb-.12, y+RISE+.012, z-RUN+.012)], .006, 'brass', '9a7c42', 6)
            for q in (.07, .205):                                          # balusters
                zz = z-q; b = y+RISE; t = ramp(zz)+.83-b; lathe([(.011,0),(.018,.02),(.018,.09),(.010,.11),(.017,.17),(.021,.25),(.012,t*.62),(.009,t*.72),(.015,t*.75),(.012,t*.79),(.012,t)], xb-.02, b, zz, 'paint', WHITE, 10)
    def slab(x0, x1, z0, z1, lo, hi, mat, col):                             # a board that follows the slope
        A = lambda x, z, o: (x, ramp(z)+o, z); s = np.hypot(1, RISE/RUN)*(z0-z1)
        for x, n in ((x0, (-1,0,0)), (x1, (1,0,0))): K.patch([A(x,z0,lo), A(x,z1,lo), A(x,z1,hi), A(x,z0,hi)], [n]*4, [[0,0],[s,0],[s,hi-lo],[0,hi-lo]], [[0,1,2],[0,2,3]], mat, col)
        for o, n in ((lo, (0,-1,-.7)), (hi, (0,1,.7))): K.patch([A(x0,z0,o), A(x0,z1,o), A(x1,z1,o), A(x1,z0,o)], [unit(np.array(n))]*4, [[0,0],[s,0],[s,x1-x0],[0,x1-x0]], [[0,1,2],[0,2,3]], mat, col)
    slab(xb-.005, xb+.035, Z0+.02, 4.95, -.42, -.02, 'wood', DARK); slab(xb-.055, xb+.015, Z0+.0, 5.0, .83, .885, 'wood', '5e3a24'); slab(xa, xa+.03, Z0, 4.95, -.05, .10, 'wood', DARK)
    def newel(x, y, z, h): box(.11, h, .11, x, y, z, 'wood', '5e3a24', .012, 2); box(.14, .035, .14, x, y+h, z, 'wood', '5e3a24', .012, 2); ball(.055, x, y+h+.08, z, 'wood', '5e3a24', 16); box(.13, .16, .13, x, y, z, 'wood', '5e3a24', .01)
    newel(xb-.02, 0, Z0+.06, 1.12); K.room = up_
    newel(xb-.02, UP, 4.95, 1.05); newel(xb-.02, UP, 9.22, 1.05)
    rail = lambda n, f, a, b: ([lathe([(.011,0),(.018,.02),(.018,.10),(.010,.12),(.017,.19),(.021,.28),(.012,.62),(.009,.74),(.015,.77),(.012,.82),(.012,.90)], *f(i/n), 'paint', WHITE, 10) for i in range(1, n)], tube([a, b], .032, 'wood', '5e3a24', 10))
    rail(31, lambda k: (xb-.02, UP, 5.0+k*4.17), (xb-.02, UP+.92, 4.97), (xb-.02, UP+.92, 9.2)); rail(8, lambda k: (xa+k*.95, UP, 9.22), (xa, UP+.92, 9.22), (xb-.05, UP+.92, 9.22))
    # edges of the opening
    K.quad((xb, CH, 4.95), (0,0,4.25), (0,.3,0), 'paint', WHITE, n=(-1,0,0)); K.quad((xa, CH, 9.2), (xb-xa,0,0), (0,.3,0), 'paint', WHITE, n=(0,0,-1)); K.quad((xa, CH, 4.95), (0,0,4.25), (0,.3,0), *wc, n=(1,0,0)); box(.05, .035, 4.3, xb, UP-.02, 7.07, 'wood', DARK, .01); box(xb-xa+.02, .035, .05, (xa+xb)/2, UP-.02, 9.2, 'wood', DARK, .01)
    # collisions
    for i in range(NT):
        z = Z0-i*RUN-RUN/2; h = ramp(z); lo = 1.95 if door and 5.07 < z < 5.77 else 0
        hit(.07, h+.9-lo, RUN, xb-.01, lo, z)
        if z > 6.75: hit(xb-xa, max(h-.25, .02), RUN, (xa+xb)/2, 0, z)
    hit(.09, 1.05, 4.3, xb-.02, UP, 7.07); hit(xb-xa, 1.05, .09, (xa+xb)/2, UP, 9.22); hit(xb-xa+.05, CH-.02, .08, (xa+xb)/2, 0, 4.95); hit(.12, 1.1, .12, xb-.02, 0, Z0+.06)
def under_stairs(shift, lo_, door):
    with at(shift[0], 0, shift[1]): under_(lo_, door)
def under_(lo_, door):
    wc = ROOMS[lo_][5:7]
    xa, xb, z0, z1 = 6.27, 7.3, 4.95, 6.95; under = lambda z: min(ramp(z)-RISE-.2, 9)
    for room, x, n, q in ((lo_, xb+.012, (1,0,0), 1), ('closet', xb-.03, (-1,0,0), 0))[:2 if door else 1]:
        K.room = room; zs = [4.95, 5.07, 5.77, *np.arange(6.0, 8.8, .2), 8.75] if q else [4.95, 5.07, 5.77, 6.3, z1]; P, ST, F = [], [], []
        for a, b in zip(zs[:-1], zs[1:]):
            i = len(P); lo = 1.9 if door and abs(a-5.07) < .01 else 0; ta, tb = ((ramp(a)-.3, ramp(b)-.3) if q else (under(a), under(b))); P += [(x,lo,a),(x,lo,b),(x,max(tb,lo),b),(x,max(ta,lo),a)]; F += [[i,i+1,i+2],[i,i+2,i+3]]
        P = np.array(P); K.patch(P, [n]*len(P), P[:, [2,1]], F, 'wood' if q else 'plaster', DARK if q else '8f8672', uv=P[:, [2,1]]/1.4)
        if q:
            for z in np.arange(6.05, 8.4, .5): box(.02, max(ramp(z)-.72, .05), .07, x+.008, .13, z, 'wood', DARK, .006)
            box(.02, .13, 8.75-5.86, x+.009, 0, (8.75+5.86)/2, 'wood', DARK, .006)
    K.room = lo_; K.quad((xa, 0, z0-.03), (xb-xa+.02,0,0), (0,CH,0), *wc, n=(0,0,-1), uv=np.array([[0,0],[1.05,0],[1.05,CH],[0,CH]])/.7); box(xb-xa+.02, .13, .018, (xa+xb)/2, 0, z0-.039, 'wood', DARK)
    if not door: return
    K.room = 'closet'; K.rect([xa, xb], [z0, z1], [], lambda u, v: (u, .001, v), (0,1,0), 'plank', '7a5a3e'); K.quad((xa+.002, 0, z0), (0,0,z1-z0), (0,CH,0), 'plaster', '8f8672', n=(1,0,0)); K.quad((xa, 0, z0+.03), (xb-xa,0,0), (0,CH,0), 'plaster', '8f8672', n=(0,0,1)); K.quad((xa, 0, z1), (xb-xa,0,0), (0,under(z1),0), 'plaster', '8f8672', n=(0,0,-1)); K.quad((xa, under(z0), z0), (xb-xa,0,0), (0,under(z1)-under(z0),z1-z0), 'wood', '6d5038', n=(0,-1,-.6)); hit(1.1, 1.2, .1, 6.8, 0, 6.95)
# ---- furniture: origin on the floor, front towards +z ----------------------------------------------------
def legs(w, d, h, t, col, x=0, z=0, turned=0, mat='wood'):
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = (x+sx*(w/2-t/2-.01), 0, z+sz*(d/2-t/2-.01))
            if turned: lathe([(t*.32,0),(t*.42,.03),(t*.30,.06),(t*.5,h*.35),(t*.36,h*.62),(t*.56,h*.68),(t*.40,h*.72),(t*.55,h)], *p, mat, col, 12)
            else: box(t, h, t, *p, mat, col, .004, skip='t')
def table(w, d, h, col, t=.035, turned=0, apron=.09): box(w, t, d, 0, h-t, 0, 'wood', col, .010, 2, hit=1); box(w-.12, apron, d-.12, 0, h-t-apron, 0, 'wood', col, .004, skip='t'); legs(w-.03, d-.03, h-t, .065, col, turned=turned)
def chair(col='6b4730', seat='5d3b33', h=1.02):                             # bentwood and cane
    box(.45, .045, .43, 0, .41, 0, 'wood', col, .016, 2); K.quad((-.18, .458, .175), (.36,0,0), (0,0,-.35), 'solihiya', 'ffffff', n=(0,1,0)); hit(.42, .98, .42)
    for sx in (-1, 1): tube([(sx*.19, .42, .17), (sx*.205, .30, .185), (sx*.185, .10, .175), (sx*.20, 0, .20)], .019, 'wood', col, 8, taper=[1.2,1.1,.8,1.0]); tube([(sx*.18, 0, -.25), (sx*.185, .42, -.18), (sx*.205, .74, -.205), (sx*.17, h-.05, -.255)], .018, 'wood', col, 8); tube([(sx*.19, .20, .17), (sx*.185, .20, -.20)], .009, 'wood', col, 6)
    tube([(-.17, h-.05, -.255), (-.10, h+.005, -.265), (0, h+.03, -.268), (.10, h+.005, -.265), (.17, h-.05, -.255)], .022, 'wood', col, 8, taper=[.8,1.2,1.5,1.2,.8]); tube([(-.19, .56, -.192), (.19, .56, -.192)], .014, 'wood', col, 7); K.cloth(lambda u, v: ((u-.5)*.36, .565+v*(h-.60), -.196-.058*v), 2, 3, .36, h-.6, 'solihiya', 'ffffff', two=1)
def drawers(w, h, d, rows, cols, col, mat='wood', knob='brass', feet=.08, top=1):
    if feet: legs(w-.02, d-.02, feet, .05, col, mat=mat)
    box(w, h-feet, d-.02, 0, feet, -.01, mat, col, .006, skip='b'); hit(w, h, d)
    if top: box(w+.04, .025, d+.02, 0, h, 0, mat, col, .009, 2)
    gw = (w-.04)/cols; gh = (h-feet-.04)/rows
    for i in range(cols):
        for j in range(rows):
            x = -w/2+.02+gw*(i+.5); y = feet+.02+gh*j; box(gw-.014, gh-.014, .02, x, y+.007, d/2-.012, mat, col, .007)
            for s in ((-.22, .22) if gw > .55 else (0,)): ball(.015, x+s*gw, y+gh/2, d/2+.012, knob, '8f7440' if knob == 'brass' else 'b9bbb8', 10)
def cupboard(w, h, d, doors, col, mat='wood', knob='brass', panels=2, feet=.08, y=0):
    with at(y=y):
        if not y: box(w-.04, feet, d-.06, 0, 0, -.03, mat, col, .004, skip='tb')
        box(w, h-feet, d-.02, 0, feet, -.01, mat, col, .005, skip=''); hit(w, h, d); g = (w-.02)/doors
        for i in range(doors):
            x = -w/2+.01+g*(i+.5); H = h-feet-.02; box(g-.008, H, .02, x, feet+.01, d/2-.01, mat, col, .005)
            for j in range(panels): ph = (H-.06*(panels+1))/panels; box(g-.15, ph, .010, x, feet+.01+.06+j*(ph+.06), d/2+.003, mat, col, .008, skip='k')
            sx = 1 if i % 2 == 0 else -1; sx = -sx if doors == 1 else sx; ball(.014, x+sx*(g/2-.045), feet+H*(.5 if y == 0 and h > 1.4 else .82 if y == 0 else .14), d/2+.022, knob, '8f7440' if knob == 'brass' else 'b9bbb8', 10)
BOOK = ['6b2a25','2f4a3c','3a3f5c','7a5a2e','4b2d3a','8a7a5c','2c2c30','5c3b22','6d6a4a','45607a']
def books(w, h, d, x, y, z, lean=1):
    p = x-w/2
    while p < x+w/2-.03:
        t = R.uniform(.018, .045); hh = h*R.uniform(.68, .96); dd = d*R.uniform(.75, .95)
        if R.random() < .07: p += R.uniform(.05, .16); continue
        with at(p+t/2, y, z, roll=R.uniform(-4, 1) if R.random() < .15 else 0): box(t, hh, dd, 0, 0, dd/2-d/2+.01, 'leather', BOOK[R.integers(10)], .004, skip='bk', dens=.7)
        p += t+.002
def shelf(w, h, d, n, col, fill='books', mat='wood', back=1):
    hit(w, h, d); t = .025
    for sx in (-1, 1): box(t, h, d, sx*(w/2-t/2), 0, 0, mat, col, .004)
    if back: box(w-.04, h-.02, .01, 0, .01, -d/2+.01, mat, col, 0)
    for i in range(n+1):
        y = .06+(h-.06-t)*i/n; box(w-2*t, t, d-.01, 0, y, 0, mat, col, .003)
        if i < n and fill: g = (h-.06-t)/n-t; fill_shelf(fill, w-.09, g, d-.05, y+t)
    if fill == 'books': box(w+.05, .04, d+.04, 0, h, 0, mat, col, .012, 2)
def fill_shelf(kind, w, g, d, y):
    if kind == 'books':
        if R.random() < .8: books(w, min(g, .3), min(d, .2), 0, y, .0)
        else: books(w*.5, min(g, .3), min(d, .2), -w*.22, y, .0); vase(w*.25, y, 0, .55, BOOK[R.integers(10)])
    elif kind == 'towels':
        n = int(w/.36)
        for i in range(n):
            c = ['b9b3a2','8fa3a0','a98f86','c9c2b0','7f8f7a'][R.integers(5)]
            for j in range(R.integers(2, max(3, min(5, int(g/.075))+1))): box(.31+R.uniform(-.015,.015), .062, d*.9, -w/2+w*(i+.5)/n, y+j*.064, 0, 'fabric', c, .028, 1, dens=.7)
    elif kind == 'cans':
        x = -w/2+.05
        while x < w/2-.04:
            q = R.random()
            if q < .55: r = .037; h = .11; [cyl(r, h, x, y, z, 'label', 'ffffff', 14, bev=.003) for z in (d*.25, -.02) if R.random() < .85]; x += .085
            elif q < .8: h = min(g*.8, R.uniform(.18,.28)); box(.10, h, .06, x+.03, y, d*.18, 'card', ['a8623a','8f7d4a','5d6d5a','7a3230'][R.integers(4)], .003); x += .15
            else: x += .1
    elif kind == 'boxes':
        x = -w/2+.05
        while x < w/2-.25:
            q = R.uniform(.24,.42); 
            if x+q > w/2: break
            with at(x+q/2, y, 0, R.uniform(-5,5)): carton(q, min(g*.85, R.uniform(.18,.36)), d*.8)
            x += q+.06
    elif kind == 'jars':
        for i in range(int(w/.13)): 
            if R.random() < .8: jar(-w/2+.07+i*.13, y, R.uniform(-.03,.05), R.uniform(.8,1.2))
def carton(w, h, d): box(w, h, d, 0, 0, 0, 'card', '9c7a50', .004); box(.05, .002, d+.002, 0, h, 0, 'card', 'b39a68', 0); box(.05, .07, .002, 0, h-.07, d/2+.001, 'card', 'b39a68', 0)
def jar(x, y, z, k=1): cyl(.038*k, .10*k, x, y, z, 'ceramic', ['7a4a2a','8f8a5a','6d2f2a','566b4a'][R.integers(4)], 14, bev=.012); cyl(.034*k, .018, x, y+.10*k, z, 'steel', 'a9a79c', 14, bev=.004)
def vase(x, y, z, k=1, col='4a6068'): lathe([(0,0),(.05*k,0),(.055*k,.01),(.085*k,.09*k),(.078*k,.16*k),(.040*k,.23*k),(.034*k,.27*k),(.045*k,.30*k),(.038*k,.30*k),(.03*k,.24*k)], x, y, z, 'ceramic', col, 20)
def picture(cell, w, h, y=1.55, frame='5b4022', gap=.0):                   # hangs on a wall behind it (local z = 0)
    t = .035; F = .045
    for sx in (-1, 1): box(F, h+2*F, t, sx*(w/2+F/2), y-h/2-F, t/2, 'wood', frame, .010, 2, skip='k')
    for yy in (y-h/2-F, y+h/2): box(w, F, t, 0, yy, t/2, 'wood', frame, .010, 2, skip='k')
    art(cell, w, h, 0, y-h/2, .012)
def art(cell, w, h, x, y, z, n=(0,0,1), u=(1,0,0), v=(0,1,0), sub=(0,0,1,1)):
    c, r = cell % 4, cell//4; a, b, p, q = sub; U = [(c+a+(p-a)*s)/4 for s in (0,1,1,0)]; V = [1-(r+1-(b+(q-b)*t))/4 for t in (0,0,1,1)]; u, v = np.array(u, float)*w, np.array(v, float)*h; K.quad(np.array([x,y,z])-u/2, u, v, 'art', 'ffffff', uv=np.stack([U, V], 1), n=n)
def rug(w, d, mat, col='ffffff', y=.0): box(w, .012, d, 0, y, 0, mat, col, .005, skip='b', dens=.9); f = K.out[-3 if False else -1]
def flatrug(w, d, name, tint='ffffff'):
    a = np.array([K.P(-w/2,0,-d/2), K.P(w/2,0,d/2)]); SOFT.append([ROOMS[K.room][0], *[round(float(q), 2) for q in (*a.min(0)[[0,2]], *a.max(0)[[0,2]])]])
    K.patch([(-w/2,.012,-d/2),(w/2,.012,-d/2),(w/2,.012,d/2),(-w/2,.012,d/2)], [(0,1,0)]*4, [[0,0],[w,0],[w,d],[0,d]], [[0,1,2],[0,2,3]], name, tint, uv=[[0,0],[1,0],[1,1],[0,1]]); e = dict(mat='fabric', col='3b2a22', r=.003)
    box(w, .012, .012, 0, 0, -d/2, **e); box(w, .012, .012, 0, 0, d/2, **e); box(.012, .012, d, -w/2, 0, 0, **e); box(.012, .012, d, w/2, 0, 0, **e)
def lampshade(x, y, z, r0=.09, r1=.17, h=.20, mat='shade'): lathe([(r1, 0), (r0, h)], x, y, z, mat, 'd9b98a', 24); lathe([(r0-.003, h), (r1-.003, 0)], x, y, z, mat, 'd9b98a', 24)
def table_lamp(x, y, z, room, col='4a5a50', on=1, P=9):
    lathe([(0,0),(.065,0),(.065,.015),(.03,.03),(.055,.09),(.062,.14),(.035,.21),(.012,.25),(.012,.34)], x, y, z, 'ceramic', col, 18); lampshade(x, y+.30, z, mat='shade' if on else 'fabric')
    lathe([(0,.002),(.115,.003),(.135,.0)], x, y, z, 'fabric', 'e6dfcc', 24); [ball(.013, x+.138*np.cos(a), y+.001, z+.138*np.sin(a), 'fabric', 'e6dfcc', 6, (1,.25,1), dens=.4) for a in np.arange(18)*np.pi/9]   # a crocheted mat
    if on: EXTRA.setdefault(room, []).append([*K.P(x, y+.40, z), P])
def sofa(w=2.05, seats=3, col='6a3b33', d=.92, wood='4a2a1a'):               # the carved sala bench: cane, scrolled arms, a thin seat cushion
    hit(w, .85, d); g = (w-.20)/seats; zb = -d/2+.16; zf = d/2-.09; box(w-.10, .085, d-.18, 0, .31, .0, 'wood', wood, .02, 2); box(w-.22, .05, .02, 0, .26, zf-.005, 'wood', wood, .008)
    n_ = max(2, round((w-.2)/.32)); K.quad((-(w-.2)/2, .20, zf-.004), (w-.2,0,0), (0,.11,0), 'callado', '8a5a38', uv=[[0,.25],[n_,.25],[n_,.75],[0,.75]], n=(0,0,1), dens=.6)
    for i in range(seats):
        x = -w/2+.10+g*(i+.5); box(g-.03, .075, d-.27, x, .395, .015, 'fabric', col, .032, 3, puff=.018); x0, x1 = x-g/2+.03, x+g/2-.03
        cloth(lambda u, v: (x0+(x1-x0)*u, .52+.40*v+.05*v*np.sin(np.pi*u), zb-.02-.13*v), 9, 3, x1-x0, .42, 'solihiya', 'ffffff', two=1, face=(0,.2,1))
        tube([(x0-.03, .93, zb-.155), (x0+(x-x0)*.4, .955, zb-.165), (x, 1.01, zb-.175), (x1-(x1-x)*.4, .955, zb-.165), (x1+.03, .93, zb-.155)], .024, 'wood', wood, 8, taper=[1,1.1,1.7,1.1,1]); ball(.034, x, 1.035, zb-.175, 'wood', wood, 12, (1.6,1,.7))
    for i in range(seats+1): x = -w/2+.10+g*i; tube([(x, .34, zb+.02), (x, .52, zb-.02), (x, .93, zb-.155)], .024, 'wood', wood, 8)
    tube([(-w/2+.10, .50, zb-.015), (w/2-.10, .50, zb-.015)], .018, 'wood', wood, 7)
    for sx in (-1, 1):
        q = sx*(w/2-.07); tube([(q, .70, zb-.08), (q, .715, zb+.12), (q*1.0+sx*.01, .69, 0), (q+sx*.015, .69, zf-.10), (q+sx*.015, .655, zf+.02), (q+sx*.012, .59, zf+.03), (q+sx*.01, .575, zf-.02)], .029, 'wood', wood, 9, taper=[.8,1,1.1,1.2,1.2,1,.7]); tube([(q, .64, zf-.07), (q, .50, zf-.02), (q, .36, zf-.03)], .022, 'wood', wood, 8)
        for z in (zf-.02, zb+.02): tube([(q, .36, z), (q+sx*.015, .24, z+(.03 if z > 0 else -.03)), (q-sx*.005, .10, z+(.0 if z > 0 else -.0)), (q+sx*.02, 0, z+(.045 if z > 0 else -.045))], .030, 'wood', wood, 9, taper=[1.2,1.25,.75,1.05])
def cushion(x, y, z, rot, col, s=.42): 
    with at(x, y, z, rot, -22): box(s, s, .10, 0, 0, 0, 'fabric', col, .045, 2, puff=.045)
def bed(w, L, col, sheet='c8c2b2', wood='6b4730', two=1, high=1.15, side=0, net=None):      # head at -z; side = which edge you can crawl under from
    if side: hide('under', 'under the bed', (side*(w/2+.10), .19, .35), (side*(w/2+.48), 0, .35), (side*w/2, .42, .3), side*90)
    hit(w+.06, .62, L); hit(w+.06, high, .1, 0, 0, -L/2); box(w+.06, high-.12, .05, 0, .12, -L/2+.0, 'wood', wood, .012, 2); box(w+.12, .06, .08, 0, high, -L/2, 'wood', wood, .02, 2); box(w+.06, .42, .05, 0, .12, L/2, 'wood', wood, .012, 2); box(w+.10, .05, .08, 0, .54, L/2, 'wood', wood, .02, 2)
    for sx in (-1, 1):
        box(.04, .20, L, sx*(w/2+.01), .16, 0, 'wood', wood, .006)
        for sz, h in ((-1, high+.10), (1, .64)): box(.08, h, .08, sx*(w/2+.02), 0, sz*L/2, 'wood', wood, .012); ball(.045, sx*(w/2+.02), h+.03, sz*L/2, 'wood', wood, 14)
    box(w-.04, .24, L-.08, 0, .28, 0, 'fabric', sheet, .06, 2, skip='b'); n_ = max(2, round(w/.36)); K.quad((-w/2, high+.06, -L/2+.01), (w,0,0), (0,.24,0), 'callado', '8a5a38', uv=[[0,0],[n_,0],[n_,1],[0,1]], n=(0,0,1), dens=.6); box(w+.02, .035, .045, 0, high+.30, -L/2, 'wood', wood, .012, 2)
    if net:                                                                 # four turned posts, a tester, and the mosquito net tied back
        for sx in (-1, 1):
            for sz in (-1, 1): lathe([(.040,0),(.040,.25),(.028,.29),(.046,.36),(.030,.44),(.024,.9),(.034,1.0),(.022,1.06),(.022,1.52),(.03,1.56)], sx*(w/2+.02), .62, sz*L/2, 'wood', wood, 12)
            box(.045, .06, L+.05, sx*(w/2+.02), 2.17, 0, 'wood', wood, .01); box(w+.05, .06, .045, 0, 2.17, sx*L/2, 'wood', wood, .01)
            for sz in (-1, 1):
                x0, z0, sd = sx*(w/2+.05), sz*(L/2-.02), R.random()*6
                def tied(u, v, x0=x0, z0=z0, sz=sz, sd=sd): k = .10+.55*abs(v-.42)**1.3*(1.6 if v > .42 else .55); return (x0+.028*np.sin(u*26+sd)*(.4+abs(v-.42)), .60+1.56*v, z0-sz*u*k*1.05)
                cloth(tied, 30, 12, .9, 1.55, 'fabric', net, two=1, face=(sx,0,0))
        cloth(lambda u, v: ((u-.5)*(w+.06), 2.235-.05*np.sin(np.pi*u)*np.sin(np.pi*v), (v-.5)*(L+.04)), 10, 10, w, L, 'fabric', net, two=1, face=(0,1,0))
        for sx in (-1, 1): cloth(lambda u, v: (sx*(w/2+.055), 2.18-.16*(1-v)-.03*abs(np.sin(u*12)), (u-.5)*(L+.06)), 40, 3, L, .18, 'fabric', net, two=1, face=(sx,0,0))
    s = R.random()*9; H = lambda u, v: .545+.016*np.sin(u*7+s)*np.sin(v*9+s*2)+.008*np.sin(u*23+v*13)
    def quilt(u, v): x = (u-.5)*(w+.34); e = max(abs(x)-w/2-.0, 0); y = H(u, v)-e*1.55-.02*(e > 0); z = -L/2+.62+v*(L-.70); return (np.sign(x)*(min(abs(x), w/2+.012)+.022*np.sin(v*31+s)*(e > .01)), y, z)
    cloth(quilt, 44, 30, w+.5, L-.6, 'inabel' if col is None else 'fabric', col or 'ffffff'); box(w+.03, .05, .22, 0, .525, -L/2+.70, 'fabric', sheet, .024, 2)
    for x in ((-w/4, w/4) if two else (0,)):
        with at(x, .52, -L/2+.30, R.uniform(-4,4), 10): box(min(w*.45, .62) if two else .62, .15, .38, 0, 0, 0, 'fabric', sheet, .07, 3, puff=.03)
def wardrobe(w=1.3, h=2.05, d=.58, col='5e3f28'):                            # the aparador: panelled doors, columns, a carved crest
    cupboard(w, h, d, 2, col, panels=3); box(w+.08, .07, d+.05, 0, h, 0, 'wood', col, .025, 3); n_ = max(2, round(w/.42)); K.quad((-w*.42, h+.07, d/2-.05), (w*.84,0,0), (0,.24,0), 'callado', '8a5a38', uv=[[0,0],[n_,0],[n_,1],[0,1]], n=(0,0,1), dens=.6); box(w*.86, .03, .05, 0, h+.30, d/2-.05, 'wood', col, .01, 2)
    for sx in (-1, 1): lathe([(.030,0),(.030,.05),(.018,.08),(.026,.3),(.022,.9),(.028,h-.30),(.016,h-.26),(.030,h-.22),(.030,h-.16)], sx*(w/2-.02), .08, d/2+.012, 'wood', col, 12); lathe([(.03,0),(.03,.03),(.014,.05),(.034,.11),(.024,.16),(.006,.20),(0,.205)], sx*(w/2-.03), h+.07, d/2-.05, 'wood', col, 12)
    hide('slats', 'in the aparador', (0, 1.5, d/2+.05), (0, 0, d/2+.46), (0, 1.15, d/2))
def cat_bowl(): lathe([(0,.004),(.050,.004),(.066,.004),(.058,.040),(.054,.041),(.044,.012),(0,.012)], 0, 0, 0, 'ceramic', '9a2f2a', 28)
def toilet():
    hit(.40, .80, .70, 0, 0, .33); lathe([(0,0),(.13,0),(.12,.05),(.09,.14),(.10,.22),(.17,.32),(.19,.385),(.19,.40),(.15,.40),(.12,.30),(0,.24)], 0, 0, .42, 'ceramic', 'dedbd0', 26); box(.24, .36, .26, 0, 0, .24, 'ceramic', 'dedbd0', .05, 3); box(.40, .36, .18, 0, .40, .10, 'ceramic', 'dedbd0', .025, 3); box(.42, .03, .20, 0, .76, .10, 'ceramic', 'dedbd0', .012, 2); tube([(.12, .70, .19), (.12, .70, .215), (.07, .695, .215)], .008, 'steel')
    old = K.M; m = np.eye(4); m[2,2] = 1.18; m[2,3] = .43; K.M = old@m; lathe([(.115,0),(.195,0),(.20,.010),(.195,.022),(.120,.022),(.115,0)], 0, .40, 0, 'ceramic', 'cfcabd', 28); K.M = old
    with at(0, .42, .22, tilt=-83): old = K.M; m = np.eye(4); m[2,2] = 1.18; K.M = old@m; lathe([(0,0),(.195,0),(.20,.010),(.19,.022),(0,.028)], 0, 0, .19, 'ceramic', 'dedbd0', 28); K.M = old
def tap(x, y, z, k=1): tube([(x, y, z), (x, y+.14*k, z), (x, y+.20*k, z+.03), (x, y+.21*k, z+.08), (x, y+.17*k, z+.13)], .011, 'steel', 'd0d2d0', 10); [(cyl(.016, .035, x+s, y, z, 'steel', 'd0d2d0', 12), box(.05, .010, .012, x+s, y+.035, z, 'steel', 'd0d2d0', .004)) for s in (-.10, .10)]
def basin(w=.56): hit(w, .85, .46, 0, 0, .23); lathe([(0,0),(.11,0),(.10,.03),(.065,.10),(.06,.45),(.09,.68)], 0, 0, .20, 'ceramic', 'dedbd0', 22); box(w, .05, .44, 0, .78, .22, 'ceramic', 'dedbd0', .022, 3, skip='t'); bowl_top(w, .44, 0, .83, .22, .19, .14); tap(0, .83, .07)
def bowl_top(w, d, x, y, z, r, deep, mat='ceramic', col='dedbd0', cut=.0): # a slab with a round-cornered basin sunk in it
    n = 40; th = np.linspace(0, 2*np.pi, n+1); sq = lambda a, b, e: np.stack([a*np.sign(np.cos(th))*abs(np.cos(th))**e, b*np.sign(np.sin(th))*abs(np.sin(th))**e], -1); rings = [(sq(w/2, d/2, .12), 0), (sq(r*1.22, r*.86, .7), 0), (sq(r*1.18, r*.82, .7), -.012), (sq(r*.95, r*.62, .75), -deep*.8), (sq(r*.5, r*.32, .9), -deep), (sq(.001, .001, 1), -deep)]
    P = np.array([[(x+q[0], y+h, z+q[1]) for q in ring] for ring, h in rings]); N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N[0] = N[1] = (0,1,0); N[-1] = (0,1,0); N[N[...,1] < 0] *= -1; K.patch(P, unit(N), P[..., [0,2]]*1.15, tris(len(rings), n+1), mat, col)
def mirror(w, h, y, frame='5b4022', mat='wood'): 
    for sx in (-1, 1): box(.05, h+.1, .03, sx*(w/2+.025), y-.05, .015, mat, frame, .01, 2, skip='k')
    for yy in (y-.05, y+h): box(w, .05, .03, 0, yy, .015, mat, frame, .01, 2, skip='k')
    K.quad((-w/2, y, .008), (w,0,0), (0,h,0), 'mirror', '8d9a98', uv=[[0,0],[w,0],[w,h],[0,h]], n=(0,0,1))
def radiator(w=.9, h=.62): 
    n = int(w/.075); [box(.062, h, .10, -w/2+.075*(i+.5), .10, .08, 'paint', 'c4beae', .024, 3) for i in range(n)]; box(w, .03, .05, 0, .13, .08, 'paint', 'c4beae', .01); hit(w, h+.1, .14, 0, 0, .07)
def plant(k=1, pot='7a4a34', n=16, L=.55):
    lathe([(0,0),(.10*k,0),(.14*k,.22*k),(.15*k,.22*k),(.15*k,.25*k),(.13*k,.25*k),(.12*k,.21*k),(0,.21*k)], 0, 0, 0, 'ceramic', pot, 20)
    for i in range(n):
        a = i*2.4+R.random()*.5; r = L*k*R.uniform(.6, 1.1); up = R.uniform(.5, 1.5); c, s = np.cos(a), np.sin(a); w = .05*k
        def leaf(u, v, r=r, up=up, c=c, s=s): e = v*r; y = .2*k+e*up*1.2-(v**2.2)*r*up*.95; q = (u-.5)*2*w*np.sin(min(v*1.12, 1)**.8*np.pi)*.9; h = e*.75; return (c*h-s*q, y+abs(u-.5)*.02, s*h+c*q)
        cloth(leaf, 3, 9, w*2, r, 'leaf', ['4c5e35','5a6638','6b6538','3f5232'][i % 4], dens=.6)
def hanging(w, n, y, zc=0, long=.95, cols=None):                           # clothes on hangers along a rail
    tube([(-w/2, y, zc), (w/2, y, zc)], .013, 'steel', 'a9a79c'); cols = cols or ['4a4a55','6b3b38','7d765f','3a4a44','8a8577','2e2c30','5c4a62']
    for i in range(n):
        x = -w/2+.08+(w-.16)*i/max(1, n-1)+R.uniform(-.02,.02); L = long*R.uniform(.72, 1.05); c = cols[R.integers(len(cols))]; hw = R.uniform(.19,.23); s = R.random()*6; tube([(x, y+.012, zc), (x, y-.04, zc)], .003, 'steel', 'a9a79c', 5)
        for sx in (-1, 1): cloth(lambda u, v, sx=sx: (x+sx*(.012+.032*np.sin(np.pi*min(1, (1-v)*1.2))*(1-(2*u-1)**2)**.5)+.010*np.sin(u*14+s)*(1-v), y-.06-(1-v)*L-.10*abs(2*u-1)**1.6*v, zc+(u-.5)*2*hw*(1+.12*(1-v))), 9, 8, hw*2, L, 'fabric', c, .7, face=(sx, 0, .3))
def bucket(x, z, col='7f8a8c'): lathe([(0,.01),(.10,.01),(.105,0),(.14,.26),(.147,.262),(.147,.275),(.137,.275),(.10,.02),(0,.02)], x, 0, z, 'steel', col, 24); tube([(x+.142*np.cos(a), .26+.0-.10*np.sin(a)*0+.05*np.sin(a), z+.145*np.sin(a)) for a in np.linspace(0, np.pi, 12)], .004, 'steel', col, 6); hit(.26, .3, .26, x, 0, z)
def basket(x, y, z, r=.21, h=.34, col='9a7a4e', cloth_=None):
    lathe([(0,0),(r*.82,0),(r,h),(r+.012,h+.012),(r-.012,h+.012),(r*.8,.02),(0,.02)], x, y, z, 'wicker', col, 22); hit(r*2, h, r*2, x, y, z)
    for c in cloth_ or []: a = R.random()*6; ball(r*.55, x+np.cos(a)*r*.32, y+h*.92, z+np.sin(a)*r*.32, 'fabric', c, 14, (1.1,.55,1.1))
def pendant(x, z, y, room, P, r=.19, drop=.62, col='3f4a44'):
    x, z = x+SH.get(room, (0,0))[0], z+SH.get(room, (0,0))[1]; K.room = room
    top = y+CH; cyl(.05, .025, x, top-.025, z, 'brass', '8f7440', 16, bev=.008); tube([(x, top, z), (x, top-drop, z)], .005, 'metal', '1f1c1a', 6); lathe([(.028, .13), (.045, .12), (.07, .085), (r, 0), (r+.004, -.008)], x, top-drop-.10, z, 'metal', col, 28); lathe([(r, -.004), (.066, .082), (.04, .115)], x, top-drop-.10, z, 'shade', 'd9d3c0', 28); ball(.032, x, top-drop-.07, z, 'bulb', 'ffffff', 12, (1,1.25,1)); LAMPS.setdefault(room, []).append([x, top-drop-.12, z, P])
def dome(x, z, y, room, P, r=.17):                                          # a ceiling flower of window-pane shell
    x, z = x+SH.get(room, (0,0))[0], z+SH.get(room, (0,0))[1]; K.room = room; cyl(r+.03, .025, x, y+CH-.025, z, 'brass', '8f7440', 28, bev=.006); n = 8; th = np.linspace(0, 2*np.pi, n*8+1)
    prof = [(1.02,-.0),(1.0,-.045),(.72,-.10),(.34,-.125),(0,-.13)]; Q = np.array([[(x+np.cos(a)*r*q*(1+.10*abs(np.sin(n*a/2))), y+CH-.022+h, z+np.sin(a)*r*q*(1+.10*abs(np.sin(n*a/2)))) for a in th] for q, h in prof]); N = Q-np.array([x, y+CH+.06, z]); K.patch(Q, unit(N), np.stack(np.broadcast_arrays(th[None]*r, np.array([q[0] for q in prof])[:,None]*r), -1), tris(len(prof), len(th)), 'shade', 'efe2c4')
    [tube([(x+np.cos(a)*r*q*1.012, y+CH-.024+h, z+np.sin(a)*r*q*1.012) for q, h in prof], .0035, 'brass', '8f7440', 5, dens=.5) for a in np.arange(n)*2*np.pi/n]; ball(.016, x, y+CH-.158, z, 'brass', '8f7440', 10); LAMPS.setdefault(room, []).append([x, y+CH-.23, z, P])
def chandelier(x, z, y, room, P):
    x, z = x+SH.get(room, (0,0))[0], z+SH.get(room, (0,0))[1]; K.room = room
    c = y+1.95; tube([(x, y+CH, z), (x, c+.25, z)], .006, 'brass', '8f7440', 6); cyl(.055, .02, x, y+CH-.02, z, 'brass', '8f7440'); lathe([(0,-.09),(.02,-.07),(.045,-.02),(.03,.05),(.018,.1),(.04,.15),(.015,.27),(0,.28)], x, c, z, 'brass', '8f7440', 18); LAMPS.setdefault(room, []).append([x, c+.16, z, P*.4])
    for i in range(6):
        a = i*np.pi/3; q = lambda r, h: (x+np.cos(a)*r, c+h, z+np.sin(a)*r); tube([q(.03,.0), q(.12,-.05), q(.24,-.03), q(.30,.06)], .007, 'brass', '8f7440', 8); p = q(.30,.06); lathe([(0,0),(.032,.004),(.036,.015),(.013,.02),(.013,.08),(0,.08)], *p, 'ceramic', 'd6ceb6', 12); ball(.013, p[0], p[1]+.105, p[2], 'bulb', 'ffffff', 10, (1,2,1))
        if i % 2 == 0: LAMPS[room].append([p[0], p[1]+.10, p[2], P*.2])
def spot(name, *p): SPOTS.append((name, K.room, *[round(float(q), 3) for q in K.P(*p)]))
def note(cell, x, y, z, w=.15, h=.21, rot=0):                              # paper lying flat
    a = np.radians(rot); u = (np.cos(a),0,np.sin(a)); v = (np.sin(a),0,-np.cos(a)); K.quad(np.array([x,y+.003,z])-np.array(u)*w/2-np.array(v)*h/2, np.array(u)*w, np.array(v)*h, 'art', 'ffffff', uv=[[(cell%4+a_)/4, 1-(cell//4+1-b_)/4] for a_, b_ in ((0,0),(1,0),(1,1),(0,1))], n=(0,1,0))
def hide(kind, what, eye, out, aim=None, look=0, spread=60):                 # somewhere to hide: eye inside, a place to step out to, what you point at; look = degrees from +z
    d = K.M[:3,:3]@np.array([np.sin(np.radians(look)), 0, np.cos(np.radians(look))]); r = lambda p: [round(float(q), 3) for q in K.P(*p)]; HIDES.append(dict(kind=kind, what=what, room=K.room, eye=r(eye), out=r(out), aim=r(aim or eye), yaw=round(float(np.arctan2(-d[0], -d[2])), 3), spread=spread))
# ---- room by room ----------------------------------------------------------------------------------------
def furnish():
    exec(compile((Path(__file__).parent/'house_rooms.py').read_text(encoding='utf-8'), 'house_rooms.py', 'exec'), globals()); exec(compile((Path(__file__).parent/'house_heritage.py').read_text(encoding='utf-8'), 'house_heritage.py', 'exec'), globals())
def dynamic():                                                             # parts that move in the game: a door leaf (hinge at x = 0) and a clock pendulum
    K.dyn = 'door'; K.room = 'hall'; w, h = .80, 2.02
    box(w, h, .036, w/2, .008, 0, 'paint', 'ffffff', .004)
    for s in (-1, 1):
        for x0, x1, y0, y1 in ((.10,.37,.24,.92),(.43,.70,.24,.92),(.10,.37,1.08,1.88),(.43,.70,1.08,1.88)):
            box(x1-x0, y1-y0, .008, (x0+x1)/2, y0, s*.020, 'paint', 'ffffff', .004); box(x1-x0-.07, y1-y0-.07, .010, (x0+x1)/2, y0+.035, s*.026, 'paint', 'ffffff', .009)
        cyl_ = lambda: lathe([(0,0),(.028,0),(.028,.006),(.011,.010),(.011,.03),(.026,.042),(.030,.056),(.024,.068),(0,.072)], 0, 0, 0, 'brass', '9a7c42', 18)
        with at(w-.07, 1.0, s*.018, tilt=90 if s > 0 else -90): cyl_()
        box(.045, .16, .004, w-.07, .91, s*.020, 'brass', '9a7c42', .002)
    K.dyn = 'pendulum'; tube([(0,0,0),(0,-.62,0)], .005, 'brass', '9a7c42', 6)
    with at(0, -.66, 0, tilt=90): cyl(.055, .012, 0, -.006, 0, 'brass', 'b0904c', 24, bev=.004)
    K.dyn = None
def build():
    for r in ROOMS: shell(r)
    openings(); windows(); stairs(MAIN, 'hall', 'landing', 1); stairs(BACK, 'backstairs', 'backlanding', 0); under_stairs(BACK, 'backstairs', 0); furnish(); dynamic()
def swings():
    out = []
    for f, a, l, c, w, k, lo, hi in DOORS:
        best = None
        for hinge in (-1, 1):
            for side in (-1, 1):
                into = lo if side < 0 else hi
                if not into or k == 'arch': continue
                u = c+hinge*(w-.064)/2; bad = 0
                for ang in np.radians([25, 50, 75, 95]):
                    for q in np.linspace(.25, 1, 5)*(w-.064):
                        du, dv = u-hinge*q*np.cos(ang), l+side*q*np.sin(ang); x, z = (du, dv) if a == 'x' else (dv, du)
                        bad += any(h[0]-.01 < x < h[3]+.01 and h[2]-.01 < z < h[5]+.01 and h[1] < f*UP+1.9 and h[4] > f*UP+.1 for h in K.hits)
                box_ = ROOMS[into][1:5]; e0, e1 = (box_[0], box_[2]) if a == 'x' else (box_[1], box_[3]); cost = bad*10+.6*min(u-e0 if hinge < 0 else e1-u, 3)+(5 if into in CORR else 0)
                if best is None or cost < best[0]: best = (cost, hinge, side, into, bad)
        if best:
            if best[4]: print('door swing touches something:', lo, hi, best)
            # sign of the turn about y that takes the closed leaf towards `side`
            cx, cz = (-best[1], 0) if a == 'x' else (0, -best[1]); tx, tz = (0, best[2]) if a == 'x' else (best[2], 0); out.append((best[1], int(np.sign(cz*tx-cx*tz)), best[3]))
        else: out.append((0, 0, None))
    return out
def channels(names):                                                       # which lamps share a light-map channel: never two that light the same room
    near = {n: {n} for n in names}
    for f, a, l, c, w, k, lo, hi in DOORS:
        if lo and hi and k != 'locked': near[lo].add(hi); near[hi].add(lo)
    [near[p].add(q) or near[q].add(p) for p, q in (('hall', 'landing'), ('backstairs', 'backlanding'))]; out = []
    for f in (0, 1):
        here = {n for n in names if ROOMS[n][0] == f}; ls = sorted((n for n in names if n in LAMPS and near[n] & here), key=lambda n: -len(near[n])); ch = [[] for _ in range(8)]
        for n in ls:
            two = {q: near[q].union(*(near[m] for m in near[q])) for q in names}; reach = near[n] & here; cost = [sum(10*len(reach & near[m])+len(two[n] & near[m] & here)+len(near[n] & two[m] & here) for m in c) for c in ch]; ch[int(np.argmin(cost))].append(n)
            if min(cost) >= 10: print('shared channel', f, n, cost)
        out.append(ch)
    return out
if __name__ == '__main__':
    build(); names = list(ROOMS); st = [p for p in K.out if not p['dyn']]; dy = [p for p in K.out if p['dyn']]; atl = {}
    for f in (0, 1):                                                       # lay every patch of a floor out on one light map
        ps = [p for p in st if ROOMS[p['room']][0] == f]; sz = np.array([p['size'] for p in ps]); dn = np.array([p['dens'] for p in ps]); lo, hi = 25., 60.
        for _ in range(6):
            m = (lo+hi)/2; r = pack(sz, LM, dn*m); lo, hi = (m, hi) if r else (lo, m)
        spot_, wh, rot = pack(sz, LM, dn*lo); print(f'floor {f}: {len(ps)} patches at {lo:.0f} px/m, {sum(len(p["F"]) for p in ps)} triangles')
        for p, s, w, t in zip(ps, spot_, wh, rot): q = p['ST'][:, ::-1] if t else p['ST']; e = np.maximum(q.max(0), 1e-6); p['lm'] = (s+.5+q/e*(w-1))/LM
    mats = sorted({p['mat'] for p in K.out}); groups = {}
    for p in K.out:
        groups.setdefault((p['dyn'] or p['room'], p['mat']), []).append(p)
        if p.get('also'): groups.setdefault((p['also'], p['mat']), []).append(p)
    blob = bytearray(); idx = []
    def put(a, t): 
        o = len(blob); blob.extend(a.astype(t).tobytes()); blob.extend(b'\0'*(-len(blob) % 4)); return o
    for (r, m), ps in groups.items():
        off = np.cumsum([0]+[len(p['P']) for p in ps]); P = np.concatenate([p['P'] for p in ps]); N = np.concatenate([p['N'] for p in ps]); uv = np.concatenate([p['uv'] for p in ps]); F = np.concatenate([p['F']+o for p, o in zip(ps, off)]); C = np.concatenate([np.tile(p['col'], (len(p['P']), 1)) for p in ps]); L = np.concatenate([p.get('lm', np.zeros((len(p['P']), 2))) for p in ps])
        idx.append(dict(room=r, mat=m, n=len(P), t=len(F), p=put(P, '<f4'), nr=put(np.round(np.c_[N, np.zeros(len(N))]*127), 'i1'), uv=put(uv, '<f4'), lm=put(np.round(L*65535), '<u2'), c=put(np.round(np.c_[C, np.ones(len(C))]*65535), '<u2'), f=put(F, '<u2' if len(P) < 65535 else '<u4')))
    hits = [[round(float(q), 3) for q in h] for h in K.hits]; lamps = {r: [[round(float(q), 3) for q in l] for l in LAMPS.get(r, [])+EXTRA.get(r, [])] for r in names}
    (ROOT/'art/house/out/house.bin').write_bytes(blob); info = dict(lm=LM, channels=channels(names), rooms=[dict(id=n, name=ROOMS[n][10], floor=ROOMS[n][0], box=ROOMS[n][1:5], ground=ROOMS[n][7]) for n in names], doors=[dict(floor=d[0], axis=d[1], line=d[2], c=d[3], w=d[4], kind=d[5], lo=d[6], hi=d[7], hinge=w[0], swing=w[1], into=w[2]) for d, w in zip(DOORS, swings())], wins=[w[:6] for w in WINS], lamps=lamps, meshes=idx, hits=hits, spots=SPOTS, stairs=[dict(x0=6.27+d[0], x1=7.3+d[0], z0=4.95+d[1], z1=Z0+d[1], rise=RISE, run=RUN, void=void_(d), lo=l, up=u) for d, l, u in ((MAIN, 'hall', 'landing'), (BACK, 'backstairs', 'backlanding'))], hides=HIDES, soft=SOFT)
    (ROOT/'art/house/out/house.json').write_text(json.dumps(info, separators=(',', ':'))); g = lambda k: np.concatenate([p[k] for p in st]); off = np.cumsum([0]+[len(p['P']) for p in st])
    np.savez(ROOT/'art/house/bake.npz', P=g('P'), N=g('N'), lm=g('lm'), F=np.concatenate([p['F']+o for p, o in zip(st, off)]), mat=np.concatenate([np.full(len(p['F']), mats.index(p['mat'])) for p in st]), lum=np.concatenate([np.full(len(p['F']), p['col']@[.3,.6,.1]) for p in st]), floor=np.concatenate([np.full(len(p['F']), ROOMS[p['room']][0]) for p in st]), mats=np.array(mats))
    print({n: (sum(p['room'] == n for p in st), sum(len(p['F']) for p in st if p['room'] == n)//1000) for n in names}); print(len(HIDES), 'hiding places'); print(len(K.out), 'patches', len(blob)/1e6, 'MB', len(hits), 'colliders', len(idx), 'meshes; materials:', *mats); print({r: len(l) for r, l in lamps.items()})
