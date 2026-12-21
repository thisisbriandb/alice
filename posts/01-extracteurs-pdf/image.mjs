// Image animée unique (1080x1350) : comparatif PyMuPDF / GROBID / Docling.
// Identité : Geist, blanc, noir, un seul accent orange. Icônes Lucide au trait, tracées à l'écran.
// Sorties : image.mp4 (LinkedIn), image.gif, image.png (dernière image).
// Usage : node image.mjs   (Playwright + ffmpeg requis)
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');

const here = dirname(fileURLToPath(import.meta.url));
const W = 1080, H = 1350, FPS = 30, DUR = 14;
const ACCENT = '#FF4D00';

const icon = (name, size, stroke = 1.5, at = 0) =>
  readFileSync(join(here, 'icons', `${name}.svg`), 'utf8')
    .replace(/<!--.*?-->\s*/s, '')
    .replace(/width="24"/, `width="${size}"`).replace(/height="24"/, `height="${size}"`)
    .replace(/stroke-width="2"/, `stroke-width="${stroke}"`)
    .replace(/class="[^"]*"/, `class="ic" data-draw="${at}"`);

// Résultats sur 235 articles, référence XML éditeur (biblio/rag/CHOIX_TECHNIQUES.md § 1)
const tools = [
  { name: 'PyMuPDF', icon: 'zap', sub: 'raw text' },
  { name: 'GROBID', icon: 'book-open', sub: 'scientific parser' },
  { name: 'Docling', icon: 'layers', sub: 'layout model' },
];
const rows = [
  { label: 'Text recovered', icon: 'file-text', v: [98.7, 94.7, 97.5], trap: true },
  { label: 'Clean text', note: 'no headers, authors, refs', icon: 'eraser', v: [70.6, 91.6, 86.6] },
  { label: 'Exact numbers', icon: 'hash', v: [91.9, 77.2, 94.0] },
  { label: 'Section headings', icon: 'heading', v: [0, 79.5, 78.9] },
  { label: 'Table cells', icon: 'table', v: [0, 50.3, 61.5] },
  { label: 'Figure captions', icon: 'image', v: [0, 76.8, 81.5] },
];
const speed = [0.003, 0.29, 2.53];

const t0Rows = 3.0, stepRows = 0.5;
let html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Geist;src:url(fonts/Geist-Variable.woff2) format('woff2');font-weight:100 900}
@font-face{font-family:GeistMono;src:url(fonts/GeistMono-Variable.woff2) format('woff2');font-weight:100 900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:${W}px;height:${H}px;background:#fff;color:#000;font-family:Geist,sans-serif;-webkit-font-smoothing:antialiased;overflow:hidden}
.wrap{position:absolute;inset:0;padding:64px 72px 56px;display:flex;flex-direction:column}
.ic{display:block;flex:none}
.kicker{font-family:GeistMono;font-size:21px;letter-spacing:.06em;text-transform:uppercase;display:flex;gap:14px;align-items:center}
.kicker i{width:12px;height:12px;background:${ACCENT};display:block}
h1{font-size:74px;line-height:.98;font-weight:650;letter-spacing:-.045em;margin-top:22px}
h1 em{font-style:normal;color:${ACCENT}}
.sub{font-size:29px;line-height:1.25;color:#4a4a4a;margin-top:16px;letter-spacing:-.01em}
.sub b{color:#000;font-weight:600}
.grid{margin-top:34px;display:grid;grid-template-columns:300px repeat(3,1fr);column-gap:24px}
.th{padding-bottom:18px;border-bottom:2px solid #000;display:flex;flex-direction:column;gap:12px}
.th .n{font-size:32px;font-weight:650;letter-spacing:-.03em;line-height:1}
.th .s{font-family:GeistMono;font-size:17px;color:#7a7a7a;line-height:1}
.th.pick .n{color:${ACCENT}}
.lab,.cell{padding:13px 0 12px;border-bottom:1px solid #e2e2e2}
.lab{display:flex;align-items:center;gap:16px;font-size:25px;font-weight:550;letter-spacing:-.015em;line-height:1.1}
.lab small{display:block;font-size:16px;font-weight:400;color:#7a7a7a;margin-top:4px;letter-spacing:0}
.lab .tag{font-family:GeistMono;font-size:14px;font-weight:500;color:#fff;background:#000;padding:4px 8px;margin-top:6px;display:inline-block;letter-spacing:.04em;text-transform:uppercase}
.cell .num{font-family:Geist;font-variant-numeric:tabular-nums;font-size:32px;font-weight:600;letter-spacing:-.02em;line-height:1}
.cell .num u{text-decoration:none;font-size:22px;font-weight:500;margin-left:2px;color:inherit;opacity:.7}
.bar{height:6px;background:#ededed;margin-top:10px;position:relative}
.bar i{position:absolute;left:0;top:0;bottom:0;background:#000;width:0}
.cell.zero .num{color:#b5b5b5}
.speed .num{font-size:26px}
.best{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:28px}
.card{border:1.5px solid #000;padding:18px 20px;display:flex;flex-direction:column;gap:8px}
.card .k{font-family:GeistMono;font-size:15px;letter-spacing:.06em;text-transform:uppercase;color:#7a7a7a}
.card .h{font-size:27px;font-weight:650;letter-spacing:-.025em;line-height:1}
.card .d{font-size:19px;line-height:1.3;color:#4a4a4a}
.card.pick{background:${ACCENT};border-color:${ACCENT};color:#fff}
.card.pick .k,.card.pick .d{color:#fff}
.lesson{margin-top:24px;display:flex;justify-content:space-between;align-items:flex-end;border-top:2px solid #000;padding-top:22px}
.lesson p{font-size:28px;font-weight:600;letter-spacing:-.02em;line-height:1.15}
.lesson p span{color:${ACCENT}}
.lesson .src{font-family:GeistMono;font-size:15px;color:#7a7a7a;text-align:right;line-height:1.5}
</style></head><body><div class="wrap">
  <div class="kicker" data-in="0.1"><i></i>PDF extraction benchmark · 235 scientific articles</div>
  <h1 data-in="0.3">Which PDF extractor<br>for your <em>RAG</em>?</h1>
  <p class="sub" data-in="0.9">The one that recovered the most text was <b>the worst of the three.</b></p>
  <div class="grid">
    <div class="th" data-in="1.5"></div>
    ${tools.map((t, j) => `<div class="th${j === 2 ? ' pick' : ''}" data-in="${1.6 + j * 0.2}">${icon(t.icon, 34, 1.75, 1.6 + j * 0.2)}<span class="n">${t.name}</span><span class="s">${t.sub}</span></div>`).join('')}
    ${rows.map((r, i) => {
      const at = t0Rows + i * stepRows;
      const max = Math.max(...r.v);
      return `<div class="lab" data-in="${at}">${icon(r.icon, 28, 1.75, at)}<div>${r.label}${r.note ? `<small>${r.note}</small>` : ''}${r.trap ? `<span class="tag" data-in="${at + 0.9}">the usual metric</span>` : ''}</div></div>` +
        r.v.map((v, j) => `<div class="cell${v === 0 ? ' zero' : ''}" data-in="${at + 0.05 * j}"><div class="num" data-count="${v}" data-at="${at + 0.05 * j}"${v === max ? ` data-hl="${at + 0.8}"` : ''}>0<u>%</u></div><div class="bar"><i data-bar="${v}" data-at="${at + 0.05 * j}"${v === max ? ` data-hl="${at + 0.8}"` : ''}></i></div></div>`).join('');
    }).join('')}
    ${(() => { const at = t0Rows + rows.length * stepRows; return `<div class="lab" data-in="${at}">${icon('timer', 28, 1.75, at)}<div>Seconds per page<small>lower is better</small></div></div>` +
      speed.map((s, j) => `<div class="cell speed" data-in="${at + 0.05 * j}"><div class="num"${j === 0 ? ` data-hl="${at + 0.6}"` : ''}>${s} s</div></div>`).join(''); })()}
  </div>
  ${(() => { const at = t0Rows + (rows.length + 1) * stepRows + 0.4; return `<div class="best">
    <div class="card" data-in="${at}"><span class="k">Best for</span><span class="h">Quality checks</span><span class="d">Fast enough to scan the whole corpus.</span></div>
    <div class="card" data-in="${at + 0.2}"><span class="k">Best for</span><span class="h">Article metadata</span><span class="d">Article titles: 97% correct. Cleanest text.</span></div>
    <div class="card pick" data-in="${at + 0.4}" data-pop="${at + 0.4}"><span class="k">Our pick for RAG</span><span class="h">Structure</span><span class="d">Headings, tables, numbers. 87.6% headings with a small adapter.</span></div>
  </div>
  <div class="lesson" data-in="${at + 1.1}"><p>“Text recovered” is the wrong metric.<br><span>Measure what your RAG needs.</span></p><div class="src">Ground truth:<br>publisher XML</div></div>`; })()}
</div>
<script>
const ACC=[255,77,0];
const ease=x=>1-Math.pow(1-Math.min(Math.max(x,0),1),3);
const back=x=>{x=Math.min(Math.max(x,0),1);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
document.querySelectorAll('[data-draw] path,[data-draw] rect,[data-draw] circle,[data-draw] line,[data-draw] polyline,[data-draw] polygon,[data-draw] ellipse').forEach(p=>{const L=p.getTotalLength?p.getTotalLength():100;p.style.strokeDasharray=L;p.dataset.len=L});
window.render=function(t){
  document.querySelectorAll('[data-in]').forEach(e=>{const k=ease((t-+e.dataset.in)/0.5);e.style.opacity=k;e.style.transform='translateY('+(1-k)*18+'px)'});
  document.querySelectorAll('[data-draw]').forEach(s=>{const k=ease((t-+s.dataset.draw)/0.9);s.querySelectorAll('[data-len]').forEach(p=>p.style.strokeDashoffset=p.dataset.len*(1-k))});
  document.querySelectorAll('[data-bar]').forEach(b=>{const k=ease((t-+b.dataset.at)/0.8);b.style.width=(+b.dataset.bar*k)+'%'});
  document.querySelectorAll('[data-count]').forEach(n=>{const v=+n.dataset.count,k=ease((t-+n.dataset.at)/0.8);n.firstChild.nodeValue=(v*k).toFixed(v%1?1:0)});
  document.querySelectorAll('[data-hl]').forEach(e=>{const k=ease((t-+e.dataset.hl)/0.4);const c='rgb('+ACC.map(a=>Math.round(a*k)).join(',')+')';if(e.tagName==='I')e.style.background=c;else e.style.color=c});
  document.querySelectorAll('[data-pop]').forEach(e=>{const k=back((t-+e.dataset.pop)/0.6);e.style.transform='scale('+(0.92+0.08*k)+')'});
};
</script></body></html>`;

writeFileSync(join(here, 'image.html'), html);

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
await page.goto('file://' + join(here, 'image.html'));
await page.evaluate(() => document.fonts.ready);

const mp4 = join(here, 'image.mp4');
const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow', '-movflags', '+faststart', mp4], { stdio: ['pipe', 'inherit', 'inherit'] });
for (let f = 0; f < FPS * DUR; f++) {
  await page.evaluate(t => window.render(t), f / FPS);
  const buf = await page.screenshot({ type: 'png' });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
}
ff.stdin.end();
await new Promise(r => ff.on('close', r));
await page.evaluate(t => window.render(t), DUR);
await page.screenshot({ path: join(here, 'image.png') });
await browser.close();

execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', mp4, '-vf',
  'fps=15,scale=810:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none', join(here, 'image.gif')]);
console.log('image.mp4 + image.gif + image.png');
