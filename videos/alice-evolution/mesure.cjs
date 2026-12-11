// Mesure dans Chromium les bords de chaque mot des lignes qui glissent ([data-mesure]) → mesures.json, lu par build.py.
// Usage : python3 build.py && NODE_PATH=$(npm root -g) node mesure.cjs && python3 build.py
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await p.goto('file://' + path.resolve(__dirname, 'index.html'));
  await p.evaluate(() => document.fonts.ready);
  const m = await p.evaluate(() => {
    const root = document.getElementById('root'); root.style.width = '1080px'; root.style.height = '1350px';
    const R = root.getBoundingClientRect(), out = {};
    for (const el of document.querySelectorAll('[data-mesure]')) {
      const c = el.closest('.clip'); c.style.display = 'flex'; c.style.visibility = 'visible'; c.style.opacity = 1;
      el.style.transform = 'none';
      const L = el.getBoundingClientRect().left;
      const parts = [...el.querySelectorAll('.w, .dot')];
      out[el.dataset.mesure] = parts.map(s => { const r = s.getBoundingClientRect(); return [Math.round((r.left - L) * 10) / 10, Math.round((r.right - L) * 10) / 10]; });
      if (el.dataset.mesure === 'jm') { const r = el.querySelector('.dot').getBoundingClientRect(); out.jm_y = Math.round((r.top + r.height / 2 - R.top) * 10) / 10; }
      c.style.display = 'none';
    }
    return out;
  });
  require('fs').writeFileSync(path.resolve(__dirname, 'mesures.json'), JSON.stringify(m, null, 1));
  console.log(Object.keys(m).length, 'lignes mesurées');
  await b.close();
})();
