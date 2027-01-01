import * as THREE from 'three';
// A dark hallway with one open doorway on the left, for judging her scale and silhouette.
function noiseTex(base, amp, streak, rep) {
  const s = 256, c = document.createElement('canvas'); c.width = c.height = s; const x = c.getContext('2d'), d = x.createImageData(s, s);
  const col = Array.from({ length: s }, () => Math.random());
  for (let j = 0; j < s; j++) for (let i = 0; i < s; i++) { const n = (Math.random() - .5) * amp + (col[i] - .5) * streak, k = (j * s + i) * 4; for (let q = 0; q < 3; q++) d.data[k + q] = base[q] + n; d.data[k + 3] = 255; }
  if (streak > 20) for (let i = 0; i < s; i += 32) for (let j = 0; j < s; j++) for (let q = 0; q < 3; q++) d.data[(j * s + i) * 4 + q] *= .35;
  x.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export const DOOR = { z: -1.6, w: .95, h: 2.08, x: -1.15 };
export function buildHall() {
  const g = new THREE.Group(), W = 1.15, H = 2.6, Z0 = -8, Z1 = 4;
  const wall = new THREE.MeshStandardMaterial({ map: noiseTex([128, 124, 108], 14, 8, [3, 1]), roughness: .95 }), floor = new THREE.MeshStandardMaterial({ map: noiseTex([84, 60, 42], 16, 34, [2, 3]), roughness: .55 });
  const trim = new THREE.MeshStandardMaterial({ color: 0xa8a294, roughness: .6 }), dark = new THREE.MeshStandardMaterial({ color: 0x1c1b1c, roughness: 1 });
  const box = (w, h, d, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; g.add(b); return b; };
  const zc = (Z0 + Z1) / 2, L = Z1 - Z0; box(6, .1, L, -1.5, -.05, zc, floor); box(6, .1, L, -1.5, H + .05, zc, wall); box(.12, H, L, W + .06, H / 2, zc, wall);
  const a = DOOR.z - DOOR.w / 2, b = DOOR.z + DOOR.w / 2, x = -W - .06;
  box(.12, H, a - Z0, x, H / 2, (a + Z0) / 2, wall); box(.12, H, Z1 - b, x, H / 2, (Z1 + b) / 2, wall); box(.12, H - DOOR.h, DOOR.w, x, (H + DOOR.h) / 2, DOOR.z, wall);
  for (const z of [a, b]) box(.17, DOOR.h + .07, .075, x, (DOOR.h + .07) / 2, z, trim); box(.17, .075, DOOR.w, x, DOOR.h + .035, DOOR.z, trim);
  box(.02, .11, L, W - .01, .055, zc, trim); box(.02, .11, a - Z0 - .04, -W + .01, .055, (a + Z0) / 2, trim); box(.02, .11, Z1 - b - .04, -W + .01, .055, (Z1 + b) / 2, trim);
  box(.1, H, L, -4.4, H / 2, zc, dark); box(3.1, H, .1, -2.8, H / 2, -3.4, dark); box(3.1, H, .1, -2.8, H / 2, .6, dark); box(2.4, H, .1, 0, H / 2, Z0, wall);
  box(.90, 2.05, .05, .05, 1.025, Z0 + .08, trim); for (const y of [.55, 1.45]) box(.62, .68, .02, .05, y, Z0 + .11, trim); const k = new THREE.Mesh(new THREE.SphereGeometry(.03, 16, 12), new THREE.MeshStandardMaterial({ color: 0x8a7340, metalness: .8, roughness: .35 })); k.position.set(.42, 1, Z0 + .15); g.add(k);
  const bowl = new THREE.Group(), bm = new THREE.MeshStandardMaterial({ color: 0x9a2f2a, roughness: .35, side: THREE.DoubleSide });
  bowl.add(new THREE.Mesh(new THREE.LatheGeometry([[.0, .004], [.050, .004], [.066, .004], [.058, .040], [.054, .041], [.044, .012], [0, .012]].map(p => new THREE.Vector2(...p)), 40), bm));
  const fm = new THREE.MeshStandardMaterial({ color: 0x6b4426, roughness: .9 }); for (let i = 0; i < 70; i++) { const r = Math.sqrt(Math.random()) * .042, t = Math.random() * 6.3, f = new THREE.Mesh(new THREE.SphereGeometry(.0055, 7, 5), fm); f.scale.y = .6; f.position.set(Math.cos(t) * r, .020 + Math.random() * .013, Math.sin(t) * r); bowl.add(f); }
  bowl.traverse(o => { o.castShadow = o.receiveShadow = true; }); g.add(bowl); g.bowl = bowl; return g;
}
