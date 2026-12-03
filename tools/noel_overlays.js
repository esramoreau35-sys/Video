// Textes à incruster pour la vidéo face caméra de Noël (Reels 1080×1920, fond transparent).
// Usage : node tools/noel_overlays.js   -> noel/incrustations/*.png + noel/apercu.png
const { chromium } = require('playwright');
const path = require('path');
const OUT = path.resolve(__dirname, '../noel');

const CSS = `
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;background:transparent;font-family:Inter,"Noto Color Emoji",sans-serif;-webkit-font-smoothing:antialiased}
.wrap{position:absolute;left:90px;right:150px;display:flex;flex-direction:column;align-items:flex-start;gap:18px}
.top{top:300px}.low{top:1230px}
.card{background:#fff;color:#111;border-radius:34px;padding:30px 40px;font-weight:800;font-size:58px;line-height:1.12;letter-spacing:-1px;
  box-shadow:0 18px 50px rgba(17,17,17,.22)}
.card .kw{color:#FF2E93}
.pink{background:#FF2E93;color:#fff}
.ink{background:#111;color:#fff}
.tag{background:#FFE3EF;color:#E0127A;border-radius:999px;padding:12px 26px;font-weight:700;font-size:32px;box-shadow:0 10px 30px rgba(17,17,17,.15)}
.big{font-size:84px;letter-spacing:-2px}
.old{font-size:44px;font-weight:600;color:#5f5a5d;text-decoration:line-through;text-decoration-thickness:4px;text-decoration-color:#FF2E93}
.was{font-size:36px;font-weight:600;color:#5f5a5d}
.row{display:flex;align-items:baseline;gap:22px}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:30px;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.45)}
.brand i{width:14px;height:14px;border-radius:50%;background:#FF2E93;display:inline-block}
.brand em{font-style:normal;font-weight:500;opacity:.9}
`;

const OVERLAYS = [
  ['01-debut', `<div class="wrap top"><span class="tag">🎄 Idée cadeau</span>
     <div class="card">Et si vous lui offriez<br><span class="kw">le premier pas</span><br>vers son projet&nbsp;?</div></div>`],
  ['02-milieu', `<div class="wrap low"><div class="brand"><i></i>L’Élan <em>by Esra</em></div>
     <div class="card pink">4 semaines de<br>coaching individuel</div></div>`],
  ['03-fin-prix', `<div class="wrap low"><span class="tag">6 premières places</span>
     <div class="card"><div class="row"><span class="big kw">599&nbsp;€</span><span class="was">au lieu de</span><span class="old">899&nbsp;€</span></div></div></div>`],
  ['04-fin-dm', `<div class="wrap low"><div class="card ink">Envoyez-moi <span class="kw">NOËL</span><br>en DM&nbsp;🎁</div></div>`],
];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [name, html] of OVERLAYS) {
    await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body>${html}</body></html>`);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: `${OUT}/incrustations/${name}.png`, omitBackground: true });
  }
  // Aperçu : les 4 incrustations sur un fond factice, avec les zones masquées par Instagram/TikTok.
  const fs = require('fs');
  const imgs = OVERLAYS.map(([n]) => 'data:image/png;base64,' + fs.readFileSync(`${OUT}/incrustations/${n}.png`).toString('base64'));
  await page.setViewportSize({ width: 4 * 540 + 5 * 30, height: 960 + 60 });
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>
    body{margin:0;background:#fff;display:flex;gap:30px;padding:30px;font-family:Inter}
    .ph{position:relative;width:540px;height:960px;border-radius:24px;overflow:hidden;
      background:radial-gradient(260px 300px at 50% 45%,#c9a48f 0%,#8a6d60 60%,#3b3030 100%)}
    .ph img{position:absolute;inset:0;width:100%;height:100%}
    .safe{position:absolute;left:0;right:0;background:repeating-linear-gradient(45deg,rgba(255,255,255,.10) 0 8px,transparent 8px 16px)}
  </style></head><body>${imgs.map(s => `<div class="ph">
    <div class="safe" style="top:0;height:110px"></div><div class="safe" style="bottom:0;height:200px"></div>
    <img src="${s}"></div>`).join('')}</body></html>`);
  await page.waitForLoadState('load');
  await page.screenshot({ path: `${OUT}/apercu.png` });
  await browser.close();
  console.log('OK');
})();
