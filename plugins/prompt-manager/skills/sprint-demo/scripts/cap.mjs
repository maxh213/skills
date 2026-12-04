// Capture an animation page frame by frame through Chrome's DevTools port.
// node cap.mjs <port> <url> <outdir> <seconds | t1,t2,...> <fps> [slow]
//   seconds: renders seconds*fps frames (f00000.jpg ...); a comma list renders just those times (previews).
//   slow: stretch time (1.25 = 80% speed): frame i shows page time i/fps/slow, so pass seconds*slow as <seconds>.
// The page must define window.seek(t) (both motion kits do).
const [,, port, url, out, spec, fpsArg, slowArg] = process.argv;
const slow = Number(slowArg || 1);
const fs = await import('node:fs');
fs.mkdirSync(out, { recursive: true });
const to = (p, ms, w) => Promise.race([p, new Promise((_, j) => setTimeout(() => j(new Error('timeout ' + w)), ms))]);
const list = await to(fetch(`http://127.0.0.1:${port}/json`).then(r => r.json()), 5000, 'json');
const page = list.find(t => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await to(new Promise(r => ws.addEventListener('open', r)), 5000, 'open');
let id = 0; const pend = new Map();
ws.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } });
const call = (method, params = {}) => to(new Promise(res => { const my = ++id; pend.set(my, res); ws.send(JSON.stringify({ id: my, method, params })); }), 20000, method);
await call('Page.enable');
await call('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
await call('Page.navigate', { url });
await new Promise(r => setTimeout(r, 3500));
const f = await call('Runtime.evaluate', { expression: 'document.fonts.ready.then(()=>[...document.fonts].filter(x=>x.status==="loaded").map(x=>x.family+" "+x.weight).join(","))', awaitPromise: true, returnByValue: true });
console.log('fonts:', f.result?.result?.value || '(none loaded: check the font link)');
const times = spec.includes(',') ? spec.split(',').map(Number) : Array.from({ length: Math.round(Number(spec) * Number(fpsArg)) }, (_, i) => i / Number(fpsArg));
for (let i = 0; i < times.length; i++) {
  const t = spec.includes(',') ? times[i] : times[i] / slow;
  await call('Runtime.evaluate', { expression: `seek(${t})`, awaitPromise: true });
  const s = await call('Page.captureScreenshot', { format: 'jpeg', quality: 92, clip: { x: 0, y: 0, width: 1920, height: 1080, scale: 1 } });
  if (!s.result?.data) { console.log('no data', JSON.stringify(s).slice(0, 300)); process.exit(1); }
  fs.writeFileSync(`${out}/f${String(i).padStart(5, '0')}.jpg`, Buffer.from(s.result.data, 'base64'));
  if (i % 100 === 0) console.log('frame', i, t.toFixed(2));
}
console.log('done', times.length); ws.close(); process.exit(0);
