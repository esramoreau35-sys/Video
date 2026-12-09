// Rendu image par image de src/index.html -> vidéo verticale 1080x1920.
// Usage : node tools/render.js <mode> [workers=4] [fps=30]
//   preview -> output/apercu_sans_son.mp4      (fond « face caméra » + sous-titres)
//   overlay -> output/incrustations_transparentes.mov  (fond transparent, codec Animation)
//   green   -> output/incrustations_fond_vert.mp4      (fond vert pour l'incrustation chroma)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'output');
const MODE = process.argv[2] || 'preview';
const WORKERS = parseInt(process.argv[3] || '4');
const FPS = parseInt(process.argv[4] || '30');
const ALPHA = MODE === 'overlay';
const TARGET = { preview: 'apercu_sans_son.mp4', overlay: 'incrustations_transparentes.mov', green: 'incrustations_fond_vert.mp4' }[MODE];

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', e => { console.error('Erreur page :', e); process.exit(1); });
  await page.goto('file://' + path.join(ROOT, 'src/index.html') + '?mode=' + MODE);
  await page.waitForFunction(() => window.READY);
  await page.evaluate(() => document.fonts.ready);
  return page;
}

function encoder(file) {
  const v = ALPHA
    ? ['-c:v', 'qtrle', '-pix_fmt', 'argb']
    : ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p'];
  return spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-', ...v, '-r', String(FPS), file]);
}

async function worker(browser, id, f0, f1, tmp) {
  const page = await openPage(browser);
  const file = path.join(tmp, `part${String(id).padStart(2, '0')}.${ALPHA ? 'mov' : 'mp4'}`);
  const ff = encoder(file);
  for (let f = f0; f < f1; f++) {
    await page.evaluate(t => window.render(t), f / FPS);
    const buf = await page.screenshot({ type: 'png', omitBackground: ALPHA });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (id === 0 && (f - f0) % 150 === 0) console.log(`  ${MODE} ${Math.round((f - f0) / (f1 - f0) * 100)} %`);
  }
  ff.stdin.end();
  await new Promise((res, rej) => ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg ' + c))));
  await page.close();
  return file;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const probe = await openPage(browser);
  const info = await probe.evaluate(() => ({ end: window.VIDEO_END, events: window.SFX_EVENTS }));
  await probe.close();
  fs.writeFileSync(path.join(OUT, 'sfx_events.json'), JSON.stringify(info, null, 1));
  const F1 = Math.round(info.end * FPS);
  const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'render-'));
  const per = Math.ceil(F1 / WORKERS);
  console.log(`Rendu ${MODE} : ${F1} images (${(F1 / FPS).toFixed(1)} s) avec ${WORKERS} navigateurs…`);
  const t0 = Date.now();
  const parts = await Promise.all([...Array(WORKERS).keys()].map(i =>
    worker(browser, i, i * per, Math.min(F1, (i + 1) * per), tmp)));
  await browser.close();
  fs.writeFileSync(path.join(tmp, 'list.txt'), parts.map(p => `file '${p}'`).join('\n'));
  const dst = path.join(OUT, TARGET);
  const extra = ALPHA ? [] : ['-movflags', '+faststart'];
  await new Promise((res, rej) => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt'), '-c', 'copy', ...extra, dst], { stdio: 'inherit' })
    .on('close', c => c === 0 ? res() : rej(new Error('concat ' + c))));
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`OK ${dst} en ${((Date.now() - t0) / 1000).toFixed(0)} s`);
})();
