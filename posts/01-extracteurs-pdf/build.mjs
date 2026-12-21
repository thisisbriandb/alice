// Post 01 : deux scènes animées 1080x1350.
//  1. pipeline.*  : le pipeline RAG, l'étape Parsing entourée, « Which tool? »
//  2. resultats.* : le tableau PyMuPDF / GROBID / Docling
//  post.mp4       : les deux scènes à la suite
// Identité : Geist (poids légers), blanc, noir, gris, un seul accent bleu encre. Icônes Lucide tracées.
// Usage : node build.mjs   (Playwright + ffmpeg requis)
import { readFileSync, writeFileSync, rmSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');

const here = dirname(fileURLToPath(import.meta.url));
const W = 1080, H = 1350, FPS = 30;
const ACCENT = '#2554F0';
const ACC_RGB = [37, 84, 240];

const icon = (name, size, stroke = 1.5, at = null, cls = '') =>
  readFileSync(join(here, 'icons', `${name}.svg`), 'utf8')
    .replace(/<!--.*?-->\s*/s, '')
    .replace(/width="24"/, `width="${size}"`).replace(/height="24"/, `height="${size}"`)
    .replace(/stroke-width="2"/, `stroke-width="${stroke}"`)
    .replace(/class="[^"]*"/, `class="ic ${cls}"${at !== null ? ` data-draw="${at}"` : ''}`);

const baseCss = `
@font-face{font-family:Geist;src:url(fonts/Geist-Variable.woff2) format('woff2');font-weight:100 900}
@font-face{font-family:GeistMono;src:url(fonts/GeistMono-Variable.woff2) format('woff2');font-weight:100 900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:${W}px;height:${H}px;background:#fff;color:#111;font-family:Geist,sans-serif;-webkit-font-smoothing:antialiased;overflow:hidden}
.wrap{position:absolute;inset:0;padding:72px 88px 64px;display:flex;flex-direction:column}
.ic{display:block;flex:none}
.top{display:flex;justify-content:space-between;font-family:GeistMono;font-size:19px;letter-spacing:.05em;text-transform:uppercase;color:#8a8a8a}
h1{font-size:78px;line-height:1.02;font-weight:500;letter-spacing:-.04em;margin-top:56px;color:#111}
.sub{font-size:30px;line-height:1.35;color:#6a6a6a;margin-top:26px;font-weight:400;letter-spacing:-.01em;max-width:860px}
.sub b{font-weight:500;color:#111}
.foot{margin-top:auto;display:flex;justify-content:space-between;font-family:GeistMono;font-size:17px;color:#9a9a9a;letter-spacing:.02em}
`;

// Moteur d'animation déterministe : render(t) place chaque élément à l'instant t.
const engine = `<script>
const ACC=${JSON.stringify(ACC_RGB)};
const ease=x=>1-Math.pow(1-Math.min(Math.max(x,0),1),3);
const mix=(a,b,k)=>'rgb('+a.map((v,i)=>Math.round(v+(b[i]-v)*k)).join(',')+')';
document.querySelectorAll('[data-draw]').forEach(s=>s.querySelectorAll('path,rect,circle,line,polyline,polygon,ellipse').forEach(p=>{const L=p.getTotalLength();p.style.strokeDasharray=L+' '+L;p.dataset.len=L}));
window.render=function(t){
  document.querySelectorAll('[data-in]').forEach(e=>{const k=ease((t-+e.dataset.in)/0.6);e.style.opacity=k;e.style.transform='translateY('+(1-k)*14+'px)'});
  document.querySelectorAll('[data-show]').forEach(e=>{e.style.opacity=ease((t-+e.dataset.show)/0.4)});
  document.querySelectorAll('[data-draw]').forEach(s=>{const d=+(s.dataset.dur||0.9),k=ease((t-+s.dataset.draw)/d);s.querySelectorAll('[data-len]').forEach(p=>p.style.strokeDashoffset=p.dataset.len*(1-k))});
  document.querySelectorAll('[data-bar]').forEach(b=>{const k=ease((t-+b.dataset.at)/0.8);b.style.width=(+b.dataset.bar*k)+'%'});
  document.querySelectorAll('[data-count]').forEach(n=>{const v=+n.dataset.count,k=ease((t-+n.dataset.at)/0.8);n.firstChild.nodeValue=(v*k).toFixed(v%1?1:0)});
  document.querySelectorAll('[data-hl]').forEach(e=>{const k=ease((t-+e.dataset.hl)/0.5),c=mix([17,17,17],ACC,k);if(e.tagName==='I')e.style.background=c;else e.style.color=c});
  document.querySelectorAll('[data-fade]').forEach(e=>{const k=ease((t-+e.dataset.fade)/0.7);e.style.color=mix([17,17,17],[196,196,196],k)});
};
</script>`;

// ---------- Scène 1 : pipeline ----------
const steps = [
  { label: 'Database', icon: 'database' },
  { label: 'Parsing', icon: 'scan-text' },
  { label: 'Chunking', icon: 'scissors' },
  { label: 'Embedding', icon: 'binary' },
  { label: 'Retrieval', icon: 'search' },
  { label: 'Answer', icon: 'sparkles' },
];
const PX = 88, PW = W - 2 * PX, STEP = PW / steps.length, PY = 930; // centre des icônes
const cx = i => PX + STEP * (i + 0.5);
const tNode = i => 1.9 + 0.4 * i, tFade = 4.6, tCircle = 5.0;

function pipelineHtml() {
  const nodes = steps.map((s, i) => `
    <div class="node" style="left:${cx(i) - STEP / 2}px;top:${PY - 74}px;width:${STEP}px" data-in="${tNode(i)}"${i >= 2 ? ` data-fade="${tFade}"` : ''}>
      <span class="n">0${i + 1}</span>${icon(s.icon, 52, 1.4, tNode(i))}<span class="l">${s.label}</span>
    </div>`).join('');
  // liaisons en pointillés avec pointe de flèche
  const links = steps.slice(1).map((_, i) => {
    const x1 = cx(i) + 40, x2 = cx(i + 1) - 40, y = PY;
    const col = i >= 1 ? 'var(--fade)' : '#111';
    return `<g data-draw="${tNode(i) + 0.25}" data-dur="0.5" style="color:${i >= 1 ? '' : '#111'}" ${i >= 1 ? `data-fade="${tFade}"` : ''}>
      <path d="M${x1} ${y} L${x2} ${y}" stroke="currentColor" stroke-width="1.4" fill="none"/>
      <path d="M${x2 - 7} ${y - 5} L${x2} ${y} L${x2 - 7} ${y + 5}" stroke="currentColor" stroke-width="1.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>`;
  }).join('');
  // cercle « au stylo » autour de Parsing, puis flèche courbe depuis l'annotation
  const x = cx(1), y = PY + 2;
  const circle = `M ${x - 6} ${y - 108} C ${x + 58} ${y - 112}, ${x + 82} ${y - 46}, ${x + 78} ${y + 18}
    C ${x + 74} ${y + 84}, ${x + 26} ${y + 114}, ${x - 16} ${y + 108}
    C ${x - 66} ${y + 100}, ${x - 84} ${y + 36}, ${x - 78} ${y - 22}
    C ${x - 72} ${y - 84}, ${x - 34} ${y - 114}, ${x + 20} ${y - 106}`;
  const ax = x + 150, ay = PY - 236;
  const ex = x + 40, ey = y - 116, c2x = x + 64, c2y = ay + 84;
  const arrow = `M ${ax - 10} ${ay + 18} C ${ax - 60} ${ay + 40}, ${c2x} ${c2y}, ${ex} ${ey}`;
  const dl = Math.hypot(ex - c2x, ey - c2y), dx = (ex - c2x) / dl, dy = (ey - c2y) / dl;
  const hx = ex - dx * 15, hy = ey - dy * 15;
  const head = `M ${hx - dy * 8} ${hy + dx * 8} L ${ex} ${ey} L ${hx + dy * 8} ${hy - dx * 8}`;
  const svg = `<svg class="ann" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
    ${links}
    <g data-draw="${tCircle}" data-dur="1.0" style="color:${ACCENT}"><path d="${circle}" stroke="currentColor" stroke-width="2.4" fill="none" stroke-linecap="round"/></g>
    <g data-draw="${tCircle + 1.0}" data-dur="0.6" style="color:${ACCENT}"><path d="${arrow}" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></g>
    <g data-draw="${tCircle + 1.5}" data-dur="0.25" style="color:${ACCENT}"><path d="${head}" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>
  </svg>`;
  const note = `<div class="note" style="left:${ax}px;top:${ay - 34}px">
    <div class="q" data-in="${tCircle + 1.3}">Which tool?</div>
    <div class="tools"><span data-in="${tCircle + 1.8}">PyMuPDF</span><span data-in="${tCircle + 2.05}">GROBID</span><span data-in="${tCircle + 2.3}">Docling</span></div>
  </div>`;
  return `<!doctype html><html><head><meta charset="utf-8"><style>${baseCss}
.node{position:absolute;display:flex;flex-direction:column;align-items:center;gap:14px;color:#111}
.node .n{font-family:GeistMono;font-size:15px;color:#a0a0a0;letter-spacing:.06em}
.node[data-fade] .n{color:inherit;opacity:.8}
.node .l{font-size:23px;font-weight:450;letter-spacing:-.01em}
.ann{position:absolute;left:0;top:0;pointer-events:none}
.note{position:absolute}
.note .q{font-size:40px;font-weight:450;letter-spacing:-.025em;color:${ACCENT}}
.note .tools{display:flex;gap:10px;margin-top:14px}
.note .tools span{font-family:GeistMono;font-size:18px;color:#555;border:1px solid #d4d4d4;border-radius:999px;padding:7px 14px}
</style></head><body><div class="wrap">
  <div class="top" data-in="0.1"><span>RAG pipeline · PDF extraction</span><span>1 / 2</span></div>
  <h1 data-in="0.3">Which PDF extractor<br>for your RAG?</h1>
  <p class="sub" data-in="0.9">On 235 scientific articles, the one that recovered the most text was <b>the worst of the three.</b></p>
  <div class="foot" data-in="8.2"><span>235 articles · publisher XML as ground truth</span><span>results →</span></div>
</div>${svg}${nodes}${note}${engine}</body></html>`;
}

// ---------- Scène 2 : résultats ----------
const tools = [
  { name: 'PyMuPDF', icon: 'zap', sub: 'raw text' },
  { name: 'GROBID', icon: 'book-open', sub: 'scientific parser' },
  { name: 'Docling', icon: 'layers', sub: 'layout model' },
];
// 235 articles, référence XML éditeur (biblio/rag/CHOIX_TECHNIQUES.md § 1)
const rows = [
  { label: 'Text recovered', note: '← the usual metric', icon: 'file-text', v: [98.7, 94.7, 97.5] },
  { label: 'Clean text', note: 'no headers, authors, refs', icon: 'eraser', v: [70.6, 91.6, 86.6] },
  { label: 'Exact numbers', icon: 'hash', v: [91.9, 77.2, 94.0] },
  { label: 'Section headings', icon: 'heading', v: [0, 79.5, 78.9] },
  { label: 'Table cells', icon: 'table', v: [0, 50.3, 61.5] },
  { label: 'Figure captions', icon: 'image', v: [0, 76.8, 81.5] },
];
const speed = [0.003, 0.29, 2.53];
const bestFor = ['Quality checks', 'Article titles', 'RAG ingestion'];

function resultsHtml() {
  const t0 = 2.2, st = 0.45;
  const cells = rows.map((r, i) => {
    const at = t0 + i * st, max = Math.max(...r.v);
    return `<div class="lab" data-in="${at}">${icon(r.icon, 24, 1.5, at)}<div>${r.label}${r.note ? `<small>${r.note}</small>` : ''}</div></div>` +
      r.v.map((v, j) => `<div class="cell${v === 0 ? ' zero' : ''}" data-in="${at + 0.05 * j}"><div class="num" data-count="${v}" data-at="${at + 0.05 * j}"${v === max ? ` data-hl="${at + 0.8}"` : ''}>0<u>%</u></div><div class="bar"><i data-bar="${v}" data-at="${at + 0.05 * j}"${v === max ? ` data-hl="${at + 0.8}"` : ''}></i></div></div>`).join('');
  }).join('');
  const atS = t0 + rows.length * st, atB = atS + st + 0.3;
  return `<!doctype html><html><head><meta charset="utf-8"><style>${baseCss}
h1{font-size:64px;margin-top:44px}
.grid{margin-top:48px;display:grid;grid-template-columns:290px repeat(3,1fr);column-gap:28px}
.th{padding-bottom:16px;border-bottom:1px solid #111;display:flex;flex-direction:column;gap:10px}
.th .n{font-size:28px;font-weight:500;letter-spacing:-.025em;line-height:1}
.th .s{font-family:GeistMono;font-size:15px;color:#9a9a9a;line-height:1}
.lab,.cell{padding:15px 0 13px;border-bottom:1px solid #ececec}
.lab{display:flex;align-items:center;gap:14px;font-size:23px;font-weight:450;letter-spacing:-.01em;line-height:1.15}
.lab small{display:block;font-size:15px;color:#9a9a9a;margin-top:3px;font-family:GeistMono;letter-spacing:0}
.cell .num{font-variant-numeric:tabular-nums;font-size:30px;font-weight:450;letter-spacing:-.02em;line-height:1}
.cell .num u{text-decoration:none;font-size:19px;margin-left:2px;opacity:.6}
.bar{height:3px;background:#efefef;margin-top:11px;position:relative}
.bar i{position:absolute;left:0;top:0;bottom:0;background:#111;width:0}
.cell.zero .num{color:#c4c4c4}
.speed .num{font-size:26px}
.bf{padding-top:22px}
.bf .k{line-height:29px;font-family:GeistMono;font-size:15px;color:#9a9a9a;text-transform:uppercase;letter-spacing:.06em}
.bf .v{font-size:24px;font-weight:450;letter-spacing:-.015em;line-height:1.2}
.bf .v.pick{color:${ACCENT}}
.lesson{margin-top:auto;margin-bottom:40px;font-size:34px;font-weight:450;letter-spacing:-.025em;line-height:1.2}
.lesson span{color:#8a8a8a}
.foot{margin-top:0}
</style></head><body><div class="wrap">
  <div class="top" data-in="0.1"><span>Results · 235 scientific articles</span><span>2 / 2</span></div>
  <h1 data-in="0.3">The most text ≠<br>the best for RAG.</h1>
  <div class="grid">
    <div class="th" data-in="1.1"></div>
    ${tools.map((t, j) => `<div class="th" data-in="${1.2 + j * 0.2}">${icon(t.icon, 30, 1.5, 1.2 + j * 0.2)}<span class="n">${t.name}</span><span class="s">${t.sub}</span></div>`).join('')}
    ${cells}
    <div class="lab" data-in="${atS}">${icon('timer', 24, 1.5, atS)}<div>Seconds per page<small>lower is better</small></div></div>
    ${speed.map((s, j) => `<div class="cell speed" data-in="${atS + 0.05 * j}"><div class="num"${j === 0 ? ` data-hl="${atS + 0.6}"` : ''}>${s} s</div></div>`).join('')}
    <div class="bf" data-in="${atB}"><div class="k">Best for</div></div>
    ${bestFor.map((b, j) => `<div class="bf" data-in="${atB + 0.15 * j}"><div class="v${j === 2 ? ' pick' : ''}">${b}</div></div>`).join('')}
  </div>
  <p class="lesson" data-in="${atB + 0.9}">“Text recovered” is the wrong metric.<br><span>Measure what your RAG actually needs.</span></p>
  <div class="foot" data-in="${atB + 1.1}"><span>Ground truth: publisher XML · Docling headings 87.6% with a small adapter</span></div>
</div>${engine}</body></html>`;
}

async function render(browser, name, html, dur) {
  const file = join(here, `${name}.html`);
  writeFileSync(file, html);
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.goto('file://' + file);
  await page.evaluate(() => document.fonts.ready);
  const mp4 = join(here, `${name}.mp4`);
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow', '-movflags', '+faststart', mp4], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < FPS * dur; f++) {
    await page.evaluate(t => window.render(t), f / FPS);
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await page.evaluate(t => window.render(t), dur);
  await page.screenshot({ path: join(here, `${name}.png`) });
  await page.close();
  rmSync(file);
  return mp4;
}

const browser = await chromium.launch();
const a = await render(browser, 'pipeline', pipelineHtml(), 12);
const b = await render(browser, 'resultats', resultsHtml(), 13);
await browser.close();

const list = join(here, 'concat.txt');
writeFileSync(list, `file '${a}'\nfile '${b}'\n`);
execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', join(here, 'post.mp4')]);
rmSync(list);
console.log('pipeline.mp4/png + resultats.mp4/png + post.mp4');
