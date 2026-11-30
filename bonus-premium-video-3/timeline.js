// Bonus premium · Vidéo 3 · « Les stories, le pont vers les DM »
// Timeline déterministe : render(t) dessine l'image à l'instant t (secondes).
(function () {
  const END = 54;
  const ICONS = {
    pencil: '<path d="M4 20l4-1 11-11-3-3L5 16z"/><path d="M14 6l3 3"/>',
    image: '<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/>',
    moon: '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    bulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.6 1 2.5h6c0-.9.2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
    play: '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M10 9l5 3-5 3z"/>',
    sparkle: '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    message: '<path d="M21 12a8 8 0 0 1-11.5 7.2L4 21l1.8-5.5A8 8 0 1 1 21 12z"/>',
    send: '<path d="M21 3L10 14"/><path d="M21 3l-7 18-4-7-7-4z"/>',
    heart: '<path d="M12 20s-8-4.6-8-10a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 5.4-8 10-8 10z"/>',
    file: '<path d="M6 2h9l5 5v15H6z"/><path d="M14 2v6h6M9 13h7M9 17h5"/>',
    back: '<path d="M15 5l-7 7 7 7"/>',
  };
  const icon = (n) => `<svg viewBox="0 0 24 24">${ICONS[n] || ''}</svg>`;

  // ---------- outils ----------
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const easeOut = (p) => 1 - Math.pow(1 - p, 3);
  const easeInOut = (p) => (p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
  const outBack = (p) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
  const P = (t, a, d) => clamp((t - a) / d);
  const lerp = (a, b, p) => a + (b - a) * p;
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => [...document.querySelectorAll(s)];
  const num = (v) => (v == null || v === '' ? null : parseFloat(v));
  function popK(t, tin, d = .5) { const p = P(t, tin, d); return { op: clamp(p * 3), s: p <= 0 ? .5 : .5 + .5 * outBack(p) }; }

  // ---------- minutage ----------
  const PAGES = [{ id: 'sp1', tin: -1 }, { id: 'sp2', tin: 15.0 }, { id: 'sp3', tin: 28.0 }, { id: 'dmv', tin: 38.0, up: true }];
  const SEGS = [[.8, 15.0], [15.0, 28.0], [28.0, 38.0]];
  const STEPS = [[5.4, 15.0], [15.0, 28.0], [28.0, 38.0], [38.0, 48.0]];
  // planning : le curseur part vers chaque créneau, clique, puis l'idée s'écrit
  const MOVE = [18.4, 20.6, 22.8];
  const CLICK = MOVE.map((m) => m + .8);
  const TXT = ['Une astuce', 'Une démo', 'Une présentation de mon offre'];
  const TYPE0 = CLICK.map((c) => c + .12);
  const TYPED = TXT.map((s, i) => TYPE0[i] + s.length * .04);
  const CHECK = TYPED.map((x) => x + .15);
  const SLOT_PT = [0, 1, 2].map((i) => ({ x: 1035, y: 430 + [120, 252, 384][i] + 58 }));
  const CUR_START = { x: 1520, y: 1010 }, CUR_END = { x: 1660, y: 1000 };
  // story 3 : la réponse part
  const FIELD = 32.0, TYPE_A = 32.2, TYPE_B = 33.3, SEND = 33.8, FLY = 34.0, FLY_D = 1.25, LAND = FLY + FLY_D;
  const BEZ = [[576, 958], [760, 600], [1000, 640], [1180, 768]];

  const SFX_EXTRA = [
    { t: .8, type: 'pop' },
    { t: 15.0, type: 'click' }, { t: 28.0, type: 'click' }, { t: 38.0, type: 'click' },
    ...CLICK.map((t) => ({ t, type: 'click' })), ...CHECK.map((t) => ({ t, type: 'pop' })),
    { t: 30.0, type: 'pop' },
    { t: FIELD, type: 'click' }, { t: SEND, type: 'click' }, { t: LAND + .05, type: 'pop' },
  ];

  let E = {}, items = [], groups = [];

  function init() {
    $$('[data-ic]').forEach((el) => { el.innerHTML = icon(el.dataset.ic) + el.innerHTML; });
    // graduations de l'horloge
    let tk = '';
    for (let i = 0; i < 12; i++) {
      const a = i * 30 * Math.PI / 180, r1 = i % 3 ? 80 : 74, r2 = 88;
      tk += `<line x1="${105 + Math.sin(a) * r1}" y1="${105 - Math.cos(a) * r1}" x2="${105 + Math.sin(a) * r2}" y2="${105 - Math.cos(a) * r2}" stroke="${i % 3 ? '#CBBFA9' : '#15120E'}" stroke-width="${i % 3 ? 3 : 5}" stroke-linecap="round"/>`;
    }
    $('#c-ticks').innerHTML = tk;

    groups = $$('.grp').map((el) => ({ el, tin: num(el.dataset.in), tout: num(el.dataset.out) }));
    items = $$('.grp [data-in]').map((el) => ({ el, tin: num(el.dataset.in), tout: num(el.dataset.out), anim: el.dataset.anim || 'up' }));
    const sfx = items.filter((it) => it.el.dataset.sfx).map((it) => ({ t: it.tin, type: it.el.dataset.sfx }));
    window.SFX_EVENTS = sfx.concat(SFX_EXTRA).sort((a, b) => a.t - b.t);
    window.VIDEO_END = END;

    E = {
      phone: $('#phone'), pages: PAGES.map((p) => ({ ...p, el: $('#' + p.id) })),
      segs: [0, 1, 2].map((k) => $$(`.segs i:nth-child(${k + 1}) b`)),
      steps: $$('#stepper .st'), stepper: $('#stepper'), progress: $('#progress'),
      under: $('#i-under'), iarc: $('#i-arc'), farc: $('#f-arc'),
      ch: $('#c-h'), cm: $('#c-m'), dig: $('#c-dig'), dcur: $('#d-cursor'),
      slots: $$('[data-slot]'), oks: $$('[data-ok]'), mini: $$('[data-mini]'),
      cursor: $('#cursor'),
      marks: [$('#mark-big'), $('#mark-small')],
      r3ph: $('#r3-ph'), r3tx: $('#r3-tx'), r3caret: $('#r3-caret'), r3send: $('#r3-send'), r3sent: $('#r3-sent'),
      fly: $('#fly'), iempty: $('#i-empty'), irow: $('#i-row'), ibadge: $('#i-badge'),
      pm: [1, 2, 3, 4].map((i) => $('#pm' + i)),
      typEsra: $('#typ-esra'), typCli: $('#typ-cli'), rcdm: $('#rc-dm'),
    };
    E.slots.forEach((el) => { el.tx = el.querySelector('.tx'); });
    [E.under].forEach((p) => { p.setAttribute('pathLength', '1'); p.style.strokeDasharray = '1'; });
  }

  function bez(p) {
    const [a, b, c, d] = BEZ, u = 1 - p;
    return [0, 1].map((k) => u * u * u * a[k] + 3 * u * u * p * b[k] + 3 * u * p * p * c[k] + p * p * p * d[k]);
  }
  function bounceDots(el, t) {
    el.querySelectorAll('i').forEach((d, i) => { d.style.transform = `translateY(${-Math.max(0, Math.sin(t * 7 - i * .9)) * 8}px)`; });
  }

  function render(t) {
    // ----- groupes (scènes) -----
    for (const g of groups) {
      const pin = easeOut(P(t, g.tin, .5)), pout = g.tout == null ? 0 : P(t, g.tout, .45);
      const op = pin * (1 - pout);
      g.el.style.display = op > 0.001 ? 'block' : 'none';
      g.el.style.opacity = op;
    }
    // ----- éléments génériques -----
    for (const it of items) {
      const p = P(t, it.tin, it.anim === 'pop' ? .5 : .6), q = it.tout == null ? 0 : P(t, it.tout, .4);
      let op = 1, tr = '';
      switch (it.anim) {
        case 'fade': op = easeOut(p); break;
        case 'up': op = easeOut(p); tr = `translateY(${(1 - easeOut(p)) * 44}px)`; break;
        case 'left': op = easeOut(p); tr = `translateX(${(1 - easeOut(p)) * -50}px)`; break;
        case 'pop': { const k = popK(t, it.tin); op = k.op; tr = `scale(${k.s})`; break; }
      }
      it.el.style.opacity = op * (1 - q);
      it.el.style.transform = tr;
    }

    // ----- ouverture -----
    E.under.style.strokeDashoffset = 1 - easeInOut(P(t, 1.4, .8));
    E.under.style.opacity = t >= 1.4 ? 1 : 0;
    E.iarc.style.opacity = easeOut(P(t, 2.5, .5));
    E.iarc.style.strokeDashoffset = -t * 30;

    // ----- téléphone -----
    {
      const k = popK(t, .8, .6);
      const m = easeInOut(P(t, 4.6, 1.0));
      const dx = lerp(880, 0, m);
      const out = easeInOut(P(t, 47.9, .5));
      E.phone.style.opacity = k.op * (1 - out);
      E.phone.style.transform = `translateX(${dx}px) scale(${(.86 + .14 * (k.s - .5) / .5) * (1 - .05 * out)})`;
    }
    // pages de story (glissement façon story)
    E.pages.forEach((pg, i) => {
      const pin = pg.tin < 0 ? 1 : easeInOut(P(t, pg.tin, .5));
      const next = E.pages[i + 1];
      const pout = next && !next.up ? easeInOut(P(t, next.tin, .5)) : 0;
      const vis = pin > 0 && pout < 1 && !(next && next.up && t > next.tin + .5);
      pg.el.style.display = vis ? 'flex' : 'none';
      if (!vis) return;
      pg.el.style.transform = pg.up ? `translateY(${(1 - pin) * 100}%)` : `translateX(${((1 - pin) - pout) * 100}%)`;
      pg.el.style.zIndex = i;
    });
    E.segs.forEach((bs, k) => { const f = P(t, SEGS[k][0], SEGS[k][1] - SEGS[k][0]); bs.forEach((b) => { b.style.width = (f * 100) + '%'; }); });

    // ----- story 1 : brouillon vide + horloge -----
    E.dcur.style.opacity = Math.floor(t * 1.8) % 2 === 0 ? 1 : 0;
    {
      const mins = 1080 + 225 * easeInOut(P(t, 8.6, 2.0));
      const hA = ((mins / 60) % 12) * 30, mA = (mins % 60) * 6;
      E.ch.setAttribute('transform', `rotate(${hA} 105 105)`);
      E.cm.setAttribute('transform', `rotate(${mA} 105 105)`);
      const r = Math.round(mins);
      E.dig.textContent = `${Math.floor(r / 60)}:${String(r % 60).padStart(2, '0')}`;
    }

    // ----- story 2 : le planning se remplit -----
    E.slots.forEach((el, i) => {
      const filled = t >= CLICK[i];
      el.classList.toggle('filled', filled);
      const n = Math.round(TXT[i].length * P(t, TYPE0[i], TYPED[i] - TYPE0[i]));
      el.tx.textContent = TXT[i].slice(0, n);
      const k = popK(t, CHECK[i], .45);
      E.oks[i].style.opacity = k.op; E.oks[i].style.transform = `scale(${k.s})`;
      E.mini[i].style.opacity = easeOut(P(t, CLICK[i], .4));
      E.mini[i].parentElement.classList.toggle('filled', filled);
    });
    {
      let pos = CUR_START, press = 0;
      for (let i = 0; i < 3; i++) {
        if (t >= MOVE[i]) {
          const from = i === 0 ? CUR_START : SLOT_PT[i - 1];
          const m = easeInOut(P(t, MOVE[i], .75));
          pos = { x: lerp(from.x, SLOT_PT[i].x, m), y: lerp(from.y, SLOT_PT[i].y, m) };
        }
        press = Math.max(press, Math.sin(Math.PI * P(t, CLICK[i] - .08, .22)));
      }
      if (t >= CHECK[2] + .2) { const m = easeInOut(P(t, CHECK[2] + .2, .6)); pos = { x: lerp(SLOT_PT[2].x, CUR_END.x, m), y: lerp(SLOT_PT[2].y, CUR_END.y, m) }; }
      const op = easeOut(P(t, 17.9, .4)) * (1 - P(t, CHECK[2] + .5, .4));
      E.cursor.style.opacity = op;
      E.cursor.style.transform = `translate(${pos.x - 6}px,${pos.y - 4}px) scale(${1 - .15 * press})`;
    }

    // ----- story 3 : PLANNING surligné, la réponse part -----
    E.marks.forEach((m) => { m.style.backgroundSize = `${easeInOut(P(t, 30.0, .7)) * 100}% 100%`; });
    {
      const typing = t >= FIELD && t < SEND + .2;
      const n = Math.round(8 * P(t, TYPE_A, TYPE_B - TYPE_A));
      E.r3tx.textContent = t < SEND + .2 ? 'PLANNING'.slice(0, n) : '';
      E.r3ph.style.display = (t >= FIELD + .1 && t < SEND + .2) ? 'none' : '';
      E.r3caret.style.opacity = typing && Math.floor(t * 2.4) % 2 === 0 ? 1 : 0;
      E.r3caret.style.display = typing ? '' : 'none';
      const s = Math.sin(Math.PI * P(t, SEND - .05, .3));
      E.r3send.style.transform = `scale(${1 + .35 * s})`;
      E.r3send.style.color = t >= SEND - .05 && t < SEND + .4 ? '#9E7A2E' : '';
      E.r3sent.style.opacity = easeOut(P(t, FLY + .1, .3)) * (1 - P(t, 36.8, .4));
    }
    E.farc.style.opacity = easeOut(P(t, SEND - .1, .3)) * (1 - P(t, LAND + .6, .6));
    E.farc.style.strokeDashoffset = -t * 30;
    {
      const p = easeInOut(P(t, FLY, FLY_D)), [x, y] = bez(p);
      const op = clamp(P(t, FLY, .15) * 1) * (1 - P(t, LAND - .1, .2));
      E.fly.style.opacity = op;
      E.fly.style.transform = `translate(${x - 115}px,${y - 28}px) rotate(${-8 * Math.sin(Math.PI * p)}deg) scale(${1 - .25 * P(t, LAND - .25, .25)})`;
      E.iempty.style.opacity = 1 - P(t, LAND, .2);
      const k = popK(t, LAND, .5);
      E.irow.style.opacity = k.op; E.irow.style.transform = `scale(${k.s})`;
      const kb = popK(t, LAND + .2, .45);
      E.ibadge.style.opacity = kb.op; E.ibadge.style.transform = `scale(${kb.s})`;
    }

    // ----- DM -----
    [39.2, 41.9, 42.5, 46.3].forEach((tin, i) => {
      const p = easeOut(P(t, tin, .45));
      E.pm[i].style.opacity = p;
      E.pm[i].style.transform = `translateY(${(1 - p) * 20}px)`;
    });
    bounceDots(E.pm[3], t);
    {
      const a = easeOut(P(t, 40.3, .3)) * (1 - P(t, 41.75, .2));
      E.typEsra.style.opacity = a; bounceDots(E.typEsra, t);
      const b = easeOut(P(t, 46.3, .4));
      E.typCli.style.opacity = b; bounceDots(E.typCli, t);
    }

    // ----- récapitulatif -----
    {
      const g = easeInOut(P(t, 51.3, .6));
      E.rcdm.style.boxShadow = `var(--shadow), 0 0 0 ${8 * g}px rgba(198,160,82,${.45 * g})`;
    }

    // ----- barre du haut -----
    E.stepper.style.opacity = easeOut(P(t, 5.4, .5)) * (1 - P(t, 47.9, .45));
    E.steps.forEach((el, i) => {
      el.style.setProperty('--f', P(t, STEPS[i][0], STEPS[i][1] - STEPS[i][0]).toFixed(4));
      el.classList.toggle('on', t >= STEPS[i][0] && t < STEPS[i][1]);
    });
    E.progress.style.width = (t / END * 100) + '%';
  }

  window.render = render;
  window.addEventListener('DOMContentLoaded', () => {
    init();
    const q = new URLSearchParams(location.search);
    if (q.has('t')) render(parseFloat(q.get('t')));
    else if (q.has('play')) {
      const t0 = performance.now() - parseFloat(q.get('play') || 0) * 1000;
      const loop = () => { render(((performance.now() - t0) / 1000) % END); requestAnimationFrame(loop); };
      loop();
    } else render(0);
    window.READY = true;
  });
})();
