// Drive a page like a person would, for screen recordings: real X mouse and keyboard input (xdotool),
// so native popups such as <select> lists open and show on camera. DevTools is used only to find
// where elements are and to navigate.
//   DISPLAY=:N node drive.mjs <port> <steps.txt>      one step per line, # comments allowed
//   DISPLAY=:N node drive.mjs <port> <step...>        a single step
// Steps:  goto <url> | pause <ms> | scroll <selector> | click <selector> | type <text> [delayMs]
//         key <xdotool key, e.g. Return Down Tab> [count] | wait <selector> [timeoutMs] | eval <js>
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
const [,, port, ...rest] = process.argv;
const list = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r));
let id = 0; const pend = new Map();
ws.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } });
const call = (method, params = {}) => new Promise(res => { const my = ++id; pend.set(my, res); ws.send(JSON.stringify({ id: my, method, params })); });
const js = async (expr) => (await call('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })).result?.result?.value;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const xdo = (...a) => execFileSync('xdotool', a.map(String));
const q = s => JSON.stringify(s);
async function point(sel) {
  const r = await js(`(()=>{const e=document.querySelector(${q(sel)});if(!e)return null;const b=e.getBoundingClientRect();
    return {x:b.left+b.width/2,y:b.top+b.height/2,dpr:devicePixelRatio,sx:screenX,sy:screenY,top:outerHeight-innerHeight}})()`);
  if (!r) throw new Error('no element ' + sel);
  return [Math.round((r.sx + r.x) * r.dpr), Math.round((r.sy + r.top + r.y) * r.dpr)];
}
const steps = rest.length === 1 && fs.existsSync(rest[0])
  ? fs.readFileSync(rest[0], 'utf8').split('\n').map(l => l.trim()).filter(l => l && !l.startsWith('#'))
  : [rest.join(' ')];
for (const line of steps) {
  const [cmd, ...a] = line.split(' '); const arg = a.join(' ');
  if (cmd === 'goto') { await call('Page.navigate', { url: arg }); await sleep(300);
    for (let i = 0; i < 100 && (await js('document.readyState')) !== 'complete'; i++) await sleep(100); await sleep(500); }
  else if (cmd === 'pause') await sleep(Number(arg));
  else if (cmd === 'scroll') { if (!(await js(`(()=>{const e=document.querySelector(${q(arg)});if(e)e.scrollIntoView({behavior:'smooth',block:'center'});return !!e})()`))) throw new Error('no element ' + arg); }
  else if (cmd === 'click') { const [x, y] = await point(arg); xdo('mousemove', x, y); await sleep(300); xdo('click', 1); }
  else if (cmd === 'type') { const m = arg.match(/^(.*?)(?:\s+(\d+))?$/); xdo('type', '--delay', m[2] || 110, m[1]); }
  else if (cmd === 'key') { const [k, n = 1] = a; for (let i = 0; i < Number(n); i++) { xdo('key', k); await sleep(250); } }
  else if (cmd === 'wait') { const [sel, ms = 10000] = a; const end = Date.now() + Number(ms);
    while (!(await js(`!!document.querySelector(${q(sel)})`))) { if (Date.now() > end) throw new Error('timeout ' + sel); await sleep(200); } }
  else if (cmd === 'eval') console.log(JSON.stringify(await js(arg)));
  else throw new Error('unknown step ' + line);
}
ws.close(); process.exit(0);
