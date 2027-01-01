import * as THREE from 'three';
/* The way: a trail of small candle flames on the floor that leads to what you have to do next, through doors and up stairs, and a mark over the place itself. G turns it off and on. */
const N = 26, GAP = .52, V = () => new THREE.Vector3(), A = V(), B = V();
export class Guide {
  constructor({ scene, nav, walk, cam, me }) {
    Object.assign(this, { nav, walk, cam, me }); this.on = localStorage.getItem('mittens-guide') !== 'off'; this.path = null; this.wait = 0; this.k = 0; this.t = 0; const g = this.g = new THREE.BufferGeometry(); this.p = new Float32Array(N * 3); this.a = new Float32Array(N); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); g.setAttribute('a', new THREE.BufferAttribute(this.a, 1));
    this.m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, h: { value: 800 } }, vertexShader: 'attribute float a; uniform float t, h; varying float k, s; void main(){ k = a; s = float(gl_VertexID); vec4 m = modelViewMatrix*vec4(position,1.); gl_Position = projectionMatrix*m; gl_PointSize = min(h*.105/-m.z, h*.12); }',
      fragmentShader: 'uniform float t; varying float k, s; void main(){ vec2 p = (gl_PointCoord-.5)*2.; p.y = -p.y; p.x += .10*sin(t*7.+s*2.1+p.y*3.)*(p.y+1.); float w = .30*(1.-smoothstep(-.55,.95,p.y))*smoothstep(-1.,-.45,p.y); float f = smoothstep(w+.05, w-.13, abs(p.x)); float glow = exp(-dot(p+vec2(0.,.25),p+vec2(0.,.25))*4.2); vec3 c = mix(vec3(1.,.46,.08), vec3(1.,.93,.66), f); float o = (f*.95+glow*.42)*k; if (o < .01) discard; gl_FragColor = vec4(c*(1.+f*.9), o);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' })); this.m.frustumCulled = false; this.m.visible = false; this.m.renderOrder = 5; scene.add(this.m);
    this.el = document.querySelector('#way');
  }
  toggle() { this.on = !this.on; localStorage.setItem('mittens-guide', this.on ? 'on' : 'off'); return this.on; }
  // goal: { at: Vector3, text? } or null
  update(dt, goal, show = true) {
    this.t += dt; const go = this.on && show && goal?.at ? goal : null, { me, el } = this; if (!go) { this.k = Math.max(0, this.k - dt * 4); this.path = null; this.wait = 0; el.className = ''; if (this.k <= 0) { this.m.visible = false; return; } this.g.attributes.a.needsUpdate = true; for (let i = 0; i < N; i++) this.a[i] *= .8; return; }
    this.k = Math.min(1, this.k + dt * 2); const y = me.y, to = go.at; if ((this.wait -= dt) <= 0 || !this.last || this.last.distanceToSquared(to) > .3) { this.wait = .35; this.last = to.clone(); A.set(me.p.x, y, me.p.z); const f = to.y > 2.9 ? 3 : 0; this.path = this.nav.path(A, B.set(to.x, f, to.z)); this.len = this.path ? this.path.len : A.distanceTo(to); }
    this.trail(y); this.mark(to, go);
  }
  trail(y0) {
    const { me, p, a } = this, w = this.path; this.m.visible = true; this.m.material.uniforms.t.value = this.t; this.m.material.uniforms.h.value = innerHeight * Math.min(devicePixelRatio, 2); a.fill(0); if (!w || w.len < 1.6) { this.g.attributes.a.needsUpdate = true; return; }
    let x = me.p.x, y = y0, z = me.p.z, s = -.95, n = 0; const total = this.len; for (const q of w.pts) { const dx = q.x - x, dy = q.y - y, dz = q.z - z, l = Math.hypot(dx, dz) || 1e-4; let u = 0; while (n < N) { const need = n * GAP - s; if (u + need > l) { s += l - u; break; } u += need; s += need; const k = u / l, gx = x + dx * k, gz = z + dz * k, up = Math.abs(dy) > 1 ? this.walk.ground(gx, gz, y + dy * k + .2) : q.y; p.set([gx, (Number.isFinite(up) ? up : y + dy * k) + .075, gz], n * 3); const d = n * GAP + .95; a[n] = this.k * Math.min(1, (N - n) / 9) * Math.min(1, Math.max(0, total - d) / .8) * (.55 + .45 * Math.max(0, Math.sin(this.t * 3.4 - n * .62)) ** 2); n++; } x = q.x; y = q.y; z = q.z; if (n >= N) break; }
    this.g.attributes.position.needsUpdate = this.g.attributes.a.needsUpdate = true;
  }
  mark(to, go) {                                   // drawn over the picture, pushed to the edge when the place is behind you
    const { cam, el } = this, W = innerWidth, H = innerHeight; A.copy(to).project(cam); B.copy(to).applyMatrix4(cam.matrixWorldInverse); let x = A.x, y = A.y; const back = B.z > 0; if (back) { x = -x; y = -.9; } const out = back || Math.abs(x) > .92 || Math.abs(y) > .86; if (out) { const m = Math.max(Math.abs(x) / .92, Math.abs(y) / .80, 1e-3); x /= m; y /= m; if (back && Math.abs(x) < .3) x = x < 0 ? -.3 : .3; }
    const d = Math.max(1, Math.round(this.len)), near = this.len < 1.7 && !out; el.className = 'on' + (near ? ' near' : '') + (go.hide ? ' hide' : ''); el.style.transform = `translate(${((x * .5 + .5) * W).toFixed(1)}px,${((-y * .5 + .5) * H).toFixed(1)}px)`; const s = (go.hide ? 'Hide  ' : '') + d + ' m'; if (el.lastChild.textContent !== s) el.lastChild.textContent = s;
  }
}
