import { v, clamp } from './rig.js';
/* A small Verlet body: points joined by sticks, pushed by gravity, hands, walls and his own muscles. Cutting a link tears a part off. */
const H = 1 / 120;
export class Ragdoll {
  constructor(walls = 1.13) { this.P = {}; this.C = []; this.pins = {}; this.muscle = {}; this.power = 0; this.walls = walls; this.acc = 0; this.hits = []; this.floor = null; this.box = null; this.solid = null; this.damp = .9965; }      // floor(x, z) and box [x0, z0, x1, z1] replace the corridor when he is somewhere else
  add(n, x, r = .05, m = 1) { this.P[n] = { x: x.clone(), p: x.clone(), r, w: 1 / m }; }
  link(a, b, tag = '', min = null, max = null) { const L = this.P[a].x.distanceTo(this.P[b].x); this.C.push({ a: this.P[a], b: this.P[b], tag, min: min ?? L, max: max ?? L }); }
  join(a, b, tag) { this.C.push({ a: this.P[a], b: this.P[b], tag, min: 0, max: 0 }); }
  cut(tag) { this.C = this.C.filter(c => c.tag !== tag); }
  kick(names, vel) { for (const n of names) this.P[n].p.addScaledVector(vel, -H); }
  step(dt, hinge) { this.acc = Math.min(this.acc + dt, .05); while (this.acc >= H) { this.acc -= H; this._sub(hinge); } }
  _sub(hinge) {
    const all = Object.entries(this.P), d = v(0, 0, 0);
    for (const [n, q] of all) {
      const vel = q.x.clone().sub(q.p).multiplyScalar(this.damp); if (vel.length() > .09) vel.setLength(.09); q.p.copy(q.x); q.x.add(vel); q.x.y -= 9.8 * H * H;
      const m = this.muscle[n]; if (m && this.power > 0) { d.copy(m).sub(q.x).multiplyScalar(this.power); q.x.add(d); q.p.addScaledVector(d, .55); }
    }
    for (let i = 0; i < 14; i++) {
      for (const n in this.pins) { const g = this.pins[n], q = this.P[n]; if (g) q.x.lerp(g.p, g.k); }
      for (const c of this.C) { d.copy(c.b.x).sub(c.a.x); const L = d.length() || 1e-6, t = clamp(L, c.min, c.max); if (Math.abs(L - t) < 1e-6) continue; const e = (L - t) / L / (c.a.w + c.b.w); c.a.x.addScaledVector(d, e * c.a.w); c.b.x.addScaledVector(d, -e * c.b.w); }
      if (i % 4 === 3) hinge?.(); if (this.solid && i % 7 === 6) for (const [, q] of all) if (this.solid(q.x, q.r)) q.p.lerp(q.x, .12);
      for (const [n, q] of all) {
        const fl = (this.floor ? this.floor(q.x.x, q.x.z, q.x.y) : 0) + q.r; if (q.x.y < fl) { if (i === 0) { const s = (q.p.y - q.x.y) / H; if (s > 1 && this.hits.length < 40) this.hits.push([n, s, q.x.clone()]); } q.x.y = fl; q.p.x += (q.x.x - q.p.x) * .10; q.p.z += (q.x.z - q.p.z) * .10; q.p.y = Math.min(q.p.y, q.x.y); }
        if (this.box) { const [a, b, c, e] = this.box; q.x.x = clamp(q.x.x, a + q.r, c - q.r); q.x.z = clamp(q.x.z, b + q.r, e - q.r); continue; } const W = this.walls - q.r; if (Math.abs(q.x.x) > W) { q.x.x = Math.sign(q.x.x) * W; q.p.y += (q.x.y - q.p.y) * .05; q.p.z += (q.x.z - q.p.z) * .05; }
      }
    }
  }
}
