// Takes frames from the page and writes one near-lossless clip per shot, plus its list of sounds.   node tools/trailer/receive.mjs
import http from 'node:http'; import { spawn } from 'node:child_process'; import { writeFileSync } from 'node:fs'; import { once } from 'node:events';
const OUT = new URL('../../art/trailer/shots/', import.meta.url).pathname.slice(1), open = {};
http.createServer(async (q, r) => {
  r.setHeader('Access-Control-Allow-Origin', q.headers.origin?.includes(':5190') ? q.headers.origin : 'null'); r.setHeader('Access-Control-Allow-Headers', '*'); if (q.method === 'OPTIONS') return r.end();
  if (!q.headers.origin?.includes(':5190')) { r.statusCode = 403; return r.end(); } const u = new URL(q.url, 'http://x'), n = (u.searchParams.get('n') ?? '').replace(/[^a-z0-9_]/g, ''), b = []; for await (const c of q) b.push(c); const d = Buffer.concat(b);
  if (u.pathname === '/frame') { const f = open[n] ??= spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '9', '-pix_fmt', 'yuv420p', '-r', '30', OUT + n + '.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] }); if (!f.stdin.write(d)) await once(f.stdin, 'drain'); }
  if (u.pathname === '/end') { writeFileSync(OUT + n + '.json', d); const f = open[n]; delete open[n]; if (f) { f.stdin.end(); await once(f, 'close'); } console.log('saved', n); }
  if (u.pathname === '/file') writeFileSync(OUT + n + '.png', d); r.end('ok');
}).listen(5299, '127.0.0.1', () => console.log('ready'));
