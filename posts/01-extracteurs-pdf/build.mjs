// Génère le carrousel LinkedIn (1080x1350) : slides/*.png + carrousel.pdf
// Identité : Geist, noir sur blanc, épuré, icônes Lucide au trait fin.
// Usage : node build.mjs
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');

const here = dirname(fileURLToPath(import.meta.url));
const W = 1080, H = 1350;

const icon = (name, size = 88, stroke = 1.25) => {
  const svg = readFileSync(join(here, 'icons', `${name}.svg`), 'utf8')
    .replace(/<!--.*?-->\s*/s, '')
    .replace(/width="24"/, `width="${size}"`)
    .replace(/height="24"/, `height="${size}"`)
    .replace(/stroke-width="2"/, `stroke-width="${stroke}"`)
    .replace(/class="[^"]*"/, 'class="ic"');
  return svg;
};

const slides = [
  // 1 — accroche
  () => `
    <div class="top">${icon('file-text', 96)}</div>
    <h1 class="xl">Which PDF extractor should you choose for your RAG?</h1>
    <p class="sub">On our benchmark, the one that recovered the most text was the <u>worst</u> of the three.</p>`,

  // 2 — protocole
  () => `
    <p class="kicker">The setup</p>
    <div class="steps">
      <div class="step">${icon('files', 64)}<div><b>235</b><span>scientific articles</span></div></div>
      <div class="step">${icon('puzzle', 64)}<div><b>3</b><span>PDF extractors compared</span></div></div>
      <div class="step">${icon('file-code', 64)}<div><b>XML</b><span>publisher version as ground truth</span></div></div>
    </div>`,

  // 3 — le score de PyMuPDF
  () => `
    <p class="kicker">PyMuPDF · text recovered</p>
    <div class="huge">98.7<small>%</small></div>
    <div class="bar"><i style="width:98.7%"></i></div>
    <p class="lead">The best score of the three.</p>
    <p class="lead muted">But.</p>`,

  // 4 — les zéros
  () => `
    <p class="kicker">PyMuPDF · what it actually kept</p>
    <div class="rows">
      <div class="row">${icon('heading', 56)}<span>Section headings</span><b>0%</b></div>
      <div class="row">${icon('table', 56)}<span>Table cells</span><b>0%</b></div>
      <div class="row">${icon('image-off', 56)}<span>Figure captions</span><b>0%</b></div>
      <div class="row">${icon('waves', 56)}<span>Noise in extracted words<em>page headers, author lists, references</em></span><b>≈1/3</b></div>
    </div>`,

  // 5 — pourquoi c'est rédhibitoire pour le RAG
  () => `
    <p class="kicker">For RAG, that's a dealbreaker</p>
    <div class="pair">
      <div>${icon('scissors', 72)}<h2>No headings</h2><p>You chunk blindly.</p></div>
      <div>${icon('hash', 72)}<h2>No tables</h2><p>You lose the numbers — exactly what people come looking for.</p></div>
    </div>`,

  // 6 — Docling
  () => `
    <p class="kicker">Docling</p>
    <div class="speed">
      <div>${icon('turtle', 48)}<b>2.5 s</b><span>per page</span></div>
      <div class="vs">vs</div>
      <div>${icon('rabbit', 48)}<b>0.003 s</b><span>PyMuPDF</span></div>
    </div>
    <div class="metrics">
      <div class="m"><span>Numbers recovered</span><div class="bar"><i style="width:94%"></i></div><b>94%</b></div>
      <div class="m"><span>Table cells</span><div class="bar"><i style="width:61.5%"></i></div><b>61.5%</b></div>
      <div class="m"><span>Section headings <em>+ small custom adapter</em></span><div class="bar"><i style="width:87.6%"></i></div><b>87.6%</b></div>
    </div>`,

  // 7 — la leçon
  () => `
    <div class="top">${icon('target', 96)}</div>
    <h1 class="xl">“Text recovered” is the wrong metric.</h1>
    <p class="sub">Measure what your use case actually needs:</p>
    <div class="tags"><span>${icon('list-tree', 36, 1.5)}Structure</span><span>${icon('hash', 36, 1.5)}Numbers</span><span>${icon('table', 36, 1.5)}Tables</span></div>`,

  // 8 — PyMuPDF reste
  () => `
    <div class="top">${icon('shield-check', 96)}</div>
    <h1 class="l">PyMuPDF didn't go away.</h1>
    <p class="sub">It now runs our quality checks, where its speed is a real asset.</p>
    <div class="chip">${icon('zap', 32, 1.5)}0.003 s per page</div>`,

  // 9 — guide de choix
  () => `
    <p class="kicker">So, which one?</p>
    <div class="pair tight">
      <div>${icon('list-tree', 56)}<h2>Docling</h2><p>When you need structure: headings, tables, numbers. The RAG case.</p></div>
      <div>${icon('zap', 56)}<h2>PyMuPDF</h2><p>When you need speed: quality checks, triage, large volumes.</p></div>
    </div>
    <p class="sub">Either way: test on your own documents, against a ground truth.</p>`,

  // 10 — question
  () => `
    <div class="top">${icon('message-circle-question', 96)}</div>
    <h1 class="xl">Which one do you use, and why?</h1>
    <p class="sub">Tell me in the comments.</p>`,
];

const css = `
@font-face{font-family:Geist;src:url(fonts/Geist-Variable.woff2) format('woff2');font-weight:100 900}
@font-face{font-family:GeistMono;src:url(fonts/GeistMono-Variable.woff2) format('woff2');font-weight:100 900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:${W}px;height:${H}px;background:#fff;color:#000;font-family:Geist,sans-serif;-webkit-font-smoothing:antialiased}
.slide{position:relative;width:${W}px;height:${H}px;padding:120px 96px;display:flex;flex-direction:column;justify-content:center;gap:40px}
.meta{position:absolute;left:96px;right:96px;font-family:GeistMono;font-size:22px;letter-spacing:.04em;display:flex;justify-content:space-between;color:#000}
.meta.t{top:64px}.meta.b{bottom:64px;color:#8a8a8a}
.meta.t::after{content:'';position:absolute;left:0;right:0;top:44px;height:1px;background:#000}
.ic{display:block;color:#000;flex:none}
.kicker{font-family:GeistMono;font-size:26px;text-transform:uppercase;letter-spacing:.08em;color:#6b6b6b}
h1{font-weight:600;letter-spacing:-.035em;line-height:1.02}
h1.xl{font-size:96px} h1.l{font-size:104px}
h1 u{text-decoration-thickness:6px;text-underline-offset:12px}
.sub u{text-decoration-thickness:3px;text-underline-offset:8px;color:#000}
.sub{font-size:40px;line-height:1.3;color:#4a4a4a;letter-spacing:-.01em;max-width:860px}
.lead{font-size:52px;font-weight:500;letter-spacing:-.02em}
.muted{color:#9a9a9a}
.huge{font-size:300px;font-weight:600;letter-spacing:-.06em;line-height:.9}
.huge small{font-size:140px;font-weight:400;letter-spacing:-.03em}
.bar{height:10px;background:#ececec;border-radius:0;position:relative}
.bar i{position:absolute;left:0;top:0;bottom:0;background:#000}
.steps{display:flex;flex-direction:column;gap:0}
.step{display:flex;align-items:center;gap:44px;padding:44px 0;border-top:1px solid #000}
.step:last-child{border-bottom:1px solid #000}
.step b{display:block;font-size:96px;font-weight:600;letter-spacing:-.04em;line-height:1}
.step span{font-size:34px;color:#4a4a4a}
.rows{display:flex;flex-direction:column}
.row{display:flex;align-items:center;gap:36px;padding:40px 0;border-top:1px solid #000}
.row:last-child{border-bottom:1px solid #000}
.row span{flex:1;font-size:42px;font-weight:500;letter-spacing:-.015em}
.row span em{display:block;font-style:normal;font-weight:400;font-size:26px;color:#6b6b6b;margin-top:8px}
.row b{font-family:GeistMono;font-size:64px;font-weight:500;letter-spacing:-.03em}
.pair{display:flex;flex-direction:column;gap:0}
.pair>div{padding:56px 0;border-top:1px solid #000}
.pair>div:last-child{border-bottom:1px solid #000}
.pair h2{font-size:72px;font-weight:600;letter-spacing:-.035em;margin:32px 0 12px}
.pair.tight>div{padding:40px 0}.pair.tight h2{font-size:60px;margin:24px 0 10px}
.pair p{font-size:40px;color:#4a4a4a;line-height:1.3;letter-spacing:-.01em}
.speed{display:flex;align-items:flex-end;gap:48px;padding-bottom:48px;border-bottom:1px solid #000}
.speed>div:not(.vs){display:flex;flex-direction:column;gap:16px}
.speed b{font-size:88px;font-weight:600;letter-spacing:-.04em;line-height:1}
.speed span{font-size:28px;color:#6b6b6b;font-family:GeistMono}
.speed .vs{font-family:GeistMono;font-size:28px;color:#9a9a9a;padding-bottom:56px}
.metrics{display:flex;flex-direction:column;gap:52px}
.m{display:grid;grid-template-columns:1fr 210px;grid-template-rows:auto auto;column-gap:32px;row-gap:18px;align-items:end}
.m span{font-size:36px;font-weight:500;letter-spacing:-.015em}
.m span em{font-style:normal;font-weight:400;font-size:26px;color:#6b6b6b;margin-left:8px}
.m .bar{grid-column:1;grid-row:2}
.m b{text-align:right;grid-column:2;grid-row:1/3;font-family:GeistMono;font-size:60px;font-weight:500;letter-spacing:-.03em;line-height:1}
.tags{display:flex;gap:20px;flex-wrap:wrap}
.tags span{display:flex;align-items:center;gap:16px;font-size:38px;font-weight:500;border:1.5px solid #000;padding:20px 32px;border-radius:999px}
.chip{align-self:flex-start;display:flex;align-items:center;gap:16px;font-family:GeistMono;font-size:30px;border:1.5px solid #000;padding:18px 30px;border-radius:999px}
`;

const total = slides.length;
const pad = n => String(n).padStart(2, '0');
const page = (body, i) => `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>
<section class="slide">
  <div class="meta t"><span>PDF extraction · benchmark</span><span>${pad(i + 1)} / ${pad(total)}</span></div>
  ${body()}
  <div class="meta b"><span>235 articles · XML ground truth</span><span>${i < total - 1 ? 'swipe →' : ''}</span></div>
</section></body></html>`;

mkdirSync(join(here, 'html'), { recursive: true });
mkdirSync(join(here, 'slides'), { recursive: true });
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
const p = await ctx.newPage();
const files = [];
for (let i = 0; i < total; i++) {
  const f = join(here, 'html', `${pad(i + 1)}.html`);
  writeFileSync(f, page(slides[i], i).replaceAll('url(fonts/', 'url(../fonts/'));
  files.push(f);
  await p.goto('file://' + f);
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: join(here, 'slides', `${pad(i + 1)}.png`) });
}
// PDF du carrousel (format document LinkedIn) : une page par slide
const all = `<!doctype html><html><head><meta charset="utf-8"><style>${css}
@page{size:${W}px ${H}px;margin:0} html,body{height:auto} .slide{break-after:page}</style></head><body>
${slides.map((s, i) => page(s, i).match(/<section[\s\S]*<\/section>/)[0]).join('\n')}</body></html>`;
writeFileSync(join(here, 'html', 'all.html'), all.replaceAll('url(fonts/', 'url(../fonts/'));
await p.goto('file://' + join(here, 'html', 'all.html'));
await p.evaluate(() => document.fonts.ready);
await p.pdf({ path: join(here, 'carrousel.pdf'), width: `${W}px`, height: `${H}px`, printBackground: true });
await browser.close();
console.log(`${total} slides → slides/*.png + carrousel.pdf`);
