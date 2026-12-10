// Mesure une fois, dans Chromium, le centre du point de « Jusqu'à maintenant. » → point.json (lu par build.py).
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await p.goto('file://' + path.resolve(__dirname, 'index.html'));
  await p.evaluate(() => document.fonts.ready);
  const c = await p.evaluate(() => {
    const root = document.getElementById('root'); root.style.width = '1080px'; root.style.height = '1350px';
    const d = document.querySelector('.jm .dot');
    let el = d; while (el && !el.classList.contains('clip')) el = el.parentElement;
    el.style.display = 'flex'; el.style.visibility = 'visible'; el.style.opacity = 1;
    const r = d.getBoundingClientRect(), R = document.getElementById('root').getBoundingClientRect();
    return [Math.round((r.left + r.width / 2 - R.left) * 10) / 10, Math.round((r.top + r.height / 2 - R.top) * 10) / 10];
  });
  require('fs').writeFileSync(path.resolve(__dirname, 'point.json'), JSON.stringify(c));
  console.log(c);
  await b.close();
})();
