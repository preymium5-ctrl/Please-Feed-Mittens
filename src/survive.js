import * as THREE from 'three';
import { v, ss, clamp } from './rig.js';
import { makeTin, soften } from './props.js';
/* What keeps you alive: your breath, tins of sardines to throw, Father Sam's rosary, and how much noise you make at night. */
const R = Math.random, $ = s => document.querySelector(s), MAX = 3, RT = .012;
// where the sardines stand, day by day: x, y, z
const TINS = { 1: [[3.96, .905, 2.78], [7.65, .508, 15.05]], 2: [[16.36, .874, 3.97], [13.4, 3.608, 14.68]], 3: [[23.83, .775, 3.25], [16.46, 3.74, 8.28]], 4: [[11.28, .895, 2.94], [7.64, 3.845, 6.56]], 5: [[17.14, .765, 16.29], [5.19, .78, 8.97]], 6: [[25.78, .80, 17.29], [11.36, 3.825, 1.95], [2.41, .66, 3.54]], 7: [[14.06, .80, 7.76], [5.6, 3.885, 1.5], [24.34, .712, 10.64]] };
export class Survive {
  constructor(story) {
    this.s = story; this.g = new THREE.Group(); story.scene.add(this.g); this.tins = []; this.whole = true; this.din = 0; this.heard = 0; this.burn = 0; this.flash = 0; this.at = v(0, -9, 0);
    for (let i = 0; i < 7; i++) { const t = { g: soften(makeTin(), .34), mode: 'gone', id: null, v: v(0, 0, 0), w: v(0, 0, 0), i }; t.g.visible = false; this.g.add(t.g); this.tins.push(t); story.things.push({ at: () => t.g.position, r: .22, far: 2.1, get low() { return t.mode === 'floor'; }, say: () => this.count < MAX ? 'Take the sardines' : 'You cannot carry more than three tins', when: () => (t.mode === 'shelf' || t.mode === 'floor') && ['day', 'night'].includes(story.phase), can: () => this.count < MAX, use: () => this.take(t) }); }
    const N = this.N = 40; this.beads = new THREE.InstancedMesh(new THREE.SphereGeometry(.0058, 10, 8), new THREE.MeshStandardMaterial({ color: 0x2b1208, roughness: .32 }), N); this.beads.frustumCulled = false; this.beads.visible = false; this.beads.castShadow = true; this.bp = Array.from({ length: N }, () => ({ p: v(0, 0, 0), v: v(0, 0, 0) })); this.bt = 99; this.g.add(this.beads);
    const me = story.me; me.onBreath = k => { const S = story.snd; if (k === 'in') S.play('inhale', { vol: 1 }); else if (k === 'out') S.play('exhale', { vol: 1 }); else if (k === 'gasp') { S.play('gasp', { vol: 1.1 }); story.shock = Math.max(story.shock ?? 0, .12); } else if (k === 'spent') { S.play('gasp', { vol: .8, rate: .9 }); this.hint('wind', 'You are out of breath. Walk, and it comes back.'); } };
    story.hunter.bait = at => this.bait(at); Object.assign(story.hunter.on, { heard: n => this.caughtBreath(n), listen: () => this.hint('ear', 'It is listening. Hold your breath: keep Space down.', 3.5), smell: () => { story.snd.play('snuffle', { at: () => story.hunter.mon.mouth(), vol: 1.6, rate: 1.25 }); }, eat: () => story.note('It stops for the fish. Hide now.', 3.5), thud: k => { story.shock = Math.max(story.shock ?? 0, .10 * k); } });
  }
  get count() { return this.s.items.tins ?? 0; }
  hint(k, text, t = 5) { const h = this.s.items.hints ??= {}; if (h[k]) return false; h[k] = 1; this.s.note(text, t); return true; }       // said once in a game
  reset() { for (const t of this.tins) { t.mode = 'gone'; t.g.visible = false; } this.din = 0; this.heard = 0; this.warned = false; this.burn = 0; this.flash = 0; this.bt = 99; this.beads.visible = false; this.wind_ = null; const m = this.s.me; m.wind = m.lungs = 1; m.gasp = 0; m.stuck = 0; }
  place(d) { const got = this.s.items.got ?? []; (TINS[d] ?? []).forEach((p, i) => { const id = d * 10 + i; if (got.includes(id)) return; const t = this.tins[i]; t.mode = 'shelf'; t.id = id; t.g.visible = true; t.g.position.set(p[0], p[1] + .0125, p[2]); t.g.rotation.set(0, id * 2.3, 0); }); }
  take(t) { const I = this.s.items; I.tins = this.count + 1; if (t.id !== null) I.got = [...(I.got ?? []), t.id]; t.id = null; t.mode = 'gone'; t.g.visible = false; this.s.snd.play('tin', { at: t.g.position.clone(), vol: .35, rate: 1.25 }); this.s.snd.play('pickup', { vol: .6 }); if (!this.hint('tin', 'Sardines. Throw a tin with R: when it is hunting you, it stops to eat.', 7)) this.s.note(`Sardines: ${this.count}`, 2); }
  // ---- throwing ----
  toss() {
    const s = this.s, me = s.me; if (!this.count) { if (['day', 'night'].includes(s.phase)) s.note('No sardines. Look on shelves and tables.', 2.5); return; } if (this.arm || me.hid || s.cut || s.scene_ || s.using || me.stuck > 0 || !['day', 'night'].includes(s.phase)) return; s.items.tins = this.count - 1; this.arm = .30; s.using = 'tin'; s.vmK = .999; s.vmS = 'tin';
  }
  release() {
    const s = this.s, me = s.me, c = s.cam, f = c.getWorldDirection(v(0, 0, 0)), r = v(-f.z, 0, f.x).normalize(), t = this.tins.find(q => q.mode === 'gone') ?? this.tins.find(q => q.mode === 'floor'); if (!t) return; t.id = null; t.mode = 'air'; t.hits = 0; t.g.visible = true; t.g.position.copy(c.position).addScaledVector(f, .30).addScaledVector(r, .10); t.g.position.y -= .06; t.v.copy(f).multiplyScalar(7.0).add(v(me.v.x * .5, 1.9, me.v.z * .5)); t.w.set(7 + R() * 4, 3 - R() * 6, 2 - R() * 4); s.snd.play('swing', { vol: .5, rate: 1.3 });
  }
  fly(t, dt) {                                     // a thrown tin: falls, knocks against furniture and walls, skids and lies still
    const W = this.s.walk, p = t.g.position; for (let n = Math.ceil(dt / .008), h = dt / n, i = 0; i < n; i++) {
      const o = p.clone(); t.v.y -= 9.8 * h; p.addScaledVector(t.v, h); let hit = 0;
      for (const L of [W.hits, W.extra]) for (const b of L) { if (b.off || p.x < b.x0 - RT || p.x > b.x1 + RT || p.z < b.z0 - RT || p.z > b.z1 + RT || p.y < b.y0 - RT || p.y > b.y1 + RT) continue; if (o.y >= b.y1 + RT - .004) { p.y = b.y1 + RT; hit = Math.max(hit, -t.v.y); t.v.y = Math.abs(t.v.y) * .24; t.v.x *= .6; t.v.z *= .6; } else if (o.y <= b.y0 - RT + .004) { p.y = o.y; t.v.y = -Math.abs(t.v.y) * .2; } else { const x = o.x <= b.x0 - RT || o.x >= b.x1 + RT; hit = Math.max(hit, Math.abs(x ? t.v.x : t.v.z)); if (x) { p.x = o.x; t.v.x *= -.28; } else { p.z = o.z; t.v.z *= -.28; } t.v.x *= .7; t.v.z *= .7; } }
      const g = W.ground(p.x, p.z, p.y + .1, true) + RT, top = p.y > 2.9 ? 5.66 : 2.66; if (p.y < g) { p.y = g; hit = Math.max(hit, -t.v.y); t.v.y = Math.abs(t.v.y) * .24; if (t.v.y < .25) t.v.y = 0; t.v.x *= .72; t.v.z *= .72; t.w.multiplyScalar(.5); t.down = true; } else t.down = false; if (p.y > top && o.y <= top) { p.y = o.y; t.v.y = -Math.abs(t.v.y) * .2; }
      if (hit > 1.1 && t.hits < 3) { this.s.snd.play('tin', { at: p.clone(), vol: clamp(hit / 4, .25, 1.3) * (t.hits ? .45 : 1.2), rate: .96 + R() * .1 }); t.hits++; }
    }
    const e = t.g.rotation, sp = t.v.length(); if (t.v.y === 0 || t.down) { const k = 1 - Math.exp(-dt * 14); e.x += (Math.round(e.x / Math.PI) * Math.PI - e.x) * k; e.z += (Math.round(e.z / Math.PI) * Math.PI - e.z) * k; } else { e.x += t.w.x * dt; e.z += t.w.z * dt; } e.y += t.w.y * dt; t.still = sp < .22 ? (t.still ?? 0) + dt : 0; if (t.still > .12) { e.x = Math.round(e.x / Math.PI) * Math.PI; e.z = Math.round(e.z / Math.PI) * Math.PI; t.mode = 'floor'; t.still = 0; }
  }
  bait(at) {                                       // is there fish on the floor that she can smell from here?
    let b = null, bl = 11; for (const t of this.tins) { if (t.mode !== 'floor' || Math.abs(t.g.position.y - at.y) > 1.9 || t.g.position.distanceTo(at) > 9) continue; const w = this.s.nav.path(at, t.g.position); if (w && w.len < bl) { bl = w.len; b = t; } } return b;
  }
  // ---- the rosary ----
  save() { if (!this.whole || !['day', 'night'].includes(this.s.phase)) return false; this.whole = false; this.s.run(this.strike()); return true; }
  *strike() {                                      // it has you, and you hold the cross up to its face. Once
    const s = this.s, m = s.me, H = s.hunter, M = H.mon, S = s.snd; if (m.hid) { s.leaveHide(); m.ok = 1; } m.stuck = 1.0; s.using = 'rosary'; s.vmS = 'rosary'; s.vmK = .55; this.burn = 0; S.play('grab', { vol: 1.2 }); M.play('scream', .12); H.roar(1.3); s.shock = .7; const t0 = s.T; let was = t0, lit = false; const f = v(H.m.at.x - m.p.x, 0, H.m.at.z - m.p.z); if (f.lengthSq() < 1e-4) f.copy(m.dir).setY(0); f.normalize(); H.m.yaw = Math.atan2(-f.x, -f.z); M.rotation.set(0, H.m.yaw, 0);
    while (s.T - t0 < 1.15) { const t = s.T - t0, dt = Math.max(0, s.T - was); was = s.T; if (t < .75) { const h = H.head(), e = s.eye, k = 1 - Math.exp(-dt * 24), y = Math.atan2(-(h.x - e.x), -(h.z - e.z)); m.yaw += Math.atan2(Math.sin(y - m.yaw), Math.cos(y - m.yaw)) * k; m.pitch += (Math.atan2(h.y - .07 - e.y, Math.hypot(h.x - e.x, h.z - e.z)) - m.pitch) * k; }
      this.burn = t < .36 ? ss(.06, .36, t) * .16 : Math.exp(-(t - .36) * 3.4) * 1.6; if (!lit && t > .36) { lit = true; this.flash = 1; s.shock = 1; S.play('sear', { vol: 1.5 }); S.play('beads', { vol: 1.2, delay: .05 }); S.play('fearscream', { at: () => M.mouth(), vol: 1.2, delay: .08 }); H.scorch(f.clone().multiplyScalar(3.4)); this.scatter(f); } yield 0; }
    this.burn = 0; if (s.using === 'rosary') s.using = null; m.stuck = 0; s.note('The rosary burns its face, and breaks. Run!', 4.5);
  }
  scatter(f) { const c = this.s.cam, r = v(-f.z, 0, f.x), o = c.position.clone().addScaledVector(f, .34).addScaledVector(r, -.10).add(v(0, -.14, 0)); this.bt = 0; this.beads.visible = true; this.bf = this.s.me.y; for (const q of this.bp) { q.p.copy(o).add(v((R() - .5) * .08, (R() - .5) * .14, (R() - .5) * .08)); q.v.copy(f).multiplyScalar(.2 + R() * 1.5).addScaledVector(r, (R() - .5) * 2.4).add(v(0, .3 + R() * 1.9, 0)); } }
  // ---- what it hears ----
  caughtBreath(n) { const s = this.s; s.shock = .35; if (n < 2) s.note('It heard you breathe. Hold it!', 3); else { s.note('It knows you are there. Get out! Run!', 3); s.snd.play('stinger', { v: 1 }); } }
  noise(dt) {                                      // at night a long run through the house is an invitation
    const s = this.s, H = s.hunter, me = s.me; if (s.phase !== 'night' || s.day < 2 || H.busy || s.scene_ || s.mute || s.canSleep || s.cut || me.hid) { if (H.hunting) this.din = 0; else this.din = Math.max(0, this.din - dt / 12); return; }
    const loud = me.run && me.speed > 1.6; this.din = clamp(this.din + (loud ? dt / 8.5 : -dt / 12), 0, 1); if (this.din > .55 && !this.warned) { this.warned = true; s.snd.play('creak', { at: v(me.p.x, me.y + 2.8, me.p.z), vol: 1.4 }); s.snd.play('snuffle', { at: s.behind(7), vol: 1.6, lp: 2400 }); s.note('Something heard you running. Walk.', 4); } if (this.din < .15) this.warned = false;
    if (this.din >= 1 && !this.heard) { this.heard = 1; this.din = 0; s.snd.play('howl', { at: s.behind(10), vol: 1.8, lp: 3000 }); H.hunt(); s.note('It heard you. Hide!', 4); }
  }
  // ---- every frame ----
  update(dt) {
    const s = this.s, me = s.me; if (this.arm) { this.arm -= dt; if (this.arm <= .12 && s.using === 'tin') { s.using = null; this.release(); } if (this.arm <= 0) this.arm = 0; } for (const t of this.tins) if (t.mode === 'air') this.fly(t, dt); this.flash = Math.max(0, this.flash - dt * 1.7);
    if (this.bt < 7) { this.bt += dt; const M = this.M4 ??= new THREE.Matrix4(), k = clamp((7 - this.bt) / .8); this.bp.forEach((q, i) => { q.v.y -= 9.8 * dt; q.p.addScaledVector(q.v, dt); const g = this.bf + .0058; if (q.p.y < g) { q.p.y = g; q.v.y = Math.abs(q.v.y) * .42; if (q.v.y < .2) q.v.y = 0; q.v.x *= .86; q.v.z *= .86; } this.beads.setMatrixAt(i, M.makeScale(k, k, k).setPosition(q.p)); }); this.beads.instanceMatrix.needsUpdate = true; if (this.bt >= 7) this.beads.visible = false; }
    this.noise(dt); const tired = 1 - me.wind, hide = me.hid && s.hunter.hunting; if (!me.still) { const k = Math.max(tired > .2 ? (tired - .2) * 1.15 : 0, hide ? .30 : 0, me.gasp > 0 ? .9 : 0); if (k > .01) s.snd.hold('mine', 'pant', k, { ease: .25, rate: 1 + .18 * tired }); }
  }
  hud(on) {
    const s = this.s, me = s.me, H = s.hunter, hid = !!me.hid, show = on && (hid ? H.hunting || me.lungs < .98 : me.wind < .98), b = $('#breath'), k = hid ? me.lungs : me.wind; b.className = show ? (me.gasp > 0 || k < .22 ? 'on low' : 'on') : ''; if (show) b.firstChild.style.width = k * 100 + '%';
    const q = $('#kit'), L = s.phase === 'dawn' || !on ? '' : `Rosary: ${this.whole ? 'whole' : 'broken'}` + (this.count ? `\nSardines: ${this.count}  (R: throw)` : ''); if (q.textContent !== L) q.textContent = L; q.classList.toggle('lost', !this.whole); $('#burn').style.opacity = this.flash * this.flash;
  }
}
