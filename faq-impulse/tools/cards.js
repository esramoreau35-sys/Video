// Exporte chaque élément animé en PNG transparent (pour Canva / CapCut) -> output/cartes/
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const DIR = path.join(ROOT, 'output', 'cartes');
(async () => {
  fs.rmSync(DIR, { recursive: true, force: true });
  fs.mkdirSync(DIR, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
  await page.goto('file://' + path.join(ROOT, 'src/index.html') + '?mode=overlay');
  await page.waitForFunction(() => window.READY);
  await page.evaluate(() => document.fonts.ready);
  const cards = await page.evaluate(() => { window.STILL = true; return window.CARDS; });
  const seen = {};
  for (const c of cards) {
    const n = seen[c.name] = (seen[c.name] || 0) + 1;
    const h = await page.evaluateHandle(({ name, n }) => document.querySelectorAll(`[data-card="${name}"]`)[n - 1], { name: c.name, n });
    await page.evaluate(({ el, t }) => { window.ONLY = el; window.render(t); }, { el: h, t: c.t });
    // le mot-choc est capturé centré, sans être coupé par le bord de l'écran
    await page.evaluate(el => { if (el.classList.contains('shock')) el.style.transform = `translateX(${(1080 - el.offsetWidth) / 2}px)`; }, h);
    const file = path.join(DIR, `${c.name}.png`);
    await h.asElement().screenshot({ path: file, omitBackground: true });
    console.log(path.basename(file));
  }
  await browser.close();
})();
