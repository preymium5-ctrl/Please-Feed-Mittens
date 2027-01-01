/* How loud the home screen's night scenes are, played in real time with the speakers off: (await import('/tests/loud.js')).run(['edge', 'roof']); the result is window.__loud (dB, one number every half second). */
export async function run(names) {
  const g = window.__g, p = g.porch, { ORDER, VISITS } = await import('/src/visits.js'), ch = new MessageChannel(); let wake; ch.port1.onmessage = () => wake(); const tick = () => new Promise(r => { wake = r; ch.port2.postMessage(0); }), out = window.__loud = { done: false }; g.frozen = true;
  for (const name of names) {
    if (p.on) p.stop(); g.home(true); const s = p.snd; try { s.master.disconnect(); } catch { /* already off */ } s.live = true; await s.ctx.resume(); for (let i = 0; i < 40; i++) p.update(.03, g.cam); s.silence(.01); p.turn = ORDER.indexOf(name); p.next = 0; p.update(.001, g.cam);
    const len = VISITS[name].len - .1, t0 = s.ctx.currentTime, rows = []; let last = t0, n = 0; while (s.ctx.currentTime - t0 < len) { await tick(); const now = s.ctx.currentTime; if (now - last < .016) continue; p.update(Math.min(.05, now - last), g.cam); s.update(g.cam); last = now; const [r, m] = s.rms(), k = Math.floor((now - t0) * 2); rows[k] ??= [0, 0]; rows[k][0] = Math.max(rows[k][0], r); rows[k][1] = Math.max(rows[k][1], m); n++; }
    out[name] = { fps: Math.round(n / len), db: rows.map(x => x ? Math.round(20 * Math.log10(x[0] + 1e-5)) : null).join(' '), peak: +Math.max(...rows.filter(Boolean).map(x => x[1])).toFixed(2) };
  }
  out.done = true; return out;
}
