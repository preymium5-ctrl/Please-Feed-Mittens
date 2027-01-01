import * as THREE from 'three';
import { v, ss, clamp } from './rig.js';
import { peekAt, UP } from './peek.js';
/* What she does on the home screen once it is night. Every visit has a length, a begin() and a run(P, u, dt, cam) that is called each frame, u seconds into it; P is the Porch.
   She walks, crawls and runs with her real gait (gait.js), so here she is only ever moved over the ground, never posed step by step.
   arrival  the cat from the morning sits in the door, grows, comes out, closes her hand over the lamp, and then she is running at you
   edge     she looks round the edge of the screen itself
   roof     out of the upstairs window, over the tiles, and her head comes down over the eaves
   dash     something runs past, close
   peek     round the frame of the door, standing
   spider   round the frame, low; then out on all fours, and back again without turning round
   empty    nothing: a chair that rocks, steps upstairs, a door that moves */
const { sin, cos, abs, min, max, exp, PI, sqrt } = Math, L = (a, b, k) => a + (b - a) * k, M4 = new THREE.Matrix4(), fwd = v(0, 0, 0), side = v(0, 0, 0);
export const FL = .36, DOOR = .62, ORDER = ['arrival', 'empty', 'edge', 'empty', 'dash', 'roof', 'empty', 'peek', 'empty', 'spider', 'empty'];
const FLOOR = FL + .012, SILL = 4.30, TILES = z => 3.875 - .176 * (z - .45);
// height of what she stands on: the porch, its two steps, the path; or the sill and the porch roof when she is up there
export const yard = (x, z) => abs(x) < 2.75 && z < 2.49 ? FLOOR : abs(x) < 1.3 && z < 2.86 ? FL - .115 : abs(x) < 1.45 && z < 3.20 ? FL - .235 : abs(x) < .62 && z > 3.5 ? .08 : .01, roofs = (x, z) => z < .60 ? SILL : TILES(min(z, 2.72));
const still = typeof matchMedia === 'function' ? matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };

// both hands on the door frame: fingers round the front of it, palm against the side
function jamb(mon, s, k, y = 1.36) {
  if (k <= 0) { mon.reach[s] = null; return; } const x = s === 'L' ? 1 : -1, j = v(-x, 0, 0), d = v(0, 0, 1).addScaledVector(UP, .22).addScaledVector(j, .05).normalize(), palm = v(x, 0, 0);
  mon.reach[s] = { p: v(x * DOOR - x * .048, FL + y, .005), k, d, lat: d.clone().cross(palm), pole: v(x * .55, -.6, -.7), curl: [L(-.05, .25, k), L(.2, .85, k), L(.2, .75, k)] };
}
const headOf = m => m.localToWorld(m.cur.p.head.clone());

export const VISITS = {
  arrival: {
    len: 21.6, begin(P) { const m = P.mon; m.dress(P.cat.g.coat ?? 'mittens'); m.snap('sit'); m.position.set(.04, FLOOR, -.22); P.leap = !still.matches && P.loops % 2 === 0; P.lurch = 0; if (!P.leap) this.len = 19.2; else this.len = 21.6; },
    run(P, u, dt, cam) {
      const { mon: m, snd, want } = P, S = (a, b) => ss(a, b, u), mouth = () => m.mouth(), cue = (t, f) => P.cue(u, t, f); m.visible = true; P.lit = 1; P.pup = .2 + .65 * S(3.2, 4.4); let pace = 1;
      want.zoom = 26 * S(.5, 2.6) - 9 * S(4.8, 7.4) + 3 * S(8.4, 9.6) - 1 * S(10, 12) + 5 * S(12.6, 14.2) - 4.5 * S(14.5, 15.4) - 15.5 * S(17.0, 18.1); want.push = .9 * S(.6, 8) - .8 * S(10, 13.2); want.at.set(.04, L(.80, 1.66, S(4.7, 7.3)) + .22 * S(8.2, 9.8) + .28 * S(13.8, 15.4), 0); want.k = .92 * S(.3, 2.2);          // close on the cat, then up with her eyes as she grows
      // ---- a cat. Her head goes over too far
      if (u < 7.7) {
        m.eyeU.uGlow.value = .7 + 1.1 * S(3.2, 5); cue(2.3, () => snd.play('meow', { v: 1, at: mouth, vol: 1.5 })); cue(3.55, () => { P.stutter(.5); snd.play('flicker', { at: P.bulbAt(), vol: 1.4 }); }); cue(3.7, () => snd.play('limb', { v: 1, at: mouth, vol: .35, rate: 1.5 })); const jerk = ss(3.7, 3.84, u) * .55 + ss(4.15, 4.26, u) * .6; m.headEul.z = jerk * (1 - S(5.2, 6.2)); const dead = u > 5.46 && u < 5.89 ? 0 : 1; P.power = (1 - .90 * S(3.95, 4.5)) * dead; P.hush = .8 * S(3.4, 4.4); cue(5.44, () => snd.play('flicker', { at: P.bulbAt(), vol: 1.2 }));
        // and she unfolds, in starts, with a crack at every start, black against the hall behind her
        cue(4.75, () => { m.play('stand', 1.55); snd.play('bones', { at: mouth, v: 1, vol: 1.2 }); snd.play('riser', { vol: .55 }); }); if (u > 4.75) { const q = u - 4.75, beat = [[0, .36], [.62, .30], [1.15, .42], [1.95, .55]]; P.lurch = .22; for (const [a, d] of beat) if (q > a && q < a + d) P.lurch = 1.05; pace = P.lurch; beat.forEach(([a], i) => i && P.cue(u, 4.75 + a, () => { snd.play(i % 2 ? 'limb' : 'necksnap', { at: mouth, vol: .55 + .12 * i }); P.shove(.05 * (i % 2 ? 1 : -1), .03); })); }
        // every light fails for a moment while the cat's body becomes hers: when it is back it is already not a cat
        P.back((.9 + 7.5 * S(4.3, 5.4)) * dead); snd.hold('purr', 'purrbad', .2 + .9 * S(4.6, 7.4), { at: mouth, rate: .8 }); m.body.x = .16 * S(5, 6) * (1 - S(6.8, 7.5)); P.lit = .75;
      } else {
        // ---- the light comes back, and she is already there
        P.back(.9 + 7.5 * (1 - S(7.7, 8.4)) + 1.4); m.eyeU.uGlow.value = 1.6; cue(7.7, () => { snd.play('stinger', { v: 2, vol: .7 }); snd.play('boom', { vol: .6 }); P.stutter(.22); P.jolt = .35; }); P.hush = .8;
        cue(8.85, () => { snd.play('grab', { at: v(DOOR, 1.7, .1), vol: 1.2 }); P.shove(.10, 0); P.swing(.5); P.jolt = .25; }); cue(9.55, () => { snd.play('grab', { at: v(-DOOR, 1.7, .1), vol: 1, rate: .92 }); snd.play('creak', { at: v(-DOOR, 1.7, .1), vol: 1.4 }); P.swing(-.7); P.jolt = .18; });
        const a = S(8.78, 8.93) * (1 - S(11.1, 11.75)), b = S(9.47, 9.64) * (1 - S(11.7, 12.3)), up = ss(14.55, 15.75, u) * (1 - S(16.9, 17.2)); jamb(m, 'L', a, 1.42); jamb(m, 'R', b, 1.24); if (u > 11.2) P.print(1, 1); if (u > 11.8) P.print(0, 1);
        // out, one step and then another, head first under the lintel, and then she straightens up under the lamp
        const z = -.22 + .46 * S(10.1, 11.3) + .50 * S(11.55, 12.95); m.position.set(.04 + .03 * S(10, 13), FLOOR, z); if (u > 9.9 && u < 17.4 && m.action !== 'stalk') m.play('stalk', .5); m.crouch = .16 * S(9.7, 10.6) * (1 - S(12.0, 13.4)); P.steps('beast', .9); m.body.set(.10 * S(9.6, 10.6) * (1 - S(12.2, 13.6)) - .05 * up, .05 * (a - b) + .12 * up, .07 * (b - a) * (u < 12 ? 1 : 0) + .06 * up); if (u > 11.6) P.air(m.position.z);
        m.jaw = .12 + .25 * S(9, 12) + .62 * S(13.4, 14.5) - .25 * up + .04 * sin(u * 23) * S(13.6, 14.4); m.headEul.z += .55 * (ss(13.05, 13.22, u) * .55 + ss(13.75, 13.88, u) * .45) - .18 * up; m.headEul.x = -.10 * up; cue(13.1, () => snd.play('necksnap', { at: mouth, vol: .55 })); cue(13.8, () => snd.play('croak', { at: mouth, v: 1, vol: 1.5 })); cue(13.5, () => P.breath(1.2));
        snd.hold('breath', 'rattle', 1.1 * S(7.9, 9) * (1 - S(16.9, 17.2)), { at: mouth }); snd.hold('heart', 'purrbad', .6 * S(8, 9) * (1 - S(16.1, 16.3)), { at: mouth, rate: .7 });
        // her hand goes up to the lamp and closes round it
        if (up > 0) { const q = P.bulbAt(), shut = S(15.55, 16.1); m.reach.R = { p: q.clone().add(v(-.012, -.115 - .05 * (1 - shut), .075 + .03 * (1 - shut))), k: up, d: v(.04, 1, -.10).normalize(), lat: v(-1, .04, 0).normalize(), pole: v(-.9, -.5, .1), curl: [L(-.10, .30, shut), L(.10, .80, shut), L(.12, .75, shut)] }; P.grip = shut; if (shut > .05) P.hang(); }
        cue(15.75, () => snd.play('sear', { at: P.bulbAt(), vol: .5, rate: .9 })); cue(16.15, () => { snd.play('lightoff', { at: P.bulbAt(), vol: 1 }); }); P.power = u > 16.12 ? 0 : 1; if (u > 16.12) { P.hush = 1; P.back(0); m.reach.R = u < 17.2 ? m.reach.R : null; }
        if (u < 17) { P.eave(4.2 * S(11, 13) * (1 - S(15.4, 16.0))); P.shade = .50 * S(7.7, 7.9); } if (u > 16.1 && u < 18.4) snd.hold('pulse', 'rattle', .35 * (1 - S(17.2, 17.5)), { at: mouth, rate: .8 });
        // only her eyes. They blink, and then they are not there
        P.lit = u < 16.1 ? .38 + .5 * S(12.4, 13.2) : 1.25 * (u > 16.75 && u < 16.86 ? 0 : 1) * (1 - ss(17.18, 17.26, u)); if (u > 17.3) m.visible = false;
        if (!P.leap) { P.power = u < 16.12 || u > 18.3 ? 1 : 0; cue(18.25, () => { P.swing(1.3); P.stutter(.6); snd.play('lighton', { at: P.bulbAt(), vol: 1.3 }); snd.play('skitter', { at: v(.2, 1, -1.6), vol: 1.4 }); P.rock(.9); }); }
        else {
          // the lamp sparks: nobody. Again: she is on the steps. Again: she is coming
          const flash = (t, d) => u > t && u < t + d ? 1 : 0; if (u > 17.3) P.power = flash(18.12, .11) || flash(18.50, .10) || (u > 18.86 && u < 19.9 ? .85 : u > 20.9 ? 1 : 0); cue(18.1, () => snd.play('flicker', { at: P.bulbAt(), vol: 1.5 })); cue(18.46, () => { snd.play('flicker', { at: P.bulbAt(), vol: 1.5 }); m.snap('crawl'); m.crouch = 0; m.jaw = null; });
          const T0 = 18.86, T1 = 19.36, C = cam.position; if (u > 18.46 && u < T0) { m.visible = true; m.reach.R = m.reach.L = null; m.body.set(0, 0, 0); m.crouch = 0; m.position.set(.1, yard(.1, 2.45), 2.05); P.lit = 1.2; }
          cue(T0, () => { m.play('chase', .12); snd.play('enraged', { v: 2, at: mouth, vol: 1.3 }); snd.play('hissing', { at: mouth, vol: 1 }); });
          if (u >= T0 && u < 19.92) { const k = clamp((u - T0) / (T1 - T0)), e = k ** 1.35, over = clamp((u - T1) / .5); m.visible = true; P.lit = L(1.2, .30, ss(.5, 1, k)); m.body.set(0, 0, 0); m.reach.R = m.reach.L = null; const z = L(2.05, C.z - 1.74 + .24 * over, e), x = L(.1, C.x, e); m.position.set(x, L(yard(x, z), C.y - 1.50, ss(.30, .92, k)), z); cam.getWorldDirection(fwd); m.headTo = k > .5 ? { p: C.clone().addScaledVector(fwd, 1.06 - .22 * over * over).addScaledVector(UP, .05), k: ss(.5, .95, k), pitch: 0 } : null; m.headEul.x = .30 * ss(.6, 1, k); if (u > T1 - .17 && m.action !== 'scream') m.play('scream', .15); m.crouch = .42 * ss(.60, 1, k); m.jaw = .5 + .5 * k; m.headEul.z = .10 * sin(u * 37) * over; P.steps('beast', 1.5); P.part(m.position.x, m.position.z + .6, 1); P.near(.20 + .42 * ss(.35, .9, k), 0xdfe6ff, .25); P.jolt = max(P.jolt, .9 * ss(.35, 1, k)); want.zoom = 0; want.push = 0; want.k = 0; want.r = 9; }
          cue(T1 - .10, () => { snd.play('roar', { v: 1, vol: 1.5, at: mouth }); snd.play('scream', { v: 3, vol: .9, rate: .72 }); snd.play('boom', { vol: 1.5 }); P.onHit?.(); }); if (u >= 19.92) { m.visible = false; m.headTo = null; P.black = 1 - ss(20.75, 20.9, u); P.hush = 1; } cue(19.92, () => { snd.silence(.04); snd.play('slam', { vol: .9 }); }); cue(20.9, () => { P.swing(2.1); P.stutter(.5); P.rock(1.2); snd.play('lighton', { at: P.bulbAt(), vol: 1.3 }); snd.play('creak', { at: P.bulbAt(), vol: 1.2 }); });
        }
      }
      if (m.visible && m.grow > .6 && u > 8.4 && u < 16) P.breathing(2.4);
      if (m.visible) { m.updateMatrixWorld(); m.update(dt * pace); }
    } },

  edge: {
    len: 13.2, begin(P) { P.mon.snap('peek', 1); P.leaned = 0; },
    run(P, u, dt, cam) {
      const { mon: m, snd, want } = P, E = this.len, S = (a, b) => ss(a, b, u), hold = S(.75, .93) * (1 - ss(E - .55, E - .30, u)), body = S(2.5, 5.0) * (1 - ss(E - .95, E - .55, u)), lunge = S(10.9, 11.05) * (1 - S(11.35, 12.0)), mouth = () => m.mouth(), cue = (t, f) => P.cue(u, t, f); m.visible = u > .6 && u < E - .25; want.zoom = 2 * body; P.hush = .55 * S(0, 1.5) * (1 - ss(E - 1, E, u));
      // the edge of the screen is the edge of a window, an arm's length away from you: a hand comes flat on the glass, and then she leans in after it
      cam.getWorldDirection(fwd); fwd.y = 0; fwd.normalize(); side.crossVectors(fwd, UP); const d = 1.18, hw = Math.tan(cam.fov * PI / 360) * cam.aspect * d, C = cam.position.clone().addScaledVector(fwd, d).addScaledVector(side, hw + .012), j = side.clone().negate(), n = fwd.clone().negate(), sx = P.look[0]; C.y = cam.position.y - 1.715 - .03 * lunge;
      m.position.copy(C).addScaledVector(j, -.34 - .46 * (1 - body) + .11 * S(6.2, 8.6) * body + .10 * lunge).addScaledVector(n, -.44 - .10 * (1 - body) + .13 * lunge); m.quaternion.setFromRotationMatrix(M4.makeBasis(UP.clone().cross(j), UP, j));
      const f = i => max(0, sin(PI * clamp((u - (1.35 + i * .115)) / .22))) + (u > 3.6 ? max(0, sin(u * 5)) * .8 * (sin(u * .9) > .25 ? 1 : 0) : 0), tap = .22 * max(f(0), f(1), f(2)), near = .80, dd = j.clone().addScaledVector(UP, .62 - .30 * body).addScaledVector(n, -.10).normalize(), slip = .16 * ss(E - 1.5, E - .4, u), G = cam.position.clone().addScaledVector(fwd, near).addScaledVector(side, hw * near / d + .055 - .075 * S(1.9, 2.3) + .085 * body + .34 * (1 - hold)).addScaledVector(UP, .035 + .175 * body - slip); m.reach.L = { p: G, k: 1, d: dd, lat: dd.clone().cross(n).normalize(), pole: side.clone().multiplyScalar(.6).addScaledVector(UP, -.8), curl: [-.12 - .5 * tap, .12 + 1.6 * tap, .10 + 1.2 * tap] };
      m.lookAt = cam.position.clone().addScaledVector(side, .34 * sx).addScaledVector(UP, -.20 * P.look[1]); m.eyeU.uGlow.value = 1.3; P.lit = .55; P.pup = .9 - .5 * S(7, 8.5); m.headEul.z = .10 - .34 * (ss(6.1, 6.24, u) - ss(8.5, 8.62, u)) + .05 * sin(u * 31) * lunge; m.jaw = .10 + .12 * S(5, 6) + .30 * S(7.4, 9.8) + .6 * lunge;
      P.near((1.5 - .82 * body) * S(.6, 1.0) * (1 - ss(E - .6, E - .2, u)) + .3 * lunge, 0xbfd0ff, .30); P.power = 1 - .45 * S(.3, 1.4) * (1 - ss(E - .5, E, u)); P.dim = 1;
      cue(.3, () => { P.stutter(.35); snd.play('flicker', { at: P.bulbAt(), vol: 1 }); }); cue(.82, () => snd.play('grab', { at: () => m.hand('L'), vol: .55, rate: 1.25 })); for (let i = 0; i < 4; i++) cue(1.42 + i * .115, () => snd.play('tap', { at: () => m.hand('L'), vol: 1.5, rate: 1 + .05 * i })); cue(2.6, () => snd.play('clawdrag', { at: () => m.hand('L'), vol: .9 })); cue(3.1, () => snd.play('nearbreath', { at: mouth, vol: .8 })); cue(5.6, () => snd.play('snuffle', { at: mouth, vol: .9 })); cue(6.14, () => snd.play('limb', { v: 2, at: mouth, vol: .4, rate: 1.4 })); cue(7.6, () => snd.play('ming', { at: mouth, vol: 1.3 })); cue(9.5, () => snd.play('teeth', { at: mouth, vol: 1.4 })); cue(10.88, () => { snd.play('snarl', { v: 2, at: mouth, vol: 1.5 }); snd.play('stinger', { v: 1, vol: .8 }); P.jolt = .7; P.fogUp(mouth(), cam, 1); }); cue(E - .95, () => snd.play('clawdrag', { at: () => m.hand('L'), vol: 1.3, rate: 1.2 })); cue(E - .2, () => snd.play('chuckle', { at: C.clone().addScaledVector(side, 1), vol: .9 }));
      snd.hold('breath', 'rattle', .62 * body * (1 - .8 * S(10.2, 10.7)), { at: mouth }); for (const t of [4.4, 6.9, 9.1]) cue(t, () => P.fogUp(mouth(), cam, .75));
      if (m.visible) { m.updateMatrixWorld(); m.update(dt); }
    } },

  roof: {
    len: 15, begin(P) { const m = P.mon; m.snap('crawl'); m.ground = roofs; m.fit = { L: .60, R: .60, l: .56, r: .56 }; this.q = v(2.50, SILL, -1.05); m.position.copy(this.q); m.rotation.set(0, 0, 0); P.snd.play('creak', { at: v(2.8, 5, .5), vol: 1.8 }); },
    run(P, u, dt, cam) {
      const { mon: m, snd, want } = P, q = this.q, S = (a, b) => ss(a, b, u), mouth = () => m.mouth(), cue = (t, f) => P.cue(u, t, f), b = P.bay, E = this.len; m.visible = u < E - .35; m.eyeU.uGlow.value = 1.7; P.pup = .8; P.hush = .5;
      // a rush, a stop, a rush: inside, at the sill, half out, down over the tiles to the edge; and at the end back the same way without turning round
      const z = -1.05 + .62 * S(.7, 1.7) + .58 * S(2.7, 3.35) + .95 * S(4.3, 5.3) + 1.06 * S(6.1, 7.15) - 3.3 * ss(12.9, 14.35, u), x = L(2.50, 1.45, S(4.0, 7.1)) + 1.05 * S(12.9, 14.2); q.x = x; q.z = z; const y = L(SILL, TILES(max(z, .5)), ss(.30, 1.05, z)); q.y += (y - q.y) * min(1, dt * 12); m.position.copy(q); const yaw = -.34 * S(4.0, 5.4) + .10 * S(7.2, 8.4); m.rotation.set(0, yaw, 0); const w = z < .9 ? .60 : 1; for (const k in m.fit) m.fit[k] += (w - m.fit[k]) * min(1, dt * 4);
      // her head comes down over the eaves, hanging by its neck, and turns the wrong way up to look at you
      const over = S(7.6, 9.2) * (1 - ss(12.55, 12.85, u)), roll = S(9.5, 10.15) * .55 + S(10.5, 10.9) * .45, hw = v(x + .02, 3.05 + .02 * sin(u * 1.7), 3.02); m.headTo = over > 0 ? { p: hw, k: over, pitch: .15 * over } : null; for (const [s, a] of [['L', 1], ['R', -1]]) { const k = S(7.0, 7.5) * (1 - ss(12.7, 12.9, u)); m.reach[s] = k > 0 ? { p: v(x + a * .36, 3.475 - (a > 0 ? 0 : .01), 2.70), k, d: v(a * .10, -.18, 1).normalize(), lat: v(1, 0, -a * .1).normalize(), pole: v(a, 1.3, -.4), curl: [.10, .95, .80] } : null; }
      m.headEul.z += -2.55 * roll * over; m.jaw = .25 + .2 * sin(u * 1.6) * .3 + .45 * S(10.9, 12) * over; P.lit = .9;
      const h = headOf(m); want.at.set(h.x * L(.86, .92, over), L(min(h.y, 4.75) + .02, h.y + .12, over), h.z); want.k = .95 * S(0, 1.2) * (1 - ss(E - 1.3, E, u)); want.zoom = (17 - 3 * S(4, 7) + 9 * over + 3 * S(10.5, 12)) * S(.4, 2.2) * (1 - ss(E - 1.6, E, u)); want.r = 2.4; P.win.position.set(b.x - .5, b.y + 1.0, b.z + 1.3); P.win.intensity = 2.6 * S(0, .8) * (1 - ss(E - 1, E, u)); P.moon(L(6.5, 2.4, over) * S(.3, 1.6) * (1 - ss(E - 1, E, u)), L(.9, .2, over), L(6.0, 2.3, over), L(3.9, 4.6, over));
      for (const s of m.gait.steps) { const r = s.p.z > .6; snd.play(r ? 'kibble' : 'skitter', { at: s.p.clone(), vol: r ? 1.5 : 1, rate: r ? .72 : 1 }); if (r) { snd.play('step', { at: s.p.clone(), vol: .6 }); P.grit(s.p, 5); } } cue(1.2, () => snd.play('clawdrag', { at: v(b.x, b.y, b.z), vol: 1.6 })); cue(2.72, () => { snd.play('grab', { at: v(b.x, b.y, b.z), vol: 1.1 }); snd.play('stinger', { v: 2, vol: .6 }); }); cue(7.1, () => { P.grit(v(x, 3.44, 2.74), 22); snd.play('grab', { at: v(x, 3.4, 2.7), vol: 1 }); snd.play('capiz', { at: v(x, 3.4, 2.7), v: 2, vol: 1 }); P.swing(.35); }); cue(8.0, () => snd.play('croak', { at: mouth, v: 2, vol: 1.3 })); cue(9.55, () => snd.play('necksnap', { at: mouth, vol: .5 })); cue(10.52, () => snd.play('limb', { v: 3, at: mouth, vol: .6 })); cue(11.1, () => snd.play('wrongmeow', { at: mouth, vol: 1.5 })); cue(12.6, () => { snd.play('hissing', { at: mouth, vol: 1.2 }); P.grit(v(x, 3.44, 2.74), 16); }); cue(14.3, () => { snd.play('body', { at: v(b.x, b.y, -.5), vol: .8 }); snd.play('capiz', { at: v(b.x, b.y, b.z), v: 1, vol: 1.2 }); });
      snd.hold('breath', 'rattle', .9 * S(1, 3) * (1 - S(13, 14)), { at: mouth }); if (over > .8) P.breathing(2.8);
      if (m.visible) { m.updateMatrixWorld(); m.update(dt); }
    } },

  dash: {
    len: 4.6, begin(P) { const m = P.mon; P.dir = P.loops % 2 ? -1 : 1; m.snap('chase'); m.visible = false; P.snd.play('rustle', { at: v(-6 * P.dir, .4, 4.5), vol: 1.4 }); },
    run(P, u, dt, cam) {
      const { mon: m, snd } = P, V = 7.2, a = P.dir, k = u - 2.0, x = -5.6 * a + a * V * k; P.hush = .7 * ss(.8, 1.8, u) * (1 - ss(3, 4.4, u)); P.cue(u, 1.95, () => snd.play('snarl', { v: 1, at: () => m.mouth(), vol: .9 })); m.visible = k > 0 && x * a < 6; if (!m.visible) return; P.moon(1.1 * (1 - ss(1.6, 3.4, abs(x))), x + .5 * a, 1.5, 6.1); m.position.set(x, yard(x, 4.35), 4.35 + .25 * sin(x * .5)); m.rotation.set(0, a * PI / 2, 0); P.lit = .9; m.jaw = .5; P.part(x + a * .3, 4.35, 1); P.steps('beast', 1.5); if (abs(x) < 2.2) P.jolt = max(P.jolt, .40); P.cue(u, 2.72, () => { snd.play('whoosh', { at: v(0, 1, 4.6), vol: 1.6 }); P.swing(.7 * a); }); m.updateMatrixWorld(); m.update(dt);
    } },

  peek: {
    len: 11, begin(P) { const D = v(.4, 1.6, -.4); P.mon.snap('peek', 1); P.snd.play('creak', { at: D, vol: 1.3 }); },
    run(P, u, dt, cam) {
      const { mon: m, snd, want } = P, left = this.len - u, t = P.t, out = clamp((u - .3) / 2.6) * clamp(left / .34), tap = max(0, sin(t * 5)) * .16 * (sin(t * .9) > .2 ? 1 : 0), mouth = () => m.mouth(), cue = (a, f) => P.cue(u, a, f); m.visible = true; P.shade = .42 * ss(.3, 1.4, u) * ss(0, .5, left); want.zoom = 22 * ss(.5, 4, u) * ss(0, 1.2, left); want.push = .7 * ss(.5, 5, u) * ss(0, 1.2, left); want.at.set(.30, 1.84, 0); want.k = .9 * ss(.4, 3, u) * ss(0, 1.2, left);
      peekAt(m, { C: v(DOOR, FL, -.09), n: v(0, 0, 1), j: v(-1, 0, 0), T: .15, k: out, tap }); m.headEul.z = -.12 * ss(4, 6, u) - .5 * (ss(6.4, 6.52, u) - ss(8.9, 9.0, u)); m.jaw = .20 + .35 * ss(6.5, 9, u); P.pup = .35 + .5 * ss(0, 3, u); P.lit = .8; if (out > .9) P.print(1, 1);
      if (u > 2.4 && (P.tap = (P.tap ?? 1) - dt) < 0) { P.tap = 1.1 + Math.random(); snd.play('tap', { at: () => m.hand('L'), vol: 1.3 }); } snd.hold('breath', 'rattle', 1.1 * out, { at: mouth }); snd.hold('purr', 'purrbad', .5 * out, { at: mouth }); cue(.5, () => snd.play('clawdrag', { at: () => m.hand('L'), vol: .9 })); cue(4.2, () => snd.play('teeth', { at: mouth, vol: 1.1 })); cue(6.42, () => snd.play('necksnap', { at: mouth, vol: .4 })); cue(7.2, () => snd.play('chuckle', { at: mouth, vol: 1.1 })); cue(this.len - .4, () => { snd.play('croak', { at: mouth, v: 3, vol: 1.1 }); snd.play('skitter', { at: v(.8, 1, -.8), vol: 1.2 }); P.swing(.3); P.push(-.5); });
      if (out > .8) P.breathing(2.6); m.updateMatrixWorld(); m.update(dt);
    } },

  spider: {
    len: 12.4, begin(P) { const D = v(.4, .7, -.4); P.mon.snap('peeklow', 1); P.snd.play('skitter', { at: D, vol: 1.2 }); P.snd.play('chuckle', { at: D, vol: .8, delay: .5 }); this.out = false; },
    run(P, u, dt, cam) {
      const { mon: m, snd, want } = P, t = P.t, mouth = () => m.mouth(), cue = (a, f) => P.cue(u, a, f), S = (a, b) => ss(a, b, u), left = this.len - u; want.zoom = (21 * S(.4, 3) - 6 * S(7.0, 8.1)) * ss(0, 1, left); want.at.set(L(.26, .02, S(5.4, 7)), L(.95, .86, S(6.5, 8)), L(0, 1.1, S(7, 8))); P.shade = .30 * S(.3, 2); want.k = .8 * S(.4, 3) * ss(0, 1, left); P.lit = .62; P.pup = .8;
      if (u < 5.6) { const k = clamp((u - .3) / 1.6) * clamp((5.35 - u) / .28), tap = max(0, sin(t * 5)) * .16 * (sin(t * .9) > .2 ? 1 : 0); m.visible = true; peekAt(m, { C: v(DOOR, FL, -.09), n: v(0, 0, 1), j: v(-1, 0, 0), T: .15, low: true, k, tap }); m.jaw = .2 + .3 * S(2, 4); snd.hold('breath', 'rattle', 1.1 * k, { at: mouth }); cue(2.2, () => snd.play('teeth', { at: mouth, vol: 1.2 })); cue(3.9, () => snd.play('ming', { at: mouth, vol: 1.1 })); cue(5.05, () => snd.play('skitter', { at: v(.9, .6, -1), vol: 1.3 })); }
      else {
        if (!this.out) { this.out = true; m.reach.L = m.reach.R = null; m.wall(); m.quaternion.identity(); m.snap('crawl'); m.fit = { L: .5, R: .5, l: .5, r: .5 }; }
        // out of the dark on all fours, dead stop at the top of the steps; and back into it, faster, still looking at you
        const z = -3.2 + 2.75 * S(6.3, 7.25) + 2.05 * S(7.5, 8.05) - 5.0 * ss(10.7, 11.75, u); m.visible = u > 6.3 && u < 11.8; m.position.set(.03 * sin(z * 3), FLOOR, z); const w = z > .55 ? .95 : .47; for (const k in m.fit) m.fit[k] += (w - m.fit[k]) * min(1, dt * 9); m.headEul.z += .58 * (ss(8.7, 8.82, u) * .5 + ss(9.35, 9.45, u) * .5) * (1 - S(10.5, 10.7)); m.jaw = .25 + .5 * S(9.4, 10.3) + .25 * S(10.6, 10.75); P.back(2.4); P.air(z);
        for (const s of m.gait.steps) snd.play('skitter', { at: s.p.clone(), vol: .8 * (.75 + s.v * .6) }); cue(6.3, () => snd.play('whoosh', { at: v(0, .7, -1), vol: .8 })); cue(8.0, () => { snd.play('stinger', { v: 2, vol: .7 }); P.swing(.4); P.jolt = .25; }); cue(8.72, () => snd.play('limb', { v: 1, at: mouth, vol: .5 })); cue(9.37, () => snd.play('necksnap', { at: mouth, vol: .5 })); cue(9.7, () => snd.play('croak', { at: mouth, v: 4, vol: 1.5 })); cue(10.66, () => snd.play('hissing', { at: mouth, vol: 1.4 })); cue(11.7, () => { P.push(-.9); snd.play('doorshut', { at: v(0, 1.4, -.1), vol: .7 }); }); if (u > 8.2 && u < 10.6) { snd.hold('breath', 'rattle', 1.2, { at: mouth }); }
      }
      if (m.visible) { m.updateMatrixWorld(); m.update(dt); }
    } },

  empty: {
    len: 4.6, begin(P) { P.mon.visible = false; const s = P.snd, k = P.ghost = ((P.ghost ?? -1) + 1) % 4; if (k === 0) { P.rock(1.0); s.play('creak', { at: v(1.7, .8, 1), vol: 1.1 }); s.play('creak', { at: v(1.7, .8, 1), vol: .8, delay: 1.9 }); } if (k === 1) for (let i = 0; i < 7; i++) s.play('footwood', { at: v(-3.4 + i * .95, 4.6, -1.2), vol: 1.5 - .05 * i, rate: .8, lp: 900, delay: .4 + i * .46 + .06 * sin(i * 5) }); if (k === 2) { P.push(-.55); s.play('dooropen', { at: v(-.4, 1.4, 0), vol: 1, rate: .7 }); } if (k === 3) { s.play('wrongmeow', { at: v(.5, .9, -2.6), vol: 1.5, delay: .8 }); s.play('clawdrag', { at: v(-.5, 4.3, -1), vol: 1, delay: 2.4, lp: 1400 }); } },
    run(P, u) { P.mon.visible = false; P.snd.hold('purr', 'purrbad', .45 * ss(0, 1.2, u) * (1 - ss(3.8, 4.6, u)), { at: v(.3, .8, -3.2), lp: 1500 }); }
  }
};
