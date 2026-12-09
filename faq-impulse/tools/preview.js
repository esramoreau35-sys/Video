// Usage : node tools/preview.js <dossier_sortie> <mode> t1 t2 ...   (captures à des instants précis)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [out, mode, ...times] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const errs = [];
  page.on('pageerror', e => errs.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await page.goto('file://' + path.resolve(__dirname, '../src/index.html') + '?mode=' + mode);
  await page.waitForFunction(() => window.READY);
  await page.evaluate(() => document.fonts.ready);
  for (const t of times) {
    await page.evaluate(t => window.render(t), parseFloat(t));
    await page.screenshot({ path: `${out}/${mode}_t${parseFloat(t).toFixed(1).padStart(5, '0')}.png`, omitBackground: mode === 'overlay' });
  }
  if (errs.length) console.log('ERREURS:', errs.join('\n'));
  console.log(JSON.stringify(await page.evaluate(() => ({ end: window.VIDEO_END, sfx: window.SFX_EVENTS.length, cards: window.CARDS }))));
  await browser.close();
})();
