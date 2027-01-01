import * as THREE from 'three';
/* Sound engine: loads public/sounds, places each sound in the room, adds the hallway's echo.
   play() fires a one-shot. hold() keeps a loop going for as long as it is called every frame, then fades it out by itself.
   To swap in a recording, replace the .ogg of the same name; nothing else needs to change. */
const P = new THREE.Vector3(), F = new THREE.Vector3(), U = new THREE.Vector3(), MAX = 52;
export class Sound {
  constructor() {
    this.ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }); const c = this.ctx; this.live = false; this.voices = new Set(); this.held = new Map(); this.last = {}; this.turn = {}; this.log = []; this.buf = {}; this.man = null; this.frame = 0;
    this.level = +(localStorage.getItem('mittens-vol') ?? .8); this.on = localStorage.getItem('mittens-sound') !== 'off';
    this.master = c.createGain(); this.master.gain.value = 0; this.bus = c.createGain(); this.lim = c.createDynamicsCompressor(); this.lim.threshold.value = -9; this.lim.knee.value = 6; this.lim.ratio.value = 10; this.lim.attack.value = .002; this.lim.release.value = .16;
    this.echo = c.createConvolver(); this.wet = c.createGain(); this.wet.gain.value = .85; this.echo.connect(this.wet).connect(this.bus); this.dull = c.createBiquadFilter(); this.dull.type = 'lowpass'; this.dull.frequency.value = 20000; this.dull.Q.value = .3; this.bus.connect(this.dull).connect(this.lim).connect(this.master).connect(c.destination); this.meter = c.createAnalyser(); this.meter.fftSize = 2048; this.lim.connect(this.meter); this._gain();
    const wake = () => { if (!document.hidden && c.state !== 'running') c.resume(); }; for (const e of ['pointerdown', 'keydown']) addEventListener(e, wake); document.addEventListener('visibilitychange', () => { document.hidden ? c.suspend() : c.resume().catch(() => {}); });      // browsers only allow sound after a click or key
  }
  async load(base = './sounds/') {
    const get = async f => this.ctx.decodeAudioData(await (await fetch(base + f + '.ogg')).arrayBuffer()); const m = await (await fetch(base + 'manifest.json')).json();
    await Promise.all([get('ir').then(b => { this.echo.buffer = b; }), ...Object.values(m).flatMap(s => s.files).map(async o => { this.buf[o.f] = await get(o.f); })]); this.man = m; return this;
  }
  _gain() { this.master.gain.setTargetAtTime(this.on ? this.level ** 1.6 * 1.25 : 0, this.ctx.currentTime, .03); }
  setLevel(x) { this.level = x; localStorage.setItem('mittens-vol', x); this._gain(); }
  muffle(on) { this.dull.frequency.setTargetAtTime(on ? 1900 : 20000, this.ctx.currentTime, on ? .12 : .06); }      // ears inside a cupboard
  toggle(on = !this.on) { this.on = on; localStorage.setItem('mittens-sound', on ? 'on' : 'off'); this._gain(); return on; }
  // o: at (point or function), vol, rate, jitter, v (which variant, 1-based), delay, wet, gap (minimum seconds between two of these), lp (muffled above this many Hz)
  play(name, o = {}) {
    if (!this.live || !this.man || this.ctx.state !== 'running') return null; const s = this.man[name], c = this.ctx, now = c.currentTime + (o.delay || 0); if (!s) throw new Error('no sound called ' + name);
    if (o.gap && now - (this.last[name] ?? -9) < o.gap) return null; if (this.voices.size >= MAX && !o.loop && (o.vol ?? 1) < .5) return null; this.last[name] = now;
    const n = s.files.length, i = o.v ? o.v - 1 : (this.turn[name] = ((this.turn[name] ?? Math.floor(Math.random() * n)) + 1 + Math.floor(Math.random() * Math.max(1, n - 1))) % n), src = c.createBufferSource(), g = c.createGain(), send = c.createGain(), vol = s.gain * (o.vol ?? 1), h = { name, at: o.at, src, g, vol, end: false };
    src.buffer = this.buf[s.files[i].f]; src.loop = !!s.loop; h.rate = (o.rate ?? 1) * (1 + (Math.random() - .5) * 2 * (o.jitter ?? (s.loop || s.files[i].env ? 0 : .05))); src.playbackRate.value = h.rate; g.gain.value = o.loop ? 0 : vol; if (o.lp) { const q = c.createBiquadFilter(); q.type = 'lowpass'; q.frequency.value = o.lp; q.Q.value = .4; src.connect(q).connect(g); } else src.connect(g);
    if (o.at && s.hrtf) { const p = h.pan = c.createPanner(); p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = 1.1; p.rolloffFactor = 1.05; this._place(h, true); g.connect(p).connect(this.bus); } else g.connect(this.bus);
    send.gain.value = o.wet ?? s.wet; g.connect(send).connect(this.echo); src.onended = () => { this.voices.delete(h); g.disconnect(); send.disconnect(); h.pan?.disconnect(); }; src.start(now); this.voices.add(h); this.log.push([+now.toFixed(3), s.files[i].f, +vol.toFixed(3)]); if (this.log.length > 900) this.log.shift(); return h;
  }
  hold(key, name, vol, o = {}) {
    if (!this.live || !this.man || this.ctx.state !== 'running') return; let h = this.held.get(key); if (!h) { if (vol < .004) return; h = this.play(name, { ...o, loop: true }); if (!h) return; this.held.set(key, h); }
    const t = this.ctx.currentTime; h.seen = this.frame; h.at = o.at; h.g.gain.setTargetAtTime(vol * this.man[name].gain, t, o.ease ?? .12); h.src.playbackRate.setTargetAtTime(o.rate ?? 1, t, .1);
  }
  drop(h, fade = .12) { if (!h || h.end) return; h.end = true; const t = this.ctx.currentTime; h.g.gain.cancelScheduledValues(t); h.g.gain.setTargetAtTime(0, t, fade / 3); try { h.src.stop(t + fade * 1.6); } catch { /* already over */ } }
  silence(fade = .15) { for (const h of this.voices) this.drop(h, fade); this.held.clear(); }
  _place(h, now) { const q = typeof h.at === 'function' ? h.at() : h.at; if (!q || !Number.isFinite(q.x + q.y + q.z)) return; const t = this.ctx.currentTime, p = h.pan; if (now) { p.positionX.value = q.x; p.positionY.value = q.y; p.positionZ.value = q.z; } else { p.positionX.setTargetAtTime(q.x, t, .02); p.positionY.setTargetAtTime(q.y, t, .02); p.positionZ.setTargetAtTime(q.z, t, .02); } }
  update(cam) {                                     // once a frame: ears follow the camera, sounds follow what makes them
    const l = this.ctx.listener, t = this.ctx.currentTime; cam.getWorldPosition(P); cam.getWorldDirection(F); U.set(0, 1, 0).applyQuaternion(cam.quaternion);
    if (l.positionX) for (const [k, x] of [['positionX', P.x], ['positionY', P.y], ['positionZ', P.z], ['forwardX', F.x], ['forwardY', F.y], ['forwardZ', F.z], ['upX', U.x], ['upY', U.y], ['upZ', U.z]]) l[k].setTargetAtTime(x, t, .012); else { l.setPosition(P.x, P.y, P.z); l.setOrientation(F.x, F.y, F.z, U.x, U.y, U.z); }
    for (const h of this.voices) if (h.pan && typeof h.at === 'function') this._place(h); for (const [k, h] of this.held) if (h.seen !== this.frame) { this.drop(h, .3); this.held.delete(k); } this.frame++;
  }
  rms() { const a = new Float32Array(2048); this.meter.getFloatTimeDomainData(a); let s = 0, m = 0; for (const x of a) { s += x * x; m = Math.max(m, Math.abs(x)); } return [Math.sqrt(s / 2048), m]; }
}
