import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { furMaterial, furUniforms, furryOnly } from './fur.js';
import { loadSkin, skinMaterial, hairMaterial } from './skin.js';
export const v = (x, y, z) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export class Spring {                            // damped spring: gives moves weight, overshoot and follow-through
  constructor(x, f = 3, z = .55) { this.x = x.clone(); this.v = x.clone().set(0, 0, 0); this.f = f; this.z = z; }
  to(target, dt) { const w = this.f * 2 * Math.PI; for (let i = 0, n = Math.max(1, Math.ceil(dt / .006)), h = dt / n; i < n; i++) { this.v.addScaledVector(target.clone().sub(this.x).multiplyScalar(w * w).addScaledVector(this.v, -2 * this.z * w), h); this.x.addScaledVector(this.v, h); } return this.x; }
  snap(x) { this.x.copy(x); this.v.set(0, 0, 0); return this; }
}
export const wobble = (t, s = 0) => Math.sin(t * 1.31 + s) * .5 + Math.sin(t * 2.17 + s * 2.3) * .3 + Math.sin(t * 4.3 + s * 5.1) * .2;
export const SIDES = [['L', 1], ['R', -1]];
export function ik(a, c, l1, l2, pole) {        // two-bone solve; stretches slightly instead of failing
  const d = c.clone().sub(a); const L = Math.max(d.length(), 1e-5); d.divideScalar(L); const s = Math.max(1, L / (l1 + l2) * 1.002); l1 *= s; l2 *= s;
  const x = clamp((l1 * l1 - l2 * l2 + L * L) / (2 * L), -l1, l1), h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
  return a.clone().addScaledVector(d, x).addScaledVector(pole.clone().addScaledVector(d, -pole.dot(d)).normalize(), h);
}
export const step = (ph, st, h, stance = .62) => { const u = (ph % 1 + 1) % 1, k = (u - stance) / (1 - stance); return u < stance ? [st * (.5 - u / stance), 0] : [st * (-.5 + ss(0, 1, k)), Math.sin(k * Math.PI) * h]; };

/* A set of independent bones. Each bone is a segment A->B; a pose only places joints and the bones stretch to fit. */
export class SegmentRig {
  static load = async (base, name) => { const [g, rig] = await Promise.all([new GLTFLoader().loadAsync(base + name + '.glb'), fetch(base + name + '_rig.json').then(r => r.json())]); if (rig.sw) rig.tex = await loadSkin(base, name, rig.hair); return [g, rig]; };
  constructor(root, gltf, rig, { shells, uni, plain = {}, shellsFor = {}, perPart = false, clip = null, unclipped = [] }) {
    this.root = root; this.rig = rig; this.bones = {}; this.rest = {}; this.inv = {}; this.restM = {}; this.parts = {}; const names = Object.keys(rig.seg), list = [], inv = [];
    for (const n of names) {
      const [a, b] = rig.seg[n].map(q => v(...q)), bone = new THREE.Bone(); bone.name = n; bone.matrixAutoUpdate = false; this.rest[n] = a.distanceTo(b); this.set(bone.matrix, a, b, v(1, 0, 0), 1, this.rest[n]);
      const i = bone.matrix.clone().invert(); inv.push(i); this.inv[n] = i; this.restM[n] = bone.matrix.clone(); this.bones[n] = bone; list.push(bone); root.add(bone);
    }
    this.skel = new THREE.Skeleton(list, inv); this.uni = furUniforms(uni); const make = u => Array.from({ length: shells + 1 }, (_, i) => furMaterial(u, i / shells)), src = [], cut = L => { if (clip) for (const m of L) { m.clippingPlanes = clip; m.clipIntersection = true; } return L; }; let mats = perPart ? null : cut(make(this.uni)); const bare = clip ? make(this.uni) : null; if (clip) cut(Object.values(plain)); this.gore = {}; this.whole = {}; this.morph = null; gltf.scene.traverse(o => o.isSkinnedMesh && src.push(o));
    for (const o of src) {
      const map = o.skeleton.bones.map(b => names.indexOf(b.name)), si = o.geometry.attributes.skinIndex; if (!o.geometry.userData.mapped) for (let i = 0; i < si.count; i++) for (let k = 0; k < 4; k++) si.setComponent(i, k, Math.max(0, map[si.getComponent(i, k)])); o.geometry.userData.mapped = true;   // the same model may be used for several bodies
      if (rig.tex) {                               // a person: one textured skin per part
        const G = this.gore[o.name] = { value: 0 }, M = o.name === 'Hair' ? hairMaterial(rig.tex) : skinMaterial(rig.tex, o.name, { uTime: this.uni.uTime, uGore: G, uNear: (this.near ??= {})[o.name] = { value: 0 } }), m = new THREE.SkinnedMesh(o.geometry, M), g = this.parts[o.name] = new THREE.Group(); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.bind(this.skel, new THREE.Matrix4());
        if (o.morphTargetDictionary) { this.morph ??= { at: o.morphTargetDictionary, w: m.morphTargetInfluences }; m.morphTargetInfluences = this.morph.w; } g.add(m); root.add(g); continue;
      }
      if (perPart) mats = make({ ...this.uni, uGore: (this.gore[o.name] = { value: 0 }) });
      const grp = this.parts[o.name] = new THREE.Group(); root.add(grp); const furGeo = plain[o.name] ? null : furryOnly(o.geometry), n = furGeo ? shells : 0, skip = shellsFor[o.name] || 1;
      for (let i = 0; i <= n; i += (i === 0 ? skip : skip)) { const m = new THREE.SkinnedMesh(i ? furGeo : o.geometry, i ? (unclipped.includes(o.name) ? bare : mats)[i] : plain[o.name] || (unclipped.includes(o.name) ? bare : mats)[0]); m.frustumCulled = false; m.castShadow = i === 0; m.receiveShadow = true; m.bind(this.skel, new THREE.Matrix4()); grp.add(m); }
    }
  }
  set(m, a, b, lat, thick, rest) {
    const z = b.clone().sub(a), L = z.length(); z.divideScalar(L || 1); const x = lat.clone().addScaledVector(z, -lat.dot(z)); if (x.lengthSq() < 1e-4) x.set(0, 1, 0).addScaledVector(z, -z.y); x.normalize();
    const y = z.clone().cross(x); m.makeBasis(x.multiplyScalar(thick), y.multiplyScalar(thick), z.multiplyScalar(Math.max(L / rest, 1e-4))); m.setPosition(a);
  }
  seg(n, a, b, lat, thick = 1) { this.set(this.bones[n].matrix, a, b, lat, thick, this.rest[n]); }
  // a part comes off: from now on it follows only its own bones (own: names it keeps, main: where the rest goes)
  sever(part, own, main) {
    const g = this.parts[part]?.children[0].geometry; if (!g) return; const I = g.attributes.skinIndex, W = g.attributes.skinWeight; this.whole[part] ??= [I.array.slice(), W.array.slice()]; const ok = this.skel.bones.map(b => own(b.name)), k = this.skel.bones.findIndex(b => b.name === main);
    for (let i = 0; i < I.count; i++) { let s = 0; for (let j = 0; j < 4; j++) if (ok[I.array[i * 4 + j]]) s += W.array[i * 4 + j]; for (let j = 0; j < 4; j++) { const q = i * 4 + j; if (s > .02) W.array[q] = ok[I.array[q]] ? W.array[q] / s : 0; else { I.array[q] = k; W.array[q] = j ? 0 : 1; } } } I.needsUpdate = W.needsUpdate = true;
  }
  mend() { for (const p in this.whole) { const g = this.parts[p].children[0].geometry; g.attributes.skinIndex.array.set(this.whole[p][0]); g.attributes.skinWeight.array.set(this.whole[p][1]); g.attributes.skinIndex.needsUpdate = g.attributes.skinWeight.needsUpdate = true; } this.whole = {}; }
  show(on) { for (const k in this.parts) this.parts[k].visible = on; }
  point(bone, rest, out = v(0, 0, 0)) { return out.copy(rest).applyMatrix4(this.inv[bone]).applyMatrix4(this.bones[bone].matrix).applyMatrix4(this.root.matrixWorld); }   // rest position -> world
}
