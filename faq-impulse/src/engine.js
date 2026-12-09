// Moteur de timeline déterministe : render(t) place chaque élément pour l'instant t (secondes).
(function () {
  const C = window.CUES;
  const W = 1080;

  function T(spec) {
    if (spec == null || spec === '') return null;
    spec = String(spec).trim();
    if (/^-?[\d.]+$/.test(spec)) return parseFloat(spec);
    const m = spec.match(/^([a-z0-9]+\.[A-Za-z0-9]+)\s*([+-]\s*[\d.]+)?$/);
    if (!m || !(m[1] in C)) throw new Error('Repère inconnu : ' + spec);
    return C[m[1]] + (m[2] ? parseFloat(m[2].replace(/\s/g, '')) : 0);
  }
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const easeOut = (p) => 1 - Math.pow(1 - p, 3);
  const easeInOut = (p) => (p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
  const outBack = (p) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };

  const SVG_MAG = '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>';
  const SVG_ARROW = '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
  const SVG_CHECK = '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7"/></svg>';

  let items = [], sfx = [], subsEl, END = 0, mode = 'preview';
  window.STILL = false;   // true pendant l'export des cartes PNG : pas de balancement
  window.ONLY = null;     // élément seul à afficher (export des cartes)

  function buildSearchBars() {
    document.querySelectorAll('[data-search]').forEach((el, i) => {
      const id = el.dataset.search, q = el.textContent.trim();
      const n = String(3).padStart(2, '0');
      el.outerHTML = `
        <div class="el sbar" data-card="${n}-barre-recherche-${id}" data-in="${id}.start" data-out="${id}.flash-0.05" data-anim="drop" data-sfx="pop">
          <span class="mag">${SVG_MAG}</span>
          <span class="txt"><span class="q" data-in="${id}.type" data-dur="${id}.typeDur" data-anim="type" data-sfx="keys">${q}</span><span class="caret" data-loop="blink"></span></span>
          <span class="go" data-in="${id}.click" data-anim="press" data-sfx="click">${SVG_ARROW}</span>
        </div>
        <div class="el flash" data-in="${id}.flash" data-anim="flash" data-dur="0.55" data-sfx="whoosh" data-sfx-at="-0.15"></div>`;
    });
  }

  function init() {
    const q = new URLSearchParams(location.search);
    mode = q.get('mode') || 'preview';
    document.body.classList.add('mode-' + mode);
    if (mode !== 'preview' || q.get('subs') === '0') document.body.classList.add('nosubs');
    END = C['video.end'];
    buildSearchBars();
    document.querySelectorAll('.chk').forEach((el) => { el.innerHTML = SVG_CHECK; });
    subsEl = document.getElementById('subs');

    document.querySelectorAll('[data-in]').forEach((el) => {
      const anim = el.dataset.anim || 'up';
      const it = {
        el, anim, tin: T(el.dataset.in), tout: T(el.dataset.out),
        dur: el.dataset.dur ? T(el.dataset.dur) : (anim === 'pop' ? .55 : anim === 'hang' ? .8 : .6),
      };
      if (anim === 'type') {
        it.full = el.textContent;
        if (el.dataset.sfx === 'keys') {
          for (let k = 0; k < it.full.length; k += 2) if (it.full[k] !== ' ') sfx.push({ t: it.tin + it.dur * k / it.full.length, type: 'tick' });
        }
      }
      if (anim === 'sweep') { it.w = el.offsetWidth; it.tout = it.tin + it.dur; }
      if (anim === 'hang') it.h = el.offsetHeight;
      items.push(it);
      if (el.dataset.sfx && el.dataset.sfx !== 'keys') sfx.push({ t: it.tin + parseFloat(el.dataset.sfxAt || 0), type: el.dataset.sfx });
    });
    document.querySelectorAll('[data-loop]').forEach((el) => items.push({ el, loop: el.dataset.loop }));
    sfx.sort((a, b) => a.t - b.t);
    window.SFX_EVENTS = sfx;
    window.VIDEO_END = END;
    window.CARDS = items.filter((it) => it.el.dataset.card).map((it) => ({
      name: it.el.dataset.card,
      // instant de capture : élément entièrement posé (cases cochées, prix barré…)
      t: it.anim === 'sweep' ? it.tin + it.dur / 2 : it.tout != null ? it.tout - .5 : it.tin + 1.6,
    }));
  }

  function render(t) {
    for (const it of items) {
      const el = it.el;
      if (it.loop) {
        if (window.STILL) { el.style.transform = ''; el.style.opacity = 1; continue; }
        if (it.loop === 'bob') el.style.transform = `translateY(${Math.sin(t * 4) * 7}px)`;
        else if (it.loop === 'blink') el.style.opacity = (Math.floor(t * 2.2) % 2 === 0) ? 1 : 0;
        continue;
      }
      const dt = t - it.tin;
      const p = clamp(dt / it.dur);
      const po = it.tout == null ? 0 : clamp((t - it.tout) / .4);
      let op = 1, tr = '';
      if (dt < 0 && it.anim !== 'press') { el.style.opacity = 0; continue; }
      switch (it.anim) {
        case 'fade': op = easeOut(p); break;
        case 'up': op = easeOut(p); tr = `translateY(${(1 - easeOut(p)) * 60}px)`; break;
        case 'down': op = easeOut(p); tr = `translateY(${(1 - easeOut(p)) * -50}px)`; break;
        case 'left': op = easeOut(p); tr = `translateX(${(1 - easeOut(p)) * -70}px)`; break;
        case 'drop': op = easeOut(p); tr = `translateY(${(1 - outBack(p)) * -140}px)`; break;
        case 'pop': op = clamp(p * 3); tr = `scale(${.45 + .55 * outBack(p)})`; break;
        case 'tilt': {
          const e = outBack(p);
          op = clamp(p * 3);
          tr = `translateY(${(1 - e) * 160}px) rotate(${(1 - e) * -14}deg) scale(${.75 + .25 * e})`;
          break;
        }
        case 'grow': op = p > 0 ? 1 : 0; tr = `scaleX(${easeInOut(p)})`; break;
        case 'type': op = 1; el.textContent = it.full.slice(0, Math.round(it.full.length * p)); break;
        case 'check': {
          el.classList.toggle('on', p > 0);
          tr = p > 0 && p < 1 ? `scale(${1 + Math.sin(Math.PI * p) * .3})` : '';
          break;
        }
        case 'press': op = 1; tr = dt > 0 && dt < .32 ? `scale(${1 - .2 * Math.sin(Math.PI * dt / .32)})` : ''; break;
        case 'flash': op = .92 * (p < .22 ? p / .22 : 1 - (p - .22) / .78); if (p >= 1) op = 0; break;
        case 'sweep': {
          // entre vite, traverse lentement le centre, ressort vite
          const start = -it.w - 60, end = W + 60, u = 2 * p - 1;
          const h = .16 * u + .84 * u * u * u;
          const x = start + (end - start) * (.5 + .5 * h);
          op = p >= 1 ? 0 : 1;
          tr = `translateX(${x}px)`;
          break;
        }
        case 'hang': {
          // tombe du haut au bout de sa ficelle, puis se balance et s'amortit
          const y = (1 - outBack(p)) * -it.h - po * it.h;
          const swing = window.STILL ? 0 : 15 * Math.exp(-dt / 1.6) * Math.sin(dt * 4.2 + .6) + 1.6 * Math.sin(dt * 2.1);
          el.style.opacity = p > 0 ? 1 - po : 0;
          el.style.transform = `translateY(${y}px) rotate(${swing}deg)`;
          continue;
        }
      }
      if (it.anim !== 'sweep' && it.anim !== 'flash') {
        op *= 1 - po;
        if (po > 0) tr += ` translateY(${-26 * po}px) scale(${1 - .05 * po})`;
      }
      el.style.opacity = op;
      el.style.transform = tr;
    }
    // export d'une seule carte : masque les autres
    if (window.ONLY) {
      document.querySelectorAll('[data-card]').forEach((c) => {
        const keep = c === window.ONLY || c.contains(window.ONLY) || window.ONLY.contains(c);
        c.style.visibility = keep ? '' : 'hidden';
      });
      document.querySelectorAll('.flash').forEach((f) => { f.style.visibility = 'hidden'; });
    }
    // sous-titres
    const s = (window.SUBS || []).find((x) => t >= x.t && t < x.e);
    if (s) {
      if (subsEl.dataset.k !== s.text) { subsEl.dataset.k = s.text; subsEl.innerHTML = s.text.replace(/\*([^*]+)\*/g, '<em>$1</em>'); }
      const k = clamp((t - s.t) / .12);
      subsEl.style.opacity = k;
      subsEl.style.transform = `translateY(${(1 - k) * 12}px)`;
    } else subsEl.style.opacity = 0;
  }

  window.render = render;
  window.addEventListener('DOMContentLoaded', () => {
    init();
    const q = new URLSearchParams(location.search);
    if (q.has('t')) render(parseFloat(q.get('t')));
    else if (q.has('play')) {
      const t0 = performance.now() - parseFloat(q.get('play') || 0) * 1000;
      const loop = () => { render(((performance.now() - t0) / 1000) % (END + 1)); requestAnimationFrame(loop); };
      loop();
    } else render(0);
    window.READY = true;
  });
})();
