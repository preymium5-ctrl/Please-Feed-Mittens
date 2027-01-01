import * as THREE from 'three';
/* Finding a way through the house. A grid per floor, joined by the two staircases; doors are not walls here, whoever walks opens them. */
const G = .2, NX = 130, NZ = 93, V = (x, y, z) => new THREE.Vector3(x, y, z), D8 = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.414], [1, -1, 1.414], [-1, 1, 1.414], [-1, -1, 1.414]];
export class Nav {
  constructor(walk, stairs, doors = []) {
    this.walk = walk; this.doors = doors; const ex = walk.extra; walk.extra = []; this.cost = [0, 3].map(y => { const c = new Float32Array(NX * NZ); for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const x = .1 + i * G, z = .1 + j * G; if (walk.blocked(x, z, y, 1.7, .225) || Math.abs(walk.ground(x, z, y) - y) > .01) continue; c[i + j * NX] = walk.blocked(x, z, y, 1.7, .40) ? 2.6 : 1; } return c; }); walk.extra = ex;
    this.stairs = stairs.map(s => { const x = (s.x0 + s.x1) / 2; return { lo: V(x, 0, s.z1 + .42), up: V(x, 3, s.z0 - .42) }; }); this.g = new Float32Array(NX * NZ); this.from = new Int32Array(NX * NZ); this.reachable();
  }
  floor(y) { return y > 1.6 ? 1 : 0; }
  cell(x, z) { return [Math.max(0, Math.min(NX - 1, Math.round((x - .1) / G))), Math.max(0, Math.min(NZ - 1, Math.round((z - .1) / G)))]; }
  reachable() {                                    // drop pockets nobody can walk into
    for (const f of [0, 1]) { const C = this.cost[f], seen = new Uint8Array(NX * NZ), q = []; for (const s of this.stairs) { const p = f ? s.up : s.lo, [i, j] = this.cell(p.x, p.z); if (!C[i + j * NX]) C[i + j * NX] = 1; q.push(i + j * NX); seen[i + j * NX] = 1; } while (q.length) { const k = q.pop(), i = k % NX, j = (k - i) / NX; for (const [a, b] of D8.slice(0, 4)) { const u = i + a, v = j + b, n = u + v * NX; if (u < 0 || v < 0 || u >= NX || v >= NZ || seen[n] || !C[n]) continue; seen[n] = 1; q.push(n); } } for (let k = 0; k < C.length; k++) if (!seen[k]) C[k] = 0; }
  }
  free(x, z, f, max = 9) { const C = this.cost[f], [i, j] = this.cell(x, z); let best = -1, bd = 1e9; for (let b = -max; b <= max; b++) for (let a = -max; a <= max; a++) { const u = i + a, v = j + b; if (u < 0 || v < 0 || u >= NX || v >= NZ) continue; const n = u + v * NX, d = a * a + b * b; if (C[n] && d < bd) { bd = d; best = n; } } return best; }
  at(n) { return [.1 + (n % NX) * G, .1 + Math.floor(n / NX) * G]; }
  flat(ax, az, bx, bz, f) {                        // way on one floor -> { pts, len }
    const C = this.cost[f], a = this.free(ax, az, f), b = this.free(bx, bz, f); if (a < 0 || b < 0) return null; const g = this.g.fill(1e9), from = this.from, bi = b % NX, bj = Math.floor(b / NX), H = [], h = n => { const x = Math.abs(n % NX - bi), y = Math.abs(Math.floor(n / NX) - bj); return Math.max(x, y) + .414 * Math.min(x, y); };
    const push = (n, k) => { let i = H.length; H.push([k, n]); while (i) { const p = (i - 1) >> 1; if (H[p][0] <= H[i][0]) break; [H[p], H[i]] = [H[i], H[p]]; i = p; } }, pop = () => { const t = H[0], e = H.pop(); if (H.length) { H[0] = e; let i = 0; for (;;) { const l = i * 2 + 1; if (l >= H.length) break; const m = l + 1 < H.length && H[l + 1][0] < H[l][0] ? l + 1 : l; if (H[i][0] <= H[m][0]) break; [H[m], H[i]] = [H[i], H[m]]; i = m; } } return t; };
    g[a] = 0; from[a] = -1; push(a, h(a)); while (H.length) { const [k, n] = pop(); if (n === b) break; if (k > g[n] + h(n) + 1e-3) continue; const i = n % NX, j = Math.floor(n / NX); for (const [p, q, w] of D8) { const u = i + p, v = j + q; if (u < 0 || v < 0 || u >= NX || v >= NZ) continue; const m = u + v * NX; if (!C[m] || (w > 1 && (!C[u + j * NX] || !C[i + v * NX]))) continue; const s = g[n] + w * (C[m] + C[n]) / 2; if (s < g[m] - 1e-4) { g[m] = s; from[m] = n; push(m, s + h(m)); } } }
    if (g[b] > 1e8) return null; const cells = []; for (let n = b; n >= 0; n = from[n]) cells.unshift(n); const pts = [cells[0]]; let i = 0; while (i < cells.length - 1) { let j = Math.min(cells.length - 1, i + 42); while (j > i + 1 && !this.clear(cells[i], cells[j], C)) j--; pts.push(cells[j]); i = j; } const y = f * 3, out = pts.map(n => { const [x, z] = this.at(n); return V(x, y, z); }); if (C[this.cell(bx, bz)[0] + this.cell(bx, bz)[1] * NX]) { out[out.length - 1].set(bx, y, bz); } return { pts: out, len: g[b] * G };
  }
  clear(a, b, C) { const [ax, az] = this.at(a), [bx, bz] = this.at(b), l = Math.hypot(bx - ax, bz - az), n = Math.ceil(l / .1); let tight = 0; for (let i = 0; i <= n; i++) { const [u, v] = this.cell(ax + (bx - ax) * i / n, az + (bz - az) * i / n), c = C[u + v * NX]; if (!c) return false; if (c > 1) tight++; } return tight < n * .45 || l < .5; }
  on(p) {                                          // which staircase is this on? The first and last step count too, or whoever starts down is sent back up to start again
    if (p.y < .2 || p.y > 2.8) return this.stairs.find(s => Math.abs(p.x - s.lo.x) < .5 && p.z > s.up.z + .05 && p.z < s.lo.z - .05 && Math.abs(p.y - 3 * Math.min(1, Math.max(0, (s.lo.z - .42 - p.z) / (s.lo.z - s.up.z - .84)))) < .5) ?? null; return this.stairs.reduce((m, s) => Math.abs(s.lo.x - p.x) < Math.abs(m.lo.x - p.x) ? s : m); }
  path(a, b) {
    const sa = this.on(a), sb = this.on(b); if (sa && sa === sb) return { pts: [V(b.x, b.y, b.z)], len: Math.abs(a.z - b.z) };
    if (sa || sb) { let best = null; const s = sa ?? sb, p = sa ? a : b; for (const e of [s.lo, s.up]) { const w = sa ? this.path(e, b) : this.path(a, e), l = w && w.len + Math.hypot(p.z - e.z, p.y - e.y); if (w && (!best || l < best.len)) best = { len: l, pts: sa ? [e.clone(), ...w.pts] : [...w.pts, V(b.x, b.y, b.z)] }; } return best; }
    const f = this.floor(a.y), h = this.floor(b.y); if (f === h) return this.flat(a.x, a.z, b.x, b.z, f); let best = null; for (const s of this.stairs) { const p = f ? s.up : s.lo, q = f ? s.lo : s.up, u = this.flat(a.x, a.z, p.x, p.z, f); if (!u || (best && u.len > best.len)) continue; const w = this.flat(q.x, q.z, b.x, b.z, h); if (!w) continue; const len = u.len + 5.5 + w.len; if (!best || len < best.len) best = { pts: [...u.pts, q.clone(), ...w.pts], len }; } return best;
  }
  any(box, floor, tries = 30) { for (let k = 0; k < tries; k++) { const x = box[0] + .3 + Math.random() * (box[2] - box[0] - .6), z = box[1] + .3 + Math.random() * (box[3] - box[1] - .6), [i, j] = this.cell(x, z); if (this.cost[floor][i + j * NX] === 1) return V(x, floor * 3, z); } const n = this.free((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, floor, 14); if (n < 0) return null; const [x, z] = this.at(n); return V(x, floor * 3, z); }
  sees(a, b) {                                     // a clear line between two points, walls and shut doors considered
    const d = b.clone().sub(a), l = d.length(); if (l < .05) return true; d.divideScalar(l); if (this.walk.sight(a, d, l) < l - .08) return false; for (const e of this.doors) { if (e.open > .35 || Math.abs((e.mid.y - 1.05) - Math.min(a.y, b.y) + 1.2) > 2.4) continue; const X = e.axis === 'x', p = X ? a.z - e.line : a.x - e.line, q = X ? b.z - e.line : b.x - e.line; if (p * q >= 0) continue; const t = p / (p - q), u = X ? a.x + (b.x - a.x) * t : a.z + (b.z - a.z) * t; if (Math.abs(u - e.c) < e.w / 2 + .03) return false; } return true;
  }
}
const crosses = (a, b, e) => { const X = e.axis === 'x', p = (X ? a.z : a.x) - e.line, q = (X ? b.z : b.x) - e.line; if (p * q > 0 || p === q) return false; const t = p / (p - q), u = X ? a.x + (b.x - a.x) * t : a.z + (b.z - a.z) * t; return Math.abs(u - e.c) < e.w / 2 + .1; };
export class Mover {                               // walks along a way: turns, opens doors, climbs stairs
  constructor(nav) { this.nav = nav; this.at = V(0, 0, 0); this.yaw = 0; this.path = []; this.left = 0; this.wait = 0; this.speed = 0; this.onDoor = null; }
  put(p, yaw = this.yaw) { this.at.copy(p); this.yaw = yaw; this.path = []; this.wait = 0; this.speed = 0; return this; }
  go(p) { const w = this.nav.path(this.at, p); let i = 0; while (w && i < w.pts.length - 1 && w.pts[i].distanceTo(this.at) < .25) i++; this.path = w ? w.pts.slice(i) : [];          // what is already underfoot is not worth turning back for
    this.len = w?.len ?? 1e9; return !!w; }
  get busy() { return this.path.length > 0; }
  face(p, dt, turn = 6) { return this.turn(Math.atan2(p.x - this.at.x, p.z - this.at.z), dt, turn); }
  turn(want, dt, k = 6) { const d = Math.atan2(Math.sin(want - this.yaw), Math.cos(want - this.yaw)); this.yaw += d * Math.min(1, dt * k); return Math.abs(d); }
  step(dt, speed, turn = 8) {
    this.speed = 0; if (!this.path.length) return false; if (this.wait > 0) { this.wait -= dt; return true; }
    const q = this.path[0], dx = q.x - this.at.x, dz = q.z - this.at.z, l = Math.hypot(dx, dz); if (l < .02) { this.path.shift(); return this.path.length > 0; }
    for (const e of this.nav.doors) { if (e.open > .55 || Math.abs(e.box.y0 - this.at.y) > .6) continue; const d = Math.hypot(e.mid.x - this.at.x, e.mid.z - this.at.z); if (d > .95) continue; if (e.still || !(crosses(this.at, q, e) || (this.path[1] && crosses(q, this.path[1], e)))) continue; const w = this.onDoor?.(e) ?? .25; this.wait = w; return true; }
    const off = this.turn(Math.atan2(dx, dz), dt, turn), s = Math.min(l, speed * dt * Math.max(.15, 1 - off * .75)); this.at.x += dx / l * s; this.at.z += dz / l * s; this.at.y += (this.nav.walk.ground(this.at.x, this.at.z, this.at.y) - this.at.y) * Math.min(1, dt * 14); this.speed = s / Math.max(dt, 1e-4); if (l - s < .03) this.path.shift(); return true;
  }
}
