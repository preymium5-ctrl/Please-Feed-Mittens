import * as THREE from 'three';
import { v } from './rig.js';
/* Blood: strings that stretch and drip from set points, flying drops, and splats that stay on the floor and hallway walls. */
const A = v(0, 0, 0), R = Math.random, UP = v(0, 1, 0), Q = new THREE.Quaternion(), M = new THREE.Matrix4(), ZERO = new THREE.Matrix4().makeScale(0, 0, 0), D = 600, SP = 520;
export function splatTex(seed) {
  const s = 256, c = document.createElement('canvas'); c.width = c.height = s; const x = c.getContext('2d'); let k = seed; const r = () => (k = (k * 16807) % 2147483647) / 2147483647; x.fillStyle = '#000'; x.fillRect(0, 0, s, s); x.fillStyle = '#fff';
  x.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.2832, q = 58 + 9 * Math.sin(a * 3 + seed) + 6 * Math.sin(a * 7 + seed * 2) + r() * 5; x.lineTo(128 + Math.cos(a) * q, 128 + Math.sin(a) * q); } x.fill();
  for (let i = 0; i < 16; i++) { const a = r() * 6.28, q = 66 + r() * 52, z = 2 + r() * 7; x.beginPath(); x.ellipse(128 + Math.cos(a) * q, 128 + Math.sin(a) * q, z * (1.2 + r()), z, a, 0, 6.3); x.fill(); if (r() < .4) { x.lineWidth = z * .7; x.strokeStyle = '#fff'; x.beginPath(); x.moveTo(128 + Math.cos(a) * 50, 128 + Math.sin(a) * 50); x.lineTo(128 + Math.cos(a) * q, 128 + Math.sin(a) * q); x.stroke(); } }
  return new THREE.CanvasTexture(c);
}
export class Blood extends THREE.Group {
  constructor(bounds = { x: 1.148, doorZ: [-2.1, -1.1] }) {
    super(); this.b = bounds; this.drops = []; this.pours = []; this.strings = []; this.sinews = []; this.n = 0; const wet = { color: 0x5a0205, roughness: .12, metalness: 0 };
    this.dm = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), new THREE.MeshStandardMaterial(wet), D); this.sm = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, .5, 1, 7).translate(0, -.5, 0), this.dm.material, 60); this.dm.castShadow = true;
    this.sp = [1, 2, 3].map(i => { const m = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0x5e0306, roughness: .10, alphaMap: splatTex(i * 7919), alphaTest: .4, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), SP / 3 | 0); m.receiveShadow = true; m.list = []; m.head = 0; return m; });
    for (const m of [this.dm, this.sm, ...this.sp]) { m.frustumCulled = false; for (let i = 0; i < m.count; i++) m.setMatrixAt(i, ZERO); this.add(m); }
  }
  clear() { this.drops.length = this.pours.length = this.sinews.length = 0; for (const m of this.sp) { m.list = []; m.head = 0; for (let i = 0; i < m.count; i++) m.setMatrixAt(i, ZERO); m.instanceMatrix.needsUpdate = true; } }
  drop(p, vel, r) { if (this.drops.length >= D) this.drops.shift(); this.drops.push({ p: p.clone(), v: vel.clone(), r }); }
  burst(p, dir, n = 60, speed = 3, spread = .8) { for (let i = 0; i < n; i++) this.drop(p.clone().add(v(R() - .5, R() - .5, R() - .5).multiplyScalar(.06)), dir.clone().add(v(R() - .5, R() - .5, R() - .5).multiplyScalar(spread * 2)).multiplyScalar(speed * (.25 + R() * .9)), .002 + R() * R() * .009); }
  pour(fn, dur, rate = 60) { this.pours.push({ fn, t: 0, dur, rate, acc: 0 }); }                 // fn() -> {p, d}
  dripFrom(list) { this.strings = list.map((fn, i) => ({ fn, t: R() * 2, wait: .3 + R() * 1.6, len: .04 + R() * .09, on: true })); }
  sinew(fa, fb, n = 9, max = .42) { for (let i = 0; i < n; i++) this.sinews.push({ fa, fb, o: v(R() - .5, R() - .5, R() - .5).multiplyScalar(.085), max: max * (.35 + R() * .9), r: .0016 + R() * .0038 }); }   // strands that stretch between a wound and the torn part, then snap
  smear(p, n) { this.splat(p.clone().add(v(0, (R() - .5) * .05, (R() - .5) * .16)), n, .10 + R() * .10); }
  splat(p, n, size) {
    const m = this.sp[this.n++ % 3]; for (const s of m.list) if (s && s.n.dot(n) > .9 && s.p.distanceToSquared(p) < (s.size * .22) ** 2 && s.size < .55) { s.to = Math.min(.55, Math.hypot(s.to, size * .55)); return; }   // drops on a puddle make it grow
    m.list[m.head] = { p: p.clone().addScaledVector(n, .0015 + (this.n % 40) * .00006), n: n.clone(), q: new THREE.Quaternion().setFromUnitVectors(v(0, 0, 1), n).multiply(new THREE.Quaternion().setFromAxisAngle(v(0, 0, 1), R() * 6.28)), size: size * .3, to: size, asp: .75 + R() * .5, i: m.head, live: true }; m.head = (m.head + 1) % m.count;
  }
  update(dt, active) {
    for (const s of this.strings) { if (!active) { s.cur = 0; continue; } s.t += dt; const k = s.t / s.wait; s.cur = s.len * Math.min(1, k) ** 1.8; if (k >= 1) { const p = s.fn(); p.y -= s.cur; this.drop(p, v(0, -.1, 0), .0042 + R() * .0028); s.t = 0; s.wait = .35 + R() * 1.5; s.len = .03 + R() * .11; } }
    for (let i = 24; i < 60; i++) this.sm.setMatrixAt(i, ZERO); let si = 24;
    this.sinews = this.sinews.filter(s => { const a = s.fa().add(s.o), b = s.fb().add(s.o), d = b.clone().sub(a), L = d.length(); if (L > s.max) { this.onSnap?.(a); this.drop(a.lerp(b, .5), v(0, -.3, 0), .004); return false; } if (si < 60 && L > .004) this.sm.setMatrixAt(si++, M.compose(a, Q.setFromUnitVectors(v(0, -1, 0), d.divideScalar(L)), v(s.r * (1 - .6 * L / s.max), L, s.r * (1 - .6 * L / s.max)))); return true; });
    this.strings.forEach((s, i) => { if (!s.cur) { this.sm.setMatrixAt(i, ZERO); return; } const p = s.fn(); this.sm.setMatrixAt(i, M.compose(p, Q.identity(), v(.0021, s.cur, .0021))); }); this.sm.instanceMatrix.needsUpdate = true;
    this.pours = this.pours.filter(o => { o.t += dt; o.acc += dt * o.rate * (1 - o.t / o.dur) * (.55 + .45 * Math.sin(o.t * 9)); while (o.acc > 1) { o.acc--; const { p, d } = o.fn(); this.drop(p, d.clone().multiplyScalar(.5 + R() * .8).add(v(R() - .5, R() - .5, R() - .5).multiplyScalar(.5)), .003 + R() * .006); } return o.t < o.dur; });
    const W = this.b.x; this.drops = this.drops.filter(o => { o.v.y -= 9.8 * dt; const px = o.p.x; if (this.solid) A.copy(o.p); o.p.addScaledVector(o.v, dt); const s = o.r * (9 + R() * 9);
      const fl = this.floor ? this.floor(o.p) : 0; if (o.p.y < fl + .002) { this.onSplat?.(o.p, s); this.splat(v(o.p.x, fl, o.p.z), UP, s); return false; } if (this.solid) { const h = this.solid(A, o.p); if (h) { if (!h.gone) { this.onSplat?.(o.p, s); this.splat(h.p, h.n, s * .8); } return false; } return true; }
      if (Math.abs(o.p.x) > W && Math.abs(px) <= W && !(o.p.x < 0 && o.p.z > this.b.doorZ[0] && o.p.z < this.b.doorZ[1])) { this.onSplat?.(o.p, s); this.splat(v(Math.sign(o.p.x) * W, o.p.y, o.p.z), v(-Math.sign(o.p.x), 0, 0), s * .8); return false; } return true; });
    for (let i = 0; i < D; i++) { const o = this.drops[i]; if (!o) { if (i >= (this.last || 0)) break; this.dm.setMatrixAt(i, ZERO); continue; } const L = o.v.length(); this.dm.setMatrixAt(i, M.compose(o.p, L > .01 ? Q.setFromUnitVectors(UP, o.v.clone().divideScalar(L)) : Q.identity(), v(o.r, o.r * (1 + Math.min(3, L * .5)), o.r))); } this.last = this.drops.length; this.dm.instanceMatrix.needsUpdate = true;
    for (const m of this.sp) { let ch = false; for (const s of m.list) if (s?.live || s?.to > s?.size + .001) { s.size += (s.to - s.size) * Math.min(1, dt * 9); if (s.to - s.size < .001) s.live = false; m.setMatrixAt(s.i, M.compose(s.p, s.q, v(s.size, s.size * s.asp, 1))); ch = true; } if (ch) m.instanceMatrix.needsUpdate = true; }
  }
}
