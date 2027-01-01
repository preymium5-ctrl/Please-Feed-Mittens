import * as THREE from 'three';
import { v, ss, clamp } from './rig.js';
/* Looking round the edge of a doorway. She stands behind the wall, side on, and only her neck, her head and one hand come out past the frame.
   C: foot of the door frame on her side, in the middle of the wall; n: towards you; j: along the wall, into the opening; T: half the thickness of wall and frame; k: 0 hidden .. 1 out */
export const UP = v(0, 1, 0), BACK = .27, BODY = .42;             // how far behind the frame's edge, and behind the wall, her spine is
const M = new THREE.Matrix4();
export function peekAt(mon, { C, n, j, T, low = false, k = 1, tap = 0 }) {
  const slide = ss(0, .72, k), lean = ss(.45, 1, k), hold = ss(.5, .92, k); mon.position.copy(C).addScaledVector(j, -BACK - .85 * (1 - slide)).addScaledVector(n, -T - BODY - .34 * (1 - lean)); mon.quaternion.setFromRotationMatrix(M.makeBasis(UP.clone().cross(j), UP, j));
  const s = mon.side > 0 ? 'L' : 'R', d = n.clone().addScaledVector(UP, .22).addScaledVector(j, .05).normalize(), palm = j.clone().negate(), p = C.clone().addScaledVector(j, .048).addScaledVector(n, T - .055 - .05 * (1 - k)).addScaledVector(UP, low ? .62 : 1.22);
  mon.reach[s] = { p, k: hold, d, lat: d.clone().cross(palm), pole: j.clone().multiplyScalar(.15).addScaledVector(UP, -.7).sub(n), curl: [.25 - tap, .85 - tap, .75] }; mon.reach[s === 'L' ? 'R' : 'L'] = null;
  mon.wall(C, n, j, T);                                            // and nothing of her may show on this side of the wall
}
/* How much room there is on either side of her, so arms and legs come in when she goes through a doorway or along a wall. */
const d1 = v(0, 0, 0), o1 = v(0, 0, 0), FRONT = [.12, .25, .38, .51, .64, .77, .9, 1.03], REAR = [.05, -.08, -.21, -.34, -.47, -.60, -.73, -.86, -.99];   // closer together than a wall is thick
export function squeeze(mon, walk, dt) {
  const f = mon.fit ??= { L: 1, R: 1, l: 1, r: 1 }, room = (sgn, zs) => { let m = 1; d1.set(sgn, 0, 0).applyQuaternion(mon.quaternion); for (const z of zs) { o1.set(0, .55, z).applyQuaternion(mon.quaternion).add(mon.position); m = Math.min(m, walk.sight(o1, d1, 1)); } return m; }, to = (k, x) => { f[k] += (x - f[k]) * Math.min(1, dt * (x < f[k] ? 22 : 5)); };
  to('L', room(1, FRONT)); to('R', room(-1, FRONT)); to('l', room(1, REAR)); to('r', room(-1, REAR));
}
