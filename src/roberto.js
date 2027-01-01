import * as THREE from 'three';
import { SegmentRig, v, clamp, ss, SIDES, ik, step, wobble } from './rig.js';
import { Ragdoll } from './ragdoll.js';
/* Roberto the cleaner. He is animated by poses until something grabs him; then a ragdoll takes over, driven by his own struggling muscles. */
const { sin, cos, PI, max, min, abs, exp } = Math, ARM = [.2735, .2475], LEG = [.4005, .4015], UP = v(0, 1, 0);
const HANDS = { relax: { c: [.30, .42], t: .15, s: 0 }, open: { c: [-.04, .03], t: -.18, s: .10 }, grip: { c: [1.22, 1.42], t: .78, s: 0 }, claw: { c: [.35, .75], t: .1, s: .10 } };
const EXT = .100, OUT = .029;                      // where a held pole sits, measured from the wrist: along the hand, and out from the palm
function hold(P, s, x, C, U, d) {                  // close hand s around a pole with direction U at point C, fingers pointing roughly along d
  d = d.clone().addScaledVector(U, -d.dot(U)).normalize(); const lat = U.clone().cross(d).normalize(), wr = C.clone().addScaledVector(d, -EXT).addScaledVector(lat, x * OUT);
  P.p['wr' + s] = wr; P.p['ha' + s] = wr.clone().addScaledVector(d, .093); P.lat['arm' + s] = lat; P.hand[s] = 'grip';
}
function pose(act, t, o) {
  const p = {}, P = { p, eul: v(0, 0, 0), jaw: .03, lat: {}, hand: { L: 'relax', R: 'relax' }, wide: 0 }, mop = act === 'mop', wave = act === 'wave', back = act === 'back', scared = act === 'scared' || back, held = act === 'held', talk = act === 'talk', work = act === 'work', cry = act === 'cry', phone = act === 'phone';
  const ph = t * 1.75, m = sin(ph), m1 = sin(ph - .55), m2 = cos(ph), br = sin(t * 1.6) * .004 * (scared ? 2.4 : 1), c = o.stride, walk = act === 'walk' || back, shift = act === 'idle' || talk ? Math.tanh(sin(t * .23 + o.seed) * 3.2) * .034 + sin(t * .9) * .003 : sin(t * .45) * .018, st = act === 'idle' ? o.stance : null;
  // hips lead, chest follows, head last
  const hipX = work ? shift * .4 : mop ? m1 * .055 : wave ? -.028 : shift * (scared ? .3 : 1), drop = mop ? -.045 + abs(m1) * .008 : scared ? -.07 : walk ? -abs(cos(c * 2 * PI)) * .022 : cry ? -.03 : -.004, lean = mop ? .16 + m2 * .035 : scared ? -.05 : cry ? .14 : work ? .10 : o.runs && walk ? .16 : .0, yaw = mop ? m * .24 : wave ? -.10 : scared ? sin(t * 2.1) * .04 : shift * 2, roll = mop ? m1 * -.05 : wave ? .055 : act === 'idle' || talk ? -shift * 1.5 : -shift;
  p.pv = v(hipX, .92 + drop, 0); p.ws = v(hipX * .95, 1.05 + drop, .010 + lean * .12); const up = v(-roll, 1, lean * 1.05).normalize(); p.ck = p.ws.clone().addScaledVector(up, .385 + br); p.nb = p.ck.clone().add(v(-roll * .03, .072, .012 + lean * .30)); p.hd = p.nb.clone().add(v(-roll * .05, .093, .022 + lean * .16));
  const side = v(cos(yaw), roll, -sin(yaw)).normalize(), fwd = side.clone().cross(up).normalize(); P.lat.torso = side; P.lat.lower = v(cos(yaw * .35), act === 'idle' || talk ? shift * 2.2 : 0, -sin(yaw * .35)).normalize(); P.lat.head = side.clone();
  P.eul.set(mop ? .42 + m2 * .04 : wave ? -.02 : cry ? .50 + sin(t * 3.1) * .03 : work ? .38 : phone ? .40 : 0, mop ? m1 * .30 : yaw * .3, (wave ? -.13 + sin(t * 6.2) * .02 : 0) + (scared ? wobble(t * 9) * .035 : wobble(t * .5) * .03));
  if (scared) P.jaw = .55 + .30 * abs(sin(t * 5.3)); if (wave) P.jaw = .22 + .14 * max(0, sin(t * 9)) * (t % 3 < 1.4 ? 1 : 0); P.wide = scared || held ? 1 : 0;
  if (mop) {                                       // figure-of-eight strokes; the pole leans against his chest line
    const f = v(m * .34, .035, .66 + sin(ph * 2) * .075), top = p.ck.clone().add(v(.085 + m1 * .02, -.075, .235)), U = top.clone().sub(f).normalize(), L = f.distanceTo(top); P.mop = [f, U];
    hold(P, 'L', 1, f.clone().addScaledVector(U, L - .02), U, v(-.75, .10, .55)); hold(P, 'R', -1, f.clone().addScaledVector(U, L * .715), U, v(.80, -.12, .50));
  }
  for (const [s, x] of SIDES) {
    const hip = p['hi' + s] = p.pv.clone().add(v(.092 * x, -.03, 0)), [z, y] = step((back ? -c : c) + (s === 'L' ? 0 : .5), .62, .09), L = s === 'L'; const an = v((mop ? .150 : .113) * x, .090, -.020 + (act === 'idle' || talk ? ((o.seed % 2 < 1) === L ? .055 : -.015) : mop ? (L ? .15 : -.13) : scared && !back ? (L ? -.10 : .12) : wave ? (L ? .03 : -.02) : 0)); if (walk) { an.z += z * (back ? .7 : 1); an.y += y; }
    const toe = mop && !L ? max(0, m) * .025 : 0; an.y += toe; p['an' + s] = an; p['to' + s] = an.clone().add(v((mop ? .045 : .022) * x, -.060 - toe + (walk ? -y * .25 : 0), .145)); p['kn' + s] = ik(hip, an, ...LEG, v(.16 * x, 0, 1));
    const sh = p['sh' + s] = p.ck.clone().addScaledVector(side, (o.sw ?? .18) * x).addScaledVector(up, -.060); if (mop) sh.addScaledVector(fwd, L ? .015 : .050).addScaledVector(side, L ? 0 : .015);
    let d, pole = v(.55 * x, -.25, -1);
    if (!mop) {
      const sw = walk ? sin(c * 2 * PI + (L ? PI : 0)) * .17 : 0; d = v(.02 * x, -1, .20 + sw * .8); let wr = sh.clone().add(v((.062 + (o.broad ?? 0)) * x, -.497, .050 + sw)); P.lat['arm' + s] = v(.92, 0, .34 * x);      // for the left hand this is the way its back faces; for the right hand, the opposite
      if (st === 'clasp') { wr = p.ws.clone().add(v(.062 * x, -.085 + (L ? .012 : -.012), .205 + (L ? .022 : 0) + br)); d = v(-.80 * x, -.55, .22); P.lat['arm' + s] = v(.35, -.1 * x, .9 * x).normalize(); pole = v(.9 * x, -.35, -.7); P.hand[s] = 'claw'; }
      if (st === 'hip' && !L) { wr = p.ws.clone().add(v(-.215, .010, -.010)); d = v(.42, -.62, .60); P.lat.armR = v(.88, .42, -.2).normalize(); pole = v(-1, -.1, -.55); P.hand.R = 'claw'; }
      if (st === 'elbow' && L) { wr = p.ck.clone().add(v(-.050, -.335 + br, .165)); d = v(-1, -.08, -.18); P.lat.armL = v(0, .25, 1).normalize(); pole = v(.8, -.8, -.2); P.hand.L = 'claw'; }
      if (st === 'fold') { wr = p.ck.clone().add(L ? v(-.055, -.190 + br, .200) : v(.060, -.240 + br, .165)); d = L ? v(-.80, .22, -.42) : v(.85, .05, -.50); P.lat['arm' + s] = (L ? v(-.4, .2, .9) : v(-.4, 0, -.9)).normalize(); pole = v(.8 * x, -.9, -.1); P.hand[s] = 'relax'; }
      if (wave && L) { const k = sin(t * 7.4), e = ss(0, .5, t); wr = sh.clone().add(v(.215 + k * .055, .135, .135)); d = v(k * .42 + sin(t * 7.4 - .7) * .12, 1, .04); P.lat.armL = v(-.12, 0, -1); pole = v(1, -.85, .05); P.hand.L = 'open'; }
      if (scared) { const q = wobble(t * 8, x * 3) * .010; wr = sh.clone().add(v(.075 * x + q, -.040 + q, .335)); d = v(-.06 * x, .95, .32); P.lat['arm' + s] = v(-.15, .28 * x, -x).normalize(); pole = v(.75 * x, -1, -.1); P.hand[s] = 'open'; }
      if (talk) { const g = wobble(t * 1.9 + o.seed, x * 2.1), e = ss(0, .5, t) * (L ? 1 : .55 + .45 * sin(t * .6 + o.seed)); wr = wr.lerp(sh.clone().add(v(.085 * x + g * .05, -.30 + g * .055, .27 + g * .03)), max(0, e)); d = v(-.25 * x + g * .25, .15 + g * .4, 1).lerp(v(.02 * x, -1, .2), 1 - max(0, e)); P.lat['arm' + s] = v(.75, -.15 * x, -.55 * x).normalize(); pole = v(.5 * x, -1, -.5); P.hand[s] = g > 0 ? 'open' : 'relax'; }
      if (work) { const q = t * 2.2 + x * 1.3; wr = sh.clone().add(v(-.03 * x + sin(q) * .05, -.355 + abs(sin(q * .5)) * .02, .285 + cos(q) * .045)); d = v(-.35 * x + sin(q) * .15, -.35, 1); P.lat['arm' + s] = v(.6, .75 * x, .1 * x).normalize(); pole = v(.7 * x, -.8, -.5); P.hand[s] = 'claw'; }
      if (cry) { const q = sin(t * 6.2) * .006 + sin(t * 2.3) * .008; wr = sh.clone().add(v(-.095 * x, .085 + q, .205)); d = v(-.10 * x, 1, -.12); P.lat['arm' + s] = v(.3, 0, x).normalize(); pole = v(.7 * x, -1, .1); P.hand[s] = 'relax'; }
      if (phone && L) { wr = sh.clone().add(v(-.10, -.20, .27)); d = v(-.2, .55, .8); P.lat.armL = v(.1, -.82, .57).normalize(); pole = v(.6, -1, -.2); P.hand.L = 'grip'; }
      if (o.runs && walk) { wr = sh.clone().add(v(.09 * x, -.27 + sw * .5, .10 + sw * 1.25)); d = v(0, .15 + sw, 1); pole = v(.4 * x, -.6, -1); P.hand[s] = 'claw'; }
      if (held) { const f = o.fight ?? 1, a = t * 8.5 + x * 1.9; wr = sh.clone().add(v((.22 + sin(a) * .16) * x, (-.02 + sin(a * 1.13 + 1) * .26) * f - .3 * (1 - f), .22 + cos(a * .87) * .18)); d = v(.2 * x + sin(a * 1.3) * .5, .35, .9); pole = v(.8 * x, -.8, -.4); P.hand[s] = 'claw'; }
      p['wr' + s] = wr; p['ha' + s] = wr.clone().addScaledVector(d.normalize(), .093);
      if (held) { const a = t * 9.5 + x * 1.6; an.set(.14 * x + sin(a * .7) * .06, hip.y - .62 + sin(a) * .20, .14 + sin(a + 1.2) * .30); p['kn' + s] = ik(hip, an, ...LEG, v(.3 * x, 0, 1)); p['to' + s] = an.clone().add(v(.02 * x, -.10, .10)); }
    }
    p['el' + s] = ik(sh, p['wr' + s], ...ARM, mop ? v(1.1 * x, L ? -.55 : -.35, L ? -.35 : -.8) : pole);
  }
  return P;
}
const RP = { pv:.11, ws:.12, wt:.12, ck:.09, cn:.07, hd:.105, hf:.05, hs:.05, tl:.07, tr:.07, tb:.05, pl:.07, pr:.07, pf:.05, sh:.06, el:.045, wr:.035, ha:.035, hi:.08, kn:.06, an:.05, to:.03 };
export class Roberto extends THREE.Group {
  static async load(base = './models/', name = 'roberto') { return new Roberto(await SegmentRig.load(base, name), name); }
  constructor(src, name = 'roberto') {
    super(); this.who = name; this.seed = name.length * 1.7 + name.charCodeAt(0); this.runs = false; this.rig = new SegmentRig(this, ...src, { shells: 8, uni: { uLen: .007, uDroop: .7, uDensity: 900, uBump: .0005, uMeat: 1 }, plain: { Strands: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, side: THREE.DoubleSide }) }, perPart: true }); this.uni = this.rig.uni; this.at = v(0, 0, 0); this.yaw = 0; this.action = 'idle'; this.t = 0; this.rate = 1; this.stride = 0; this.lookAt = null; this.eyesAt = null; this.look = new THREE.Quaternion(); this.headScale = 1; this.hands = { L: [.3, .4, .1, 0], R: [.3, .4, .1, 0] };
    this.sw = this.rig.rig.sw; this.eyes = []; this.lids = []; this.lows = []; this.mood = {}; let x;
    const c2 = document.createElement('canvas'); c2.width = 256; c2.height = 96; x = c2.getContext('2d'); x.fillStyle = '#ece6d8'; x.fillRect(0, 0, 256, 96); x.strokeStyle = '#8a2a22'; x.lineWidth = 8; x.strokeRect(4, 4, 248, 88); x.fillStyle = '#222'; x.font = 'bold 46px Segoe UI, sans-serif'; x.textAlign = 'center'; x.fillText('Roberto', 128, 64); const t2 = new THREE.CanvasTexture(c2); t2.colorSpace = THREE.SRGBColorSpace;
    const tag = new THREE.Mesh(new THREE.PlaneGeometry(.082, .031), new THREE.MeshStandardMaterial({ map: t2, roughness: .5 })), M = this.rig.inv.torso.clone().multiply(new THREE.Matrix4().makeRotationX(-.10).setPosition(...this.rig.rig.tag)); tag.matrixAutoUpdate = false; tag.matrix.copy(M); if (name === 'roberto') this.rig.bones.torso.add(tag);
    this.mop = new THREE.Group(); const wood = new THREE.MeshStandardMaterial({ color: 0x8c6239, roughness: .6 }), yarn = new THREE.MeshStandardMaterial({ color: 0xb9b2a2, roughness: 1 }), pole = new THREE.Mesh(new THREE.CylinderGeometry(.0125, .0125, 1.42, 12).translate(0, .71, 0), wood), hd = new THREE.Mesh(new THREE.CylinderGeometry(.028, .045, .06, 14), new THREE.MeshStandardMaterial({ color: 0x9a2f2a, roughness: .5 })); hd.position.y = .05; this.mop.add(pole, hd);
    for (let i = 0; i < 46; i++) { const a = i / 46 * 2 * PI * 3.1, r = .05 + .085 * Math.random(), q = new THREE.CatmullRomCurve3([v(cos(a) * .02, .05, sin(a) * .02), v(cos(a) * r * .7, .035, sin(a) * r * .7), v(cos(a) * r * 1.25, -.015, sin(a) * r * 1.25)]); this.mop.add(new THREE.Mesh(new THREE.TubeGeometry(q, 6, .0055, 5), yarn)); }
    this.bucket = new THREE.Group(); const bm = new THREE.MeshStandardMaterial({ color: 0xc9a21c, roughness: .45, side: THREE.DoubleSide }), wt = new THREE.Mesh(new THREE.CircleGeometry(.135, 32).rotateX(-PI / 2), new THREE.MeshStandardMaterial({ color: 0x4d5a57, roughness: .08 })); wt.position.y = .2; this.bucket.add(new THREE.Mesh(new THREE.CylinderGeometry(.15, .11, .27, 32, 1, true).translate(0, .135, 0), bm), wt); const hn = new THREE.Mesh(new THREE.TorusGeometry(.15, .005, 6, 30, PI), new THREE.MeshStandardMaterial({ color: 0x777777, metalness: .8, roughness: .4 })); hn.position.y = .265; hn.rotation.x = 1.25; this.bucket.add(hn);
    for (const o of [this.mop, this.bucket]) { o.traverse(m => { m.castShadow = m.receiveShadow = true; }); if (name === 'roberto') this.add(o); } this._fingerRest(); this.reset();
  }
  _fingerRest() { this.fr = {}; for (const [s, x] of SIDES) { const [a, b] = this.rig.rig.seg['hand' + s].map(q => v(...q)), z = b.sub(a).normalize(), X = v(1, 0, 0).addScaledVector(z, -z.x).normalize(), y = z.clone().cross(X); this.fr[s] = { z, y, X, x }; } }
  reset() { this.doll = null; this.torn = {}; this.rig.mend(); this.headScale = 1; for (const k in this.rig.gore) this.rig.gore[k].value = 0; this.mopFall = null; this.rate = 1; this.fight = 1; this.dead = 0; this.lt = null; this.aim = null; this.scream = this.lips = null; this.neck = 7; this.lastMop = null; this.eyesAt = null; this.env = null; this.puppet = undefined; this.clutch = {}; this.action = ''; this.play('idle'); this.bl = 1; }
  play(a, blend = .4) { if (a === this.action) return; this.from = this.cur; this.bl = this.from ? 0 : 1; this.blT = blend; this.action = a; this.t = 0; if (a !== 'mop' && this.lastMop && !this.mopFall) this.mopFall = { p: this.lastMop[0].clone(), u: this.lastMop[1].clone(), w: 0, a: 0 }; if (a === 'mop') this.mopFall = null; }
  // ---- physics body -------------------------------------------------
  limp() {                                          // hand the current pose over to physics
    const W = this.W, D = this.doll = Object.assign(new Ragdoll(), this.env), S = this.latN.torso.clone(), pre = this.Wp || W, dt = max(this.ldt || .016, .004); const U = W.ck.clone().sub(W.ws).normalize(), F = S.clone().cross(U).normalize();
    const A = (n, x, r, m) => D.add(n, x, r, m); A('ws', W.ws, .12, 2); A('wt', W.ws, .12, 2.5); A('ck', W.ck, .09, 2.5); A('cn', W.ck, .07, 1.2); A('pv', W.pv, .11, 2.5); A('hd', W.hd, .105, 1.6);
    const Hf = v(0, 0, 1).applyQuaternion(this.hq), Hs = v(1, 0, 0).applyQuaternion(this.hq); A('hf', W.hd.clone().addScaledVector(Hf, .1), .04); A('hs', W.hd.clone().addScaledVector(Hs, .08), .04);
    A('tl', W.shL, .07, 1.6); A('tr', W.shR, .07, 1.6); A('tb', W.ws.clone().lerp(W.ck, .5).addScaledVector(F, -.10), .02, 1.6); A('pl', W.hiL, .07, 1.6); A('pr', W.hiR, .07, 1.6); A('pf', W.pv.clone().addScaledVector(F, .1), .02, 1.2);
    for (const [s] of SIDES) for (const [n, m] of [['sh',1],['el',.8],['wr',.6],['ha',.4],['hi',1.4],['kn',1.1],['an',.8],['to',.5]]) A(n + s, W[n + s], RP[n], m);
    const L = (...a) => D.link(...a); for (const g of [['wt','ck','tl','tr','tb'], ['ws','pv','pl','pr','pf'], ['cn','hd','hf','hs']]) for (let i = 0; i < g.length; i++) for (let j = i + 1; j < g.length; j++) L(g[i], g[j]);
    D.join('wt', 'ws', 'waist'); L('ck', 'pv', 'waist', .47, .525); L('tl', 'pl', 'waist', .40, .56); L('tr', 'pr', 'waist', .40, .56); L('tb', 'pf', 'waist', .24, .42); D.join('ck', 'cn', 'neck'); L('hd', 'wt', 'neck', .49, .56); L('hd', 'tl', 'neck', .23, .37); L('hd', 'tr', 'neck', .23, .37); L('hf', 'tb', 'neck', .30, .52);
    for (const [s, x] of SIDES) { const a = 'arm' + s, l = 'leg' + s, t = x > 0 ? 'tl' : 'tr', q = x > 0 ? 'pl' : 'pr'; D.join('sh' + s, t, a); L('sh' + s, 'el' + s); L('el' + s, 'wr' + s); L('wr' + s, 'ha' + s); L('sh' + s, 'wr' + s, '', .17, .518); L('el' + s, 'ha' + s, '', .27, .345); L('el' + s, 'tb', a, .17, .42); D.join('hi' + s, q, l); L('hi' + s, 'kn' + s); L('kn' + s, 'an' + s); L('an' + s, 'to' + s); L('hi' + s, 'an' + s, '', .36, .798); L('kn' + s, 'to' + s, '', .37, .50); L('kn' + s, 'pf', l, .22, .52); }
    L('knL', 'knR', '', .13, 1.4);
    for (const n in D.P) { const k = { wt: 'ws', cn: 'ck', tl: 'shL', tr: 'shR', pl: 'hiL', pr: 'hiR' }[n] || n; if (pre[k] && W[k]) D.P[n].p.copy(W[k]).addScaledVector(W[k].clone().sub(pre[k]), -clamp((1 / 120) / dt)); }
    return D;
  }
  frame(a = 'torso') { const P = this.doll.P, T = a === 'torso', u = T ? P.ck.x.clone().sub(P.wt.x).normalize() : P.ws.x.clone().sub(P.pv.x).normalize(), s = (T ? P.tl.x.clone().sub(P.tr.x) : P.pl.x.clone().sub(P.pr.x)).normalize(), f = s.clone().cross(u).normalize(); return { u, s, f, o: (T ? P.wt.x : P.pv.x).clone() }; }
  holdTorso(pos, q, k) {                            // grip his chest: the torso follows this frame, everything else hangs from it
    const D = this.doll; if (!D) return; if (k <= 0) { for (const n of ['wt', 'ck', 'tl', 'tr', 'tb']) delete D.pins[n]; return; }
    for (const [n, o] of [['wt', v(0, -.26, 0)], ['ck', v(0, .125, 0)], ['tl', v(this.sw, .065, 0)], ['tr', v(-this.sw, .065, 0)], ['tb', v(0, -.068, -.10)]]) D.pins[n] = { p: o.applyQuaternion(q).add(pos), k };
  }
  pin(n, p, k = 1) { if (this.doll) { if (p) this.doll.pins[n] = { p, k }; else delete this.doll.pins[n]; } }
  tear(part) { if (this.torn[part]) return; this.torn[part] = true; this._part(part); this.doll.cut({ lower: 'waist', head: 'neck' }[part] || part); }
  _part(n) {                                        // flesh lets go: the two sides no longer share any skin
    const R = this.rig, S = n.at(-1), limb = p => b => new RegExp(`^(${p === 'arm' ? 'armUp|armLo|hand|fg' : 'legUp|legLo|foot'})${S}`).test(b), no = f => b => !f(b);
    if (n === 'head') { const h = b => /^(head|eye)/.test(b); R.sever('Head', h, 'head'); R.sever('Torso', b => b !== 'neck' && !h(b), 'torso'); }
    else if (n === 'lower') { const lo = b => /^(pelvis|leg|foot)/.test(b); R.sever('Pelvis', lo, 'pelvis'); R.sever('Torso', no(lo), 'torso'); }
    else { const k = n.slice(0, 3), f = limb(k), P = k === 'arm' ? 'Arm' : 'Leg'; R.sever(P + S, f, k + 'Up' + S); if (k === 'arm') R.sever('Torso', no(f), 'torso'); else { R.sever('Pelvis', no(f), 'pelvis'); R.sever('Torso', no(f), 'torso'); } }
  }
  stump(n) { const P = this.W, a = { legR: ['hiR', 'knR'], legL: ['hiL', 'knL'], armR: ['shR', 'elR'], armL: ['shL', 'elL'], waist: ['wt', 'ck'], waist2: ['ws', 'pv'], neck: ['ck', 'wt'], neck2: ['cn', 'hd'], hipR: ['prr', 'pv'], shoR: ['trr', 'ck'], hipL: ['pll', 'pv'], shoL: ['tll', 'ck'] }[n]; return { p: P[a[0]].clone(), d: P[a[0]].clone().sub(P[a[1]]).normalize() }; }
  // ---- per frame ----------------------------------------------------
  update(dt) {
    this.t += dt * this.rate; this.bl = min(1, (this.bl ?? 1) + dt / (this.blT || .4)); if (this.action === 'walk' || this.action === 'back') this.stride += dt * this.rate;
    const P = pose(this.action, this.t, this); if (this.bl < 1 && this.from) { const k = ss(0, 1, this.bl), f = this.from; for (const n in P.p) P.p[n].lerpVectors(f.p[n], P.p[n].clone(), k); P.eul.lerpVectors(f.eul, P.eul.clone(), k); P.jaw = f.jaw + (P.jaw - f.jaw) * k; for (const n in P.lat) if (f.lat[n]) P.lat[n].lerpVectors(f.lat[n], P.lat[n].clone(), k).normalize(); }
    this.cur = P; const Y = new THREE.Quaternion().setFromAxisAngle(UP, this.yaw), W = {}, B = this.rig, toW = q => q.clone().applyQuaternion(Y).add(this.at); for (const n in P.p) W[n] = toW(P.p[n]); W.wt = W.ws.clone(); W.cn = W.ck.clone(); W.prr = W.hiR.clone(); W.trr = W.shR.clone(); W.pll = W.hiL.clone(); W.tll = W.shL.clone();
    const lat = this.latN = {}; for (const n of ['torso', 'lower', 'head', 'armL', 'armR', 'legL', 'legR']) lat[n] = (P.lat[n] || P.lat.lower).clone().applyQuaternion(Y);
    const want = new THREE.Quaternion(), HB = Y.clone(); if (this.lookAt) { const d = this.lookAt.clone().sub(W.hd).applyQuaternion(Y.clone().invert()).normalize(); want.setFromEuler(new THREE.Euler(clamp(-Math.asin(clamp(d.y, -1, 1)), -.6, .7), clamp(Math.atan2(d.x, d.z), -1.25, 1.25), 0, 'YXZ')); } else want.setFromEuler(new THREE.Euler(P.eul.x, P.eul.y, 0, 'YXZ'));
    this.look.slerp(want, dt === 0 ? 1 : 1 - exp(-dt * (this.neck || 7))); this.hq = HB.multiply(this.look).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, P.eul.z)));
    if (this.doll) this._doll(dt, P, W, lat);
    for (const s in this.clutch) { const c = this.clutch[s]; if (!c) continue; const d = c.d.clone().addScaledVector(c.U, -c.d.dot(c.U)).normalize(), l = c.U.clone().cross(d).normalize(), x = s === 'L' ? 1 : -1; W['wr' + s].copy(c.C).addScaledVector(d, -EXT).addScaledVector(l, x * OUT); W['ha' + s].copy(W['wr' + s]).addScaledVector(d, .093); lat['arm' + s] = l; }      // a hand that has got hold of a bar, C a point on it, U its direction
    this.Wp = this.W; this.W = W; this.ldt = dt; W.nb = W.cn.clone().lerp(W.hd, .44); const hs = this.headScale;
    B.seg('pelvis', W.pv, W.ws, lat.lower); B.seg('torso', W.wt, W.ck, lat.torso); B.seg('neck', W.hd.clone().lerp(W.cn, hs), W.hd.clone().lerp(W.nb, hs), lat.head, hs);
    for (const [s] of SIDES) { const a = lat['arm' + s], l = lat['leg' + s]; B.seg('armUp' + s, W['sh' + s], W['el' + s], a.clone().lerp(lat.torso, this.torn['arm' + s] ? 0 : .5)); B.seg('armLo' + s, W['el' + s], W['wr' + s], a); B.seg('hand' + s, W['wr' + s], W['ha' + s], a); B.seg('legUp' + s, W['hi' + s], W['kn' + s], l); B.seg('legLo' + s, W['kn' + s], W['an' + s], l); B.seg('foot' + s, W['an' + s], W['to' + s], l); this._fingers(s, HANDS[this.clutch[s] ? 'grip' : this.doll ? (this.dead > .5 ? 'relax' : 'claw') : P.hand[s]], dt); }
    const hm = B.bones.head.matrix.compose(W.hd, this.hq, v(hs, hs, hs)), jaw = this.dead > .5 ? this.puppet ?? .55 : this.scream ?? P.jaw; this.jw = (this.jw ?? jaw) + (jaw - (this.jw ?? jaw)) * min(1, dt * 16 + (dt === 0)); this._face(dt, hm, P); this._mop(dt, P, toW, Y); this.uni.uTime.value += dt;
  }
  _doll(dt, P, W, lat) {
    const D = this.doll, Q = D.P, T = this.frame(), L = this.frame('lower'); // muscles pull toward the struggling pose, rebuilt around wherever the torso is now
    const R = new THREE.Matrix4().makeBasis(T.s, T.u, T.f), o = P.p.ws, tgt = n => P.p[n].clone().sub(o).applyMatrix4(R).add(T.o); D.muscle = {}; D.power = .030 * (1 - this.dead) * this.fight; for (const [s] of SIDES) { if (!this.torn['arm' + s]) for (const n of ['el', 'wr']) D.muscle[n + s] = tgt(n + s); if (!this.torn['leg' + s] && !this.torn.lower) for (const n of ['kn', 'an']) D.muscle[n + s] = tgt(n + s); } if (!this.torn.head) { D.muscle.hd = tgt('hd').add(v(wobble(this.t * 7, 1), 0, wobble(this.t * 6, 4)).multiplyScalar(.09)); }
    if (this.aim) for (const n in this.aim) if (D.muscle[n]) D.muscle[n] = this.aim[n];      // hands that cling to something
    const bend = (a, m, b, f, k) => { const A = Q[a].x, B = Q[b].x, M = Q[m].x, e = M.clone().sub(A.clone().add(B).multiplyScalar(.5)).dot(f); if (e < k) M.addScaledVector(f, (k - e) * .5); };      // knees fold back, elbows fold forward
    D.step(dt, () => { const t = this.frame(), l = this.frame('lower'); for (const [s] of SIDES) { if (!this.torn['leg' + s]) bend('hi' + s, 'kn' + s, 'an' + s, l.f, .012); if (!this.torn['arm' + s]) bend('sh' + s, 'el' + s, 'wr' + s, t.f.clone().multiplyScalar(-1), .006); } });
    const was = this.Wp2 || W; for (const n of ['ws', 'wt', 'ck', 'cn', 'pv', 'hd']) W[n].copy(Q[n].x); W.prr.copy(Q.pr.x); W.trr.copy(Q.tr.x); W.pll.copy(Q.pl.x); W.tll.copy(Q.tl.x); for (const [s] of SIDES) for (const n of ['sh', 'el', 'wr', 'ha', 'hi', 'kn', 'an', 'to']) W[n + s].copy(Q[n + s].x);
    const t = this.frame(), l = this.frame('lower'); lat.torso.copy(t.s); lat.lower.copy(l.s); const f = Q.hf.x.clone().sub(Q.hd.x).normalize(), sd = Q.hs.x.clone().sub(Q.hd.x), y = f.clone().cross(sd).normalize(), x = y.clone().cross(f); this.hq = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, f)); lat.head.copy(x);
    this.lt ??= {}; for (const [s] of SIDES) for (const [k, a, b, ref] of [['arm' + s, 'el', 'wr', t.s], ['leg' + s, 'kn', 'an', l.s]]) { const d = Q[b + s].x.clone().sub(Q[a + s].x).normalize(), e = this.lt[k] ??= { d: d.clone(), x: lat[k].clone() }; e.x.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(e.d, d)); e.d.copy(d); if (!this.torn[k] && !(k[0] === 'l' && this.torn.lower && 0)) e.x.lerp(ref, min(1, dt * 5)); e.x.addScaledVector(d, -e.x.dot(d)).normalize(); lat[k].copy(e.x); }
  }
  _fingers(s, H, dt) {                              // each finger curls about the hand's own axis
    const h = this.hands[s], k = dt === 0 ? 1 : 1 - exp(-dt * 11); [H.c[0], H.c[1], H.t, H.s].forEach((q, i) => (h[i] += (q - h[i]) * k)); const { y, z, x } = this.fr[s], B = this.rig, base = B.bones['hand' + s].matrix.clone().multiply(B.inv['hand' + s]), seg = B.rig.seg, tw = this.doll && !this.dead ? .22 : .03;
    const rot = (p, ax, a) => new THREE.Matrix4().makeTranslation(p.x, p.y, p.z).multiply(new THREE.Matrix4().makeRotationAxis(ax, a)).multiply(new THREE.Matrix4().makeTranslation(-p.x, -p.y, -p.z));
    for (let i = 0; i < 5; i++) {
      const a = v(...seg[`fg${s}${i}0`][0]), b = v(...seg[`fg${s}${i}1`][0]), n = sin(this.t * (3 + i) + i * 2) * tw; let M;
      if (i < 4) { M = base.clone().multiply(rot(a, y, -x * (h[0] * (1 + .05 * i) + n))).multiply(rot(a, v(1, 0, 0).addScaledVector(z, -z.x).normalize(), -h[3] * (1.5 - i) * .8)); B.bones[`fg${s}${i}0`].matrix.copy(M).multiply(B.restM[`fg${s}${i}0`]); M.multiply(rot(b, y, -x * (h[1] + n))); }
      else { M = base.clone().multiply(rot(a, z, x * h[2] * 1.35)).multiply(rot(a, y, -x * h[2] * .55)); B.bones[`fg${s}40`].matrix.copy(M).multiply(B.restM[`fg${s}40`]); M.multiply(rot(b, z, x * h[2] * .75)); }
      B.bones[`fg${s}${i}1`].matrix.copy(M).multiply(B.restM[`fg${s}${i}1`]);
    }
  }
  _face(dt, hm, P) {
    const inv = hm.clone().invert(), t = this.eyesAt || this.lookAt; let ex = P.mop ? .25 : 0, ey = P.mop ? sin(this.t * 1.75 - .3) * .3 : 0; if (t && this.headScale > .5) { const d = t.clone().applyMatrix4(inv).normalize(); ey = clamp(Math.atan2(d.x, d.z), -.55, .55); ex = clamp(-Math.asin(clamp(d.y, -1, 1)), -.35, .35); } const fear = P.wide || this.doll ? 1 : 0, dead = this.dead; if (dead > .5) { ex = -.28; ey = .1; }
    const j = Math.floor(this.t * (fear ? 6 : 1.4)); ex += sin(j * 7.7) * .03 * (1 - dead); ey += sin(j * 12.9) * (fear ? .06 : .04) * (1 - dead); this.bk = (this.bk ?? 2) - dt; if (this.bk < -.16) this.bk = 1.6 + Math.random() * 3.2;
    const [X, Y_, Z] = this.rig.rig.eye, E = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(ex, ey, 0, 'YXZ')); for (const [s, x] of SIDES) this.rig.bones['eye' + s].matrix.copy(hm).multiply(E.setPosition(X * x, Y_, Z));
    // the face: every feeling is a mix of shapes, and slides from one to the next
    const act = this.action, jw = this.jw, cry = act === 'cry' ? 1 : 0, glad = act === 'wave' ? 1 : act === 'talk' && !fear && !this.grave ? .22 : 0, talk = this.scream != null && !fear ? 1 : 0, live = 1 - dead, look = max(0, ex) * .9;
    const T = { open: jw * (fear ? 1.55 : 1.15), blink: dead > .5 ? .55 : max(this.bk < 0 && !fear ? sin(-this.bk / .16 * PI) : 0, cry * .55, look), wide: fear * live, up: max(fear * .95, cry * .7, talk * .25 * (.5 + .5 * sin(this.t * 2.3))) * live, down: act === 'mop' || act === 'work' ? .25 : 0, sad: cry * .9 + fear * .35 * live + (this.grave && act === 'talk' ? .18 : 0), grim: fear * .75 * live + cry * .25, smile: glad * live, round: talk * jw * max(0, sin(this.t * 11)) * .8, aa: 0, ee: 0, ii: 0, oo: 0, pp: 0, ff: 0, ss: 0, nn: 0 };
    const L = dead < .5 ? this.lips : null, loud = L ? min(1, jw / .5) : 0; if (L) { Object.assign(T, { open: L[1] * .22 * loud + L[10] * .22 + L[4] * .12 * loud, aa: L[1] * (.52 + .55 * loud), ee: L[2] * (.75 + .4 * loud), ii: L[3] * (.8 + .3 * loud), round: L[4] * (.75 + .4 * loud), oo: L[5] * 1.35, pp: L[6] * 1.5, ff: L[7], ss: L[8], nn: L[9] * (.45 + .25 * loud) }); T.up = max(T.up, .30 * loud * live); }      // speech: the shape of every sound, wider when louder
    const w = this.rig.morph; if (w) for (const n in T) { const q = this.mood[n] ?? 0, r = n === 'blink' || n === 'open' || n === 'round' || n.length === 2 && n !== 'up' ? 1 : min(1, dt * 7 + (dt === 0)); w.w[w.at[n]] = this.mood[n] = q + (T[n] - q) * r; }
  }
  _mop(dt, P, toW, Y) {
    let a, u; if (P.mop && this.bl > .5) { a = toW(P.mop[0]); u = P.mop[1].clone().applyQuaternion(Y); this.lastMop = [a, u]; } else if (this.mopFall) { const f = this.mopFall; if (f.a < 1.52) { f.w += dt * (1.2 + 9 * sin(f.a + .08)); f.a += f.w * dt; if (f.a >= 1.52) { f.a = 1.52 - .002; if (f.w > 1.2) { this.onClatter?.(); f.w *= -.22; f.a = 1.515; } else f.a = 1.52; } } a = f.p.clone().setY(this.at.y + .03); u = v(sin(f.a) * -.93, cos(f.a), sin(f.a) * .36).normalize().lerp(f.u, max(0, 1 - f.a * 3)).normalize(); }
    this.mop.visible = !!a; if (a) { this.mop.position.copy(a); this.mop.quaternion.setFromUnitVectors(UP, u); }
  }
}
