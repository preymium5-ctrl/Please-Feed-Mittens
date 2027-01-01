/* Walking and bumping into things. No graphics in here, so the tests can run it on its own. */
export const RAD = .23, TALL = 1.7, STEP = .34;
export class Walk {
  constructor(info) { this.hits = info.hits.map(([x0, y0, z0, x1, y1, z1]) => ({ x0, y0, z0, x1, y1, z1 })); this.st = info.stairs; this.rooms = info.rooms; this.extra = []; }   // extra: door leaves
  ground(x, z, y, tread = false) {                // height of the floor under your feet: the highest one you could step onto. tread: the real steps, not the slope over them
    let g = 0, hole = false; for (const s of this.st) {
      const [vx0, vx1, vz0, vz1] = s.void; if (x > s.x0 - .1 && x < s.x1 + .04 && z > s.z0 && z < s.z1 + .02) { const h = Math.min(3, s.rise * (tread ? Math.floor(1 + (s.z1 - z) / s.run) : 1 + (s.z1 - z) / s.run)); if (h <= y + STEP) g = h; }
      if (x > vx0 - .02 && x < vx1 && z > vz0 && z < vz1) hole = true;
    } if (3 <= y + STEP && !hole) g = 3; return g;
  }
  blocked(x, z, y, tall = TALL, r = RAD) { for (const l of [this.hits, this.extra]) for (const b of l) { if (b.y1 <= y + STEP || b.y0 >= y + tall || b.off) continue; const dx = x - Math.min(b.x1, Math.max(b.x0, x)), dz = z - Math.min(b.z1, Math.max(b.z0, z)); if (dx * dx + dz * dz < r * r) return b; } return null; }
  slide(p, y, tall = TALL) {                      // push the point out of anything solid
    for (let k = 0; k < 5; k++) {
      let any = false; for (const l of [this.hits, this.extra]) for (const b of l) {
        if (b.y1 <= y + STEP || b.y0 >= y + tall || b.off) continue; const cx = Math.min(b.x1, Math.max(b.x0, p.x)), cz = Math.min(b.z1, Math.max(b.z0, p.z)), dx = p.x - cx, dz = p.z - cz, d2 = dx * dx + dz * dz; if (d2 >= RAD * RAD) continue; any = true;
        if (d2 > 1e-9) { const d = Math.sqrt(d2), k2 = (RAD + 1e-4) / d; p.x = cx + dx * k2; p.z = cz + dz * k2; }
        else { const e = [[p.x - b.x0, 'x', b.x0 - RAD], [b.x1 - p.x, 'x', b.x1 + RAD], [p.z - b.z0, 'z', b.z0 - RAD], [b.z1 - p.z, 'z', b.z1 + RAD]].sort((a, c) => a[0] - c[0])[0]; p[e[1]] = e[2]; }
      } if (!any) return p;
    } return p;
  }
  move(p, y, dx, dz, tall) { const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .08)); for (let i = 0; i < n; i++) { const ox = p.x, oz = p.z; p.x += dx / n; p.z += dz / n; this.slide(p, y, tall); if (this.blocked(p.x, p.z, y, tall, RAD - .02)) { p.x = ox; p.z = oz; } y = this.ground(p.x, p.z, y); } return y; }
  room(x, z, y) { const f = y > 1.9 ? 1 : 0; let best = null; for (const r of this.rooms) { const [a, b, c, d] = r.box; if (r.floor === f && x >= a && x <= c && z >= b && z <= d && (!best || (c - a) * (d - b) < best.a)) best = { r, a: (c - a) * (d - b) }; } return best?.r ?? null; }
  sight(o, d, far) {                              // distance to the first wall-like thing along a ray
    let best = far; for (const b of this.hits) { if (b.y1 - b.y0 < 1.9) continue; let t0 = 0, t1 = best; for (const [q, v, lo, hi] of [[o.x, d.x, b.x0, b.x1], [o.y, d.y, b.y0, b.y1], [o.z, d.z, b.z0, b.z1]]) { if (Math.abs(v) < 1e-7) { if (q < lo || q > hi) { t1 = -1; break; } continue; } const a = (lo - q) / v, c = (hi - q) / v; t0 = Math.max(t0, Math.min(a, c)); t1 = Math.min(t1, Math.max(a, c)); if (t0 > t1) break; } if (t0 <= t1 && t1 >= 0 && t0 > 0) best = Math.min(best, t0); } return best;
  }
}
