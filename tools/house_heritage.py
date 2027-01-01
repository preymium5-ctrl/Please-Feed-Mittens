# What makes it an old family house in the provinces. Run after house_rooms.py; coordinates here are the house's own.
def wall0(room, side, u, off=0): s = SH.get(room, (0,0)); return wall(room, side, u-s[0 if side in 'NS' else 1], off)
def floor0(room, x, z, rot=0): s = SH.get(room, (0,0)); return floor(room, x-s[0], z-s[1], rot)
NARRA = '6b4022'
def ladle(kind, L=.92):                                                      # the giant wooden spoon and fork every dining room has
    tube([(0,0,.03),(0,L*.40,.022),(0,L*.62,.03)], .020, 'wood', NARRA, 10, taper=[.9,1.1,1.2]); [ball(.026, 0, h, .026, 'wood', NARRA, 10) for h in (.0, L*.30)]
    if kind == 'spoon': K.cloth(lambda u, v: ((u-.5)*.21*np.sin(np.pi*min(max(v,.03),.985))**.55, L*.60+v*.36, .052-.030*(1-(2*u-1)**2)*np.sin(np.pi*v)), 14, 16, .21, .36, 'wood', NARRA, two=1, face=(0,0,1))
    else:
        K.cloth(lambda u, v: ((u-.5)*(.05+.13*v**.6), L*.60+v*.14, .034), 6, 6, .18, .14, 'wood', NARRA, two=1, face=(0,0,1)); [tube([((i-1.5)*.050, L*.60+.13, .034), ((i-1.5)*.052, L*.60+.27, .040), ((i-1.5)*.050, L*.60+.37, .030)], .0125, 'wood', NARRA, 8, taper=[1.2,1,.4]) for i in range(4)]
def banga(x, z, k=1, col='8a4a30', y=0, lid=1):                              # an earthen water jar
    lathe([(0,0),(.12*k,0),(.20*k,.10*k),(.235*k,.22*k),(.20*k,.34*k),(.115*k,.42*k),(.10*k,.46*k),(.13*k,.50*k),(.118*k,.505*k),(.09*k,.46*k)], x, y, z, 'ceramic', col, 26); lid and lathe([(.135*k,0),(.135*k,.015),(.05*k,.03),(.02*k,.03),(.022*k,.06),(0,.065)], x, y+.50*k, z, 'wood', NARRA, 18)
def bilao(x, y, z, r=.27, col='b08a4e', flat=0):                             # a winnowing basket
    with at(x, y, z, 0, 0 if flat else 90): lathe([(0,.0),(r*.92,.0),(r,.03),(r+.012,.035),(r+.012,.002),(r*.93,-.012),(0,-.012)], 0, .012, 0, 'wicker', col, 30)
def salakot(x, y, z): 
    with at(x, y, z, 0, 72): lathe([(.24,0),(.17,.06),(.08,.115),(.02,.14),(.012,.17),(0,.175)], 0, 0, 0, 'wicker', 'a9854c', 28); lathe([(.24,0),(.235,.008)], 0, 0, 0, 'brass', '8f7440', 28)
def parol(x, y, z, r=.30, rot=0):                                            # a star lantern of bamboo and shell
    with at(x, y, z, rot):
        a = np.pi/2+np.arange(10)*np.pi/5; q = np.array([(np.cos(t)*(r if i % 2 == 0 else r*.40), np.sin(t)*(r if i % 2 == 0 else r*.40)) for i, t in enumerate(a)])
        for sg in (-1, 1):
            for i in range(10): p0, p1 = q[i], q[(i+1) % 10]; P = np.array([(0,0,sg*.085),(p0[0],p0[1],0),(p1[0],p1[1],0)]); n = np.cross(P[1]-P[0], P[2]-P[0]); n *= np.sign(n[2])*sg; K.patch(P, [unit(n)]*3, P[:, :2], [[0,1,2]], 'capiz', ['e8b0a0','d8d09a','a8c8b0'][i//2 % 3], uv=P[:, :2]*2+.03, dens=1.2)
        [tube([(q[i][0], q[i][1], 0), (q[(i+1) % 10][0], q[(i+1) % 10][1], 0)], .006, 'wicker', 'a98a50', 5, dens=.5) for i in range(10)]; tube([(0, r, 0), (0, r+.16, 0)], .003, 'wicker', '8a6a40', 4); [cloth(lambda u, v, sx=sx: (sx*r*.60+(u-.5)*.05+.01*np.sin(v*9), -r*.80-.26*(1-v), .004*np.sin(u*30)), 8, 5, .06, .26, 'fabric', 'c9a7a0', two=1) for sx in (-1, 1)]
def lace(w, d, y, drop=.16): drape(w, d, y, drop, 'ded6c0', flare=.012, fold=.010)
def garlic(x, y, z): tube([(x, y, z), (x+.01, y-.30, z+.02)], .006, 'wicker', 'b09a68', 5); [ball(.026, x+.028*np.cos(i*2.4), y-.07-.026*i, z+.02+.028*np.sin(i*2.4), 'ceramic', 'd8ccb4', 8, (1,1.1,1), dens=.6) for i in range(10)]
def palayok(x, y, z, k=1, col='5a2f22'): lathe([(0,0),(.05*k,.0),(.115*k,.05*k),(.125*k,.09*k),(.095*k,.14*k),(.09*k,.155*k),(.115*k,.17*k),(.105*k,.172*k),(.08*k,.15*k)], x, y, z, 'ceramic', col, 22); lathe([(.105*k,0),(.09*k,.02*k),(.03*k,.04*k),(.018*k,.045*k),(.02*k,.065*k),(0,.07*k)], x, y+.165*k, z, 'ceramic', col, 18)
def butaca(col='5a3622'):                                                    # the long-armed planter's chair
    hit(.66, .8, 1.0, 0, 0, .05); [tube([(sx*.29,.40,-.34),(sx*.30,.56,-.20),(sx*.30,.575,.20),(sx*.31,.55,.72),(sx*.31,.53,.78)], .026, 'wood', col, 8, taper=[.8,1.1,1.1,1.2,.9]) for sx in (-1, 1)]; [tube([(sx*.26,.0,.34),(sx*.26,.36,.30),(sx*.29,.56,.24)], .022, 'wood', col, 8) or tube([(sx*.26,0,-.40),(sx*.26,.24,-.24),(sx*.25,.95,-.62)], .022, 'wood', col, 8) for sx in (-1, 1)]
    K.cloth(lambda u, v: ((u-.5)*.50, *((lambda t: (.38-.13*np.sin(min(t, .5)*np.pi)+(max(t-.45, 0)/.55)**1.05*.70, .32-.62*min(t/.5, 1)-.30*max(t-.5, 0)/.5))(v))), 8, 16, .5, 1.25, 'solihiya', 'ffffff', two=1, face=(0,1,.6)); tube([(-.25,.95,-.62),(0,1.0,-.64),(.25,.95,-.62)], .024, 'wood', col, 8, taper=[1,1.5,1]); tube([(-.26,.37,.31),(.26,.37,.31)], .018, 'wood', col, 7)
def sungka(x, y, z, rot=0):                                                  # the shell game, a boat of small hollows
    with at(x, y, z, rot): box(.62, .055, .15, 0, .02, 0, 'wood', NARRA, .024, 3); [lathe([(.026,0),(.020,.004),(0,.006)], (i-3)*.070, .0752, s*.036, 'wood', '2a180f', 12) for i in range(7) for s in (-1, 1)]; [lathe([(.045,0),(0,.004)], s*.275, .0752, 0, 'wood', '2a180f', 14) for s in (-1, 1)]; [ball(.007, (i % 7-3)*.070+R.uniform(-.012,.012), .081, (1 if i % 2 else -1)*.036+R.uniform(-.012,.012), 'ceramic', 'd8ccb4', 6, (1,.6,1.3), dens=.4) for i in range(34)]
# -- hall and corridors
parol(10.8, 2.18, 10.3, .30); K.room = 'hall'
for x, z, k in ((8.98, 18.18, 1.15), (9.5, 18.28, .8)):
    with floor0('hall', x, z): banga(0, 0, k); hit(.5*k, .6*k, .5*k)
with wall0('hall', 'S', 12.35): picture(12, .30, .38, 1.72, '7a5a2a')
with wall0('gallery', 'N', 12.55): picture(0, .40, .52, 1.66, '7a5a2a')
# -- living room
parol(4.3, 2.14, 18.28, .27); K.room = 'living'
with floor0('living', 2.25+.6, 8.1+7.6, 90): sungka(-.28, .42, .16, 6)
# -- dining room
for x, k in ((14.15, 'spoon'), (16.25, 'fork')):
    with wall0('dining', 'N', x):
        with at(0, 1.25, 0): ladle(k)
with floor0('dining', 13.42, 18.2): banga(0, 0, 1.2, '7a4030'); hit(.5, .6, .5)
# -- kitchen: what hangs, and the clay pots
with wall0('kitchen', 'E', 5.0): bilao(-.35, 1.75, .03, .30); bilao(.18, 1.98, .03, .22, 'a07a44'); bilao(.22, 1.46, .03, .17, 'b8945a')
with floor0('kitchen', 3.05, 2.75):
    palayok(.05, .905, -.20, 1.05); palayok(-.24, .905, -.24, .8, '3a2620'); tube([(-1.0, 1.98, 0), (1.0, 1.98, 0)], .016, 'wicker', 'a98a50', 8); [tube([(x, 1.98, 0), (x, 2.70, 0)], .003, 'wicker', '8a6a40', 4) for x in (-.95, .95)]; garlic(-.7, 1.98, 0); garlic(-.45, 1.98, .01); [lathe([(0,0),(.05,.005),(.10,.05),(.105,.06),(.09,.055),(0,.012)], x, 1.72, 0, 'wicker', 'a07a44', 16) or tube([(x-.10,1.775,0),(x,1.97,0),(x+.10,1.775,0)], .003, 'wicker', '8a6a40', 4) for x in (.15, .62)]
# -- back hall
with wall0('back', 'E', 4.6): salakot(0, 1.62, .06); salakot(.02, 1.18, .06)
with floor0('back', 10.2, 4.95): banga(0, 0, 1.25, '8a4a30'); hit(.5, .6, .5)
# -- upstairs
with wall0('landing', 'S', 9.3): picture(12, .34, .42, 1.62, '7a5a2a')
with wall0('sitter', 'E', 2.9): crucifix(0, 1.35, 0, .62)
with wall0('granny', 'W', 17.0): picture(12, .30, .38, 1.60, '7a5a2a')
with wall0('master', 'W', 15.8): crucifix(0, 1.52, 0, .0001) if 0 else None
# -- for the priest: a kneeler under the crucifix, a shell of holy water by the front door, and what Father Anselmo left behind
with wall0('sitter', 'E', 2.9, .26):
    box(.60, .10, .20, 0, .10, .16, 'wood', NARRA, .02, 3); box(.54, .05, .18, 0, .20, .16, 'fabric', '6a2024', .02, 3); [box(.045, .84, .10, sx*.27, 0, -.12, 'wood', NARRA, .01) for sx in (-1, 1)]; [box(.045, .10, .42, sx*.27, 0, .04, 'wood', NARRA, .01) for sx in (-1, 1)]; box(.50, .56, .02, 0, .24, -.13, 'wood', '4a2a1a', .004); box(.64, .035, .24, 0, .84, -.10, 'wood', NARRA, .012, 2); tube([(-.26,.60,-.115),(0,.66,-.112),(.26,.60,-.115)], .008, 'wood', '7a5230', 6); hit(.62, .9, .5); spot('kneel', 0, .88, -.08)
with wall0('hall', 'S', 9.55, .0):
    box(.20, .30, .02, 0, 1.12, .012, 'wood', NARRA, .008); lathe([(0,0),(.035,.004),(.085,.03),(.118,.066),(.108,.066),(.07,.036),(0,.022)], 0, 1.10, .11, 'marble', 'd8d2c4', 28); spot('font', 0, 1.2, .12)
with floor0('dust', 25.25, 12.25, 200):
    box(.46, .27, .20, 0, 0, 0, 'leather', '2a1c14', .05, 4); box(.40, .05, .10, 0, .26, 0, 'leather', '2a1c14', .02, 3); tube([(-.09,.30,0),(-.07,.37,0),(.07,.37,0),(.09,.30,0)], .010, 'leather', '1c120c', 8); [box(.03, .05, .012, x, .17, .104, 'brass', '8a7038', .004) for x in (-.13, .13)]; spot('bag', 0, .3, .1)
    lathe([(0,.10),(.085,.10),(.10,.085),(.10,.02),(.19,.012),(.19,0),(0,0)], .48, 0, .06, 'fabric', '141414', 28)
