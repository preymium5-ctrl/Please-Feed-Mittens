/* Hunts seen from where you stand: import('/tests/hunt.js'), then
   see(x, z, floor, yaw, pitch, () => H.hunt(V(x, y, z)), frames, step, first, cols)   pictures side by side
   stairs()   seconds she needs from floor to floor, both staircases, both ways (about 2 to 4 each) */
await import('/tests/view.js'); const G = window.G = __g, H = window.H = G.hunter; G.frozen = true; H.on.caught = () => {};
window.night = (d = 3) => { H.off(); setup(d, 21.6); G.story.phase = 'night'; G.story.h = 22; G.story.fade = G.story.fadeTo = 0; for (const c of G.cats.list) c.g.visible = false; for (const k in G.house.on) G.house.on[k] = 1; };
window.see = (px, pz, f, yaw, pitch, start, n = 12, dt = .1, first = .2, cols = 4) => { night(); const P = () => G.me.put(px, pz, f, yaw, pitch); P(); G.adv(.1, 1 / 30, null, true); const ok = start(); G.adv(first, 1 / 60, null, true); sheet(n, i => { if (i) G.adv(dt, 1 / 60, null, true); P(); G.tick(.0001); }, cols); return JSON.stringify([ok, H.mode, H.d?.toFixed(2), H.mon.gait.speed?.toFixed(2)]); };
const run = (start, px, pz, f) => { night(); const P = () => G.me.put(px, pz, f, 0, 0); P(); G.adv(.1, 1 / 30, null, true); H.hunt(start); let T = 0; for (let i = 0; i < 120 && H.mode === 'chase'; i++) { G.adv(.1, 1 / 60, null, true); P(); T += .1; } return H.mode + ' ' + T.toFixed(1); };
window.stairs = () => [run(V(9.2, 3, 11.9), 9.2, 18, 0), run(V(9.2, 0, 17.9), 9.2, 11.5, 1), run(V(17.6, 3, .4), 17.6, 5.8, 0), run(V(17.6, 0, 5.7), 17.6, .4, 1), run(V(11, 3, 11), 9.2, 14.8, 0), run(V(12, 3, 10), 12, 14, 0), run(V(12, 0, 14), 12, 10, 1)].join(', ');
