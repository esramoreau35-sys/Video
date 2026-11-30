// Bonus · Comment vendre son produit digital ? — vidéo 2 « Écrire un CTA qui donne envie d’agir ».
// Timeline déterministe : render(t) dessine l'image à l'instant t (secondes). ?play pour la voir en direct, ?t=12 pour figer.
(function () {
  const END = 54;
  const ICONS = {
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 15-5 16 0"/>',
    refresh: '<path d="M20 12a8 8 0 1 1-2.6-5.9"/><path d="M20 4v6h-6"/>',
    help: '<circle cx="12" cy="12" r="9.5"/><path d="M9.3 9.2a2.8 2.8 0 0 1 5.4 1c0 1.9-2.7 2.4-2.7 4"/><path d="M12 17.6h.01"/>',
    moon: '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    bulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.6 1 2.5h6c0-.9.2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    message: '<path d="M21 12a8 8 0 0 1-11.5 7.2L4 21l1.8-5.5A8 8 0 1 1 21 12z"/><path d="M8.5 11h7M8.5 14h4"/>',
    hand: '<path d="M8 13V5a1.5 1.5 0 0 1 3 0v6M11 10V4a1.5 1.5 0 0 1 3 0v6M14 10V5.5a1.5 1.5 0 0 1 3 0V14c0 4-2.5 7-6 7-3 0-4.5-1.5-6-4l-1.5-3a1.5 1.5 0 0 1 2.6-1.4L8 14"/>',
    gift: '<rect x="3" y="8" width="18" height="13" rx="2"/><path d="M12 8v13M3 12h18M12 8c-2-4-6-4-6-1.5S9 8 12 8c3 0 6 .9 6-1.5S14 4 12 8"/>',
    check: '<path d="M5 12.5l4.5 4.5L19 7"/>',
  };
  const icon = (n) => `<svg viewBox="0 0 24 24">${ICONS[n] || ''}</svg>`;

  // ---------- outils ----------
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const easeOut = (p) => 1 - Math.pow(1 - p, 3);
  const easeInOut = (p) => (p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
  const outBack = (p) => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
  const P = (t, a, d) => clamp((t - a) / d);
  const lerp = (a, b, p) => a + (b - a) * p;
  const $ = (s) => document.querySelector(s);
  const set = (el, op, tr) => { el.style.opacity = op; el.style.transform = tr || ''; };
  const outQ = (t, tout, d = .45) => (tout == null ? 0 : easeInOut(P(t, tout, d)));
  function up(el, t, tin, tout, dist = 40) {
    const p = easeOut(P(t, tin, .7)), q = outQ(t, tout);
    set(el, p * (1 - q), `translateY(${(1 - p) * dist - q * 16}px)`);
  }
  function pop(el, t, tin, tout) {
    const p = P(t, tin, .55), q = outQ(t, tout);
    const s = p <= 0 ? .6 : .6 + .4 * outBack(p);
    set(el, clamp(p * 3) * (1 - q), `scale(${s * (1 - .06 * q)})`);
  }
  const hl = (el, t, tin, d) => { el.style.backgroundSize = `${easeInOut(P(t, tin, d)) * 100}% 72%`; };

  // ---------- minutage (s) ----------
  const T = {
    title: .4, player: .7, barA: 1.0, barB: 3.4, ended: 3.5, comment: 4.0, def: 2.7, s1out: 5.7,
    b1: 6.3, b2: 9.0, q: 11.7, s2out: 14.8,
    h3: 15.7, morph1: 15.7, hlGo: 17.6, hlB1: 19.4, page: 21.4, arrow: 23.0, ideas: 23.4, s3out: 28.6,
    h4: 29.2, b2back: 29.5, morph2: 30.3, hlRes: 32.4, hlB2: 34.4, plan: 36.4, rows: 37.0, s4out: 43.5,
    fTitle: 44.0, hlF1: 45.0, hlF2: 45.8, fc1: 47.2, fplus: 47.9, fc2: 48.5,
  };
  const SFX = [
    { t: T.title, type: 'pop' }, { t: T.ended, type: 'click' }, { t: T.comment, type: 'pop' }, { t: T.def, type: 'pop' },
    { t: T.b1, type: 'pop' }, { t: T.b2, type: 'pop' }, { t: T.q, type: 'pop' },
    { t: T.morph1, type: 'click' }, { t: T.hlGo, type: 'tick' }, { t: T.hlB1, type: 'tick' }, { t: T.ideas, type: 'pop' },
    { t: T.b2back, type: 'pop' }, { t: T.morph2 + .1, type: 'click' }, { t: T.hlRes, type: 'tick' }, { t: T.hlB2, type: 'tick' }, { t: T.plan, type: 'pop' },
    ...[0, 1, 2, 3, 4].map((i) => ({ t: T.rows + .45 * i + .25, type: 'tick' })),
    { t: T.fTitle, type: 'pop' }, { t: T.fc1, type: 'pop' }, { t: T.fplus, type: 'click' }, { t: T.fc2, type: 'pop' },
  ].sort((a, b) => a.t - b.t);

  // ---------- bulles : géométrie ----------
  const PADL = 146, PADR = 52, PADV = 34, MINH = 152;
  const BUB = {
    b1: { la: 54, lb: 50, lbW: 1420 },
    b2: { la: 54, lb: 50, lbW: 880 },
  };
  let E = {}, M = {};
  function measure(id) {
    const b = $('#' + id), cfg = BUB[id];
    const la = b.querySelector('.la'), lb = b.querySelector('.lb');
    la.style.fontSize = cfg.la + 'px'; la.style.lineHeight = '1.3';
    lb.style.fontSize = cfg.lb + 'px'; lb.style.lineHeight = '1.32'; lb.style.width = cfg.lbW + 'px';
    const a = { w: la.scrollWidth, h: la.offsetHeight }, bb = { w: cfg.lbW, h: lb.offsetHeight };
    const box = (s) => ({ w: PADL + s.w + PADR, h: Math.max(MINH, PADV * 2 + s.h) });
    la.style.top = Math.max(0, (MINH - PADV * 2 - a.h) / 2) + 'px';
    return { la, lb, A: box(a), B: box(bb) };
  }
  function placeBubble(el, x, y, w, h, op, sc) {
    el.style.left = x + 'px'; el.style.top = y + 'px'; el.style.width = w + 'px'; el.style.height = h + 'px';
    el.style.opacity = op; el.style.transform = `scale(${sc})`;
  }
  const popScale = (p) => (p <= 0 ? .6 : .6 + .4 * outBack(p));

  function init() {
    document.querySelectorAll('[data-ic]').forEach((el) => { el.innerHTML = icon(el.dataset.ic); });
    document.querySelectorAll('#plan .ck').forEach((el) => { el.innerHTML = icon('check'); });
    M.b1 = measure('b1'); M.b2 = measure('b2');
    E = {
      s1title: $('#s1-title'), s1def: $('#s1-def'), player: $('#player'), plBar: $('#pl-bar'), plPlay: $('#pl-play'),
      plVeil: $('#pl-veil'), plReplay: $('#pl-replay'), b0: $('#b0'), dots: [...document.querySelectorAll('#b0 .dots i')],
      b1: $('#b1'), b2: $('#b2'), q: $('#q'),
      h3: $('#h3'), hlGo: $('#hl-go'), hlB1: $('#hl-b1'), vis3: $('#vis3'), page: $('#v3-page'), cur: $('#v3-cur'),
      arrow: $('#v3-arrow'), ideas: $('#v3-ideas'), ideaRows: [...document.querySelectorAll('#v3-ideas .r')],
      h4: $('#h4'), hlRes: $('#hl-res'), hlB2: $('#hl-b2'), plan: $('#plan'), planRows: [...document.querySelectorAll('#plan .r')],
      fTitle: $('#f-title'), hlF1: $('#hl-f1'), hlF2: $('#hl-f2'), fc1: $('#fc1'), fplus: $('#fplus'), fc2: $('#fc2'),
      progress: $('#progress'),
    };
    const ap = E.arrow.querySelector('path'); ap.setAttribute('pathLength', '1'); ap.style.strokeDasharray = '1';
    window.SFX_EVENTS = SFX;
    window.VIDEO_END = END;
  }

  function render(t) {
    // ----- Scène 1 : une vidéo se termine, une bulle s'ouvre -----
    up(E.s1title, t, T.title, T.s1out, 50);
    pop(E.s1def, t, T.def, T.s1out);
    {
      const p = easeOut(P(t, T.player, .7)), q = outQ(t, T.s1out);
      set(E.player, p * (1 - q), `translateY(${(1 - p) * 40}px) scale(${1 - .04 * q})`);
      E.plBar.style.width = (easeInOut(P(t, T.barA, T.barB - T.barA)) * 100) + '%';
      E.plPlay.style.opacity = 1 - P(t, T.barA, .3);
      const e = easeOut(P(t, T.ended, .5));
      E.plVeil.style.opacity = e; E.plReplay.style.opacity = e;
      E.plReplay.style.transform = `rotate(${(1 - e) * -90}deg)`;
    }
    {
      const p = P(t, T.comment, .55), q = outQ(t, T.s1out);
      placeBubble(E.b0, 1090, 730, 330, MINH, clamp(p * 3) * (1 - q), popScale(p));
      E.dots.forEach((d, i) => { d.style.transform = `translateY(${-Math.max(0, Math.sin((t - T.comment) * 6 - i * .9)) * 10}px)`; d.style.background = t > T.comment + .3 ? '#D9C193' : ''; });
    }

    // ----- Bulle 1 : scène 2 (vague) -> scène 3 (CTA frustration) -----
    {
      const m = M.b1, p = P(t, T.b1, .55), q = outQ(t, T.s3out, .5);
      const mv = easeInOut(P(t, T.s2out, 1.0)), mo = easeInOut(P(t, T.morph1, .8));
      const x = lerp(300, (1920 - m.B.w) / 2, mv), y = lerp(250, 290, mv);
      const w = lerp(m.A.w, m.B.w, mo), h = lerp(m.A.h, m.B.h, mo);
      placeBubble(E.b1, x - 60 * q, y, w, h, clamp(p * 3) * (1 - q), popScale(p));
      m.la.style.opacity = 1 - clamp(mo / .3);
      m.lb.style.opacity = clamp((mo - .4) / .6);
      hl(E.hlGo, t, T.hlGo, .5); hl(E.hlB1, t, T.hlB1, 1.4);
    }
    // ----- Bulle 2 : scène 2 (vague), sort, revient en scène 4 (CTA désir) -----
    {
      const m = M.b2;
      if (t < T.s3out) {
        const p = P(t, T.b2, .55), q = outQ(t, T.s2out + .1, .5);
        placeBubble(E.b2, 300 + 120 * q, 490 + 40 * q, m.A.w, m.A.h, clamp(p * 3) * (1 - q), popScale(p));
        m.la.style.opacity = 1; m.lb.style.opacity = 0;
      } else {
        const p = P(t, T.b2back, .55), q = outQ(t, T.s4out);
        const mo = easeInOut(P(t, T.morph2, .9));
        const w = lerp(m.A.w, m.B.w, mo), h = lerp(m.A.h, m.B.h, mo);
        placeBubble(E.b2, 80, lerp(400, 350, mo), w, h, clamp(p * 3) * (1 - q), popScale(p) * (1 - .04 * q));
        m.la.style.opacity = 1 - clamp(mo / .3);
        m.lb.style.opacity = clamp((mo - .4) / .6);
      }
      hl(E.hlRes, t, T.hlRes, .6); hl(E.hlB2, t, T.hlB2, 1.4);
    }

    // ----- Scène 2 : la question -----
    {
      up(E.q, t, T.q, T.s2out, 40);
      const w = t > T.q + .6 && t < T.s2out ? Math.sin((t - T.q) * 2.4) * 1.2 : 0;
      E.q.firstElementChild.style.transform = `rotate(${w}deg)`;
    }

    // ----- Scène 3 : CTA frustration -----
    up(E.h3, t, T.h3, T.s3out);
    {
      const q = outQ(t, T.s3out);
      E.vis3.style.opacity = 1 - q;
      pop(E.page, t, T.page, null);
      E.cur.style.opacity = (Math.floor((t - T.page) * 1.8) % 2 === 0) ? 1 : 0;
      const ap = E.arrow.querySelector('path');
      E.arrow.style.opacity = t >= T.arrow ? 1 : 0;
      ap.style.strokeDashoffset = 1 - easeInOut(P(t, T.arrow, .6));
      pop(E.ideas, t, T.ideas, null);
      E.ideaRows.forEach((r, i) => up(r, t, T.ideas + .35 + .3 * i, null, 20));
    }

    // ----- Scène 4 : CTA désir profond -----
    up(E.h4, t, T.h4, T.s4out);
    {
      const p = easeOut(P(t, T.plan, .7)), q = outQ(t, T.s4out);
      set(E.plan, p * (1 - q), `translateX(${(1 - p) * 70}px)`);
      E.planRows.forEach((r, i) => {
        up(r, t, T.rows + .45 * i, null, 18);
        const c = r.querySelector('.ck'), pc = P(t, T.rows + .45 * i + .25, .4);
        c.style.opacity = clamp(pc * 3); c.style.transform = `scale(${pc <= 0 ? .4 : .4 + .6 * outBack(pc)})`;
      });
    }

    // ----- Scène 5 : la formule -----
    up(E.fTitle, t, T.fTitle, null, 50);
    hl(E.hlF1, t, T.hlF1, .7); hl(E.hlF2, t, T.hlF2, .7);
    pop(E.fc1, t, T.fc1, null);
    pop(E.fplus, t, T.fplus, null);
    pop(E.fc2, t, T.fc2, null);
    if (t > T.fplus + .6) E.fplus.style.transform = `scale(${1 + Math.sin((t - T.fplus - .6) * 2.6) * .05})`;

    E.progress.style.width = (clamp(t / END) * 100) + '%';
  }

  window.render = render;
  function start() {
    init();
    const q = new URLSearchParams(location.search);
    if (q.has('t')) render(parseFloat(q.get('t')));
    else if (q.has('play')) {
      const t0 = performance.now() - parseFloat(q.get('play') || 0) * 1000;
      const loop = () => { render(((performance.now() - t0) / 1000) % (END + 1)); requestAnimationFrame(loop); };
      loop();
    } else render(0);
    window.READY = true;
  }
  window.addEventListener('DOMContentLoaded', () => document.fonts.ready.then(start));
})();
