const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const dir='/tmp/claude-0/s/162354313805/scratchpad/og/';
  for (const [k, f] of [['home','og.jpg'],['commercial','og-commercial.jpg'],['residential','og-residential.jpg']]) {
    const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
    await p.goto('file://' + dir + 'og.html#' + k); await p.waitForTimeout(3500);
    await p.screenshot({ path: dir + f, type: 'jpeg', quality: 88 });
    await p.close();
  }
  await b.close();
})();
