// Rendu image par image de src/index.html -> MP4 (H.264, 1920x1080, 30 i/s).
// Usage : [PAGE=dossier/index.html OUT=dossier/output] node tools/render.js [workers=4] [fps=30] [start] [end]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, process.env.OUT || 'output');
const PAGE = path.join(ROOT, process.env.PAGE || 'src/index.html');
const WORKERS = parseInt(process.argv[2] || '4');
const FPS = parseInt(process.argv[3] || '30');

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', e => { console.error('Erreur page :', e); process.exit(1); });
  await page.goto('file://' + PAGE);
  await page.waitForFunction(() => window.READY);
  await page.evaluate(() => document.fonts.ready);
  return page;
}

async function worker(browser, id, f0, f1, tmp) {
  const page = await openPage(browser);
  const file = path.join(tmp, `part${String(id).padStart(2, '0')}.mp4`);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-r', String(FPS), file]);
  for (let f = f0; f < f1; f++) {
    await page.evaluate(t => window.render(t), f / FPS);
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (id === 0 && (f - f0) % 300 === 0) console.log(`  worker0 ${Math.round((f - f0) / (f1 - f0) * 100)} %`);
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
  const start = parseFloat(process.argv[4] || 0), end = parseFloat(process.argv[5] || info.end);
  const F0 = Math.round(start * FPS), F1 = Math.round(end * FPS);
  const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'render-'));
  const per = Math.ceil((F1 - F0) / WORKERS);
  console.log(`Rendu de ${F1 - F0} images (${((F1 - F0) / FPS).toFixed(1)} s) avec ${WORKERS} navigateurs…`);
  const t0 = Date.now();
  const parts = await Promise.all([...Array(WORKERS).keys()].map(i =>
    worker(browser, i, F0 + i * per, Math.min(F1, F0 + (i + 1) * per), tmp)));
  await browser.close();
  fs.writeFileSync(path.join(tmp, 'list.txt'), parts.map(p => `file '${p}'`).join('\n'));
  const silent = path.join(OUT, 'video_sans_son.mp4');
  await new Promise((res, rej) => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt'), '-c', 'copy', '-movflags', '+faststart', silent], { stdio: 'inherit' })
    .on('close', c => c === 0 ? res() : rej(new Error('concat ' + c))));
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`OK ${silent} en ${((Date.now() - t0) / 1000).toFixed(0)} s`);
})();
