// Moteur de timeline déterministe : render(t) place chaque élément pour l'instant t (secondes).
// Même principe que la vidéo du module 1, palette du bonus premium.
(function () {
  const C = window.CUES;
  const ICONS = {
    file: '<path d="M6 2h9l5 5v15H6z"/><path d="M14 2v6h6M9 13h7M9 17h5"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    heart: '<path d="M12 20s-8-4.6-8-10a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 5.4-8 10-8 10z"/>',
    bulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.6 1 2.5h6c0-.9.2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
    eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    message: '<path d="M21 12a8 8 0 0 1-11.5 7.2L4 21l1.8-5.5A8 8 0 1 1 21 12z"/>',
    gift: '<rect x="3" y="8" width="18" height="13" rx="2"/><path d="M12 8v13M3 12h18M12 8c-2-4-6-4-6-1.5S9 8 12 8c3 0 6 .9 6-1.5S14 4 12 8"/>',
    arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    check: '<path d="M5 12.5l4.5 4.5L19 7"/>',
    sparkle: '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    play: '<circle cx="12" cy="12" r="9"/><path d="M10 8.5l5.5 3.5-5.5 3.5z"/>',
    magnet: '<path d="M6 3v8a6 6 0 0 0 12 0V3"/><path d="M6 7h4M14 7h4"/>',
    link: '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    bookmark: '<path d="M6 3h12v18l-6-4-6 4z"/>',
    dots: '<circle cx="5" cy="12" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="19" cy="12" r="1.3"/>',
  };
  const svgIcon = (n) => `<svg viewBox="0 0 24 24">${ICONS[n] || ''}</svg>`;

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
  const outBack = (p) => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
  const ramp = (t, a, b, d = .4) => clamp((t - a) / d) * (b == null ? 1 : 1 - clamp((t - b) / d));
  const intervals = (attr) => !attr ? [] : attr.split(',').map((s) => s.split('~').map((x) => T(x)));

  let items = [], scenes = [], sfx = [], END = 0, steps = [];

  function init() {
    END = C['video.end'];
    steps = window.STEPS.map((s) => ({ t: T(s.from), label: s.label }));
    document.querySelectorAll('[data-ic]').forEach((el) => { el.innerHTML = svgIcon(el.dataset.ic); });
    document.querySelectorAll('.chk').forEach((el) => { el.innerHTML = svgIcon('check'); });

    document.querySelectorAll('.scene').forEach((el) => {
      scenes.push({ el, tin: T(el.dataset.in), tout: T(el.dataset.out) });
      if (el.dataset.sfx) sfx.push({ t: T(el.dataset.in) + parseFloat(el.dataset.sfxAt || 0), type: el.dataset.sfx });
    });
    document.querySelectorAll('.scene [data-in]').forEach((el) => {
      const anim = el.dataset.anim || 'up';
      const it = {
        el, anim, tin: T(el.dataset.in), tout: T(el.dataset.out),
        dur: parseFloat(el.dataset.dur || (anim === 'draw' ? 1.0 : anim === 'pop' ? .55 : anim === 'unfold' ? .7 : .65)),
        dim: intervals(el.dataset.dim), hl: intervals(el.dataset.hl),
      };
      if (anim === 'type') { it.full = el.textContent; it.dur = parseFloat(el.dataset.dur || it.full.length * .045); }
      if (anim === 'draw') { el.setAttribute('pathLength', '1'); el.style.strokeDasharray = '1'; }
      items.push(it);
      if (el.dataset.sfx) sfx.push({ t: it.tin + parseFloat(el.dataset.sfxAt || 0), type: el.dataset.sfx });
    });
    document.querySelectorAll('[data-loop]').forEach((el) => items.push({ el, loop: el.dataset.loop, phase: parseFloat(el.dataset.phase || 0), amp: parseFloat(el.dataset.amp || 1) }));
    document.querySelectorAll('.scene [data-hl]:not([data-in]), .scene [data-dim]:not([data-in])').forEach((el) => {
      items.push({ el, anim: 'static', tin: -1, tout: null, dur: 1, dim: intervals(el.dataset.dim), hl: intervals(el.dataset.hl) });
    });
    sfx.sort((a, b) => a.t - b.t);
    window.SFX_EVENTS = sfx;
    window.VIDEO_END = END;
    const dots = document.querySelector('#stepper .dots');
    steps.forEach(() => dots.appendChild(document.createElement('i')));
  }

  function render(t) {
    for (const s of scenes) {
      const vis = t >= s.tin - .001 && (s.tout == null || t < s.tout + .55);
      s.el.style.display = vis ? 'block' : 'none';
      if (!vis) continue;
      const pi = easeOut(clamp((t - s.tin) / .55)), po = s.tout == null ? 0 : easeInOut(clamp((t - s.tout) / .5));
      s.el.style.opacity = pi * (1 - po);
      s.el.style.transform = `translateY(${(1 - pi) * 24 - po * 24}px)`;
    }
    for (const it of items) {
      const el = it.el;
      if (it.loop) {
        const w = t + it.phase, a = it.amp;
        if (it.loop === 'bob') el.style.transform = `translateY(${Math.sin(w * 2.2) * 7 * a}px)`;
        else if (it.loop === 'float') el.style.transform = `translate(${Math.sin(w * .7) * 10 * a}px,${Math.cos(w * .9) * 9 * a}px)`;
        else if (it.loop === 'blink') el.style.opacity = (Math.floor(w * 1.8) % 2 === 0) ? 1 : 0;
        continue;
      }
      const p = clamp((t - it.tin) / it.dur);
      const po = it.tout == null ? 0 : clamp((t - it.tout) / .4);
      let op = 1, tr = '';
      switch (it.anim) {
        case 'fade': op = easeOut(p); break;
        case 'up': op = easeOut(p); tr = `translateY(${(1 - easeOut(p)) * 40}px)`; break;
        case 'left': op = easeOut(p); tr = `translateX(${(1 - easeOut(p)) * -70}px)`; break;
        case 'right': op = easeOut(p); tr = `translateX(${(1 - easeOut(p)) * 70}px)`; break;
        case 'pop': op = clamp(p * 3); tr = `scale(${p <= 0 ? .6 : .6 + .4 * outBack(p)})`; break;
        case 'zoom': op = easeOut(p); tr = `scale(${.9 + .1 * easeOut(p)})`; break;
        case 'unfold': op = clamp(p * 4); tr = `scaleY(${.08 + .92 * easeInOut(p)})`; break;
        case 'grow': op = p > 0 ? 1 : 0; tr = `scaleX(${easeInOut(p)})`; break;
        case 'wipe': op = p > 0 ? 1 : 0; el.style.clipPath = p >= 1 ? 'none' : `inset(-40px ${(1 - easeInOut(p)) * 100}% -40px -40px)`; break;
        case 'draw': op = p > 0 ? 1 : 0; el.style.strokeDashoffset = 1 - easeInOut(p); break;
        case 'type': op = p > 0 ? 1 : 0; el.textContent = it.full.slice(0, Math.round(it.full.length * p)); break;
        case 'press': op = 1; tr = p > 0 && p < 1 ? `scale(${1 - .09 * Math.sin(Math.PI * p)})` : ''; break;
        case 'tap': op = p > 0 && p < 1 ? Math.sin(Math.PI * p) : 0; tr = `scale(${.4 + .9 * p})`; break;
        case 'check':
          el.classList.toggle('on', p > 0);
          tr = p > 0 && p < 1 ? `scale(${1 + Math.sin(Math.PI * p) * .3})` : '';
          break;
        case 'fill': op = 1; el.classList.toggle('on', p > 0); tr = p > 0 && p < 1 ? `scale(${1 + Math.sin(Math.PI * p) * .35})` : ''; break;
        case 'static': break;
      }
      let dimK = 0, hlK = 0;
      for (const [a, b] of it.dim) dimK = Math.max(dimK, ramp(t, a, b));
      for (const [a, b] of it.hl) hlK = Math.max(hlK, ramp(t, a, b));
      op *= (1 - po) * (1 - .45 * dimK);
      if (hlK > 0) {
        tr += ` translateY(${-12 * hlK}px)`;
        el.style.boxShadow = `var(--shadow), 0 0 0 ${6 * hlK}px rgba(184,137,59,${hlK})`;
      } else if (it.hl.length) el.style.boxShadow = '';
      el.style.opacity = op;
      el.style.transform = tr;
    }
    let cur = 0;
    steps.forEach((s, i) => { if (t >= s.t) cur = i; });
    const st = document.getElementById('stepper');
    st.style.opacity = clamp((t - 0.6) / .5);
    st.querySelector('.lbl').innerHTML = `<b>${steps[cur].label}</b>`;
    st.querySelectorAll('.dots i').forEach((d, i) => { d.className = i === cur ? 'on' : i < cur ? 'done' : ''; });
    document.getElementById('progress').style.width = (t / END * 100) + '%';
  }

  window.render = render;
  window.addEventListener('DOMContentLoaded', () => {
    init();
    const q = new URLSearchParams(location.search);
    if (q.has('t')) render(parseFloat(q.get('t')));
    else if (q.has('play')) {
      const t0 = performance.now() - parseFloat(q.get('play') || 0) * 1000;
      const loop = () => { render((performance.now() - t0) / 1000); requestAnimationFrame(loop); };
      loop();
    } else render(0);
    window.READY = true;
  });
})();
