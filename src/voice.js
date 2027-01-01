/* Spoken lines. Each is public/voice/<id>.ogg with a caption in Tagalog and English a loudness curve, and the time of every sound (lips), which move the speaker's mouth. */
const $ = s => document.querySelector(s), NAMES = { tesia: 'Tesia', ronnie: 'Ronnie', michael: 'Michael', lisa: 'Lisa', randy: 'Randy', roberto: 'Roberto', nena: 'Aling Nena', radio: 'Radio', lola: 'Lola, on the phone' };
/* Where the mouth is at time t of a line (tools/lipsync.py found when each sound is said). Lips start to move before the sound and slide from one shape into the next: [rest, a, e, i, o, u, m b p, f v, s, t d n l r, k g ng] */
const ease = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export function lipsAt(L, t, out = new Float32Array(11)) {
  out.fill(0); t *= 100; let sum = 0; for (let n = 0; n < L.length; n += 2) { const a = L[n], b = L[n + 2] ?? a + 14; if (b + 6 < t) continue; if (a - 7 > t) break; const s = L[n + 1], q = s === 6 || s === 7, w = ease(a - (q ? 6 : 7), a + 1.5, t) * (1 - ease(b - (q ? 1.5 : 3), b + (q ? 3.5 : 5), t)); out[s] = Math.max(out[s], w); }
  for (const w of out) sum += w; if (sum > 1) for (let i = 0; i < 11; i++) out[i] /= sum; const shut = Math.max(out[6], out[7]); if (shut > .35) for (let i = 1; i < 11; i++) if (i !== 6 && i !== 7) out[i] *= 1 - shut * .8; return out;
}
export class Voice {
  constructor(snd, base = './voice/') { Object.assign(this, { snd, base }); this.man = {}; this.now = null; this.jobs = {}; this.box = $('#say'); }
  async load() { this.man = await (await fetch(this.base + 'voice.json')).json(); return this; }
  fetch(id) { return this.jobs[id] ??= (async () => { const l = this.man[id]; if (!l) throw new Error('no line called ' + id); const b = await this.snd.ctx.decodeAudioData(await (await fetch(this.base + id + '.ogg')).arrayBuffer()), f = 'v_' + id; this.snd.buf[f] = b; this.snd.man[f] = { files: [{ f, len: b.duration, env: l.env }], gain: l.who.startsWith('it') ? 1.15 : .95, hrtf: !['radio', 'lola'].includes(l.who) || true, wet: l.who.startsWith('it') ? .45 : .16 }; })().catch(e => { this.jobs[id] = null; console.error('line failed to load', id, e); }); }
  warm(ids) { for (const i of ids) if (this.man[i]) this.fetch(i); }
  // who: a Person whose mouth moves; at: where the voice comes from; quiet: no caption; lp: heard through walls
  say(id, { who = null, at = null, vol = 1, lp = 0, quiet = false, rate = 1 } = {}) {
    const l = this.man[id]; if (!l) return null; const j = { id, l, who, t: -.02, len: l.len / rate, rate, at: at ?? (who ? () => who.mouth() : undefined), vol, lp, quiet, h: null, end: false }; this.fetch(id).then(() => { j.ready = true; }); this.stop(who); (this.list ??= []).push(j); return j;
  }
  stop(who) { for (const j of this.list ?? []) if (!who || j.who === who) { if (j.h) this.snd.drop(j.h, .1); if (j.who) j.who.rob.scream = j.who.rob.lips = null; j.end = true; } }
  update(dt, ear) {
    let show = null; for (const j of this.list ??= []) {
      if (j.end) continue; if (!j.ready) { j.late = (j.late ?? 0) + dt; if (j.late < 3) continue; j.ready = true; } if (!j.h && !j.went) { j.went = true; j.h = this.snd.buf['v_' + j.id] ? this.snd.play('v_' + j.id, { at: j.at, vol: j.vol, rate: j.rate, jitter: 0, ...(j.lp ? { lp: j.lp } : {}) }) : null; } j.t += dt; if (j.t > j.len + .12) { j.end = true; if (j.who) j.who.rob.scream = j.who.rob.lips = null; continue; }
      const k = j.t * j.rate / .04, e = j.l.env, y = (e[k | 0] ?? 0) + ((e[(k | 0) + 1] ?? 0) - (e[k | 0] ?? 0)) * (k % 1); if (j.who) { j.who.rob.scream = .02 + .62 * Math.max(0, y) ** .8; if (j.l.lips) j.who.rob.lips = lipsAt(j.l.lips, j.t * j.rate, j.who.rob.lips ?? undefined); } const p = typeof j.at === 'function' ? j.at() : j.at; if (!j.quiet && (!p || j.vol > 1.4 || p.distanceTo(ear) < 13)) show = j;
    } this.list = this.list.filter(j => !j.end); const id = show?.id ?? ''; if (id !== this.shown) { this.shown = id; if (show) { const w = show.l.who, n = w === 'it' ? '???' : w.startsWith('it_') ? (NAMES[w.slice(3)] ?? '') + '?' : NAMES[w] ?? w, [a, b, c] = this.box.children; a.textContent = n; b.textContent = show.l.tl; c.textContent = show.l.en; this.box.className = 'on' + (w.startsWith('it') ? ' it' : ''); } else this.box.className = ''; }
  }
  get busy() { return (this.list ?? []).some(j => !j.quiet); }
}
