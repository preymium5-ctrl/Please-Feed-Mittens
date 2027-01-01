import * as THREE from 'three';
/* Mittens moving about the house where you cannot see her. Sound only: she walks from room to room through the real doorways,
   never enters a room you could look into, and stops now and then to hiss. When you hide she comes to listen for you. */
const PACE = 1.25, LEG = .62, V = () => new THREE.Vector3();
export class Prowl {
  constructor(house, snd) {
    const { info } = house; this.house = house; this.snd = snd; this.at = V(); this.on = false; this.wait = 14; this.foot = 0; this.stride = 0; this.pause = 0; this.log = []; this.gap = [38, 80]; this.mid = {}; this.nodes = [];
    for (const r of info.rooms) this.mid[r.id] = new THREE.Vector3((r.box[0] + r.box[2]) / 2, r.floor * 3, (r.box[1] + r.box[3]) / 2);
    this.links = []; const add = (a, b, pts, door) => { this.links.push({ a, b, pts, door }); this.links.push({ a: b, b: a, pts: [...pts].reverse(), door }); };
    for (const d of info.doors) if (d.lo && d.hi && !['locked', 'closet'].includes(d.kind)) add(d.lo, d.hi, [d.axis === 'x' ? new THREE.Vector3(d.c, d.floor * 3, d.line) : new THREE.Vector3(d.line, d.floor * 3, d.c)], house.doors.find(e => e.floor === d.floor && e.axis === d.axis && e.line === d.line && e.c === d.c) ?? null);
    for (const s of info.stairs) { const x = (s.x0 + s.x1) / 2; add(s.lo, s.up, [new THREE.Vector3(x, 0, s.z1 + .3), new THREE.Vector3(x, 3, s.z0 - .3)], null); }
  }
  open(l) { return !l.door || l.door.open > .02; }
  seen(room) { const s = new Set([room]); for (const l of this.links) if (l.a === room && this.open(l)) s.add(l.b); return s; }   // rooms you might look into from where you stand
  route(from, to, bad) { const prev = { [from]: null }, q = [from]; while (q.length) { const a = q.shift(); if (a === to) break; for (const l of this.links) if (l.a === a && !(l.b in prev) && !bad.has(l.b)) { prev[l.b] = l; q.push(l.b); } } if (!(to in prev)) return null; const out = []; for (let l = prev[to]; l; l = prev[l.a]) out.unshift(l); return out; }
  begin(me) {                                      // start somewhere out of sight and pass as close to you as she can
    const bad = this.seen(me.room), pos = new THREE.Vector3(me.x, me.y, me.z), rooms = Object.keys(this.mid).filter(r => !bad.has(r) && !['locked', 'closet', 'wc'].includes(r)), far = r => { const p = this.mid[r]; return Math.hypot(p.x - pos.x, p.z - pos.z) + (Math.abs(p.y - pos.y) > 1 ? 1.5 : 0); }; rooms.sort((a, b) => far(a) - far(b)); const pick = (a, b) => rooms[Math.floor(rooms.length * (a + Math.random() * (b - a)))];
    for (let k = 0; k < 12; k++) { const to = me.hid ? rooms[k % 3] : pick(0, .3), from = pick(.25, .7); if (!to || from === to) continue; const path = this.route(from, to, bad); if (path?.length) { this.room = from; this.at.copy(this.mid[from]); this.path = path; this.on = true; this.goal = to; this._leg(); this.stops = 1 + (Math.random() < .5); this.log.push(['begin', from, to]); return true; } } return false;
  }
  _leg() { const l = this.path.shift(); this.link = l ?? null; this.pts = l ? [...l.pts, this.path.length ? null : this.mid[l.b]].filter(Boolean) : []; }
  _sound(me, name, o = {}) {                       // walls between you take the top off a sound
    const d = this.at.distanceTo(new THREE.Vector3(me.x, me.y + 1.5, me.z)), floor = Math.abs(this.at.y - me.y) > 1.2; let through = floor ? 520 : 760; if (!floor) for (const l of this.links) if (l.a === me.room && l.b === this.room && this.open(l)) through = 2600; const p = this.at.clone(); p.y += o.high ?? .1;
    return this.snd.play(name, { ...o, at: p, lp: through * (o.clear ?? 1), vol: (o.vol ?? 1) * (d > 13 ? .5 : 1) });
  }
  hiss(me, v = 1) {                                // she stops and makes a noise: never the same one twice running
    const L = ['wrongmeow', 'croak', 'teeth', 'chuckle', 'hissing', 'ming', 'clawdrag'].filter(n => n !== this.cry), n = this.cry = L[Math.floor(Math.random() * L.length)]; this.log.push(['hiss', this.room, n]); this._sound(me, n, { vol: 1.9 * v, clear: 3.2, high: 1.3 }); }
  update(dt, me) {                                 // me: x, y, z, room, hid
    if (!me.room) return; if (me.hid && !this.was) { this.was = true; this.wait = Math.min(this.wait, 2.2 + Math.random() * 2); } if (!me.hid) this.was = false;
    if (!this.on) { if ((this.wait -= dt) <= 0 && !this.begin(me)) this.wait = 4; return; }
    const bad = this.seen(me.room), leave = () => { this.on = false; this.link = null; this.wait = me.hid ? 9 + Math.random() * 8 : this.gap[0] + Math.random() * (this.gap[1] - this.gap[0]); };
    if (bad.has(this.room)) { this.log.push(['slip away', this.room]); return leave(); }            // you came looking: she is not there
    if (this.pause > 0) { this.pause -= dt; if (this.told === 0 && this.pause < 2.4) { this.told = 1; this.hiss(me); } if (this.pause <= 0 && this.last) leave(); return; }
    if (!this.pts?.length) { if (this.link) { this.room = this.link.b; } if (this.path.length && !bad.has(this.path[0].b)) this._leg(); else { this.last = true; this.pause = 4.2; this.told = 0; if (me.hid) this._sound(me, 'snuffle', { vol: 2, clear: 3, high: 1 }); return; } this.last = false; }
    const q = this.pts[0], v = q.clone().sub(this.at), l = v.length(), s = Math.min(l, PACE * dt); if (l < .02 || s >= l) { this.at.copy(q); this.pts.shift(); if (this.link?.door && !this.open(this.link) && q === this.link.pts[0]) { this._sound(me, 'dooropen', { vol: 1.2 }); this._sound(me, 'doorshut', { vol: .9, delay: 1.5 }); } if (this.link && !this.pts.length) this.room = this.link.b; else if (this.stops && Math.random() < .3) { this.stops--; this.last = false; this.pause = 3.2; this.told = 0; } } else this.at.addScaledVector(v, s / l);
    if ((this.stride += s) > LEG) { this.stride -= LEG * (.92 + Math.random() * .16); this.foot ^= 1; this._sound(me, 'beast', { vol: 2.1 * (this.foot ? 1 : .86) }); this.steps = (this.steps ?? 0) + 1; }
    const d = this.at.distanceTo(new THREE.Vector3(me.x, me.y, me.z)); if (d < 9) { this.snd.hold('prowl', 'rattle', .9, { at: () => this.at, lp: 1100 }); this.snd.hold('prowl2', 'purrbad', .8, { at: () => this.at, lp: 900 }); }
  }
  near(me) { return this.on ? Math.max(0, 1 - this.at.distanceTo(new THREE.Vector3(me.x, me.y, me.z)) / 10) : 0; }
}
