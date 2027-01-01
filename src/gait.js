import * as THREE from 'three';
import { v, clamp, ss, SIDES, ik } from './rig.js';
/* How she gets about: walking upright (stalk), crawling on floor, wall or ceiling (crawl), galloping on all fours (chase).
   Nothing here is a loop played over a sliding body. Her real movement is measured; every hand and foot takes hold of a point in the world and stays on it
   while the body passes over, then peels off, swings and lands where the body is going to be. Hips, shoulders, back, head and tail follow from where the
   hands and feet are and which of them carry weight. Her frame: x = her left, y = away from the surface, z = forward, metres. */
const { sin, cos, PI, max, min, abs, exp, hypot, sign, random } = Math, L = (a, b, k) => a + (b - a) * k, frac = x => x - Math.floor(x), rnd = a => (random() * 2 - 1) * a;
export const ARM = [.488, .502], LEG = [.482, .434], SW = .235, HW = .135;          // half the width of her shoulders and hips
export const GAITS = new Set(['stalk', 'crawl', 'chase']);
class S1 { constructor(x) { this.x = x; this.v = 0; } to(t, dt, f, z) { const w = f * 2 * PI, n = max(1, Math.ceil(dt / .006)), h = dt / n; for (let i = 0; i < n; i++) { this.v += ((t - this.x) * w * w - 2 * z * w * this.v) * h; this.x += this.v * h; } return this.x; } }

/* L: length of a whole stride, duty: part of it a limb is on the ground, off: when each limb lands (0..1), at speed s. N: where it lands under a body that stands still (sideways, forward) */
const KIND = {
  stalk: { limbs: ['foL', 'foR'], L: s => clamp(.56 + .46 * s, .56, 1.55), duty: s => L(.66, .60, ss(.8, 2, s)), off: () => ({ foL: 0, foR: .47 }), N: { fo: [.150, -.02] }, lift: { fo: .13 }, out: { fo: .02 }, noise: .022, hit: .30 },
  crawl: { limbs: ['foL', 'haL', 'foR', 'haR'], L: s => clamp(.60 + .36 * s, .60, 1.5), duty: s => L(.70, .56, ss(.7, 2.3, s)), off: s => { const k = ss(1.0, 2.1, s); return { foL: 0, haL: .27 + .23 * k, foR: .5, haR: .77 + .23 * k }; }, N: { ha: [.57, .46], fo: [.53, -.50] }, lift: { ha: .16, fo: .13 }, out: { ha: .10, fo: .09 }, noise: .05, hit: .34,
    yR: .375, yF: .335, zR: -.54, zF: .10, arch: .085, flex: .10, bob: .018, head: .345, hz: .42, scap: .10, pull: .34, pole: [v(1, 1.5, -.25), v(1, 1.6, .3)], ankle: .62, turn: .15, roll: .16, sway: .07, yaw: .78, jaw: .34 },
  chase: { limbs: ['foR', 'foL', 'haR', 'haL'], L: s => clamp(.62 + .40 * s, .7, 2.35), duty: s => L(.56, .37, ss(1.4, 3.2, s)), off: s => { const k = ss(1.5, 2.7, s); return { foR: 0, foL: .5 - .37 * k, haR: .5 - .02 * k, haL: 1 - .39 * k }; }, N: { ha: [.36, .50], fo: [.31, -.48] }, lift: { ha: .22, fo: .19 }, out: { ha: .05, fo: .05 }, noise: .04, hit: .62,
    yR: .84, yF: .76, zR: -.60, zF: .07, arch: .10, flex: .16, bob: .060, head: .82, hz: .40, scap: .06, pull: .26, pole: [v(.8, 1, -.35), v(.9, 1, .7)], ankle: .80, turn: .22, roll: .12, sway: .03, yaw: .34, jaw: .80 } };
const TAIL = { stalk: [[0, .95, -.51], [0, .76, -.60], [0, .55, -.61], [0, .36, -.56], [0, .20, -.47]], crawl: [[0, .47, -.80], [0, .40, -.98], [0, .32, -1.12], [0, .28, -1.27], [0, .32, -1.42]], chase: [[0, .92, -.84], [0, 1.06, -.97], [0, 1.20, -1.10], [0, 1.30, -1.27], [0, 1.33, -1.46]] }, TL = [.170, .211, .210, .197, .180];

export class Gait {
  constructor(mon) { this.m = mon; this.kind = null; this.steps = []; this.pos = v(0, 0, 0); this.quat = new THREE.Quaternion(); this.inv = new THREE.Quaternion(); this.vel = v(0, 0, 0); this.w = 0; this.clear(); }
  clear() { this.s = {}; this.ph = 0; this.T = 0; this.still = 1; this.tilt = 0; this.tiltT = .6; this.trem = 0; this.tail = null; this.on = ''; }
  sp(n, to, dt, f, z) { const s = this.s[n] ??= new S1(to); return dt > 0 ? s.to(to, dt, f, z) : s.x; }          // a named spring
  kick(n, d) { const s = this.s[n]; if (s) s.v += d; }
  local(p) { return this.m.worldToLocal(p.clone()); } world(p) { return this.m.localToWorld(p.clone()); }
  floor(q) {                                       // height of what is under a point, in her frame: 0 everywhere but on stairs
    const g = this.m.ground; if (!g || !this.up) return 0; const h = g(q.x, q.z, this.pos.y + .75) - this.pos.y; return abs(h) < 1.1 ? h : 0;          // she reaches several steps ahead
  }
  N(n, C = this.C) { const [x, z] = C.N[n.slice(0, 2)], s = n[2] === 'L' ? 1 : -1; return v(x * s, 0, z); }
  enter(kind, cur) {                               // take over from another pose: what touches the ground stays there, what is in the air comes down
    this.clear(); this.kind = kind; const C = this.C = KIND[kind]; this.off = C.off(0); this.duty = C.duty(0); this.move = this.speed = 0; this.l = {};          /* never the old gait's timing: walking has no hands in it */ for (const n of C.limbs) {
      const N = this.N(n), q = cur?.p[n], up = q && q.y > .14, l = this.l[n] = { n, x: n[2] === 'L' ? 1 : -1, foot: n[0] === 'f', k: up ? 0 : 1, T: .20 + .10 * random(), age: 1, u: 0, th: new S1(0), w: new S1(1), nx: 0, nz: 0, c: N.clone(), s: 0 }; const p = q ? v(q.x, up ? q.y : 0, q.z) : N; l.h = up ? 0 : this.floor(this.world(p)); if (!up) p.y = l.h; l.p = this.world(p); l.a = l.p.clone(); l.b = null; l.d = v(l.foot ? .10 * l.x : .16 * l.x, 0, 1).normalize().applyQuaternion(this.quat);
    } this.age = 0; if (!cur) this.vel.set(0, 0, 0); this.w = cur ? this.w : 0;
  }
  // ---- measure, step, and build the pose ----
  pose(kind, dt, P, cur) {
    const m = this.m, p0 = v(0, 0, 0), q0 = new THREE.Quaternion(); m.updateWorldMatrix(true, false); m.matrixWorld.decompose(p0, q0, v(0, 0, 0)); const jump = this.kind && this.pos.distanceTo(p0), spin = this.kind ? this.quat.angleTo(q0) : 0, go = dt > .0015, tread = m.tread || 0;
    const fresh = this.kind !== kind || this.fresh || jump > max(.45, dt * 9) || spin > 1.25; if (fresh || go) { if (!fresh && go) { const d = p0.clone().sub(this.pos).applyQuaternion(this.inv.copy(q0).invert()).divideScalar(dt); d.y = 0; d.z += tread; const k = this.age < .05 ? 1 : 1 - exp(-dt * 16); this.vel.lerp(d, k); const dq = this.quat.clone().invert().multiply(q0); this.w += (2 * dq.y * sign(dq.w || 1) / dt - this.w) * (1 - exp(-dt * 10)); } this.pos.copy(p0); this.quat.copy(q0); }
    this.inv.copy(this.quat).invert(); this.up = v(0, 1, 0).applyQuaternion(this.quat).y > .98; if (fresh) { const c = this.fresh || jump > .45 ? null : cur; this.fresh = false; this.enter(kind, c); }
    if (go) { this.T += dt; this.age += dt; this.steps.length = 0; if (tread) { const f = v(0, 0, -tread * dt).applyQuaternion(this.quat); for (const n in this.l) { const l = this.l[n]; l.p.add(f); l.a.add(f); l.b?.add(f); } } this.step(dt); }
    const d = go ? dt : 0; this.twitch(d); kind === 'stalk' ? this.biped(P, d) : this.quad(P, d); this.rope(P, d); return P;
  }
  step(dt) {
    const C = this.C, V = this.vel, s = this.speed = V.length(), len = C.L(s), duty = this.duty = C.duty(s), f = min(3.4, s / len), off = this.off = C.off(s), move = s > .06; this.move = this.sp('move', move ? 1 : 0, dt, 1.6, 1); this.ph = frac(this.ph + f * dt); this.still = move ? 0 : this.still + dt; let air = 0; for (const n of C.limbs) if (this.l[n].k < 1) air++; const half = this.half = max(.10, duty * len / 2), vd = move ? V.clone().divideScalar(s) : v(0, 0, 0), fit = this.m.fit;
    for (const n of C.limbs) {
      const l = this.l[n], N = this.N(n), q = frac(this.ph - off[n] + 1 - duty), trig = l.q !== undefined && q < l.q - .5, t2 = n.slice(0, 2); l.q = q; l.age += dt; let c = this.local(l.p); const dx = c.x - N.x, dz = c.z - N.z, far = hypot(dx, dz);
      if (l.k >= 1 && ((move && trig && l.age > .06) || far > half + .17 || (!move && this.still > .12 && air === 0 && far > .17))) { l.k = 0; l.a.copy(l.p); l.b = null; l.T = move ? clamp((1 - duty) / max(f, .1), .11, .52) * (1 + rnd(.07)) : .36; l.nx = rnd(C.noise); l.nz = rnd(C.noise); l.d0 = l.d.clone(); air++; }
      if (l.k < 1) {
        l.k = min(1, l.k + dt / l.T); const rem = (1 - l.k) * l.T; if (l.k < .88 || !l.b) {
          const o = V.clone().multiplyScalar(rem).addScaledVector(vd, half * .94), t = v(N.x + l.nx, 0, N.z + l.nz), r = clamp(this.w * (rem + (move ? duty / max(f, .4) / 2 : 0)), -.7, .7); t.set(t.x * cos(r) + t.z * sin(r), 0, t.z * cos(r) - t.x * sin(r)); t.add(o); if (fit) { const lim = l.foot ? max(.13, fit[l.x > 0 ? 'l' : 'r'] - .10) : max(.15, fit[n[2]] - .17); t.x = min(t.x * l.x, lim) * l.x; } const w = this.world(t); l.h = this.floor(w); t.y = l.h; const b = this.world(t); l.b ? l.b.lerp(b, 1 - exp(-dt * 26)) : l.b = b;
        }
        if (l.k >= 1) { l.p.copy(l.b); l.age = 0; const hard = C.hit * (.6 + .4 * min(2, s)) * (1 + rnd(.25)), F = l.foot ? 'r' : 'f'; this.kick(F + 'y', -hard); this.kick(F + 'x', l.x * hard * .22); this.kick('hy', -hard * .18); this.on = n; this.steps.push({ n, p: l.p.clone(), v: hard }); }
      }
      // where it is now, how far through its hold or its swing, and how the wrist or heel is bent
      const u = l.u = l.k < 1 ? l.k : 0, peel = l.foot ? .62 : 1.0, dang = l.foot ? (C === KIND.chase ? 1.15 : .85) : (C === KIND.chase ? 1.75 : 1.35); let th; if (l.k < 1) {
        const e = ss(.05, .97, u) * .75 + .25 * u, h = C.lift[t2] * (n === 'foR' && C === KIND.stalk ? .55 : 1) * (.65 + .35 * min(1.4, hypot(l.b.x - l.a.x, l.b.z - l.a.z, l.b.y - l.a.y) / .6)) * sin(PI * u ** .72); c = this.local(l.a.clone().lerp(l.b, e)); if (l.k < 1 && c.y < 0 && !this.up) c.y = 0; if (this.up && this.m.ground) { const r = l.b.y - l.a.y; c.y += r * ((r > 0 ? ss(0, .55, u) : ss(.45, 1, u)) - e); } c.y += h; c.x += l.x * C.out[t2] * sin(PI * u); th = u < .22 ? L(peel, dang, ss(0, .22, u)) : L(dang, -.34, ss(.34, .86, u)); th = L(th, 0, ss(.93, 1, u)); const want = v((l.foot ? .10 : .16) * l.x + clamp(this.w * .12, -.4, .4), 0, 1).normalize().applyQuaternion(this.quat); l.d.lerpVectors(l.d0 ?? l.d, want, ss(.1, .8, u)).normalize(); l.s = 0;
      } else { c = this.local(l.p); if (!this.up || !this.m.ground) c.y = 0; l.s = clamp(-((c.x - N.x) * vd.x + (c.z - N.z) * vd.z) / half, -1.3, 1.3); th = peel * ss(.25, 1.05, l.s); }
      l.c.copy(c); l.th.to(th, dt, l.foot ? 7 : 8.5, .62); l.w.to(l.k < 1 ? 0 : 1, dt, 4.2, .62);
    }
  }
  twitch(dt) {                                     // her head does not sway: it holds still, then snaps to a new angle
    if (dt > 0 && (this.tiltT -= dt) < 0) { const k = this.kind, a = k === 'crawl' ? .62 : k === 'stalk' ? .42 : .16, old = this.tilt; this.tilt = random() < .3 ? 0 : rnd(a); if (abs(this.tilt - old) > .3) this.trem = 1; this.tiltT = .5 + random() * (k === 'chase' ? 1 : 2.4); } this.trem *= exp(-dt * 7); this.tz = this.sp('tilt', this.tilt, dt, 4.6, .46) + this.trem * sin(this.T * 58) * .07;
  }
  // ---- hands and feet ----
  foot(P, l, base, pole) {                         // heel up as she rolls off the toes, toes trailing in the air, flat again before it lands
    const p = P.p, q = l.n[2], d = l.d.clone().applyQuaternion(this.inv).setY(0).normalize(), a = base + l.th.x, c = l.c; p['fo' + q] = v(c.x, c.y + .030, c.z); const hk = p['hk' + q] = p['fo' + q].clone().addScaledVector(d, -.336 * cos(a)); hk.y += .336 * sin(a); p['kn' + q] = ik(p['hi' + q], hk, ...LEG, pole);
  }
  palm(P, l, pole) {
    const p = P.p, q = l.n[2], d = l.d.clone().applyQuaternion(this.inv).setY(0).normalize(), a = .30 + l.th.x, c = l.c, up = l.k < 1 ? sin(PI * min(1, l.u * 1.02)) : 0, ha = p['ha' + q] = v(c.x, c.y + .040, c.z).addScaledVector(d, -.02), wr = p['wr' + q] = ha.clone().addScaledVector(d, -.126 * cos(a)); wr.y += .126 * sin(a);
    const sh = p['sh' + q], r = wr.clone().sub(sh), over = r.length() - .955; if (over > 0) sh.addScaledVector(r.normalize(), min(.13, over * .8)); p['el' + q] = ik(sh, wr, ...ARM, pole);
    // spread and arched on the ground, digging in as the body is pulled past, hanging loose in the air, stretched just before it lands
    const grip = l.k < 1 ? 0 : ss(-1, .9, l.s), land = l.k < 1 ? ss(.55, .85, l.u) : 0, slap = l.k >= 1 ? exp(-l.age * 14) : 0, G = [-.24 - .10 * grip + .22 * slap, .46 + .20 * grip - .32 * slap, .40 + .14 * grip - .25 * slap], A = [.22 - .42 * land, .48 - .34 * land, .46 - .24 * land], k = clamp(up * 2.2); P['curl' + q] = G.map((x, i) => L(x, A[i], k)); P['flat' + q] = L(.97, .06 + .3 * land, k); P['low' + q] = this.up && this.m.ground ? min(l.h, c.y) : 0; P['spread' + q] = L(.24 + .07 * slap - .04 * grip, .10 + .20 * land, k);
  }
  // ---- on all fours ----
  quad(P, dt) {
    const C = this.C, l = this.l, p = P.p, t = this.T, mv = this.move ?? 0, fast = this.kind === 'chase', o = this.off ?? C.off(0), du = this.duty ?? .6, A = l.haL, B = l.haR, E = l.foL, F = l.foR, br = sin(t * (fast ? 7 : 1.7)) * (fast ? .006 : .009), nh = C.N.ha[1], nf = C.N.fo[1];
    const hz = (A.c.z + B.c.z) / 2 - nh, fz = (E.c.z + F.c.z) / 2 - nf, g = this.sp('g', clamp(fz - hz, -.75, .75) * mv, dt, 5, .75), gyF = this.sp('gyF', (A.h + B.h) / 2 || 0, dt, 2.4, .9), gyR = this.sp('gyR', (E.h + F.h) / 2 || 0, dt, 2.4, .9), mid = (a, b) => { let d = b - a; d -= Math.round(d); return a + d / 2 + du / 2; }, wave = a => -cos(2 * PI * (this.ph - a)), gal = fast ? ss(1.5, 2.7, this.speed ?? 0) : 0;
    const bend = clamp(this.w * .10, -.32, .32) * mv, lean = clamp(this.w * (this.speed ?? 0) * .012, -.10, .10), half = fast ? gal : 1;
    const F0 = this.m.fit, open = F0 ? clamp((min(F0.L, F0.R, F0.l, F0.r) - .34) / .40, .12, 1) : 1;                    // in a doorway there is no room to swing about
    // the shoulders and the hips each ride on their own two limbs
    const yF = this.sp('fy', C.yF + gyF + C.bob * mv * wave(mid(o.haL, o.haR)) * half + br, dt, fast ? 3.4 : 2.5, .38), yR = this.sp('ry', C.yR + gyR + C.bob * 1.2 * mv * wave(mid(o.foL, o.foR)) * half, dt, fast ? 3.4 : 2.5, .40), side = (a, b) => a.w.x - b.w.x, xF = this.sp('fx', (C.sway * side(A, B) + lean) * open, dt, 2.2, .55), xR = this.sp('rx', (C.sway * side(E, F) + lean * .6) * open, dt, 2.0, .55);
    const wF = this.sp('fw', clamp((A.c.z - B.c.z) * -C.yaw, -.5, .5) * open + bend, dt, 3.6, .6), wR = this.sp('rw', clamp((E.c.z - F.c.z) * -C.yaw * .9, -.38, .38) * open - bend * .5, dt, 3.2, .6), rF = this.sp('fr', C.roll * side(A, B), dt, 3, .5), rR = this.sp('rr', C.roll * .8 * side(E, F), dt, 3, .5);
    const R = v(xR, yR, C.zR + C.pull * fz * mv + .06 * g), H = v(xF, yF, C.zF + C.pull * hz * mv - .05 * g), fw = a => v(sin(a), 0, cos(a)), lt = (a, r) => v(cos(a), sin(r), -sin(a)).normalize(), fR = fw(wR), fF = fw(wF), lR = lt(wR, rR), lF = lt(wF, rF);
    p.s1 = R.clone().addScaledVector(fR, .065); p.s0 = R.clone().addScaledVector(fR, -.065); p.s0.y -= .045 + .16 * max(0, g) - .05 * min(0, g) * -1; p.s3 = H.clone(); { const d = p.s3.clone().sub(p.s1), n = d.length(), far = .69 - .05 * abs(g); if (n > far) { d.multiplyScalar((far - n) * .5 / n); p.s3.add(d); H.add(d); d.negate(); p.s1.add(d); p.s0.add(d); R.add(d); } } p.s2 = p.s1.clone().lerp(p.s3, .42); p.s2.y += C.arch + C.flex * g + br; p.s2.x += (wR - wF) * (fast ? .08 : .20);
    // the head keeps its own line through all this
    const hx = this.sp('hx', xF * .25 + bend * .45, dt, 1.8, .75), hy = this.sp('hy', C.head + (gyF * 1.25 - gyR * .25) + (fast ? .03 * -g : 0), dt, 1.7, .62), hh = this.sp('hz', C.zF + C.hz + C.pull * .55 * hz * mv + .04 * mv, dt, 2.6, .6); p.head = this.neck(p.s3, v(hx, hy, hh)); p.s4 = p.s3.clone().lerp(p.head, .70); p.s4.y += .018; p.s4.x += sin(wF) * .06;
    P.eul.set((fast ? 0 : -.16) + .10 * clamp((this.s.hy?.v ?? 0), -1, 1), 0, this.tz); P.jaw = C.jaw + (fast ? .14 * -wave(mid(o.haL, o.haR)) * mv : .07 * sin(t * 1.7)); 
    for (const [q, x] of SIDES) {
      const a = l['ha' + q], b = l['fo' + q], dz = clamp((a.c.z - nh) / .4, -1, 1); p['hi' + q] = R.clone().addScaledVector(lR, HW * x).addScaledVector(fR, -.02 + .05 * clamp((b.c.z - nf) / .4, -1, 1)); p['sh' + q] = H.clone().addScaledVector(lF, SW * x).addScaledVector(fF, .07 * dz); p['sh' + q].y += -.05 + C.scap * (a.w.x - .45);          // the blade of the arm that carries her stands up over her back
      const [pa, pl] = C.pole; this.palm(P, a, v(pa.x * x, pa.y, pa.z)); this.foot(P, b, C.ankle, v(pl.x * x, pl.y, pl.z));
    }
  }
  neck(s, h) { const d = h.clone().sub(s), l = d.length(), far = .42; return l > far ? h.addScaledVector(d, (far - l) * .85 / l) : h; }           // it is only so long
  // ---- upright ----
  biped(P, dt) {
    const l = this.l, p = P.p, t = this.T, mv = this.move ?? 0, s = min(this.speed ?? 0, 2), E = l.foL, F = l.foR, nz = this.C.N.fo[1], eL = E.c.z - nz, eR = F.c.z - nz, on = this.on === 'foL' ? 1 : this.on === 'foR' ? -1 : 0, br = sin(t * 1.35), gy = this.sp('gy', (E.h + F.h) / 2 || 0, dt, 2.2, .9), reach = (E.w.x * eL * eL + F.w.x * eR * eR) / max(.5, E.w.x + F.w.x), bend = clamp(this.w * .10, -.3, .3);
    // the weight goes over onto each foot as it lands, the hips sink into it, and the other hip drops
    const y = this.sp('ry', .995 - .022 * s + gy - .55 * reach + .02 * mv, dt, 2.3, .36), x = this.sp('rx', on * .075 * mv, dt, 1.35, .62), rr = this.sp('rr', on * .13 * mv, dt, 2.1, .5), wR = this.sp('rw', clamp((eL - eR) * -.42, -.36, .36), dt, 2.8, .6), wF = this.sp('fw', clamp((eL - eR) * .34, -.32, .32) + bend, dt, 1.7, .5), rF = this.sp('fr', -on * .085 * mv, dt, 1.5, .45);
    const cx = this.sp('cx', x * .30 + this.w * s * .012, dt, 1.3, .6), cy = this.sp('fy', y + .655 + br * .010, dt, 2.0, .42), cz = this.sp('cz', .135 + .045 * s, dt, 1.5, .6), fR = v(sin(wR), 0, cos(wR)), lR = v(cos(wR), sin(rr), -sin(wR)).normalize(), lF = v(cos(wF), sin(rF), -sin(wF)).normalize(), fF = v(sin(wF), 0, cos(wF));
    p.s1 = v(x, y + .115, -.285); p.s0 = p.s1.clone().addScaledVector(fR, -.08); p.s0.y -= .118; p.s3 = v(cx, cy, cz); { const d = p.s3.clone().sub(p.s1), l = d.length(); if (l > .69) p.s3.addScaledVector(d, (.69 - l) * .8 / l); } p.s2 = v(L(x, p.s3.x, .43) + (wR - wF) * .03, L(p.s1.y, p.s3.y, .44) + .030, L(-.285, cz, .30) - .035 - br * .006);
    const hx = this.sp('hx', cx * .2 + bend * .3, dt, 1.2, .8), hy = this.sp('hy', 1.755 - .035 * s + gy, dt, 1.1, .7), hz = this.sp('hz', cz + .425 + .02 * (abs(eL) + abs(eR)) * mv, dt, 1.8, .55); p.head = this.neck(p.s3, v(hx, hy + br * .004, hz)); p.s4 = p.s3.clone().lerp(p.head, .72); p.s4.y += .02; P.eul.set(.06, 0, this.tz); P.jaw = .50 + br * .06; P.curl = [.12, .30, .35];
    for (const [q, d] of SIDES) {
      const b = l['fo' + q]; p['hi' + q] = p.s1.clone().addScaledVector(lR, HW * d).add(v(0, -.10, .01)); this.foot(P, b, .93, v(.16 * d, 0, 1));
      // long arms, heavy, a little behind everything else: they swing against the legs because the shoulders drag them
      const sh = p['sh' + q] = p.s3.clone().addScaledVector(lF, SW * d); sh.y -= .10; const opp = d > 0 ? eR : eL, n = 'w' + q, sw = opp * .62 * mv, ax = this.sp(n + 'x', .315 * d + cx + .4 * (sh.x - SW * d - cx), dt, 1.15, .34), ay = this.sp(n + 'y', sh.y - .915 + .30 * sw * sw + br * .008, dt, 1.9, .5), az = this.sp(n + 'z', sh.z + .16 + sw, dt, 1.02, .30), wr = p['wr' + q] = v(ax, ay, az), vz = clamp(this.s[n + 'z'].v, -2, 2), vx = clamp(this.s[n + 'x'].v, -1, 1);
      p['ha' + q] = wr.clone().add(v(-.05 * vx, -.122, .045 - .055 * vz).setLength(.133)); p['el' + q] = ik(sh, wr, ...ARM, v(.35 * d, 0, -1)); const r = i => .10 * max(0, sin(t * 1.9 + d * 1.3 - i * .7)) ** 3; P['curl' + q] = [.10 + r(0) + .06 * vz, .28 + r(1) * 1.6, .34 + r(2) * 1.6]; P['flat' + q] = 0; P['spread' + q] = .10 + .05 * max(0, sin(t * .7 + d));
    }
  }
  // ---- the tail: a rope that wants to hold a shape, and hangs down wherever down is ----
  rope(P, dt) {
    const p = P.p, a = p.s0.clone().add(v(0, .010, -.02)), sh = TAIL[this.kind], t = this.T, ex = this.kind === 'chase' ? .10 : .07, rest = sh.map((q, i) => this.world(v(a.x + q[0] + sin(t * .9 - i * .55) * ex * (i + 1) / 3, q[1] + (this.kind === 'stalk' ? a.y - 1.0 : (a.y - (this.kind === 'chase' ? .80 : .43)) * .6), q[2]))), A = this.world(a); p.t0 = a;
    const T = this.tail ??= rest.map(q => ({ p: q.clone(), v: v(0, 0, 0) })); if (dt > 0) for (let j = 0, n = Math.ceil(dt / .012), h = dt / n; j < n; j++) {
      T.forEach((q, i) => { const w = [70, 46, 30, 20, 14][i]; q.v.addScaledVector(rest[i].clone().sub(q.p), w * h); q.v.y -= 4.2 * h; q.v.multiplyScalar(exp(-4.2 * h)); q.o = q.p.clone(); q.p.addScaledVector(q.v, h); }); for (let it = 0; it < 3; it++) { let c = A; T.forEach((q, i) => { const d = q.p.clone().sub(c), e = d.length() || 1; q.p.copy(c).addScaledVector(d, TL[i] / e); c = q.p; }); } for (const q of T) { const o = this.local(q.p); if (o.y < .045) { o.y = .045; q.p.copy(this.world(o)); } q.v.copy(q.p).sub(q.o).divideScalar(h).clampLength(0, 9); }
    } T.forEach((q, i) => (p['t' + (i + 1)] = this.local(q.p)));
  }
}
