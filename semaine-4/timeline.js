// Semaine 4 · Ton planning réutilisable — timeline déterministe : render(t) dessine l'image à l'instant t (s).
(function () {
  const END = 40;
  const ICONS = {
    euro: '<path d="M17 6.5a7 7 0 1 0 0 11M4 10h9M4 14h9"/>',
    video: '<rect x="2" y="6" width="14" height="12" rx="2.5"/><path d="M16 10.5l6-3.5v10l-6-3.5z"/>',
    social: '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.3 6.7h.01"/>',
    sparkle: '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    refresh: '<path d="M20 12a8 8 0 1 1-2.6-5.9"/><path d="M20 4v6h-6"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    moon: '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    cap: '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5"/>',
    send: '<path d="M21 3L10 14"/><path d="M21 3l-7 18-4-7-7-4z"/>',
  };
  const icon = (n) => `<svg viewBox="0 0 24 24">${ICONS[n] || ''}</svg>`;

  // ---------- géométrie de l'agenda (coordonnées internes, 1180 × 720) ----------
  const AG = { left: 120, top: 250, w: 1180, h: 720, vpTop: 96 };
  const colX = (d) => 156 + d * 141;
  const ROWS = { matin: { band: 74, cell: 79, lab: 'Matin', ic: 'sun' }, journee: { band: 254, cell: 259, lab: 'Journée', ic: 'cap' }, soir: { band: 434, cell: 439, lab: 'Soir', ic: 'moon' } };
  const DAYS = ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim'];
  const slotCenter = (d, row) => ({ x: AG.left + colX(d) + 66.5, y: AG.top + AG.vpTop + ROWS[row].cell + 80 });

  const WEEK1 = {
    form: [0, 1, 2, 3, 4],
    slots: [
      { d: 1, row: 'matin', t: '6h30 – 7h30', dur: '1 h', at: 10.8, fill: { ic: 'video', l: 'Une vidéo' } },
      { d: 5, row: 'matin', t: '9h – 11h', dur: '2 h', at: 11.3, fill: { ic: 'sparkle', l: 'Offre digitale' } },
      { d: 0, row: 'soir', t: '20h – 21h', dur: '1 h', at: 12.8, fill: { ic: 'euro', l: 'Tes comptes' } },
      { d: 3, row: 'soir', t: '20h – 21h', dur: '1 h', at: 13.3, fill: { ic: 'social', l: 'Instagram / Facebook' } },
    ],
  };
  const WEEK2 = {
    form: [0, 1, 3, 4],
    slots: [
      { d: 0, row: 'soir', t: '20h – 21h', dur: '1 h' },
      { d: 2, row: 'journee', t: '14h – 16h', dur: '2 h' },
      { d: 3, row: 'soir', t: '20h – 21h', dur: '1 h' },
      { d: 5, row: 'matin', t: '9h – 11h', dur: '2 h' },
    ],
  };

  function buildWeek(root, wk) {
    let h = '';
    for (const k in ROWS) {
      const r = ROWS[k];
      h += `<div class="band" style="top:${r.band}px;height:170px"></div>`;
    }
    DAYS.forEach((d, i) => { h += `<div class="dayh${i > 4 ? ' we' : ''}" data-day="${i}" style="left:${colX(i)}px">${d}</div>`; });
    wk.form.forEach((d) => { h += `<div class="cell form" data-form="${d}" style="left:${colX(d)}px;top:${ROWS.journee.cell}px"><b>Formation</b><span>9h – 17h</span></div>`; });
    wk.slots.forEach((s, i) => {
      h += `<div class="cell slot" data-slot="${i}" style="left:${colX(s.d)}px;top:${ROWS[s.row].cell}px"><span class="t">${s.t}</span><span class="plus">+</span><span class="d">${s.dur}</span></div>`;
      if (s.fill) h += `<div class="cell fill" data-fill="${i}" style="left:${colX(s.d)}px;top:${ROWS[s.row].cell}px"><span class="t">${s.t}</span><span class="ic" data-ic="${s.fill.ic}"></span><span class="l">${s.fill.l}</span></div>`;
    });
    root.innerHTML = h;
  }

  // ---------- outils ----------
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const easeOut = (p) => 1 - Math.pow(1 - p, 3);
  const easeInOut = (p) => (p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
  const outBack = (p) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
  const P = (t, a, d) => clamp((t - a) / d);
  const lerp = (a, b, p) => a + (b - a) * p;
  const $ = (s) => document.querySelector(s);
  function set(el, op, tr) { el.style.opacity = op; el.style.transform = tr || ''; }
  // entrée / sortie standard
  function up(el, t, tin, tout, dist = 40) {
    const p = easeOut(P(t, tin, .6)), q = tout == null ? 0 : P(t, tout, .4);
    set(el, p * (1 - q), `translateY(${(1 - p) * dist - q * 20}px)`);
  }
  function fromRight(el, t, tin, tout) {
    const p = easeOut(P(t, tin, .6)), q = tout == null ? 0 : P(t, tout, .4);
    set(el, p * (1 - q), `translateX(${(1 - p) * 80 + q * 40}px)`);
  }
  function pop(el, t, tin, tout, extra = '') {
    const p = P(t, tin, .55), q = tout == null ? 0 : P(t, tout, .35);
    const s = p <= 0 ? .5 : .5 + .5 * outBack(p);
    set(el, clamp(p * 3) * (1 - q), `${extra} scale(${s * (1 - .2 * q)})`);
  }

  // ---------- minutage ----------
  const DRAG = [0, 1, 2, 3].map((i) => 19.4 + 2.5 * i);       // instant où le curseur attrape la carte i
  const TASK_TO_SLOT = [2, 0, 3, 1];                          // carte i -> créneau de WEEK1
  const FLIGHT = 1.1, LIFT = .15;
  const dropAt = (i) => DRAG[i] + LIFT + FLIGHT;
  const SFX = [
    { t: .3, type: 'pop' }, { t: 1.0, type: 'pop' }, { t: 1.6, type: 'pop' }, { t: 2.6, type: 'whoosh' }, { t: 3.4, type: 'click' },
    { t: 6.0, type: 'whoosh' },
    ...[0, 1, 2, 3, 4].map((i) => ({ t: 8.0 + .22 * i, type: 'tick' })),
    ...WEEK1.slots.map((s) => ({ t: s.at, type: 'pop' })),
    { t: 14.4, type: 'pop' }, ...[1, 2, 3, 4, 5].map((k) => ({ t: 14.6 + 1.2 * k / 5, type: 'tick' })),
    ...[0, 1, 2, 3].map((i) => ({ t: 17.6 + .3 * i, type: 'pop' })),
    ...DRAG.map((t) => ({ t, type: 'click' })), ...DRAG.map((_, i) => ({ t: dropAt(i), type: 'pop' })),
    { t: 31.0, type: 'ding' }, { t: 31.8, type: 'pop' },
    { t: 34.2, type: 'click' }, { t: 34.35, type: 'whoosh' }, { t: 35.6, type: 'pop' },
  ].sort((a, b) => a.t - b.t);

  let E = {};
  function init() {
    buildWeek($('#week1'), WEEK1);
    buildWeek($('#week2'), WEEK2);
    let lab = '';
    for (const k in ROWS) { const r = ROWS[k]; lab += `<div class="rowlab" style="top:${AG.vpTop + r.band}px;height:170px"><span class="ic" data-ic="${r.ic}"></span>${r.lab}</div>`; }
    $('#rowlabs').innerHTML = lab;
    document.querySelectorAll('[data-ic]').forEach((el) => { el.innerHTML = icon(el.dataset.ic); });
    const rings = $('#cover');
    for (let i = 0; i < 6; i++) { const r = document.createElement('div'); r.className = 'ring'; r.style.top = (90 + i * 108) + 'px'; rings.appendChild(r); }
    E = {
      intro: $('#intro'), tag: $('#i-tag'), l1: $('#i-l1'), l2: $('#i-l2'), line: $('#i-line'),
      agenda: $('#agenda'), cover: $('#cover'), glow: $('#glow'), toplabel: $('#toplabel'),
      hA: $('#hA'), hB: $('#hB'), hC: $('#hC'),
      lg: [1, 2, 3, 4].map((i) => $('#lg' + i)), count: $('#count'),
      tk: [0, 1, 2, 3].map((i) => $('#tk' + i)), cursor: $('#cursor'),
      stamp: $('#stamp'), cta: $('#cta'), cta2: $('#cta2'), reuse: $('#reuse'), nextbtn: $('#nextbtn'),
      wk1: $('#wk1'), wk2: $('#wk2'), week1: $('#week1'), week2: $('#week2'),
      days1: [...document.querySelectorAll('#week1 [data-day]')],
      form1: [...document.querySelectorAll('#week1 [data-form]')],
      slots1: [...document.querySelectorAll('#week1 [data-slot]')],
      fills1: [...document.querySelectorAll('#week1 [data-fill]')],
      progress: $('#progress'),
    };
    window.SFX_EVENTS = SFX;
    window.VIDEO_END = END;
  }

  function cardCenter(i) { const top = [270, 398, 526, 654][i]; return { x: 1350 + 225, y: top + 54 }; }

  function render(t) {
    // ----- ouverture -----
    pop(E.tag, t, .3, null);
    up(E.l1, t, .6, null);
    pop(E.l2, t, 1.0, null);
    E.line.style.strokeDashoffset = 1 - easeInOut(P(t, 1.5, .9));
    E.line.style.opacity = t >= 1.5 ? 1 : 0;
    { const q = easeInOut(P(t, 5.8, .5)); set(E.intro, 1 - q, `translateX(${-80 * q}px)`); }

    // agenda : mini à droite -> plein cadre
    {
      const a = P(t, 1.6, .7), m = easeInOut(P(t, 6.0, 1.1));
      const s0 = .5 * (a <= 0 ? .6 : .6 + .4 * outBack(a));
      const s = lerp(s0, 1, m), x = lerp(740, 0, m), y = lerp(-40, 0, m);
      set(E.agenda, clamp(a * 3), `translate(${x}px,${y}px) scale(${s})`);
      const c = easeInOut(P(t, 2.6, 1.0));
      E.cover.style.transform = `perspective(2400px) rotateY(${-178 * c}deg)`;
      E.cover.style.opacity = c < .5 ? 1 : 0;
    }
    E.days1.forEach((el, i) => pop(el, t, 3.3 + .08 * i, null));
    E.toplabel.style.opacity = easeOut(P(t, 6.8, .6));

    // ----- 7–17 s : temps disponible -----
    up(E.hA, t, 7.2, 16.6);
    E.form1.forEach((el, i) => pop(el, t, 8.0 + .22 * i, null));
    fromRight(E.lg[0], t, 7.9, 16.5);
    fromRight(E.lg[1], t, 10.3, 16.6);
    fromRight(E.lg[2], t, 12.3, 16.7);
    pop(E.lg[3], t, 14.4, 16.8);
    E.count.textContent = Math.min(5, Math.floor(5 * P(t, 14.6, 1.2) + 1e-6));
    WEEK1.slots.forEach((s, i) => {
      const filled = TASK_TO_SLOT.indexOf(i), td = dropAt(filled);
      pop(E.slots1[i], t, s.at, td + .1);
      const fp = P(t, td, .45);
      set(E.fills1[i], fp > 0 ? 1 : 0, `scale(${fp <= 0 ? .6 : .6 + .4 * outBack(fp)})`);
    });

    // ----- 17–30 s : glisser les cartes -----
    up(E.hB, t, 17.2, 29.6);
    let cur = { x: 1720, y: 1060 }, curOp = 0;
    E.tk.forEach((el, i) => {
      const t0 = DRAG[i], c0 = cardCenter(i), sc = slotCenter(WEEK1.slots[TASK_TO_SLOT[i]].d, WEEK1.slots[TASK_TO_SLOT[i]].row);
      const appear = P(t, 17.6 + .3 * i, .55);
      if (t < t0) {
        set(el, clamp(appear * 3), `scale(${appear <= 0 ? .5 : .5 + .5 * outBack(appear)})`);
        el.style.boxShadow = '';
      } else {
        const lift = easeOut(P(t, t0, LIFT)), f = easeInOut(P(t, t0 + LIFT, FLIGHT));
        const x = lerp(c0.x, sc.x, f) - c0.x, y = lerp(c0.y, sc.y, f) - c0.y - Math.sin(Math.PI * f) * 90;
        const s = lerp(1 + .06 * lift, .3, f), op = 1 - clamp((f - .82) / .18);
        set(el, op, `translate(${x}px,${y}px) scale(${s}) rotate(${Math.sin(Math.PI * f) * -4}deg)`);
        el.style.boxShadow = '0 30px 70px rgba(224,18,122,.28), 0 0 0 4px #FF2E93';
      }
    });
    // curseur
    {
      const pts = [{ t: 18.8, p: { x: 1720, y: 1060 } }];
      DRAG.forEach((t0, i) => {
        const c0 = cardCenter(i), sl = WEEK1.slots[TASK_TO_SLOT[i]], sc = slotCenter(sl.d, sl.row);
        pts.push({ t: t0 - .1, p: { x: c0.x - 120, y: c0.y } });
        pts.push({ t: t0 + LIFT, p: { x: c0.x - 120, y: c0.y } });
        pts.push({ t: t0 + LIFT + FLIGHT, p: { x: sc.x - 36, y: sc.y }, arc: true, from: { x: c0.x, y: c0.y }, to: sc });
        pts.push({ t: t0 + LIFT + FLIGHT + .35, p: { x: sc.x - 36, y: sc.y } });
      });
      pts.push({ t: 29.1, p: { x: 1720, y: 1060 } });
      cur = pts[0].p;
      for (let k = 1; k < pts.length; k++) {
        const A = pts[k - 1], B = pts[k];
        if (t >= B.t) { cur = B.p; continue; }
        if (t > A.t) {
          const p = B.arc ? easeInOut((t - A.t) / (B.t - A.t)) : easeInOut((t - A.t) / (B.t - A.t));
          cur = { x: lerp(A.p.x, B.p.x, p), y: lerp(A.p.y, B.p.y, p) - (B.arc ? Math.sin(Math.PI * p) * 90 : 0) };
        }
        break;
      }
      curOp = clamp((t - 18.8) / .3) * (1 - clamp((t - 28.7) / .4));
      let press = 0;
      DRAG.forEach((t0) => { if (t >= t0 && t < t0 + LIFT + FLIGHT) press = 1; });
      set(E.cursor, curOp, `translate(${cur.x - 6}px,${cur.y - 4}px) scale(${press ? .86 : 1})`);
    }

    // ----- 30–40 s : envoi + semaine suivante -----
    up(E.hC, t, 30.1, null);
    {
      const g = easeOut(P(t, 30.8, .5)) * (1 - P(t, 34.2, .4));
      E.glow.style.opacity = g;
      pop(E.stamp, t, 31.0, 34.1, `translate(1060px,720px) rotate(${-8}deg)`);
    }
    pop(E.cta, t, 31.8, null);
    up(E.cta2, t, 35.9, null);
    {
      const w = easeInOut(P(t, 34.35, .9));
      E.week1.style.transform = `translateX(${-1030 * w}px)`;
      E.week1.style.opacity = 1 - .5 * w;
      E.week2.style.transform = `translateX(${1030 * (1 - w)}px)`;
      E.week2.style.opacity = t >= 34.35 ? 1 : 0;
      set(E.wk1, 1 - w, `translateY(${-50 * w}px)`);
      set(E.wk2, w, `translateY(${50 * (1 - w)}px)`);
      const b = P(t, 34.15, .3);
      E.nextbtn.style.transform = `scale(${1 + Math.sin(Math.PI * b) * .22})`;
      E.nextbtn.style.background = b > 0 && b < 1 ? 'var(--pink)' : '';
      E.nextbtn.querySelector('svg').style.stroke = b > 0 && b < 1 ? '#fff' : '';
    }
    pop(E.reuse, t, 35.6, null);

    E.progress.style.width = (clamp(t / END) * 100) + '%';
  }

  window.render = render;
  window.addEventListener('DOMContentLoaded', () => {
    init();
    const q = new URLSearchParams(location.search);
    if (q.has('t')) render(parseFloat(q.get('t')));
    else if (q.has('play')) {
      const t0 = performance.now() - parseFloat(q.get('play') || 0) * 1000;
      const loop = () => { const t = (performance.now() - t0) / 1000; render(t % END); requestAnimationFrame(loop); };
      loop();
    } else render(0);
    window.READY = true;
  });
})();
