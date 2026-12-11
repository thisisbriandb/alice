const { chromium } = require('playwright');
(async () => { const pages = require('/tmp/claude-0/s/313037314181/scratchpad/maq16/pages.json');
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const f of pages) { await p.goto('file://' + f); await p.waitForTimeout(400); await p.screenshot({ path: f.replace('.html', '.jpg'), quality: 90, type: 'jpeg' }); }
  await b.close(); })();
