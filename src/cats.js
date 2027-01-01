import * as THREE from 'three';
import { Mittens } from './cat.js';
import { SegmentRig } from './rig.js';
import { Mover } from './nav.js';
/* Seven cats. Six are cats. The seventh eats, meows, purrs and looks at you exactly like the others; only now and then, when you happen to be watching, does it move in a way no cat can (odd). */
export const CATS = [['mittens', 'Mittens', 'black and white'], ['puti', 'Puti', 'white'], ['mingming', 'Mingming', 'orange'], ['muning', 'Muning', 'grey'], ['tagpi', 'Tagpi', 'patched'], ['batik', 'Batik', 'brown'], ['uling', 'Uling', 'black']], R = Math.random, SIZE = [1, .97, 1.08, 1.02, .94, 1.05, .98];
const HAUNTS = ['kitchen', 'living', 'library', 'hall', 'dining', 'drawing', 'conserv', 'study', 'games', 'laundry', 'sitter', 'landing', 'master', 'child', 'guest', 'sewing', 'granny', 'gallery'];
export class Cats {
  static async load() { return new Cats(await SegmentRig.load('./models/', 'mittens')); }
  constructor(src) { this.list = CATS.map(([id, name, hue], i) => { const g = new Mittens(src, null).dress(id); g.visible = false; g.scale.setScalar(SIZE[i]); g.t = R() * 50; return { i, id, name, hue, g, on: false, act: 'sit', wait: R() * 6, imp: false, at: null }; }); }
  use(nav, house, snd) { Object.assign(this, { nav, house, snd }); for (const c of this.list) { c.m = new Mover(nav); c.m.onDoor = e => { if (!e.still && e.goal < .5) { house.toggleDoor(e); snd.play('dooropen', { at: e.mid, vol: .35, rate: .8, gap: 1 }); } return .5; }; c.at = c.m.at; } }
  room(id) { return this.house.info.rooms[this.house.rid[id]]; }
  scatter(rooms = HAUNTS) { const q = [...rooms].sort(() => R() - .5); this.list.forEach((c, i) => { const r = this.room(q[i % q.length]); c.home = r.id; c.m.put(this.nav.any(r.box, r.floor), R() * 6.28); c.on = true; c.mode = 'free'; c.wait = R() * 6; c.act = 'sit'; c.g.snap('sit', R() * 20); c.stare = null; this.even(c); c.no = 10 + R() * 12; }); }
  choose(worn = []) { for (const c of this.list) c.imp = false; let q = this.list.filter(c => !worn.includes(c.id)); if (!q.length) q = this.list.filter(c => c.id !== worn.at(-1)); const c = q[Math.floor(R() * q.length)]; c.imp = true; c.no = 10 + R() * 12; return c; }     // a new colour every day, and never the same one twice in the week
  get imp() { return this.list.find(c => c.imp); }
  call(bowls) { for (const c of this.list) { if (!c.on) continue; c.mode = 'come'; c.bowl = bowls[c.i]; c.wait = R() * 1.2; } }
  line(pts, look) { this.list.forEach((c, i) => { c.on = true; c.m.put(pts[i % pts.length], Math.atan2(look.x - pts[i % pts.length].x, look.z - pts[i % pts.length].z)); c.mode = 'stare'; c.act = 'sit'; c.g.snap('sit', R() * 20); }); }
  flee(c, from) { c.mode = 'flee'; let b = null, bd = 0; for (let k = 0; k < 5; k++) { const r = this.room(HAUNTS[Math.floor(R() * HAUNTS.length)]), p = this.nav.any(r.box, r.floor), d = p.distanceTo(from); if (d > bd) { bd = d; b = [p, r.id]; } } c.home = b[1]; c.m.go(b[0]); c.wait = 0; }
  hide() { for (const c of this.list) { c.on = false; c.g.visible = false; } }
  update(dt, me, see, day) {                       // see(at): could the player see something there
    for (const c of this.list) {
      if (!c.on) { c.g.visible = false; continue; } const g = c.g, m = c.m, vis = see(m.at), d = m.at.distanceTo(me.eye); let pace = 0;
      if (c.mode === 'come') { if ((c.wait -= dt) <= 0) { if (!m.busy && !c.went) { c.went = true; m.go(c.bowl.stand); } pace = vis ? 1.35 : 4; if (c.went && !m.busy) { c.went = false; c.mode = 'eat'; c.wait = 11 + R() * 5; } } }
      else if (c.mode === 'eat') { m.turn(c.bowl.yaw, dt, 5); c.act = 'eat'; if ((c.wait -= dt) <= 0) { c.mode = 'after'; c.wait = 14 + R() * 12; } else c.bowl.eat(dt / 12); }
      else if (c.mode === 'after') { c.act = 'sit'; if ((c.wait -= dt) <= 0) { c.mode = 'free'; } }
      else if (c.mode === 'flee') { pace = 3.6; if (!m.busy) { c.mode = 'free'; c.wait = 5; } }
      else if (c.mode === 'stare') { c.act = 'sit'; }
      else if (m.busy) pace = .42; else if ((c.wait -= dt) <= 0) { const q = R(); c.wait = 6 + R() * 12; if (q < .42) c.act = 'sit'; else if (q < .58) c.act = 'idle'; else { const near = q < .9 ? this.room(c.home) : this.room(HAUNTS[Math.floor(R() * HAUNTS.length)]); c.home = near.id; const p = this.nav.any(near.box, near.floor); if (p) m.go(p); } }
      if (pace) { m.step(dt, pace, 9); c.act = m.busy && m.wait <= 0 ? 'walk' : 'idle'; g.rate = c.act === 'walk' ? Math.min(8, Math.max(1.4, m.speed / .150)) : 1; } else g.rate = 1;
      if (g.action !== c.act) g.play(c.act, .5); g.visible = vis && d < 16; if (!g.visible) continue; g.position.copy(m.at); g.rotation.set(0, m.yaw, 0); const watch = d < 3.4 && Math.sin(g.t * .23 + c.i * 2) > .1; g.lookAt = c.mode === 'stare' || watch ? me.eye : null;
      const dark = 1 - day; g.eyeU.uPupil.value += ((.18 + .67 * dark) - g.eyeU.uPupil.value) * Math.min(1, dt * 2); g.eyeU.uGlow.value = .30 + .75 * dark; if (c.imp || c.odd) this.weird(c, dt, d, me); g.update(dt); this.sound(c, dt, d);
    }
  }
  // ---- what gives it away ----
  even(c) { const g = c.g; c.odd = null; g.headEul.set(0, 0, 0); g.headTo = null; g.crouch = 0; g.scale.setScalar(SIZE[c.i]); }
  weird(c, dt, d, me) {
    const g = c.g, m = c.m; if (!c.imp || !['free', 'after'].includes(c.mode) || !g.visible) { if (c.odd) this.even(c); return; }
    if (!c.odd) { if (d > 11 || (c.no -= dt) > 0) return; const L = m.busy ? ['glide', 'back', 'high'] : g.action === 'sit' || g.action === 'idle' ? ['head', 'neck', 'tall', 'slide', 'flat', 'tick'] : []; const q = L.filter(k => k !== c.last); if (!q.length) return; c.last = q[Math.floor(R() * q.length)]; c.odd = { k: c.last, t: 0, s: R() < .5 ? 1 : -1, x: m.at.x, z: m.at.z }; c.wait = Math.max(c.wait, 4.5); }
    const o = c.odd, t = o.t += dt, up = (a, b) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); }, H = g.headEul, end = T => { if (t > T) { this.even(c); c.no = 20 + R() * 24; } }; g.lookAt = null;
    if (o.k === 'glide') { g.rate = 0; end(1.9); }                                        // goes on moving with its legs still
    else if (o.k === 'back') { g.rotation.y += Math.PI; end(2.4); }                       // walks the wrong way round
    else if (o.k === 'high') { g.crouch = -.045 * up(0, .3) * (1 - up(1.8, 2)); g.rate *= .55; end(2.1); }
    else if (o.k === 'head') { H.y = o.s * 2.75 * up(0, 1.1) * (1 - up(2.9, 2.98)); end(3.2); }      // looks straight behind it
    else if (o.k === 'neck') { const k = up(0, 1.4) * (1 - up(2.8, 2.95)); if (k > 0) g.headTo = { p: g.localToWorld(new THREE.Vector3(0, .362 + .17, .10)), k, pitch: 0 }; end(3.1); }
    else if (o.k === 'tall') { g.scale.y = SIZE[c.i] * (1 + .24 * up(0, 1.6) * (1 - up(2.8, 2.9))); end(3.1); }
    else if (o.k === 'slide') { const f = .42 * up(.2, 1.7), x = o.x + Math.cos(m.yaw) * o.s * f, z = o.z - Math.sin(m.yaw) * o.s * f, w = this.nav.walk; if (!w.blocked(x, z, m.at.y, .4, .16)) { m.at.x = x; m.at.z = z; } g.rate = 0; end(2.0); }       // moves over, sitting
    else if (o.k === 'flat') { H.z = o.s * 1.5 * up(0, .12) * (1 - up(2.1, 2.2)); end(2.6); }        // the head falls on its side
    else { const j = Math.floor(t * 17); H.set(.22 * Math.sin(j * 12.9), .55 * Math.sin(j * 7.7), .35 * Math.sin(j * 4.1)); end(.8); }
  }
  sound(c, dt, d) {
    const { snd } = this, g = c.g, at = () => g.position.clone().setY(g.position.y + .25); if (d > 9) return; if (g.action === 'walk') { c.st = (c.st ?? 0) + dt * g.rate; if (c.st > .5) { c.st = 0; snd.play('paw', { at: at(), vol: .5 }); } } if (g.action === 'eat' && (c.nb = (c.nb ?? 0) - dt) < 0) { c.nb = .3 + R() * .35; snd.play('kibble', { at, vol: .55 + R() * .4 }); }
    if (c.mode === 'free' && (c.nm = (c.nm ?? 5 + R() * 20) - dt) < 0) { c.nm = 16 + R() * 34; snd.play('meow', { at, vol: .7 }); }
  }
}
