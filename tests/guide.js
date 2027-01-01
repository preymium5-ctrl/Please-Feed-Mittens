/* Where does the way lead? For each day: the work is done, you rest, the evening begins, and at night you go to sleep. Lists every place the guide points to.
   const { default: t } = await import('/tests/guide.js'); await t([1, 2, 3])          use a page on http://[::1]:5190, never the one with a saved game */
export default async function (days = [1, 2, 3, 4, 5, 6, 7]) {
  const g = window.__g, s = g.story, out = [], BED = [1.3, 3.7, 3.35], q = p => [p.x, p.y, p.z].map(n => +n.toFixed(1)), isBed = p => Math.hypot(p.x - BED[0], p.y - BED[1], p.z - BED[2]) < .3; g.hunter.on.caught = () => {};
  for (const d of days) {
    const L = []; let last = '', clock = 0; const look = tag => { const w = s.hunter.hunting ? null : s.way(), k = w ? (isBed(w.at) ? 'BED' : q(w.at).join(' ')) : '-', line = `${tag} ${s.phase} ${s.h.toFixed(1)} ${k} | ${s.now && !s.now.done ? s.now.text : ''}`, id = tag + (k === '-' || k === 'BED' ? k : 'x') + (s.now?.text ?? '');          // somebody who walks is listed once
      if (id !== last) { last = id; L.push(line); } return k; };
    const run = (sec, tag, f) => { for (let t = 0; t < sec; t += 1 / 20) { g.adv(1 / 20, 1 / 20, null, true); g.me.active = true; s.next = 99; if (s.hunter.hunting) s.hunter.off(); look(tag); if (f?.()) return true; } return !f; }, to = (x, z, f) => g.me.put(x, z, f, 0, 0);
    g.jump(d); run(150, 'morning', () => { if (s.meetAt && s.tasks.some(t => t.id[0] === 'g')) to(s.meetAt.x + 1, s.meetAt.z, s.meetAt.y > 1 ? 1 : 0); return s.tasks.some(t => t.id[0] !== 'g'); });
    for (let i = 0; i < 2; i++) { for (const t of s.tasks) if (!t.done && t.id !== 'phone') { t.done = true; } run(d === 5 && !i ? 30 : .2, 'done', d === 5 ? () => s.tasks.some(t => t.id === 'phone') : null); if (d === 5 && s.tasks.some(t => t.id === 'phone')) { s.picked = true; run(60, 'phone', () => !s.scene_ && !s.open('phone')); } }
    to(1.9, 3.35, 1); const may = s.mayRest(), before = look('done'); s.run(s.rest()); run(1.9, 'resting'); const bad = []; run(100, 'rested', () => { const k = look('rested'); if (k === 'BED') bad.push(s.h); const o = s.tasks.find(t => t.id === 'door'); if (o && !o.done) to(10.95, 15.6, 0); return s.phase === 'night' && s.tasks.some(t => !t.done && !/talking/.test(t.text)); });
    s.jobs = []; s.scene_ = false; s.mute = false; s.film.on && s.film.stop(); s.bedtime(); g.adv(.1, 1 / 20, null, true); const night = look('bedtime'); s.run(s.sleep()); let asleep = 0; run(1.2, 'asleep', null); run(14, 'asleep', () => { if (s.phase === 'asleep' && look('asleep') !== '-') asleep++; return s.phase === 'day'; }); run(3, 'next day'); out.push({ d, may, before, night, badAfterRest: bad.length, whileAsleep: asleep, L });
  }
  return out;
}
