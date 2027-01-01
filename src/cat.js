import * as THREE from 'three';
import { SegmentRig, v, clamp, ss, SIDES, ik, step } from './rig.js';
import { Gait, GAITS, ARM, LEG, SW, HW } from './gait.js';
/* Mittens: two sculpts (cat, monster) driven by one set of joints. Space: x = her left, y = up, z = forward, metres. */
const { sin, cos, PI, max, min, abs, exp } = Math, X = v(1, 0, 0);
export const COATS = {
  mittens: { p: -1 }, puti: { p: 0, a: [.47, .445, .40], w: [.54, .515, .475], eye: [.7, 1.1, 5] }, mingming: { p: 1, a: [.52, .20, .045], b: [.27, .075, .012], w: [.70, .58, .44], keep: .9, eye: [1.6, .95, .6] }, muning: { p: 1, a: [.20, .20, .20], b: [.040, .041, .046], w: [.62, .61, .60], keep: .75 },
  tagpi: { p: 2, a: [.50, .185, .040], b: [.012, .011, .011], w: [.70, .67, .62], eye: [1.5, .9, .5] }, batik: { p: 1, a: [.17, .105, .055], b: [.024, .015, .009], w: [.36, .27, .18], keep: .5, eye: [1.4, 1, .6] }, uling: { p: 0, a: [.0075, .0075, .0085], w: [.0075, .0075, .0085], eye: [2.2, 1.25, .5] } };
export const ACTIONS = { idle: 0, walk: 0, sit: 0, eat: 0, stand: 1, stalk: 1, chase: 1, peek: 1, scream: 1, crawl: 1, hang: 1, peeklow: 1, sniff: 1, stun: 1, die: 1, feed: 1 };
const blank = () => ({ p: {}, eul: v(0, 0, 0), look: 1, jaw: 0, hs: 1, thick: 1, armT: 1, legT: 1, handT: 1, footT: 1, tailT: 1, flat: 0, curl: [.12, .30, .35], spread: .10, latL: v(1, 0, 0), latR: v(1, 0, 0) });
const SCAL = ['look', 'jaw', 'hs', 'thick', 'armT', 'legT', 'handT', 'footT', 'tailT', 'spread', 'flat'];
const tail = (P, pts) => pts.forEach((q, i) => (P.p['t' + i] = q));

function catPose(act, t) {
  const P = blank(), p = P.p, breathe = sin(t * 1.9) * .0022, walk = act === 'walk' ? 1 : 0, c = t * 1.25, w = c * 2 * PI, bob = walk * sin(w * 2) * .004;
  p.s0 = v(0, .240 + bob, -.185); p.s1 = v(0, .236 + bob, -.085); p.s2 = v(walk * sin(w) * .006, .236 + breathe - bob, .020);
  p.s3 = v(0, .246 + breathe - bob, .125); p.s4 = v(0, .312 - bob * .5, .186); p.head = v(0, .334 - bob * .5, .212); P.hs = 1.10;
  const sw = act === 'idle' ? sin(t * .9) : sin(t * 1.6);
  tail(P, [v(0,.252+bob,-.195), v(sw*.010,.272+bob,-.256), v(sw*.030,.290,-.325), v(sw*.055,.322,-.386), v(sw*.075,.372,-.430), v(sw*.065,.430,-.446)]);
  P.look = .8; P.eul.set(0, 0, sin(t * .5) * .05); const sit = act === 'sit';
  if (act === 'eat') { const lap = sin(t * 11); p.s2.y -= .010; p.s3.set(0, .196, .128); p.s4.set(0, .140, .206); p.head.set(0, .112 + lap * .0035, .236); P.eul.set(.62 + lap * .035, 0, sin(t * 1.1) * .06); P.look = 0; }
  if (sit) {
    p.s0.set(0, .072, -.105); p.s1.set(0, .100, -.040); p.s2.set(0, .176 + breathe, .012); p.s3.set(0, .262 + breathe, .052); p.s4.set(0, .340, .108); p.head.set(0, .362, .132); P.look = 1;
    tail(P, [v(0,.060,-.115), v(.045,.030,-.160), v(.100,.018,-.130), v(.125,.016,-.065), v(.115,.017,-.002), v(.082,.024+max(0,sin(t*2.2))*.012,.050)]);
  }
  for (const [s, x] of SIDES) {
    const f = step(c + (s === 'L' ? 0 : .5), .075, .026, .65), b = step(c + (s === 'L' ? .75 : .25), .075, .026, .65), fz = .128 + f[0] * walk, fy = f[1] * walk, bz = -.140 + b[0] * walk, by = b[1] * walk;
    const sh = p['sh' + s] = v(.040 * x, p.s3.y - .038, p.s3.z - .020); p['ha' + s] = v(.044 * x, .016 + fy, fz); const wr = p['wr' + s] = v(.044 * x, .046 + fy * 1.5, fz - .030 - fy * .5); p['el' + s] = ik(sh, wr, .080, .093, v(.15 * x, 0, -1));
    const hip = p['hi' + s] = v(.038 * x, p.s1.y - .021, p.s1.z - .055); p['fo' + s] = v(.048 * x, .016 + by, bz); const hk = v(.048 * x, .068 + by * 1.3, bz - .040 - by * .6);
    if (sit) { hip.set(.040 * x, .092, -.070); p['fo' + s].set(.066 * x, .015, .030); hk.set(.062 * x, .024, -.046); }
    p['hk' + s] = hk; p['kn' + s] = ik(hip, hk, .093, .111, v((sit ? .7 : .25) * x, sit ? .6 : 0, 1));
  }
  return P;
}

const bulk = P => Object.assign(P, { hs: 2.6, thick: 2.1, armT: 1.75, legT: 1.9, handT: 1.7, footT: 1.9, tailT: 1.6 });
function monPose(act, t) {
  const P = blank(), p = P.p; bulk(P);              // walking, crawling and galloping are in gait.js
  if (act === 'hang') return crawlPose(P, t, true); if (act === 'peeklow') return lowPeek(P, t); if (act === 'sniff') return sniffPose(P, t); if (act === 'stun') return stunPose(P, t); if (act === 'feed') return feedPose(P, t); if (act === 'die') return diePose(P, t);
  const b = sin(t * 1.25), tw = exp(-((t * .55) % 1) * 9) * sin(t * 38) * .5, stalk = act === 'stalk' ? 1 : 0, c = t * .60, w = c * 2 * PI, sway = stalk * sin(w) * .040 + sin(t * .6) * .010, scream = act === 'scream', peek = act === 'peek';
  const bob = stalk * -abs(cos(w)) * .035 - (peek ? .27 : 0), hv = b * .010;                  // hv: slow heaving breath
  p.s0 = v(sway, 1.02 + bob, -.34); p.s1 = v(sway, 1.14 + bob, -.26); p.s2 = v(sway * .7, 1.42 + bob + hv * .4, -.17 - hv * .5); p.s3 = v(sway * .3, 1.76 + bob + hv, .08); p.s4 = v(0, 1.84 + bob * .6 + hv, .36); p.head = v(0, 1.86 + bob * .5 + hv, .46);
  P.jaw = .62 + b * .06; P.eul.set(.10, 0, .16 * sin(t * .4) + tw * .22);
  if (scream) { const r = () => (Math.random() - .5) * .018; p.s3.z += .05; p.s3.y += .02; p.s4.set(r(), 1.90, .42); p.head.set(r(), 1.93 + r(), .53 + r()); P.jaw = 1; P.eul.set(-.10 + r() * 3, 0, r() * 7); P.curl = [-.10, .25, .45]; P.spread = .26; }
  if (peek) { const k = .03 * sin(t * .5); p.s2.x -= .03; p.s4.x = .42 + k; p.s4.z = .40; p.head.set(.56 + k, p.s4.y + .02, .50); P.eul.set(.06, 0, -.42 + tw * .2); P.jaw = .40 + b * .08; }
  const T = t * .8; tail(P, [v(sway,1.03+bob,-.36), v(sway+sin(T)*.02,.95+bob*.6,-.51), v(sin(T-.4)*.05,.76,-.60), v(sin(T-.8)*.09,.55,-.61), v(sin(T-1.2)*.13,.36,-.56), v(sin(T-1.7)*.17,.20,-.47)]);
  for (const [s, x] of SIDES) {
    const [fz, fy] = step(c + (s === 'L' ? 0 : .5), .60 * stalk, .12, .62), z = fz, y = fy * stalk, hip = p['hi' + s] = v(HW * x + sway, 1.04 + bob, -.27);
    p['fo' + s] = v(.185 * x, .030 + y * .8, -.02 + z); const hk = p['hk' + s] = v(.175 * x, .300 + y * 1.3, -.22 + z - y * .4); p['kn' + s] = ik(hip, hk, ...LEG, v(.12 * x, 0, 1));
    const sh = p['sh' + s] = v(SW * x + p.s3.x, p.s3.y - .10, p.s3.z + .010), swing = stalk * sin(w + (s === 'L' ? PI : 0)) * .15, il = sin(t * .9 + x) * .014;
    let wr = v(.33 * x + sway, .70 + bob * .6 + il, .24 + swing), ha = wr.clone().add(v(0, -.122, .050)), pole = v(.35 * x, 0, -1);
    if (scream) { wr = v(.60 * x, 1.56 + sin(t * 31 + x) * .010, .52); ha = wr.clone().add(v(.035 * x, .080, .100)); pole = v(.7 * x, -1, -.2); }
    if (peek && s === 'L') { wr = v(.440, 1.24, .505); ha = wr.clone().add(v(.012, .030, .125)); pole = v(-.4, -1, -.6); const tap = max(0, sin(t * 5)) * .10; P.latL.set(0, -1, .15); P.curl = [.02 - tap, .10 + tap, .16]; P.spread = .20; }
    
    p['wr' + s] = wr; p['ha' + s] = ha; p['el' + s] = ik(sh, wr, ...ARM, pole);
  }
  return P;
}
// ---- more ways to be somewhere she should not be ----
function crawlPose(P, t, hang) {                 // belly to the surface, elbows above her back; the surface may be floor, wall or ceiling
  const p = P.p, u = t * 1.15, c = u + .085 * sin(u * 4 * PI), w = c * 2 * PI, b = sin(w * 2) * .018, yaw = sin(w) * .055, st = hang ? 0 : 1; P.curl = [-.04, .16, .20]; P.spread = .27; P.flat = .9; P.jaw = .34 + .10 * sin(t * 1.7);
  p.s0 = v(-yaw, .50 + b, -.60); p.s1 = v(-yaw * .6, .56 + b, -.50); p.s2 = v(yaw * .4, .60, -.24); p.s3 = v(yaw, .52 - b, .10); p.s4 = v(yaw * .5, .48 - b * .5, .38); p.head = v(0, .47 + b * .3, .49); const tw = exp(-((t * .7) % 1) * 11) * sin(t * 40); P.eul.set(-.18, 0, .30 * sin(t * .8) + tw * .25);
  if (hang) { const k = ss(0, .55, t), s = sin(t * 1.3) * .03; p.s2.y += .06 * k; p.s3.set(s * .5, .52 + .22 * k, .10 + .04 * k); p.s4.set(s, .48 + .55 * k, .38 - .10 * k); p.head.set(s * 1.4, .47 + .74 * k, .49 - .14 * k); P.jaw = .3 + .6 * k; P.eul.set(.05, 0, s * 4 + tw * .3); }
  tail(P, [v(-yaw, .51 + b, -.62), v(-yaw, .52, -.78), v(sin(w) * .08, .44, -.94), v(sin(w - .7) * .16, .36, -1.08), v(sin(w - 1.3) * .24, .34, -1.22), v(sin(w - 1.9) * .32, .38, -1.36)]);
  for (const [s, x] of SIDES) {
    const [az, ay] = step(c + (s === 'L' ? 0 : .5), .46 * st, .13, .60), [lz, ly] = step(c + (s === 'L' ? .5 : 0), .42 * st, .11, .60), reach = hang && s === 'R' ? ss(.35, 1, t) : 0, sh = p['sh' + s] = v(SW * x + yaw, p.s3.y - .04, .10), wr = p['wr' + s] = v(.56 * x, .070 + ay * st, .44 + az); if (reach) wr.lerp(v(-.30, 1.02, .62), reach);
    p['ha' + s] = wr.clone().add(v(.045 * x, -.045 + ay * .1 + reach * .13, .115)); p['el' + s] = ik(sh, wr, ...ARM, v(1.0 * x, 1.5, -.25)); const hip = p['hi' + s] = v(HW * x - yaw, .50 + b, -.52), hk = p['hk' + s] = v(.46 * x, .200 + ly * st, -.74 + lz);
    p['fo' + s] = v(.50 * x, .028 + ly * .7 * st, -.56 + lz); p['kn' + s] = ik(hip, hk, ...LEG, v(1.0 * x, 1.6, .3));
  }
  return P;
}
function lowPeek(P, t) {                          // round the edge of a door, chin almost on the boards
  crawlPose(P, 0); const p = P.p, k = ss(0, .5, t) * (1 + .05 * sin(t * .8)), tw = exp(-((t * .6) % 1) * 9) * sin(t * 38); p.s4.set(.42 * k, .41, .42); p.head.set(.57 * k, .35 + .01 * sin(t * 2), .52); P.eul.set(.02, 0, -.95 * k + tw * .2); P.jaw = .25 + .55 * ss(1.0, 2.2, t); p.hkL = v(.24, .20, -.70); p.foL = v(.25, .028, -.52); p.knL = ik(p.hiL, p.hkL, ...LEG, v(.1, 1.6, .3));
  const wr = p.wrL = v(.43, .62, .505); p.haL = wr.clone().add(v(.012, .035, .125)); p.elL = ik(p.shL, wr, ...ARM, v(-.3, 1, -.6)); P.latL.set(0, -1, .15); P.flat = 0; P.curl = [.02 - max(0, sin(t * 5)) * .1, .10, .16]; return P;
}
function sniffPose(P, t) {                        // bent right over, listening at a cupboard door
  const p = P.p, s = sin(t * .9) * .16, n = max(0, sin(t * 9)) * .025 * (sin(t * 1.3) > -.2 ? 1 : 0), b = sin(t * 1.4) * .01; p.s0 = v(0, 1.00, -.42); p.s1 = v(0, 1.13, -.36); p.s2 = v(s * .2, 1.38 + b, -.20); p.s3 = v(s * .5, 1.46 + b, .14); p.s4 = v(s * .8, 1.36 + n * .5, .44); p.head = v(s, 1.30 + n, .56); P.eul.set(.18, s * .8, .55 * sin(t * .7)); P.jaw = .22 + .12 * sin(t * 2);
  tail(P, [v(0,1.0,-.44), v(.02,.90,-.58), v(sin(t)*.05,.72,-.66), v(sin(t-.4)*.09,.52,-.68), v(sin(t-.8)*.13,.34,-.62), v(sin(t-1.2)*.17,.18,-.52)]);
  for (const [q, x] of SIDES) { const hip = p['hi' + q] = v(HW * x, 1.02, -.36); p['fo' + q] = v(.21 * x, .030, x > 0 ? .02 : -.16); const hk = p['hk' + q] = v(.20 * x, .30, (x > 0 ? .02 : -.16) - .20); p['kn' + q] = ik(hip, hk, ...LEG, v(.12 * x, 0, 1)); const sh = p['sh' + q] = v(SW * x + p.s3.x, 1.38 + b, .12), wr = p['wr' + q] = x > 0 ? v(.40, 1.55 + .05 * sin(t * 1.1), .60) : v(-.34, .92 + .03 * sin(t * 1.7), .58); p['ha' + q] = wr.clone().add(v(0, .06, .115)); p['el' + q] = ik(sh, wr, ...ARM, v(.8 * x, -.8, -.3)); }
  P.curl = [.05 + .08 * sin(t * 3), .2, .25]; P.spread = .2; return P;
}
function stunPose(P, t) {                         // shot: down on one knee, hands over her face, shaking
  const p = P.p, k = ss(0, .22, t), j = () => (Math.random() - .5) * .022, r = sin(t * 3) * .05, d = .44 * k; P.jaw = .8 + .2 * sin(t * 23); p.s0 = v(r, 1.02 - d, -.30); p.s1 = v(r, 1.14 - d, -.24); p.s2 = v(r * 1.4, 1.40 - d, -.10); p.s3 = v(r * 2 + j(), 1.60 - d, .14 - .10 * k); p.s4 = v(r * 2 + j(), 1.62 - d, .34); p.head = v(r * 2.2 + j(), 1.58 - d + j(), .42); P.eul.set(.35 + j() * 3, .5 * sin(t * 5), .3 * sin(t * 7) + j() * 8);
  tail(P, [v(r,1.0-d,-.34), v(r,.80-d,-.50), v(sin(t*4)*.12,.30,-.66), v(sin(t*4-.5)*.2,.10,-.80), v(sin(t*4-1)*.28,.06,-.92), v(sin(t*4-1.5)*.34,.05,-1.02)]);
  for (const [s, x] of SIDES) { const hip = p['hi' + s] = v(HW * x + r, 1.04 - d, -.27), L = s === 'L'; p['fo' + s] = v(.19 * x, .030, L ? .22 : -.42); const hk = p['hk' + s] = v(.18 * x, L ? .30 : .16, L ? .02 : -.60); p['kn' + s] = ik(hip, hk, ...LEG, v(.3 * x, L ? .5 : -.8, 1)); const sh = p['sh' + s] = v(SW * x + p.s3.x, p.s3.y - .10, p.s3.z), wr = p['wr' + s] = v(p.head.x + .15 * x + j(), p.head.y - .10, p.head.z + .06); p['ha' + s] = wr.clone().add(v(-.05 * x, .115, .02)); p['el' + s] = ik(sh, wr, ...ARM, v(x, -.6, .2)); }
  P.curl = [.4, .6, .5]; P.spread = .16; return P;
}
function feedPose(P, t) {                         // on her hands and knees over something on the floor, tearing at it, throwing her head back to swallow
  crawlPose(P, 0); const p = P.p, c = t % 2.5, up = ss(1.75, 2.0, c) * (1 - ss(2.25, 2.5, c)), eat = 1 - up, r = sin(t * 15) * .016 * eat, yank = Math.pow(max(0, sin(t * 4.6)), 6) * eat, b = sin(t * 2.2) * .008; P.flat = .2; P.jaw = .30 + .34 * max(0, sin(t * 11)) * eat + .35 * up;
  p.s0.y = .56 + b; p.s1.y = .64 + b; p.s2.set(r * .5, .74 + b, -.20); p.s3.set(r, .62 + b + .06 * up, .14); p.s4.set(r * 1.4 + .05 * sin(t * 1.3), .36 + .20 * up + .05 * yank, .42 - .03 * up - .04 * yank); p.head.set(r * 1.8 + .07 * sin(t * 1.3), .170 + .40 * up + .085 * yank, .60 - .03 * up - .04 * yank); P.eul.set(.78 - 1.35 * up - .18 * yank, .25 * sin(t * 1.3), .30 * sin(t * 2.1) * eat + r * 9);
  tail(P, [v(0,.57,-.62), v(.02,.66,-.76), v(sin(t*1.7)*.07,.78,-.86), v(sin(t*1.7-.6)*.15,.86,-.90), v(sin(t*1.7-1.1)*.24,.84,-.94), v(sin(t*1.7-1.7)*.32,.74,-.98)]);
  for (const [s, x] of SIDES) { const sh = p['sh' + s] = v(SW * x + r, p.s3.y - .05, .13), wr = p['wr' + s] = v(.235 * x, .085, .585 + .02 * x + .03 * yank); p['ha' + s] = wr.clone().add(v(-.055 * x, -.050, .100)); p['el' + s] = ik(sh, wr, ...ARM, v(1.0 * x, 1.1, -.35)); const hip = p['hi' + s] = v(HW * x, .56 + b, -.53), hk = p['hk' + s]; p['kn' + s] = ik(hip, hk, ...LEG, v(1.0 * x, 1.2, .5)); }
  P.curl = [.10, .30, .42]; P.spread = .22; return P;
}
function diePose(P, t) {                          // the end of her: she screams, folds, and does not get up
  if (t < 1.5) { const Q = monPose('scream', t); Q.p.head.x += sin(t * 60) * .03; return Q; }
  const k = ss(1.5, 2.3, t), f = ss(2.2, 2.9, t), A = stunPose(blank(), t), B = P, tw = exp(-max(0, t - 3)) * sin(t * 30) * .03; Object.assign(A, { hs: P.hs, thick: P.thick, armT: P.armT, legT: P.legT, handT: P.handT, footT: P.footT, tailT: P.tailT }); B.jaw = .9 - .3 * f; B.eul.set(.1, 1.2, .3); B.curl = [.5, .8, .7]; const p = B.p;
  Object.assign(p, { s0: v(.02, .20, -.30), s1: v(.04, .21, -.18), s2: v(.08, .20, .10), s3: v(.05, .19, .42), s4: v(-.04, .16, .68), head: v(-.09 + tw, .135, .80) }); tail(B, [v(.02,.18,-.32), v(0,.10,-.48), v(-.08,.05,-.62), v(-.2,.04,-.72), v(-.33,.04,-.76), v(-.45,.04,-.72)]);
  for (const [s, x] of SIDES) { const sh = p['sh' + s] = v(SW * x + .04, .18, .38), wr = p['wr' + s] = v(x > 0 ? .62 : -.50, .06, x > 0 ? .78 : .22 + tw); p['ha' + s] = wr.clone().add(v(.06 * x, -.02, .10)); p['el' + s] = ik(sh, wr, ...ARM, v(x, .6, -.2)); const hip = p['hi' + s] = v(HW * x + .02, .19, -.26), hk = p['hk' + s] = v(x > 0 ? .42 : -.30, .08, x > 0 ? -.72 : -.98); p['fo' + s] = hk.clone().add(v(.06 * x, -.04, -.12)); p['kn' + s] = ik(hip, hk, ...LEG, v(x, .5, .2)); }
  return k < 1 ? mixPose(monPose('scream', t), A, k) : mixPose(A, B, f);
}
function flip(P) {                                // the same pose, other-handed
  const o = {}; for (const n in P.p) { const q = P.p[n], m = /[LR]$/.test(n) ? n.slice(0, -1) + (n.endsWith('L') ? 'R' : 'L') : n; o[m] = v(-q.x, q.y, q.z); } P.p = o; P.eul.y *= -1; P.eul.z *= -1; const a = P.latL, b = P.latR; P.latL = v(b.x, -b.y, -b.z); P.latR = v(a.x, -a.y, -a.z); return P;
}
function mixPose(a, b, k) {
  const L = (x, y) => x + (y - x) * k, o = { p: {}, eul: a.eul.clone().lerp(b.eul, k), latL: a.latL.clone().lerp(b.latL, k), latR: a.latR.clone().lerp(b.latR, k), curl: a.curl.map((c, i) => L(c, b.curl[i])) };
  for (const n in b.p) o.p[n] = a.p[n].clone().lerp(b.p[n], k); for (const n of SCAL) o[n] = L(a[n], b[n]);
  for (const q of ['L', 'R']) if (a['curl' + q] || b['curl' + q]) { const A = a['curl' + q] ?? a.curl, B = b['curl' + q] ?? b.curl; o['curl' + q] = A.map((c, i) => L(c, B[i])); for (const n of ['flat', 'spread']) o[n + q] = L(a[n + q] ?? a[n], b[n + q] ?? b[n]); } return o;
}

export class Mittens extends THREE.Group {
  static async load(base = './models/') { const [c, m] = await Promise.all([SegmentRig.load(base, 'mittens'), SegmentRig.load(base, 'monster')]); return new Mittens(c, m); }
  // six coats and the original; c: main, b: stripe or patch, w: what the white parts become, keep: how much of the white bib and socks stay
  dress(name) { const C = COATS[name], u = this.cat.uni; this.coat = name; u.uPat.value = C.p; if (C.a) u.uCa.value.setRGB(...C.a); if (C.b) u.uCb.value.setRGB(...C.b); if (C.w) u.uCw.value.setRGB(...C.w); u.uKeep.value = C.keep ?? 1; this.eyeU.uIris.value.setRGB(...(C.eye ?? [1, 1, 1])); return this; }
  constructor(c, m) {
    super(); this.action = 'idle'; this.face = 0; this.grow = 0; this.t = 0; this.rate = 1; this.lookAt = null; this._look = new THREE.Quaternion(); this.gore = .8;
    this.reach = { L: null, R: null }; this.headTo = null; this.jaw = null; this.body = v(0, 0, 0); this.headEul = v(0, 0, 0); this.crouch = 0; this.twitch = 1;         // scene overrides, world space
    this.side = 1; this.rage = 0; this.tread = 0; this.ground = null; this.gait = new Gait(this);         // tread: ground sliding back under her (m/s); ground(x, z, y): height of the floor, for stairs
    this.cat = new SegmentRig(this, ...c, { shells: m ? 14 : 9, uni: {} }); this.solo = !m; if (m) this._monster(m);
    this._eyes(); this._whiskers(); this.cur = this._pose('idle', 0); this.from = this.cur; this.bl = 1; this.blDur = .4; this.update(0);
  }
  _monster(m) {
    const hard = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .30 }), hair = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .78, side: THREE.DoubleSide }); this.hairNear = { value: 0 }; hair.onBeforeCompile = q => { q.uniforms.uNear = this.hairNear; q.fragmentShader = q.fragmentShader.replace('void main() {', 'uniform float uNear;\nvoid main() {\n if (length(vViewPosition) < uNear) discard;'); };
    this.cut = [new THREE.Plane(v(0, 0, 1), 1e6), new THREE.Plane(v(0, 0, 1), 1e6)];   // what lies behind both of these is not drawn: see wall()
    this.mon = new SegmentRig(this, ...m, { shells: 12, clip: this.cut, unclipped: ['Fingers'], uni: { uLen: .044, uDroop: .75, uMange: .35, uDensity: 270, uS: .42, uBump: .0034, uGore: 1 }, plain: { Mane: hair }, shellsFor: { Fingers: 4 } });
    
  }
  _pose(a, t) { const P = ACTIONS[a] ? monPose(a, t) : catPose(a, t); return this.side < 0 && ACTIONS[a] ? flip(P) : P; }
  _eyes() {
    const { eye, eyeR } = this.mon?.rig ?? {}, { eyeN, eyeNR } = this.cat.rig; this.eyeU = { uGlow: { value: 1 }, uPupil: { value: .35 }, uIris: { value: new THREE.Color(1, 1, 1) } };
    const em = new THREE.ShaderMaterial({ uniforms: this.eyeU, vertexShader: `varying vec3 vL; varying vec3 vN, vV; void main(){ vL=normalize(position); vec4 q=modelViewMatrix*vec4(position,1.); vN=normalize(normalMatrix*normal); vV=normalize(-q.xyz); gl_Position=projectionMatrix*q; }`,
      fragmentShader: `uniform float uGlow,uPupil; uniform vec3 uIris; varying vec3 vL,vN,vV; void main(){ float r=length(vL.xy); float a=atan(vL.y,vL.x); float fib=.75+.25*sin(a*46.+sin(a*13.)*2.);
        vec3 c=mix(vec3(.62,.66,.10),vec3(.20,.38,.06),smoothstep(.25,.80,r))*fib*uIris; c*=smoothstep(.93,.72,r); float pu=length(vec2(vL.x/mix(.10,.62,uPupil), vL.y/.66)); float in_=smoothstep(1.08,.94,pu); c=mix(c,vec3(.004),in_);
        float back=pow(clamp(dot(vN,vV),0.,1.),2.5); c*=.10+.5*uGlow*back; c+=vec3(.75,1.,.35)*in_*back*max(0.,uGlow-.3)*1.1; vec3 h=normalize(vV+vec3(.1,.35,.1)); c+=pow(clamp(dot(vN,h),0.,1.),260.)*.9; gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
      }` });
    this.eyesN = new THREE.Group(); this.eyesM = new THREE.Group(); this.pinMat = new THREE.MeshBasicMaterial({ color: 0xffffff }); const bead = this.bead = new THREE.MeshStandardMaterial({ color: 0x0a0404, roughness: .06 });
    for (const x of [1, -1]) {
      const e = new THREE.Mesh(new THREE.SphereGeometry(eyeNR, 28, 20), em); e.position.set(eyeN[0] * x, eyeN[1], eyeN[2]); e.rotation.y = .20 * x; this.eyesN.add(e);
      if (!this.mon) continue; const b = new THREE.Mesh(new THREE.SphereGeometry(eyeR, 24, 16), bead); b.position.set(eye[0] * x, eye[1], eye[2]); this.eyesM.add(b);
      const p = new THREE.Mesh(new THREE.SphereGeometry(.0030, 10, 8), this.pinMat); p.position.set((eye[0] + .0062) * x, eye[1] + .001, eye[2] + eyeR * .86); this.eyesM.add(p);
    }
    if (this.mon) {                                // the red glare when she is enraged
      const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.12, 'rgba(255,255,255,.75)'); g.addColorStop(.35, 'rgba(255,255,255,.18)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64);
      this.glare = new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), color: 0x000000, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false, sizeAttenuation: true }); this.glares = [1, -1].map(x => { const q = new THREE.Sprite(this.glare); q.position.set((eye[0] + .012) * x, eye[1] + .001, eye[2] + eyeR * 1.5); q.scale.setScalar(.115); this.eyesM.add(q); return q; });
    }
    this.cat.bones.head.add(this.eyesN); this.mon?.bones.head.add(this.eyesM);
  }
  _whiskers() {
    const g = this.whN = new THREE.Group(), mat = new THREE.MeshStandardMaterial({ color: 0xd8d2c6, roughness: .5 });
    for (const x of [1, -1]) for (let i = 0; i < 7; i++) {
      const k = i / 6 - .5, L = .062 * (.75 + .25 * cos(k * 4)) * (1 + .1 * sin(i * 7.3 + x)), a = v((.017 + .004 * (i % 2)) * x, -.0130 - k * .008, .0500 - (i % 3) * .003), c = new THREE.QuadraticBezierCurve3(a, a.clone().add(v(L * .55 * x, -k * L * .35 + .006, .004)), a.clone().add(v(L * x, -k * L * .8 - .010, -L * .22)));
      const tg = new THREE.TubeGeometry(c, 10, .00032, 4), pos = tg.attributes.position; for (let j = 0; j <= 10; j++) { const q = c.getPoint(j / 10); for (let n = 0; n < 5; n++) { const id = j * 5 + n, s = 1 - j / 10.5; pos.setXYZ(id, q.x + (pos.getX(id) - q.x) * s, q.y + (pos.getY(id) - q.y) * s, q.z + (pos.getZ(id) - q.z) * s); } } g.add(new THREE.Mesh(tg, mat));
    }
    this.cat.bones.head.add(g);
  }
  get monstrous() { return ACTIONS[this.action]; }
  play(a, dur) { if (a === this.action) return; const turn = ACTIONS[a] !== ACTIONS[this.action]; this.from = this.cur; this.bl = 0; this.blDur = dur ?? (turn ? 1.5 : .45); this.action = a; this.t = 0; this.tread = 0; }
  snap(a, t = 0) { this.action = a; this.t = t; this.bl = 1; this.grow = this.face = ACTIONS[a]; this._look.identity(); this.tread = 0; this.gait.fresh = true; }
  wall(C, n, j, T) {                              // standing behind a wall: C is on its middle, n points out of its front, j along it to the opening. Call with nothing to forget it
    const [a, b] = this.cut ?? []; if (!a) return; if (!C) { a.constant = b.constant = 1e6; return; } a.setFromNormalAndCoplanarPoint(n.clone().negate(), C.clone().addScaledVector(n, -T)); b.setFromNormalAndCoplanarPoint(j, C.clone().addScaledVector(j, -.004));
  }
  mouth(out) { return this.mon.point('head', v(0, 1.86 - .185, .46 + .150), out); }                       // world point between the jaws
  hand(s, out) { return this.localToWorld((out || v(0, 0, 0)).copy(this.cur.p['ha' + s])); }
  update(dt) {
    this.t += dt * this.rate; this.bl = min(1, this.bl + dt / this.blDur); const tgt = this.monstrous, live = GAITS.has(this.action) && this.mon ? this.gait.pose(this.action, dt, bulk(blank()), this.cur) : this._pose(this.action, this.t), k = ss(0, 1, this.bl), st = dt / 1.5;
    this.grow += clamp(tgt - this.grow, -st, st); this.face = ss(.38, .58, this.grow); const P = this.cur = this.bl < 1 ? mixPose(this.from, live, k) : live, p = P.p, g = this.grow, on = this.face > .5;
    if (!GAITS.has(this.action)) this.gait.kind = null; if (g > .01 && g < .99) { const j = sin(this.t * 90) * .012 * g; p.head.x += j; p.s3.x -= j; }
    this.updateWorldMatrix(true, false); let lean = 0; const inv = this.getWorldQuaternion(new THREE.Quaternion()).invert(), PC = { L: P.curlL ?? P.curl, R: P.curlR ?? P.curl }, chestQ = new THREE.Quaternion(), midQ = new THREE.Quaternion();
    if (this.crouch) { const c = this.crouch; for (const n of ['s0', 's1', 's2', 's3', 's4', 'head', 'shL', 'shR', 'hiL', 'hiR', 't0', 't1']) p[n].y -= c; for (const [s, x] of SIDES) { p['kn' + s] = ik(p['hi' + s], p['hk' + s], ...LEG, v(.12 * x, 0, 1)); } }
    if (this.body.lengthSq() > 1e-6 && on) {      // bend and twist from the waist; hips stay planted
      const e = this.body, o = p.s1.clone(); chestQ.setFromEuler(new THREE.Euler(e.x, e.y, e.z, 'YXZ')); midQ.slerp(chestQ, .5); const turn = (n, q) => p[n].sub(o).applyQuaternion(q).add(o);
      turn('s2', midQ); for (const n of ['s3', 's4', 'head', 'shL', 'shR']) turn(n, chestQ); for (const [s, x] of SIDES) { for (const n of ['wr', 'ha']) turn(n + s, chestQ); p['el' + s] = ik(p['sh' + s], p['wr' + s], ...ARM, v(.35 * x, 0, -1).applyQuaternion(chestQ)); }
    }
    if (this.headTo?.k > 0) { const h = this.worldToLocal(this.headTo.p.clone()), d = h.sub(p.head).multiplyScalar(this.headTo.k); p.head.add(d); p.s4.addScaledVector(d, .8); p.s3.addScaledVector(d, .35); p.s2.addScaledVector(d, .1); lean = this.headTo.pitch || 0; for (const [s] of SIDES) p['sh' + s].addScaledVector(d, .35); }
    for (const [s, x] of SIDES) { const r = this.reach[s]; if (!r || r.k <= 0) continue; const h = this.worldToLocal(r.p.clone()), d = r.d ? r.d.clone().applyQuaternion(inv).normalize() : h.clone().sub(p['sh' + s]).normalize(); if (r.lat) P['lat' + s] = P['lat' + s].clone().lerp(r.lat.clone().applyQuaternion(inv), r.k).normalize(); if (r.curl) PC[s] = PC[s].map((c, i) => c + (r.curl[i] - c) * r.k); p['ha' + s].lerp(h, r.k); p['wr' + s].lerp(h.clone().addScaledVector(d, -.13), r.k); p['el' + s] = ik(p['sh' + s], p['wr' + s], ...ARM, r.pole ? r.pole.clone().applyQuaternion(inv) : v(.9 * x, -.55, -.35)); }
    if (this.plant && on) {                       // feet stay where they are in the world until the body has moved away, then step
      const F = this.feet ??= { L: null, R: null }; for (const [s, x] of SIDES) {
        const want = this.localToWorld(p['fo' + s].clone()), f = F[s] ??= { p: want.clone(), k: 1 }, o = F[s === 'L' ? 'R' : 'L'], off = p['hk' + s].clone().sub(p['fo' + s]); let lift = 0;
        if (f.k >= 1 && f.p.distanceTo(want) > .13 && !(o && o.k < .55)) { f.k = 0; f.a = f.p.clone(); } if (f.k < 1) { f.k = min(1, f.k + dt / .24); f.p.lerpVectors(f.a, want, ss(0, 1, f.k)); lift = sin(f.k * PI) * .13; }
        const l = this.worldToLocal(f.p.clone()); l.y += lift * .8; p['fo' + s] = l; p['hk' + s] = l.clone().add(off).add(v(0, lift * .5, -lift * .4)); p['kn' + s] = ik(p['hi' + s], p['hk' + s], ...LEG, v(.12 * x, 0, 1));
      }
    } else this.feet = null;
    if (this.fit && on) for (const [s, x] of SIDES) {            // a narrow place: hands, feet, elbows and knees come in
      const a = max(.17, this.fit[s] - .15), b = max(.15, this.fit[s === 'L' ? 'l' : 'r'] - .08), over = p['ha' + s].x * x - a;
      if (over > 0 || (a < .5 && this.gait.kind && this.gait.kind !== 'stalk')) { const e = v(clamp(a / .56) * x * (a < .5 ? .6 : 1), 1.5, -.25); p['ha' + s].x -= max(0, over) * x; p['wr' + s].x = min(p['wr' + s].x * x, a) * x; p['el' + s] = ik(p['sh' + s], p['wr' + s], ...ARM, e); if (p['el' + s].x * x > a + .03) p['el' + s].x = (a + .03) * x; }
      if (p['fo' + s].x * x > b || p['hk' + s].x * x > b || (b < .45 && this.gait.kind && this.gait.kind !== 'stalk')) { p['fo' + s].x = min(p['fo' + s].x * x, b) * x; p['hk' + s].x = min(p['hk' + s].x * x, b) * x; p['kn' + s] = ik(p['hi' + s], p['hk' + s], ...LEG, v(clamp(b / .56) * x, 1.6, .3)); if (p['kn' + s].x * x > b + .03) p['kn' + s].x = (b + .03) * x; }
    }
    const mt = .45 + .55 * ss(.35, 1, g);
    for (const [R, big] of [[this.cat, 0], [this.mon, 1]]) {
      if (!R || !!big !== on) continue; const S = (n, a, b, lat, th) => R.seg(n, p[a], p[b], lat, big ? mt : th), Xm = X.clone().applyQuaternion(midQ), Xc = X.clone().applyQuaternion(chestQ);
      S('pelvis', 's0', 's1', X, P.thick * (1 - .12 * g)); S('spine', 's1', 's2', Xm, P.thick * (1 - .28 * g)); S('chest', 's2', 's3', Xc, P.thick); S('neck', 's3', 's4', Xc, P.thick); for (let i = 0; i < 5; i++) S('tail' + i, 't' + i, 't' + (i + 1), X, P.tailT);
      for (const [s] of SIDES) { const la = P['lat' + s]; S('armUp' + s, 'sh' + s, 'el' + s, la, P.armT); S('armLo' + s, 'el' + s, 'wr' + s, la, P.armT); S('hand' + s, 'wr' + s, 'ha' + s, la, P.handT); S('legUp' + s, 'hi' + s, 'kn' + s, X, P.legT); S('legLo' + s, 'kn' + s, 'hk' + s, X, P.legT); S('foot' + s, 'hk' + s, 'fo' + s, X, P.footT); if (big) this._fingers(s, p['wr' + s], p['ha' + s], la, { curl: PC[s], flat: (P['flat' + s] ?? P.flat) * (this.reach[s]?.k > .5 ? P.flat ? 1 : 0 : 1), spread: P['spread' + s] ?? P.spread, low: this.reach[s]?.k > 0 ? undefined : P['low' + s] }, ss(.5, 1, g)); }
    }
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(P.eul.x + lean + this.headEul.x, P.eul.y + this.headEul.y, 0)), want = new THREE.Quaternion();
    if (this.lookAt && P.look > .01) { const d = this.worldToLocal(this.lookAt.clone()).sub(p.head).normalize(), yaw = clamp(Math.atan2(d.x, d.z), -1.35, 1.35), pit = clamp(-Math.asin(clamp(d.y, -1, 1)), -.8, .6); want.setFromEuler(new THREE.Euler(pit * P.look, yaw * P.look, 0, 'YXZ')); }
    this._look.slerp(want, dt === 0 ? 1 : 1 - exp(-dt * (g > .5 ? 6 : 4))); q.premultiply(this._look).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, P.eul.z + this.headEul.z)));
    const one = v(1, 1, 1); if (!on) this.cat.bones.head.matrix.compose(p.head, q, one.setScalar(P.hs));
    else {
      const M = this.mon.bones, hm = M.head.matrix.compose(p.head, q, one.setScalar(mt)), j = clamp(this.jaw ?? P.jaw), R = a => new THREE.Matrix4().makeRotationX(a * PI / 180);
      M.jaw.matrix.copy(hm).multiply(new THREE.Matrix4().makeTranslation(...this.mon.rig.jawHinge)).multiply(R(5 + j * 66)).multiply(new THREE.Matrix4().makeScale(1, 1, 1 + .22 * j)).multiply(R(-this.mon.rig.jawOpen));
    }
    this.cat.show(!on); this.mon?.show(on); this.eyesN.visible = this.whN.visible = !on; this.eyesM.visible = on;
    const rg = this.rage; this.pinMat.color.setRGB(2.4 + 9 * rg, 2.1 * (1 - rg * .97), 1.5 * (1 - rg * .98)).multiplyScalar(.15 + this.eyeU.uGlow.value * .75); this.bead.emissive.setRGB(1.9 * rg, .012 * rg, .006 * rg); if (this.glare) { const f = rg * (.62 + .12 * sin(this.t * 17)); this.glare.color.setRGB(f * 1.6, f * .05, f * .02); for (const q of this.glares) q.visible = rg > 0; }
    for (const R of [this.cat, this.mon]) if (R) R.uni.uTime.value += dt; if (this.mon) this.mon.uni.uGore.value = this.gore; this.cat.uni.uLen.value = .013 + .02 * g;
  }
  _fingers(s, a, b, lat, P, g) {
    const dir = b.clone().sub(a).normalize(); if (P.flat) { dir.y *= 1 - P.flat; dir.normalize(); } const x = lat.clone().addScaledVector(dir, -lat.dot(dir)).normalize(), k0 = max(g, .001), FL = this.mon.rig.fingers;
    for (let i = 0; i < 4; i++) {
      const o = i - 1.5, d = dir.clone().addScaledVector(x, o * P.spread).normalize(), ax = x.clone().addScaledVector(d, -x.dot(d)).normalize(), len = 1 - .10 * abs(o) + .05 * sin(i * 5); let q = b.clone().addScaledVector(x, o * .031).addScaledVector(dir, -.012), ang = 0;
      for (let j = 0; j < 3; j++) { ang += P.curl[j] * (1 + .15 * sin(i * 3.1 + j)); const r = q.clone().addScaledVector(d.clone().applyAxisAngle(ax, ang), FL[j] * k0 * len); if (r.y < P.low + .007) { const e = r.clone().sub(q), h = Math.hypot(e.x, e.z), y = max(P.low + .007 - q.y, -FL[j] * k0 * len * .98), f = Math.sqrt(max(0, (FL[j] * k0 * len) ** 2 - y * y)) / (h || 1); r.set(q.x + e.x * f, q.y + y, q.z + e.z * f); } this.mon.seg(`fing${s}${i}${j}`, q, r, ax, k0); q = r; }
    }
  }
}
