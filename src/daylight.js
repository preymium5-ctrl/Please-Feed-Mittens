import * as THREE from 'three';
import { ss } from './rig.js';
/* Time of day. The light that comes through the windows was baked once, as moonlight; by day the same light is turned up and made warm, and the sky outside changes. */
const NIGHT = new THREE.Color(.42, .60, 1.0).multiplyScalar(2), NOON = new THREE.Color(1.0, .955, .87).multiplyScalar(9.5), GOLD = new THREE.Color(1.0, .60, .30).multiplyScalar(7.5), DUSK = new THREE.Color(.62, .42, .72).multiplyScalar(2.4), C = new THREE.Color();
export class Daylight {
  constructor(house, scene, R, day) {
    Object.assign(this, { house, scene, R }); this.k = 0; this.warm = 0; const n = this.night = house.getObjectByName('sky'); this.sky = new THREE.Mesh(n.geometry, new THREE.MeshBasicMaterial({ map: day, side: THREE.BackSide, fog: false, transparent: true, opacity: 0, depthWrite: false })); this.sky.position.copy(n.position); this.sky.scale.setScalar(.995); this.sky.renderOrder = -1; house.add(this.sky);
    // one window per spot, with the room it lights
    this.wins = house.info.wins.map(([room, side, c]) => { const r = house.info.rooms[house.rid[room]], b = r.box; return { room, x: side === 'W' ? b[0] + .5 : side === 'E' ? b[2] - .5 : c, z: side === 'N' ? b[1] + .5 : side === 'S' ? b[3] - .5 : c }; }); this.sun = new THREE.PointLight(0xffffff, 0, 14, 1.6); scene.add(this.sun); this.fogN = new THREE.Color(0x05070a); this.fogD = new THREE.Color(0xb9c4c6); this.set(21);
  }
  set(h) {                                         // h: hour of the day, 0 to 24
    this.h = h; const k = this.k = ss(5.3, 7.2, h) * (1 - ss(17.2, 19.1, h)), gold = Math.max(1 - ss(6.4, 8.6, h), ss(15.6, 17.8, h)) * k, dusk = Math.max(1 - ss(5.3, 6.6, h), ss(18.0, 19.0, h)) * (k > 0 ? 1 : 0), u = this.house.u;
    C.copy(NOON).lerp(GOLD, gold).lerp(DUSK, dusk * .8); u.uMoon.value.copy(NIGHT).lerp(C, k); u.uAmb.value = .020 + .052 * k; this.sky.material.opacity = k; this.sky.visible = k > .003; this.sky.material.color.setRGB(1, 1 - .20 * gold, 1 - .42 * gold).multiplyScalar(1.25 - .55 * dusk);
    this.scene.fog.color.copy(this.fogN).lerp(this.fogD, k * .55); this.scene.fog.density = .012 - .009 * k; this.R.toneMappingExposure = 1.55 - .45 * k; this.tint = C;
  }
  light(cam, room, hemi) {                         // ordinary light for people and cats: the nearest window, and the sky's own glow
    const k = this.k; hemi.intensity += 1.15 * k; if (k > .02) { hemi.color.lerp(C.copy(this.tint).multiplyScalar(1 / Math.max(this.tint.r, .01)), k); } this.sun.intensity = 0; if (this.lamp) { this.sun.position.copy(this.lamp.p); this.sun.color.set(this.lamp.c); this.sun.intensity = this.lamp.i; return; } if (k < .02 || !room) return; let b = null, bd = 1e9; const y = room.floor * 3 + 1.6;
    for (const w of this.near(room)) { const d = (w.x - cam.x) ** 2 + (w.z - cam.z) ** 2; if (d < bd) { bd = d; b = w; } } if (!b) return; this.sun.position.set(b.x, y, b.z); this.sun.color.copy(this.tint).multiplyScalar(1 / Math.max(this.tint.r, .01)); this.sun.intensity = 9 * k;
  }
  near(room) { return (this.by ??= {})[room.id] ??= this.wins.filter(w => w.room === room.id); }
}
