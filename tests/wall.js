/* Does any of her show on the wrong side of a wall? import('/tests/wall.js') then await wallTest().
   Points on her body are compared with the walls: a point that has come out of the front of the wall beside the door, on your side, is a fault. */
const T = __g.THREE, V3 = (x, y, z) => new T.Vector3(x, y, z);
const SEG = [['s0', 's1', .15], ['s1', 's2', .16], ['s2', 's3', .17], ['s3', 's4', .10], ['head', 'head', .15]]; for (const s of 'LR') SEG.push(['sh' + s, 'el' + s, .055], ['el' + s, 'wr' + s, .045], ['hi' + s, 'kn' + s, .07], ['kn' + s, 'hk' + s, .05], ['hk' + s, 'fo' + s, .05]);
export const points = mon => { const out = [], P = mon.cur.p; for (const [a, b, r] of SEG) for (let i = 0; i <= 6; i++) out.push([a + '-' + b, mon.localToWorld(P[a].clone().lerp(P[b], i / 6)), r]); return out; };
// C, n, j, T as in src/peek.js. depth: how far past the front face of the wall
export const poke = (mon, C, n, j, T0) => { let worst = [0, '']; for (const [name, p, r] of points(mon)) { const d = p.clone().sub(C), out = d.dot(n) + r - T0, side = d.dot(j); if (side < -r * .3 && out > worst[0]) worst = [out, name + ` side ${side.toFixed(2)}`]; } return worst; };
window.poke = poke; window.pts = points;
window.wallTest = () => {
  const g = __g, H = g.hunter, mon = H.mon, res = { tried: 0, bad: [], inside: 0 }; g.frozen = true; setup(3, 21.6); g.story.phase = 'night';
  for (const d of H.house.info.doors) { if (!d.lo || !d.hi || ['locked', 'closet'].includes(d.kind)) continue; for (const s of [1, -1]) for (const low of [false, true]) {
    const X = d.axis === 'x', c = V3(X ? d.c : d.line, d.floor * 3, X ? d.line : d.c), n = X ? V3(0, 0, s) : V3(s, 0, 0), p = c.clone().addScaledVector(n, 3); let l = 3; while (l > 2.3 && !H.nav.sees(p.clone().setY(c.y + 1.5), c.clone().addScaledVector(n, .3).setY(c.y + 1.5))) { l -= .2; p.copy(c).addScaledVector(n, l); } const yaw = Math.atan2(n.x, n.z);
    g.me.put(p.x, p.z, d.floor, yaw, 0); g.adv(.05, 1 / 30, null, true); H.off(); const f0 = Math.random; let ok = false; for (let k = 0; k < 6 && !ok; k++) ok = H.peek(low); if (!ok) continue; res.tried++;
    let w = [0, '']; for (let t = 0; t < 4.2 && H.busy; t += .06) { H.update(.06); if (!H.busy) break; const a = mon.cut[0], b = mon.cut[1]; if (a.constant > 1e5) { res.bad.push('no guard'); break; } const nn = a.normal.clone().negate(), jj = b.normal.clone(), C = a.coplanarPoint(V3(0, 0, 0)).addScaledVector(jj, -b.distanceToPoint(a.coplanarPoint(V3(0, 0, 0)))).addScaledVector(nn, .10); const q = poke(mon, C, nn, jj, .07); if (q[0] > w[0]) w = [q[0], q[1] + ` t ${t.toFixed(1)}`]; }
    if (w[0] > .02) res.bad.push(`${d.lo}/${d.hi} ${low ? 'low' : 'high'} ${w[0].toFixed(2)} ${w[1]}`); H.off(); } }
  return res; };
// How many frames of her crawling out through doorways have a limb inside a wall: leaveTest(). leaveTest(0) is without the squeeze, to compare
window.leaveTest = fit => {
  const g = __g; if (g.porch.on) g.porch.stop(); setup(3, 21.6); g.story.phase = 'night'; const H = g.hunter, m = H.mon, W = H.walk, hits = W.hits.filter(b => b.y1 - b.y0 > 1.9), sum = { n: 0, frames: 0, bad: 0, most: 0, by: {} };
  for (const d of H.house.info.doors) { if (!d.lo || !d.hi || ['locked', 'closet'].includes(d.kind)) continue; const X = d.axis === 'x', y = d.floor * 3, c = V3(X ? d.c : d.line, y, X ? d.line : d.c), n = X ? V3(0, 0, 1) : V3(1, 0, 0), a = c.clone().addScaledVector(n, 1.6), b = c.clone().addScaledVector(n, -1.6); if (W.blocked(a.x, a.z, y) || W.blocked(b.x, b.z, y)) continue;
    H.off(); m.snap('crawl'); H.stand(a, Math.atan2(-n.x, -n.z)); H.set('leave'); const e = H.house.doors.find(q => q.mid.x === c.x && q.mid.z === c.z); if (e) { e.open = 1; e.goal = 1; } if (!H.m.go(b)) continue; sum.n++;
    for (let i = 0; i < 90 && H.m.busy; i++) { H.gone = -99; H.mt = 1; H.update(1 / 30); if (fit === 0) { m.fit = null; m.update(0); } sum.frames++; let w = 0, nm = ''; for (const [k, p] of points(m)) for (const h of hits) { const q = Math.min(p.x - h.x0, h.x1 - p.x, p.z - h.z0, h.z1 - p.z); if (q > w && p.y > h.y0 && p.y < h.y1) { w = q; nm = k; } } if (w > .03) { sum.bad++; const k = nm + ' ' + d.lo + '/' + d.hi; sum.by[k] = (sum.by[k] || 0) + 1; } sum.most = Math.max(sum.most, w); } }
  H.off(); return sum; };
