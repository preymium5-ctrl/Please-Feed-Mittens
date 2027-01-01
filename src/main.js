import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { Mittens, ACTIONS } from './cat.js';
import { buildHall, DOOR } from './hall.js';
import { Blood } from './blood.js';
import { Roberto } from './roberto.js';
import { DayFour } from './day4.js';
import { Sound } from './sound.js';
import { Foley } from './foley.js';

const $ = s => document.querySelector(s), q = new URLSearchParams(location.search);
const R = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' }); R.setPixelRatio(Math.min(devicePixelRatio, 1.5)); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.15; $('#view').append(R.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x030304); scene.fog = new THREE.FogExp2(0x040506, .13);
const cam = new THREE.PerspectiveCamera(45, 1, .03, 40), ctl = new OrbitControls(cam, R.domElement); ctl.enableDamping = true; ctl.minDistance = .22; ctl.maxDistance = 5; ctl.maxPolarAngle = 1.62;
const hall = buildHall(); scene.add(hall);
const hemi = new THREE.HemisphereLight(0x8fa3c4, 0x2a211b, .30); scene.add(hemi);
const lamp = new THREE.PointLight(0xffdcb8, 0, 10, 1.4); lamp.position.set(.35, 2.45, 1.5); lamp.castShadow = true; lamp.shadow.mapSize.set(1024, 1024); lamp.shadow.bias = -.003; lamp.shadow.normalBias = .03; lamp.shadow.radius = 4; scene.add(lamp);
const back = new THREE.PointLight(0x7f9cd0, 2.2, 7, 1.7); back.position.set(.5, 2.1, -5.2); scene.add(back);
const fill = new THREE.PointLight(0xffc8a0, 0, 4.5, 1.4); scene.add(fill);
const torch = new THREE.SpotLight(0xfff0d8, 0, 14, .52, .75, 1.2); torch.castShadow = true; torch.shadow.mapSize.set(1024, 1024); torch.shadow.bias = -.002; torch.shadow.normalBias = .02; torch.shadow.camera.near = .1; scene.add(torch, torch.target);
const comp = new EffectComposer(R, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 })); comp.addPass(new RenderPass(scene, cam)); const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .35, .5, 1.0); comp.addPass(bloom); comp.addPass(new OutputPass());
const grain = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: { value: 0 }, a: { value: .055 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position,1.);}',
  fragmentShader: 'uniform sampler2D tDiffuse;uniform float t,a;varying vec2 u;float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23))+t)*43758.5);}void main(){vec3 c=texture2D(tDiffuse,u).rgb;float n=h(floor(gl_FragCoord.xy/1.5))-.5;c+=n*a;c*=1.-.75*pow(length(u-.5)*1.25,2.6);gl_FragColor=vec4(c,1.);}' }); comp.addPass(grain);

const [cat, rob] = await Promise.all([Mittens.load(), Roberto.load()]), blood = new Blood(); scene.add(cat, rob, blood); const day4 = new DayFour(cat, rob, blood); const snd = new Sound(), foley = new Foley(snd, cat, rob, blood, day4); snd.load().catch(e => console.error('sound failed to load', e)); let light = 'dim', flick = 0, run = 0, who = 'cat', robAct = ''; ctl.addEventListener('start', () => { day4.free = true; }); scene.add(day4.fixture);
blood.dripFrom(cat.mon.rig.drips.map(([b, p]) => { const q = new THREE.Vector3(...p); return () => cat.mon.point(b, q); }));
const VIEWS = { idle: [[.42, .42, .80], [0, .22, 0]], walk: [[.9, .75, 1.35], [0, .15, -.1]], sit: [[.28, .40, .82], [0, .22, 0]], eat: [[.50, .30, .72], [0, .13, .12]],
  stand: [[-1.0, 1.30, 3.0], [0, 1.08, 0]], stalk: [[.25, 1.45, 3.0], [0, 1.15, -2]], chase: [[.35, 1.35, 2.9], [0, .70, -1.2]], peek: [[.35, 1.50, .85], [-.92, 1.34, -1.35]], scream: [[.10, 1.62, 2.25], [0, 1.56, 0]],
  crawl: [[.9, 1.15, 1.9], [0, .45, 0]], wall: [[-.85, 1.5, 1.7], [.7, 1.35, -.4]], ceiling: [[-.35, 1.15, 1.9], [0, 2.1, -.3]], hang: [[.15, 1.45, 2.0], [0, 1.75, -.1]], peeklow: [[.35, .85, .75], [-.92, .45, -1.35]], sniff: [[1.0, 1.55, 2.0], [0, 1.1, .1]], stun: [[.7, 1.35, 2.1], [0, .8, 0]], die: [[.8, 1.5, 2.4], [0, .5, .2]],
  mop: [[-.55, 1.35, 2.5], [.05, .92, 0]], wave: [[-.35, 1.45, 1.9], [.05, 1.15, 0]], scared: [[-.45, 1.5, 1.7], [0, 1.2, 0]], day4: [[-.42, 1.40, 1.75], [.16, 1.12, -1.3]] };
function place(a) {
  cat.position.set(0, 0, 0); cat.rotation.y = 0; run = 0; hall.bowl.visible = a === 'eat' || a === 'sit' || a === 'idle'; hall.bowl.position.set(a === 'eat' ? 0 : .24, 0, a === 'eat' ? .268 : .12);
  cat.up.set(0, 1, 0); cat.quaternion.identity(); if (a === 'wall') { cat.position.set(1.14, 1.35, -2.6); cat.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(-1, 0, 0), new THREE.Vector3(0, 0, 1))); } if (a === 'ceiling') { cat.position.set(0, 2.6, -2.8); cat.rotation.z = Math.PI; } if (a === 'hang') { cat.position.set(0, 2.6, -.55); cat.rotation.z = Math.PI; }
  if (a === 'peek' || a === 'peeklow') cat.position.set(DOOR.x - .35, 0, DOOR.z - .15);
  if (a === 'stalk') cat.position.z = -5; if (a === 'chase') cat.position.z = -6.6;
}
function view(a) { const [p, t] = VIEWS[a]; cam.position.set(...p); ctl.target.set(...t); ctl.update(); }
const REAL = a => a === 'wall' || a === 'ceiling' ? 'crawl' : a; function go(a, move = true) {
  foley.start(a); day4.stop(); size(); cat.visible = true; blood.clear(); who = REAL(a) in ACTIONS ? 'cat' : a; rob.visible = who !== 'cat'; cat.visible = who === 'cat' || who === 'day4'; robAct = rob.visible ? a : ''; if (who !== 'cat') { hall.bowl.visible = false; if (a === 'day4') day4.start(); else { rob.reset(); rob.at.set(0, 0, 0); rob.yaw = 0; rob.play(a); rob.bucket.position.set(-.55, 0, .35); rob.bucket.visible = a === 'mop'; if (a !== 'mop') rob.mopFall = null, rob.lastMop = null; } view(a); document.querySelectorAll('[data-a]').forEach(b => b.setAttribute('aria-pressed', b.dataset.a === a)); return; }
  cat.crawlOn = a; const on = REAL(a), turn = ACTIONS[on] !== ACTIONS[cat.action]; if (turn) flick = 1.3; if (['chase', 'crawl', 'hang', 'peeklow', 'die', 'stun', 'sniff'].includes(on)) cat.snap(on); else if (a === 'peek' || a === 'stalk') cat.snap(a); else cat.play(on);
  place(a); if (move) view(a); document.querySelectorAll('[data-a]').forEach(b => b.setAttribute('aria-pressed', b.dataset.a === a));
}
function setLight(l) { light = l; document.querySelectorAll('[data-l]').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === l)); }
document.querySelectorAll('[data-a]').forEach(b => b.onclick = () => go(b.dataset.a)); document.querySelectorAll('[data-l]').forEach(b => b.onclick = () => setLight(b.dataset.l));
const sb = $('#snd'), sv = $('#vol'), showSnd = () => { sb.textContent = snd.on ? 'Sound on' : 'Sound off'; sb.setAttribute('aria-pressed', snd.on); }; sv.value = snd.level * 100; showSnd(); sb.onclick = () => { snd.toggle(); showSnd(); }; sv.oninput = () => { snd.setLevel(sv.value / 100); if (!snd.on) { snd.toggle(true); showSnd(); } };
$('#turn').onclick = () => go(cat.monstrous ? 'idle' : 'stand');
function size() { const w = innerWidth, h = innerHeight; R.setSize(w, h); comp.setPixelRatio(R.getPixelRatio()); comp.setSize(w, h); cam.aspect = w / h; cam.fov = w < h ? 62 : 45; cam.updateProjectionMatrix(); } addEventListener('resize', size); size();

let T = 0;
function tick(dt) {
  T += dt; flick = Math.max(0, flick - dt); cat.lookAt = cam.position; if (who === 'day4') { day4.update(dt, cam.position); flick = Math.max(flick, day4.flick); day4.flick = 0; } day4.fixture.visible = who === 'day4';
  if (who === 'cat') {
  if (cat.action === 'walk') { const r = .55, a = T * .19 / r; cat.position.set(Math.cos(a) * r, 0, Math.sin(a) * r - .2); cat.rotation.y = -a; }
  if (cat.action === 'crawl') { const d = cat.crawlOn; if (d === 'crawl') { cat.position.z = -.5; cat.tread = 1; } else { cat.position.z += dt * .88; if (cat.position.z > .6) cat.position.z = -3.4; } } if (cat.action === 'die' && cat.t > 6) cat.t = 0; if (cat.action === 'hang' && cat.t > 7) cat.t = 0;
  if (cat.action === 'stalk') { cat.position.z += dt * .62; if (cat.position.z > .7) cat.position.z = -5; }
  if (cat.action === 'chase') { if (run === 0) { cat.position.z += dt * 2.6; if (cat.position.z > .9) { run = .001; } } else { run += dt; if (run > 1.1) { run = 0; cat.position.z = -6.6; } } if (run) cat.position.z = .9; }
  }
  const f = flick > 0 ? (Math.sin(T * 47) * Math.sin(T * 31) > .1 ? 1 : .06) : 1 - .04 * Math.sin(T * 13) * Math.sin(T * 7);
  const L = { bright: [11, 1.3, 0], dim: [3.0, .75, 0], torch: [0, .12, 34] }[light]; lamp.intensity = L[0] * f; hemi.intensity = L[1] * (flick > 0 ? .5 + .5 * f : 1); torch.intensity = Math.min(L[2], L[2] * .075 * Math.max(.3, cam.position.distanceToSquared(who === 'cat' || who === 'day4' ? cat.localToWorld(cat.cur.p.head.clone()) : rob.at))) * f; back.intensity = light === 'torch' ? .9 : 2.2;
  if (who === 'day4') { const k = 1 - day4.black; lamp.position.copy(day4.bulb()); lamp.intensity = (light === 'dim' ? 5.2 : lamp.intensity) * (light === 'dim' ? f : 1) * k; if (light === 'dim') hemi.intensity *= .62; hemi.intensity *= Math.max(.012, k); back.intensity *= k; torch.intensity *= k; fill.intensity = .75 * k * (.4 + .6 * f); fill.position.copy(cam.position).add(new THREE.Vector3(-.35, .35, .1)); day4.glow(light === 'torch' ? 0 : f * k); } else { lamp.position.set(.35, 2.45, 1.5); fill.intensity = 0; }
  torch.position.copy(cam.position).add(new THREE.Vector3(.10, -.10, 0)); torch.target.position.copy(ctl.target);
  cat.eyeU.uPupil.value += ((light === 'bright' ? .12 : .85) - cat.eyeU.uPupil.value) * Math.min(1, dt * 3 + (dt === 0)); cat.eyeU.uGlow.value = light === 'bright' ? .30 : light === 'torch' ? 1.5 : .95; if (who === 'day4') cat.eyeU.uGlow.value += day4.black * 1.6;
  if (cat.visible) cat.update(dt); if (rob.visible) { if (who !== 'day4') rob.lookAt = who === 'mop' ? null : cam.position; rob.update(dt); } blood.update(dt, cat.visible && cat.grow > .7); if (!(who === 'day4' && day4.camera(dt, cam, ctl))) ctl.update(); foley.update(dt, who, f * (1 - day4.black) * (light === 'torch' ? 0 : 1), flick > 0 && f < .5 && day4.black < 1); snd.update(cam); grain.uniforms.t.value = (T * 60 | 0) % 97; comp.render(dt);
}
const start = q.get('a') || 'idle'; setLight(q.get('l') || 'dim'); if (start in ACTIONS) cat.snap(start); go(start); $('#load').remove();
// contact sheet: play the scene once and paint chosen moments side by side
function sheet(times, cols = 4) {
  document.querySelector('#sheet')?.remove(); if (!times) return; frozen = true; snd.live = false; snd.silence(); go('day4'); const c = document.createElement('canvas'), w = 330, h = 250; c.id = 'sheet'; c.width = w * cols; c.height = h * Math.ceil(times.length / cols); c.style.cssText = 'position:fixed;inset:0;width:100%;z-index:9;background:#000'; const x = c.getContext('2d'); document.body.append(c); let i = 0;
  const pr = R.getPixelRatio(); R.setPixelRatio(1); R.setSize(w * 1.5, h * 1.5, false); comp.setPixelRatio(1); comp.setSize(w * 1.5, h * 1.5); cam.aspect = w / h; for (const t of times) { while (day4.t < t) sim(1 / 60); flick = 0; tick(.0005); x.drawImage(R.domElement, (i % cols) * w, (i / cols | 0) * h, w, h); x.fillStyle = '#fff'; x.font = '15px sans-serif'; x.fillText(t.toFixed(1), (i % cols) * w + 6, (i / cols | 0) * h + 17); i++; } R.setPixelRatio(pr); size();
}
function sim(h) { day4.update(h, cam.position); if (cat.visible) cat.update(h); rob.update(h); blood.update(h, cat.visible); day4.camera(h, cam, ctl); day4.flick = 0; }
window.__m = { sheet, sim, rob, blood, day4, snd, foley, day(t) { frozen = true; snd.live = false; snd.silence(); go('day4'); flick = 0; while (day4.t < t) sim(1 / 60); flick = 0; tick(.0005); }, bench(set) { set?.(); const gl = R.getContext(), px = new Uint8Array(4), t0 = performance.now(); for (let i = 0; i < 40; i++) { tick(.016); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); } return +((performance.now() - t0) / 40).toFixed(1); }, comp, scene, shot(a, l, t, p, g) { setLight(l); frozen = true; snd.live = false; snd.silence(); go(a); flick = 0; if (REAL(a) in ACTIONS) cat.snap(REAL(a), t); else rob.t = t; if (p) { cam.position.set(...p); ctl.target.set(...g); ctl.update(); } for (let i = 0; i < 40; i++) { if (a === 'chase' || a === 'stalk') cat.position.z = -.4; cat.lookAt = cam.position; cat.visible && cat.update(.016); rob.visible && rob.update(.016); } tick(.016); },  cat, cam, ctl, go, setLight, tick, THREE, R, set frozen(x) { frozen = x; snd.live = !x; if (x) snd.silence(); } }; let frozen = false, last = performance.now(), n = 0, acc = 0; window.__fps = 0;
R.setAnimationLoop(now => { const raw = (now - last) / 1000, dt = Math.min(.05, raw); last = now; acc += raw; if (++n === 60) { window.__fps = 60 / acc; n = acc = 0; } snd.live = !frozen; if (!frozen) tick(dt); });
