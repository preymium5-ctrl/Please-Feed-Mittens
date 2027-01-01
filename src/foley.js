import { v, ss, clamp } from './rig.js';
import { ACTIONS } from './cat.js';
import { T } from './day4.js';
/* Foley: listens to what the bodies are doing (feet landing, limbs hitting the floor, mop strokes, drops of blood) and plays the matching sound.
   The day 4 scene adds a cue sheet on top: [time, sound, options]. `by` says where it comes from. */
const { sin, cos, PI, abs, min, max } = Math, R = Math.random;
const CUES = [
  [4.55, 'creak', { by: 'hall', vol: .9 }], [5.7, 'jaw', { by: 'cat', vol: .5, v: 2 }], [6.62, 'plip', { by: 'rob', vol: 1.5, v: 2 }], [6.72, 'plip', { by: 'rob', vol: 1.1, v: 4 }], [7.05, 'gasp', { by: 'rob', vol: .40, v: 1, mouth: 1 }], [7.6, 'plip', { by: 'rob', vol: 1.1, v: 1 }],
  [7.85, 'riser', { vol: .75 }], [8.5, 'gasp', { by: 'rob', v: 2, mouth: 1 }], [8.98, 'stinger', { v: 1, vol: .85 }], [9.25, 'hissing', { by: 'cat', v: 4, vol: .8 }], [9.9, 'whimper', { by: 'rob', v: 1, vol: .8, mouth: 1 }],
  [10.32, 'whoosh', { by: 'cat', v: 1 }], [10.36, 'roar', { by: 'cat', v: 1 }], ['grab', 'grab', { by: 'rob' }], [10.7, 'scream', { by: 'rob', v: 1, mouth: 1 }], [10.74, 'whoosh', { by: 'rob', v: 2, vol: 1.2 }], [11.62, 'choke', { by: 'rob', mouth: 1 }], [11.45, 'sniff', { by: 'cat', v: 2 }], [12.15, 'sniff', { by: 'cat', v: 1, rate: .9 }], [12.55, 'snarl', { by: 'cat', v: 1, vol: .7 }],
  // the leg: strain, a joint going, and only then the tear
  [13.02, 'strain', { by: 'legL', v: 1 }], [13.13, 'pop', { by: 'legL', v: 1, vol: .8 }], [13.16, 'scream', { by: 'rob', v: 2, mouth: 1 }], [13.72, 'strain', { by: 'legL', v: 2, vol: 1.2 }], [13.95, 'snarl', { by: 'cat', v: 2 }], [14.10, 'tear', { by: 'legL', v: 1 }], ['legOff', 'pop', { by: 'legL', v: 2 }], [14.32, 'spray', { by: 'legL', v: 1 }], [14.34, 'scream', { by: 'rob', v: 3, mouth: 1 }], [14.32, 'boom', { vol: .5 }],
  // the arm
  [15.2, 'snarl', { by: 'cat', v: 3, vol: .8 }], [15.35, 'jaw', { by: 'cat', v: 1, vol: .7 }], ['armBite', 'bite', { by: 'armL', v: 1 }], [16.0, 'scream', { by: 'rob', v: 4, mouth: 1 }], [16.12, 'shake', { by: 'cat' }], [16.3, 'strain', { by: 'armL', v: 2 }], [16.55, 'tear', { by: 'armL', v: 2 }], ['armOff', 'pop', { by: 'armL', v: 1 }], [16.78, 'spray', { by: 'armL', v: 2 }], [16.95, 'scream', { by: 'rob', v: 5, vol: .85, mouth: 1 }], ['armGo', 'spit', { by: 'cat' }],
  // in half
  [17.6, 'whimper', { by: 'rob', v: 3, vol: .8, mouth: 1 }], [18.0, 'strain', { by: 'waist', v: 1, rate: .78, vol: 1.2 }], [18.32, 'strain', { by: 'waist', v: 2, rate: .72, vol: 1.4 }], [18.30, 'scream', { by: 'rob', v: 2, vol: .9, mouth: 1 }], [18.45, 'tear', { by: 'waist', v: 3 }], ['halfOff', 'boom', { vol: .7 }], [18.78, 'spray', { by: 'waist', v: 3, vol: 1.3 }], [18.86, 'gurgle', { by: 'rob', mouth: 1 }],
  // the head
  [19.9, 'sniff', { by: 'cat', v: 3, rate: .92 }], [20.45, 'jaw', { by: 'cat', v: 2, vol: 1.2 }], ['bite', 'bite', { by: 'cat', v: 2 }], [21.12, 'strain', { by: 'cat', v: 1, rate: .9 }], [21.24, 'tear', { by: 'cat', v: 4 }], ['headOff', 'pop', { by: 'cat', v: 1, rate: .8 }], [21.48, 'spray', { by: 'neck', v: 1 }], [21.5, 'boom', { vol: .45 }], [21.86, 'slide', { by: 'waist' }], ...[0, 1, 2].map(i => [22.15 + i * .7306, 'chew', { by: 'cat', v: i + 1 }]), [22.52, 'chew', { by: 'cat', v: 4, vol: .5 }], [23.25, 'chew', { by: 'cat', v: 5, vol: .5 }], [23.72, 'gulp', { by: 'cat' }],
  // she remembers you
  [25.25, 'jaw', { by: 'cat', v: 2, vol: .6 }], [25.02, 'stinger', { v: 2, vol: .55 }], [25.5, 'snarl', { by: 'cat', v: 3, rate: .72, vol: .45 }], [25.7, 'hissing', { by: 'cat', v: 3, rate: .9 }], ['dark', 'lightoff', { by: 'bulb' }], [27.25, 'nearbreath', { by: 'cat', vol: 1.3 }], ['light', 'lighton', { by: 'bulb' }], [30.4, 'creak', { by: 'hall', v: 3, vol: .9 }],
].map(([t, n, o]) => [T[t] ?? t, n, o]).sort((a, b) => a[0] - b[0]);
// the end of it when it is you: on the floor, still listening
const LAST = [...CUES.filter(c => c[0] < 24), [22.3, 'gurgle', { by: 'rob', mouth: 1 }], [24.5, 'sniff', { by: 'cat', v: 3, vol: 1.1 }], [25.2, 'nearbreath', { by: 'cat', vol: 1.5 }], [26.0, 'jaw', { by: 'cat', v: 2, vol: .7 }], [27.0, 'bones', { by: 'cat', v: 2, vol: .9 }], [28.7, 'purr', { by: 'cat', vol: 1.2 }], [30.9, 'meow', { by: 'cat', v: 2, rate: .8, vol: 1.1 }]].sort((a, b) => a[0] - b[0]);
export class Foley {
  constructor(snd, cat, rob, blood, day4) {
    Object.assign(this, { snd, cat, rob, blood, day4 }); this.i = 0; this.pt = 0; this.lag = 0; this.said_ = {}; this.up = {}; this.cool = {}; this.clock = 0; this.heart = 0; this.next = { creak: 8, meow: 3, bite: 0, roar: 0, hey: 0 };
    blood.onSplat = (p, size) => snd.play('plip', { at: p.clone(), vol: clamp(size * 9, .16, 1), gap: .08, rate: 1.1 - size, wet: .2 }); blood.onSnap = p => snd.play('snap', { at: p.clone(), gap: .04, vol: .9 });
    const c = rob.onClatter; rob.onClatter = () => { c?.(); snd.play('clatter', { at: rob.mop.position.clone() }); };
    day4.vox = t => this.mouth(t);                  // his mouth moves to the loudness of the scream being played
  }
  mouth(t) { const m = this.snd.man; if (!m) return .4 * abs(sin(t * 3.1)); let y = 0; for (const c of CUES) { let [t0, n, o] = c; if (t0 > t) break; if (!o.mouth) continue; t0 -= this.lag - (this.said_[c[0] + n] ?? this.lag); const f = m[n].files[o.v ? o.v - 1 : 0], e = f.env; if (!e || t > t0 + f.len) continue; const k = (t - t0) / .05, i = min(e.length - 1, k | 0); y = max(y, e[i] + ((e[i + 1] ?? 0) - e[i]) * (k % 1)); } return y ** .7; }
  from(by) { const { cat, rob, day4 } = this; return { cat: () => cat.mouth(), rob: () => rob.W?.hd, bulb: () => day4.bulb(), hall: v(.4, .1, -4.5), legL: () => rob.stump('hipL').p, armL: () => rob.stump('shoL').p, waist: () => rob.stump('waist').p, neck: () => rob.stump('neck').p }[by]; }
  start(who) {                                      // a different button was pressed
    const { snd, cat } = this; if (this.who) snd.silence(.12); const was = this.mon; this.mon = who in ACTIONS ? ACTIONS[who] : null; this.up = {}; this.stroke = null; this.i = 0; this.pt = 0; this.clock = 0; this.slam = false; this.heart = 0; Object.assign(this.next, { meow: 1.2 + R() * 2, bite: .3, roar: .15, hey: .25, snarl: 0, hiss: 1.6 });
    if (this.who && !['stalk', 'chase', 'peek'].includes(who) && was !== null && this.mon !== null && was !== this.mon && cat.grow > 0 === !!was) { const at = () => cat.localToWorld(v(0, .3 + cat.grow, 0)); snd.play('bones', { at, v: this.mon ? 1 : 2, rate: this.mon ? 1 : 1.15 }); if (this.mon) snd.play('snarl', { at: () => cat.mouth(), v: 3, delay: 1.15 }); else snd.play('meow', { at, v: 3, delay: 1.5 }); } this.who = who;
  }
  update(dt, who, lit, flicker) {
    const { snd, cat, rob, day4 } = this, d4 = who === 'day4', t = d4 ? day4.t : this.clock; this.clock += dt; if (!snd.man) return; const S = (a, b) => ss(T[a] ?? a, T[b] ?? b, t);
    if (d4 && t < this.pt) { this.i = 0; this.slam = false; this.heart = 0; snd.silence(.1); }
    // the house
    const hush = d4 ? (1 - .65 * S(4.8, 6)) * (1 - .5 * S(10.3, 10.6)) * (1 - .8 * S(23.8, 24.1) + .8 * S(24.8, 25.5)) + .45 * S(29, 31) : 1; snd.hold('room', 'room', hush); snd.hold('buzz', 'buzz', lit * (d4 ? .9 : .45), { at: d4 ? day4.bulb() : v(.35, 2.45, 1.5), ease: .02 }); if (flicker && !this.wasF) snd.play('flicker', { at: d4 ? day4.bulb() : v(.35, 2.4, 1.5), gap: .07 }); this.wasF = flicker;
    if (!d4 && this.clock > this.next.creak) { this.next.creak = this.clock + 11 + R() * 14; snd.play('creak', { at: v((R() - .5) * 2, R() < .5 ? .1 : 2.5, -2 - R() * 5), vol: .5 }); }
    if (cat.visible) this.creature(dt, who, d4, t); if (rob.visible) this.roberto(dt, who, d4, t); if (d4) this.scene(dt, t, S); this.pt = t;
  }
  feet(o, list, hi, lo, hit) { for (const n of list) { const q = o.p[n]; if (!q) continue; if (q.y > hi) this.up[n] = true; else if (this.up[n] && q.y < lo) { this.up[n] = false; hit(q); } } }
  creature(dt, who, d4, t) {
    const { snd, cat } = this, a = cat.action, n = this.next, c = this.clock, mouth = () => cat.mouth();
    if (cat.grow > .7) {
      const gallop = a === 'chase'; this.feet(cat.cur, gallop ? ['foL', 'foR', 'haL', 'haR'] : ['foL', 'foR'], .070, .046, q => snd.play('step', { at: cat.localToWorld(q.clone()), vol: gallop ? .95 : d4 ? .85 : .7, rate: gallop ? 1.12 : .95 }));
      if (!d4) { snd.hold('breath', 'breath', a === 'scream' ? 0 : gallop ? .5 : .9, { at: mouth, rate: gallop ? 1.7 : a === 'peek' ? .9 : 1 }); snd.hold('growl', 'growl', gallop ? 1 : a === 'stalk' ? .45 : a === 'stand' ? .22 : 0, { at: mouth, rate: gallop ? 1.25 : 1 }); }
      if (a === 'scream' && c > n.roar) { n.roar = c + 3.7; snd.play('roar', { at: mouth }); } if (a === 'peek') { const k = sin(cat.t * 5) > 0; if (this.tapping && !k) snd.play('tap', { at: () => cat.hand('L') }); this.tapping = k; }
      if (!d4 && ['stalk', 'stand', 'peek'].includes(a) && c > n.hiss) { n.hiss = c + 5 + R() * 5; snd.play('hissing', { at: mouth }); }
      if (gallop) { const near = cat.position.z > -.6; if (near && !this.near) snd.play('snarl', { at: mouth, v: 2, vol: 1.1 }); this.near = near; }
    } else if (cat.grow < .2) {
      const at = () => cat.localToWorld(cat.cur.p.head.clone()); if (a === 'walk') this.feet(cat.cur, ['foL', 'foR', 'haL', 'haR'], .028, .020, q => snd.play('paw', { at: cat.localToWorld(q.clone()) })); snd.hold('purr', 'purr', a === 'sit' ? 1 : a === 'eat' ? .35 : 0, { at });
      if (a === 'eat' && c > n.bite) { n.bite = c + .28 + R() * .34; snd.play('kibble', { at, vol: .6 + R() * .5 }); } if ((a === 'idle' || a === 'walk') && c > n.meow) { n.meow = c + 6 + R() * 7; snd.play('meow', { at, v: R() < .25 ? 3 : R() < .5 ? 2 : 1 }); }
    }
  }
  roberto(dt, who, d4, t) {
    const { snd, rob } = this, head = () => rob.W?.hd, c = this.clock, act = rob.action, n = this.next; if (!rob.W) return;
    if (act === 'mop') { const s = cos(rob.t * 1.75) > 0; if (s !== this.stroke && rob.rate > .4) snd.play('mop', { at: () => rob.lastMop?.[0] ?? rob.at, rate: .9 * rob.rate, vol: d4 ? 1 : .9 }); this.stroke = s; snd.hold('hum', 'hum', d4 ? (t < T.stop + .12 ? 1 : 0) : 1, { at: head, ease: .05 }); }
    if (!rob.doll) this.feet({ p: { anL: rob.cur.p.anL, anR: rob.cur.p.anR } }, ['anL', 'anR'], .125, .104, q => snd.play('shoe', { at: v(rob.at.x, 0, rob.at.z), vol: 1 })); else for (const [name, speed, p] of rob.doll.hits.splice(0)) this.impact(name, speed, p, c);
    if (who === 'wave') { if (c > n.hey) { this.said = c; n.hey = c + 5.5; snd.play('hey', { at: head }); } const f = snd.man.hey.files[0], k = (c - (this.said ?? -9)) / .05; rob.scream = .04 + .55 * (f.env[k | 0] ?? 0); }
    if (who === 'scared') { if (c > n.hey) { n.hey = c + 7; snd.play(this.first === c ? 'gasp' : R() < .5 ? 'gasp' : 'whimper', { at: head, vol: .8 }); } snd.hold('pant', 'pant', 1, { at: head }); }
  }
  impact(name, speed, p, c) {                       // a loose part hits the floor: big parts thud, small ones slap
    const big = /^(wt|ck|cn|tl|tr|tb|ws|pv|pl|pr|pf|hi[LR])$/.test(name), g = big ? 'b' : 'l' + name.at(-1); if (speed < (big ? 1.1 : 1.3) || c < (this.cool[g] ?? 0)) return; this.cool[g] = c + (big ? .35 : .16); this.snd.play(big ? 'body' : 'limb', { at: p, vol: clamp(speed / 3.6, .25, 1.1), rate: big ? 1 : 1.08 });
  }
  scene(dt, t, S) {
    const { snd, cat, rob, day4 } = this, mouth = () => cat.mouth(), head = () => rob.W?.hd, me = day4.keep, Q = me ? LAST : CUES;
    while (this.i < Q.length && Q[this.i][0] <= t) { const [t0, n, o] = Q[this.i++]; this.said_[t0 + n] = this.lag; if (t - t0 < .25) snd.play(n, { ...o, ...(o.mouth && this.pitch ? { rate: (o.rate ?? 1) * this.pitch } : {}), at: o.by && this.from(o.by) }); }
    if (day4.done.has('slam') && !this.slam) { this.slam = true; const at = rob.W.ck.clone(); snd.play('slam', { at }); snd.play('boom', { vol: .8 }); snd.play('oof', { at: head, delay: .03 }); snd.play('creak', { at: () => day4.bulb(), v: 1, vol: .5, rate: 1.5, delay: .35 }); }
    const alive = 1 - S('dead', 19.7); snd.hold('breath', 'breath', me && t > 27 ? 0 : cat.visible ? .55 + .45 * S(3, 5.2) - .4 * S(10.2, 10.5) + .35 * S(21.8, 23.5) - .95 * S(23.75, 24.05) + 1.1 * S(24.9, 25.6) : 0, { at: mouth, rate: 1 + .3 * S(10.4, 11) - .25 * S(24, 25) }); snd.hold('growl', 'growl', me && t > 25 ? 0 : cat.visible ? .7 * S(8.9, 10) + .25 * S(12.4, 13) - .5 * S(19.2, 19.8) - .3 * S(21.7, 23) + .7 * S(25.2, 26.4) : 0, { at: mouth, rate: 1 + .15 * S(12.5, 14) - .2 * S(19, 20) });
    snd.hold('drone', 'drone', t < T.dark ? .75 * S(4.6, 8) - .25 * S(10.6, 11.5) + .3 * S(17.5, 18.5) - .8 * S(21.8, 23.9) + .7 * S(24.6, 26.4) : 0); snd.hold('pant', 'pant', (S(9.1, 9.5) * (1 - S(10.3, 10.5)) + S(12.0, 12.4) * (1 - S(12.95, 13.1)) + .8 * S(15.0, 15.2) * (1 - S(15.8, 15.95))) * alive, { at: head, rate: 1.15 }); snd.hold('ring', 'ring', me ? .7 * S(21.2, 21.6) * (1 - S(23, 27)) + .5 * S(29.5, 32) : S(27.9, 28.3) * (1 - S(29.2, 31.5)));
    // a heartbeat that is yours: quicker as she closes in, and again in the dark
    const beat = me && t > 21.6 ? L(.8, 2.3, S(22, 31.5)) : t < 6.2 ? 0 : t < T.lunge ? L(1.05, .46, S(6.2, 10.4)) : t < 24.9 ? 0 : t < T.gone ? L(.9, .36, S(24.9, 27.9)) : t < 31 ? L(.55, 1.2, S(28, 31)) : 0; if (beat && t > this.heart) { this.heart = t + beat; snd.play('heart', { vol: t < T.lunge ? .5 + .5 * S(6.2, 10) : t < T.dark ? .7 : 1.1 - .7 * S(28.4, 31), jitter: .01 }); }
    if (!me && t > 29.2 && t > (this.drip ?? 0)) { this.drip = t + .7 + R() * 1.5; snd.play('plip', { at: v(1.1, .05, -1.1), vol: .9, wet: .6 }); } else if (t < 29) this.drip = 0;
  }
}
const L = (a, b, k) => a + (b - a) * k;
