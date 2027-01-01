import * as THREE from 'three';
import { v } from './rig.js';
/* Where she kills you: the scene in day4.js is worked out in its own small space (you at 0, she comes from -z, a wall at x = 1.15).
   This finds the place in the house, as near as possible to where she caught you, that this space can be laid over: turned so that a real wall is the one she slams you into, or in the open when no wall is near. */
const { sin, cos, abs, PI, hypot, min, max } = Math, WALLX = 1.15;
export const YOU = [.05, -.20], HER = [.05, -1.74], SCARE = [.05, -1.58];
// circles that must be free, in the scene's space: x, z, radius
const ROOM = [[.05, -1.95, .22], [.05, -1.70, .28], [.05, -1.35, .28], [.22, -.95, .24], [.05, -.20, .22], [.05, -.62, .22], [.62, -1.05, .20], [.45, -.55, .20], [-.30, -.95, .18]], OPEN = [[.98, -1.05, .22], [.95, -.70, .18]];
export class Spot {
  constructor(x, y, z, yaw, wall) { this.t = v(x, y, z); this.yaw = yaw; this.wall = wall; this.c = cos(yaw); this.s = sin(yaw); this.q = new THREE.Quaternion().setFromAxisAngle(v(0, 1, 0), yaw); }
  out(p) { const x = p.x, z = p.z; p.x = x * this.c + z * this.s + this.t.x; p.z = -x * this.s + z * this.c + this.t.z; p.y += this.t.y; return p; }       // scene -> house
  in(p) { const x = p.x - this.t.x, z = p.z - this.t.z; p.x = x * this.c - z * this.s; p.z = x * this.s + z * this.c; p.y -= this.t.y; return p; }              // house -> scene
  dir(d) { const x = d.x, z = d.z; d.x = x * this.c - z * this.s; d.z = x * this.s + z * this.c; return d; }
  at([x, z], y = 0) { return this.out(v(x, y, z)); }
}
export function findSpot(o) {
  let best = search(o); const { p, her, nav, walk } = o, y = p.y > 1.5 ? 3 : 0; if (best.score > 2.4 && nav) {      // a cupboard, a toilet, a narrow stair: she pulls you out to where there is room
    const near = []; for (const r of [.7, 1.2, 1.8, 2.4, 3.1, 3.8]) for (let k = 0; k < 10; k++) { const a = k / 10 * 2 * PI + r, q = v(p.x + sin(a) * r, y, p.z + cos(a) * r); if (walk.room(q.x, q.z, y) && walk.ground(q.x, q.z, y) === y && !walk.blocked(q.x, q.z, y, 1.9, .3)) near.push([r, q]); }
    let n = 0; for (const [r, q] of near) { if (r * .8 > best.score || n > 8 || best.score < 1.9) break; const w = nav.path(p.clone().setY(y), q); if (!w || w.len > r * 1.6 + 1.2) continue; n++; const s = search({ ...o, p: q, her: q.clone().add(her).sub(p) }); s.score += r * .8; s.moved += r; if (s.score < best.score) best = s; }
  } return finish(best, o);
}
// a place chosen by hand: t is the scene's origin, with the wall at +x
export function fixedSpot(x, y, z, yaw, o) { const s = new Spot(x, y, z, yaw, true), near = b => b.x1 > x - 7 && b.x0 < x + 7 && b.z1 > z - 7 && b.z0 < z + 7 && b.y1 > y + .05 && b.y0 < y + 2.4, W = Object.create(o.walk); W.hits = o.walk.hits.filter(near); W.extra = o.walk.extra.filter(near); s.W = W; s.moved = 0; return finish(s, o); }
function search({ walk, p, her }) {
  const y = p.y > 1.5 ? 3 : 0, best = { s: 1e9 }, th0 = Math.atan2(p.x - her.x, p.z - her.z), near = b => b.x1 > p.x - 6 && b.x0 < p.x + 6 && b.z1 > p.z - 6 && b.z0 < p.z + 6 && b.y1 > y + .05 && b.y0 < y + 2.4;
  const W = Object.create(walk); W.hits = walk.hits.filter(near); W.extra = walk.extra.filter(near); const eye = v(p.x, y + 1.5, p.z), see = (a, b) => { const d = b.clone().sub(a), l = d.length(); return l < .05 || W.sight(a, d.divideScalar(l), l) > l - .01; }, home = walk.room(p.x, p.z, y);
  const from = (yaw, x, z) => { const s = new Spot(0, y, 0, yaw, false), o = s.at(YOU); s.t.x = x - o.x; s.t.z = z - o.z; return s; };
  const rate = (s, wall) => {
    const you = s.at(YOU, 1.5), g = s.at(HER, 1.5), turn = abs(((s.yaw - th0) % (2 * PI) + 3 * PI) % (2 * PI) - PI); let c = hypot(you.x - p.x, you.z - p.z) * 1.0 + turn * .30 + (wall ? 0 : .55); if (c > best.s) return; if (!see(eye, you)) return;
    for (const [x, z, r] of wall ? ROOM : [...ROOM, ...OPEN]) { const q = s.at([x, z]), R = walk.room(q.x, q.z, y); if (W.blocked(q.x, q.z, y, 1.9, r)) c += 1.6; if (abs(walk.ground(q.x, q.z, y) - y) > .02) c += 3; if (!R) c += 2; else if (R !== home) c += .25; if (c > best.s) return; } if (!see(you, g)) c += 2.5; if (c < best.s) Object.assign(best, { s: c, spot: s, wall });
  };
  const steps = [0, .3, -.3, .6, -.6, .95, -.95, 1.35, -1.35];
  for (let k = 0; k < 4; k++) { const yaw = k * PI / 2; for (const dz of steps) { const s = from(yaw, p.x + sin(yaw) * dz, p.z + cos(yaw) * dz), d = [[-1.45, 1.5], [-1.05, 1.5], [-.65, 1.5], [-1.05, 2.0], [-1.05, 1.0]].map(([z, h]) => W.sight(s.at([.05, z], h), v(s.c, 0, -s.s), 3)), lo = min(...d); if (lo > 2.4 || max(...d) - lo > .05) continue; const sh = .05 + lo - WALLX; s.t.x += s.c * sh; s.t.z -= s.s * sh; s.wall = true; rate(s, true); } }
  for (let k = 0; k < 16; k++) for (const a of [0, .35, -.35, .8, -.8]) for (const b of [0, .35, -.35, .8, -.8]) rate(from(th0 + k * PI / 8, p.x + a, p.z + b), false);
  const s = best.spot ?? from(th0, p.x, p.z); s.score = best.s; s.moved = hypot(s.at(YOU).x - p.x, s.at(YOU).z - p.z);
  s.W = W; return s;
}
function finish(s, { walk, house }) {
  const W = s.W, y = s.t.y; if (s.wall) s.t.y = y;
  // the wall as it is really drawn: panelling and frames stand out from the box you bump into
  if (s.wall) { const ray = new THREE.Raycaster(), D = v(s.c, 0, -s.s), hit = []; ray.far = 1.6; const R = s.at([.4, -1.05]), r = walk.room(R.x, R.z, y)?.id, L = house.shots.filter(o => o.userData.room === r && o.userData.mat !== 'glass'); for (const z of [-1.3, -1.05, -.8]) for (const h of [1.25, 1.65, 1.95]) { ray.set(s.at([.35, z], h), D); const i = ray.intersectObjects(L, false)[0]; if (i) hit.push(i.distance + .35); } if (hit.length > 4) { const w = min(...hit); if (abs(w - WALLX) < .25) { s.t.x += s.c * (w - WALLX); s.t.z -= s.s * (w - WALLX); } } }
  // what flies about has to stop at walls and furniture
  const all = W.hits, tall = all.filter(b => b.y1 - b.y0 > 1.9), low = all.filter(b => b.y1 - b.y0 <= 1.9 && b.y0 < y + 1.2), Q = v(0, 0, 0), O = v(0, 0, 0), reach = (dx, dz) => W.sight(s.at([.2, -.6], 1.2), v(dx, 0, dz).applyQuaternion(s.q), 6);
  s.env = { floor: () => 0, box: [.2 - reach(-1, 0), -.6 - reach(0, -1), s.wall ? 1.13 : .2 + reach(1, 0), -.6 + reach(0, 1)],
    solid: (q, r) => { Q.copy(q); s.out(Q); for (const b of low) { const x0 = b.x0 - r, x1 = b.x1 + r, z0 = b.z0 - r, z1 = b.z1 + r, y1 = b.y1 + r; if (Q.x <= x0 || Q.x >= x1 || Q.z <= z0 || Q.z >= z1 || Q.y >= y1 || Q.y <= b.y0) continue; const e = [Q.x - x0, x1 - Q.x, Q.z - z0, z1 - Q.z, y1 - Q.y], i = e.indexOf(min(...e)); if (i === 0) Q.x = x0; else if (i === 1) Q.x = x1; else if (i === 2) Q.z = z0; else if (i === 3) Q.z = z1; else Q.y = y1; q.copy(s.in(Q)); return true; } } };
  s.hit = (a, b) => {                              // a drop went from a to b: did it meet a wall?
    if (s.wall && b.x > 1.148 && a.x <= 1.148 && abs(b.z + 1.05) < 1.0) return { p: v(1.148, b.y, b.z), n: v(-1, 0, 0) };
    Q.copy(b); s.out(Q); for (const w of tall) if (Q.x > w.x0 && Q.x < w.x1 && Q.z > w.z0 && Q.z < w.z1 && Q.y > w.y0 && Q.y < w.y1) { O.copy(a); s.out(O); const n = v(0, 0, 0); if (O.x <= w.x0) { n.x = -1; Q.x = w.x0; } else if (O.x >= w.x1) { n.x = 1; Q.x = w.x1; } else if (O.z <= w.z0) { n.z = -1; Q.z = w.z0; } else if (O.z >= w.z1) { n.z = 1; Q.z = w.z1; } else return { gone: true }; if (s.wall && s.dir(n.clone()).x < -.9) return { gone: true }; return { p: s.in(Q.clone()).add(s.dir(n.clone()).multiplyScalar(.004)), n: s.dir(n) }; }
  };
  return s;
}
