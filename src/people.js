import * as THREE from 'three';
import { Roberto } from './roberto.js';
import { SegmentRig, v } from './rig.js';
import { Mover } from './nav.js';
/* The family. Each is the same body as Roberto with their own clothes, hair and size, walking the house by themselves. */
export const FAMILY = { ronnie: 1.0, tesia: .945, michael: .985, lisa: .925, randy: .815, roberto: 1, nena: .93 };
export class Person {
  static async load(name) { return new Person(new Roberto(await SegmentRig.load('./models/', name), name), name, FAMILY[name] ?? 1); }
  constructor(rob, name, size) { Object.assign(this, { rob, name, size }); rob.scale.setScalar(size); rob.stance = { tesia: 'clasp', ronnie: 'hip', lisa: 'elbow', michael: 'fold', nena: 'fold' }[name] ?? null; rob.broad = { ronnie: .03, tesia: .02, nena: .02, roberto: .02 }[name] ?? 0; this.on = false; this.act = 'idle'; this.look = null; this.eyesOn = true; rob.visible = false; }
  use(nav, onDoor) { this.m = new Mover(nav); this.m.onDoor = onDoor; return this; }
  get at() { return this.m.at; }
  mouth() { return (this.rob.W?.hd ? this.rob.W.hd.clone().multiplyScalar(this.size) : v(this.at.x, this.at.y + 1.5 * this.size, this.at.z)); }
  put(p, yaw = 0, act = 'idle') { this.on = true; this.m.put(p, yaw); this.want = yaw; this.act = act; this.goal = null; this.rob.runs = false; this.rob.play(act, .01); this.rob.Wp = null; return this; }
  // walk somewhere, then turn to face yaw and do something there
  go(p, yaw = null, act = 'idle', speed = 1.15) { this.want = yaw; this.act = act; this.pace = speed; this.goal = p.clone(); if (!this.m.go(p)) { this.m.put(p, yaw ?? 0); this.goal = null; } return this; }
  stay(act = 'idle') { this.m.path = []; this.goal = null; this.act = act; return this; }
  leave() { this.on = false; this.rob.visible = false; this.m.path = []; this.goal = null; }
  get walking() { return this.m.busy; }
  update(dt, me, vis, near) {
    const r = this.rob; if (!this.on) { r.visible = false; return; } const m = this.m; if (m.busy) { const d = Math.hypot(me.x - m.at.x, me.z - m.at.z), ahead = (me.x - m.at.x) * Math.sin(m.yaw) + (me.z - m.at.z) * Math.cos(m.yaw), stop = Math.abs(me.y - m.at.y) < 1 && d < .72 && ahead > .25 && (this.pause = (this.pause ?? 0) + dt) < 2.5; if (!stop) { if (d > 1) this.pause = 0; m.step(dt, vis ? this.pace : this.pace * 1.5); } r.runs = this.pace > 2; const act = stop || m.wait > 0 ? 'idle' : 'walk'; if (r.action !== act) r.play(act, .3); r.rate = act === 'walk' ? Math.max(.5, m.speed / this.size / (r.runs ? 1.5 : 1.06)) : 1; }
    else { r.rate = 1; r.runs = false; const t = this.face ? Math.atan2(this.face.x - m.at.x, this.face.z - m.at.z) : this.want; if (t !== null && t !== undefined) m.turn(t, dt, 4); const a = this.talking ? (this.act === 'idle' || this.act === 'work' ? 'talk' : this.act) : this.act; if (r.action !== a) r.play(a, .45); }
    r.visible = vis; if (!vis) return; r.at.copy(m.at).divideScalar(this.size); r.yaw = m.yaw; const L = this.look ?? (near && this.eyesOn && !['work', 'phone', 'cry'].includes(r.action) ? me.eye : null); r.lookAt = L ? L.clone().divideScalar(this.size) : null; if (L) { const a = Math.atan2(L.x - m.at.x, L.z - m.at.z) - m.yaw; if (Math.cos(a) < .15) r.lookAt = null; } r.update(dt);
  }
}
