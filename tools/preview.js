// Usage : node tools/preview.js <dossier_sortie> t1 t2 ...   (captures à des instants précis)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [out, ...times] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = [];
  page.on('pageerror', e => errs.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await page.goto('file://' + path.resolve(process.env.VIDEO_DIR || path.join(__dirname, '..'), 'src/index.html'));
  await page.waitForFunction(() => window.READY);
  await page.evaluate(() => document.fonts.ready);
  for (const t of times) {
    await page.evaluate(t => window.render(t), parseFloat(t));
    await page.screenshot({ path: `${out}/t${String(parseFloat(t).toFixed(1)).padStart(6, '0')}.png` });
  }
  if (errs.length) console.log('ERREURS:', errs.join('\n'));
  console.log(JSON.stringify(await page.evaluate(() => ({ end: window.VIDEO_END, sfx: window.SFX_EVENTS.length }))));
  await browser.close();
})();
