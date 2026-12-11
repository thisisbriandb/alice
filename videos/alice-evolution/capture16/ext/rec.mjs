import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'node:fs';
const EXT = '/home/user/alice/extension';
fs.rmSync('frames', { recursive: true, force: true }); fs.mkdirSync('frames');
fs.rmSync('/tmp/claude-0/s/313037314181/scratchpad/extprof16', { recursive: true, force: true });
const ctx = await chromium.launchPersistentContext('/tmp/claude-0/s/313037314181/scratchpad/extprof16', {
  headless: true, channel: 'chromium', locale: 'fr-FR',
  args: [`--disable-extensions-except=${EXT}`, `--load-extension=${EXT}`, '--headless=new', '--lang=fr-FR'],
  viewport: { width: 1536, height: 864 }, deviceScaleFactor: 2.5 });
let [sw] = ctx.serviceWorkers(); if (!sw) sw = await ctx.waitForEvent('serviceworker');
await sw.evaluate(() => chrome.storage.local.set({ session: { token: 'demo', expires_at: '2099-01-01T00:00:00Z', email: 'camille.martin@exemple.fr', api: 'http://127.0.0.1:8766', app: 'https://alice-agent.fr' } }));
const p = ctx.pages()[0] || await ctx.newPage();
await p.goto('http://127.0.0.1:3200/', { waitUntil: 'networkidle' }); await p.waitForTimeout(1200);
if (process.argv[2] === 'shot') { await p.getByText('Alice', { exact: true }).last().click(); await p.waitForTimeout(900);
  await p.getByText(/Remplir avec Alice|Remplir à nouveau/).click(); await p.waitForTimeout(6500);
  await p.screenshot({ path: 'filled.png' }); await ctx.close(); process.exit(0); }
const cdp = await ctx.newCDPSession(p); const frames = []; let n = 0;
cdp.on('Page.screencastFrame', async (f) => { const file = `frames/f${String(n++).padStart(5, '0')}.jpg`; fs.writeFileSync(file, Buffer.from(f.data, 'base64'));
  frames.push({ file, t: f.metadata.timestamp }); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 95, maxWidth: 3840, maxHeight: 2160, everyNthFrame: 1 });
await p.waitForTimeout(800);
await p.getByText('Alice', { exact: true }).last().click(); await p.waitForTimeout(900);
await p.getByText(/Remplir avec Alice|Remplir à nouveau/).click(); await p.waitForTimeout(3000);
const bx = await p.getByText(/J'ai rempli/).first().evaluate((e) => { let n = e; for (let i = 0; i < 6 && n.parentElement; i++) { n = n.parentElement; if (n.getBoundingClientRect().height > 200) break; } const r = n.getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height }; }).catch((e) => String(e));
fs.writeFileSync('box.json', JSON.stringify(bx)); await p.waitForTimeout(3500);
const tEnd = Date.now() / 1000; await cdp.send('Page.stopScreencast');
let list = ''; frames.forEach((f, i) => { const dur = i + 1 < frames.length ? frames[i + 1].t - f.t : Math.max(0.05, tEnd - f.t);
  list += `file '${f.file}'\nduration ${dur.toFixed(4)}\n`; });
list += `file '${frames.at(-1).file}'\n`;
fs.writeFileSync('frames.txt', list); console.log(frames.length, 'frames');
await ctx.close();
