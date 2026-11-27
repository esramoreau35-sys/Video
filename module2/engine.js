// Moteur de timeline déterministe (module 2) : render(t) place chaque élément pour l'instant t (secondes).
// Tous les instants sont écrits en secondes directement dans index.html (data-in / data-out).
(function () {
  const ICONS = {
    video: '<rect x="2" y="6" width="14" height="12" rx="2.5"/><path d="M16 10.5l6-3.5v10l-6-3.5z"/>',
    file: '<path d="M6 2h9l5 5v15H6z"/><path d="M14 2v6h6M9 13h7M9 17h5"/>',
    pencil: '<path d="M4 20l4-1 11-11-3-3L5 16z"/><path d="M14 6l3 3"/>',
    needle: '<path d="M4 20L18 6"/><ellipse cx="18.5" cy="5.5" rx="1.4" ry="2.4" transform="rotate(45 18.5 5.5)"/><path d="M19 5c3 4-6 6-2 11"/>',
    machine: '<rect x="2" y="17" width="20" height="4" rx="1.5"/><path d="M18 17V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v6h3V9h11"/><path d="M5.5 13v4"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 15-5 16 0"/>',
    users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-4.5 12.2-4.5 13 0"/><circle cx="17" cy="9" r="2.8"/><path d="M16 14.2c3.2-.3 5.3 1.4 5.8 4.8"/>',
    target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    alert: '<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5v.2"/>',
    arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    check: '<path d="M5 12.5l4.5 4.5L19 7"/>',
    gift: '<rect x="3" y="8" width="18" height="13" rx="2"/><path d="M12 8v13M3 12h18M12 8c-2-4-6-4-6-1.5S9 8 12 8c3 0 6 .9 6-1.5S14 4 12 8"/>',
    sparkle: '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    refresh: '<path d="M20 12a8 8 0 1 1-2.6-5.9"/><path d="M20 4v6h-6"/>',
    scissors: '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M8.5 7.5L20 18M8.5 16.5L20 6"/>',
    hand: '<path d="M8 13V5a1.5 1.5 0 0 1 3 0v6M11 10V4a1.5 1.5 0 0 1 3 0v6M14 10V5.5a1.5 1.5 0 0 1 3 0V14c0 4-2.5 7-6 7-3 0-4.5-1.5-6-4l-1.5-3a1.5 1.5 0 0 1 2.6-1.4L8 14"/>',
    heart: '<path d="M12 20s-8-4.6-8-10a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 5.4-8 10-8 10z"/>',
    spool: '<rect x="7" y="3" width="10" height="3" rx="1"/><rect x="7" y="18" width="10" height="3" rx="1"/><path d="M8.5 6v12M15.5 6v12M8.5 9h7M8.5 12h7M8.5 15h7"/>',
    layers: '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
  };
  const svgIcon = (n) => `<svg viewBox="0 0 24 24">${ICONS[n] || ''}</svg>`;

  const T = (s) => (s == null || s === '' ? null : parseFloat(s));
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const easeOut = (p) => 1 - Math.pow(1 - p, 3);
  const easeInOut = (p) => (p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
  const outBack = (p) => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };

  let items = [], scenes = [], sfx = [], END = 0;

  function init() {
    END = parseFloat(document.body.dataset.end);
    document.querySelectorAll('[data-ic]').forEach((el) => { el.innerHTML = svgIcon(el.dataset.ic); });
    document.querySelectorAll('.chk').forEach((el) => { el.innerHTML = svgIcon('check'); });

    document.querySelectorAll('.scene').forEach((el) => {
      scenes.push({ el, tin: T(el.dataset.in), tout: T(el.dataset.out) });
    });
    document.querySelectorAll('.scene [data-in]').forEach((el, idx) => {
      const anim = el.dataset.anim || 'up';
      const it = {
        el, anim, idx, tin: T(el.dataset.in), tout: T(el.dataset.out),
        dur: parseFloat(el.dataset.dur || (anim === 'draw' ? 1.2 : anim === 'pop' ? .55 : anim === 'slide' ? 1.1 : anim === 'flip' ? 1.3 : .8)),
        dx: parseFloat(el.dataset.dx || 0), dy: parseFloat(el.dataset.dy || 0), z: el.dataset.z,
      };
      if (anim === 'type') { it.full = el.textContent; it.dur = parseFloat(el.dataset.dur || it.full.length * .05); }
      if (anim === 'draw') { el.setAttribute('pathLength', '1'); el.style.strokeDasharray = '1'; }
      items.push(it);
      if (el.dataset.sfx) sfx.push({ t: +(it.tin + parseFloat(el.dataset.sfxAt || 0)).toFixed(3), type: el.dataset.sfx });
    });
    document.querySelectorAll('[data-loop]').forEach((el) => items.push({ el, loop: el.dataset.loop, phase: parseFloat(el.dataset.phase || 0), amp: parseFloat(el.dataset.amp || 1) }));
    sfx.sort((a, b) => a.t - b.t);
    window.SFX_EVENTS = sfx;
    window.VIDEO_END = END;
  }

  function render(t) {
    for (const s of scenes) {
      const vis = t >= s.tin - .001 && (s.tout == null || t < s.tout + .6);
      s.el.style.display = vis ? 'block' : 'none';
      if (!vis) continue;
      const pi = s.tin <= 0 ? 1 : easeOut(clamp((t - s.tin) / .6));
      const po = s.tout == null ? 0 : clamp((t - s.tout) / .6);
      s.el.style.opacity = pi * (1 - po);
    }
    for (const it of items) {
      const el = it.el;
      if (it.loop) {
        const w = t + it.phase, a = it.amp;
        if (it.loop === 'bob') el.style.transform = `translateY(${Math.sin(w * 1.8) * 7 * a}px)`;
        else if (it.loop === 'float') el.style.transform = `translate(${Math.sin(w * .6) * 10 * a}px,${Math.cos(w * .8) * 9 * a}px)`;
        else if (it.loop === 'spin') el.style.transform = `rotate(${(w * 72 * a) % 360}deg)`;
        else if (it.loop === 'blink') el.style.opacity = (Math.floor(w * 1.6) % 2 === 0) ? 1 : .25;
        else if (it.loop === 'wiggle') el.style.transform = `rotate(${Math.sin(w * 2.2) * 5 * a}deg)`;
        else if (it.loop === 'needle') el.style.transform = `translateY(${(Math.sin(w * 7) * .5 + .5) * 10 * a}px)`;
        continue;
      }
      const p = clamp((t - it.tin) / it.dur);
      const po = it.tout == null ? 0 : clamp((t - it.tout) / .5);
      let op = 1, tr = '';
      switch (it.anim) {
        case 'fade': op = easeOut(p); break;
        case 'up': op = easeOut(p); tr = `translateY(${(1 - easeOut(p)) * 34}px)`; break;
        case 'left': op = easeOut(p); tr = `translateX(${(1 - easeOut(p)) * -70}px)`; break;
        case 'right': op = easeOut(p); tr = `translateX(${(1 - easeOut(p)) * 70}px)`; break;
        case 'pop': op = clamp(p * 3); tr = `scale(${p <= 0 ? .6 : .6 + .4 * outBack(p)})`; break;
        case 'zoom': op = easeOut(p); tr = `scale(${1.05 - .05 * easeOut(p)})`; break;
        case 'slide': { const e = easeInOut(p); op = clamp(p * 4); tr = `translate(${(1 - e) * it.dx}px,${(1 - e) * it.dy}px)`; break; }
        case 'wipe': op = p > 0 ? 1 : 0; el.style.clipPath = p >= 1 ? 'none' : `inset(-40px ${(1 - easeInOut(p)) * 100}% -40px -40px)`; break;
        case 'grow': op = p > 0 ? 1 : 0; tr = `scaleX(${easeInOut(p)})`; break;
        case 'draw': op = p > 0 ? 1 : 0; el.style.strokeDashoffset = 1 - easeInOut(p); break;
        case 'type': op = p > 0 ? 1 : 0; el.textContent = it.full.slice(0, Math.round(it.full.length * p)); break;
        case 'flip': {
          tr = `perspective(2200px) rotateY(${-180 * easeInOut(p)}deg)`;
          el.style.zIndex = p > 0 ? 20 + Math.round(it.tin) : (it.z || 1);
          break;
        }
        case 'pencil': {
          // le crayon glisse en écrivant puis s'efface
          op = p > 0 && p < 1 ? 1 : (p >= 1 ? clamp(1 - (t - it.tin - it.dur) / .4) : 0);
          tr = `translate(${it.dx * easeInOut(p)}px,${Math.sin(p * 34) * 9 + it.dy * p}px)`;
          break;
        }
        case 'check': {
          el.classList.toggle('on', p > 0);
          tr = p > 0 && p < 1 ? `scale(${1 + Math.sin(Math.PI * p) * .22})` : '';
          break;
        }
      }
      op *= (1 - po);
      el.style.opacity = op;
      if (it.anim !== 'draw') el.style.transform = tr;
    }
  }

  window.render = render;
  window.addEventListener('DOMContentLoaded', () => {
    init();
    const q = new URLSearchParams(location.search);
    if (q.has('t')) render(parseFloat(q.get('t')));
    else if (q.has('play')) {
      const t0 = performance.now() - parseFloat(q.get('play') || 0) * 1000;
      const loop = () => { render(Math.min(END, (performance.now() - t0) / 1000)); requestAnimationFrame(loop); };
      loop();
    } else render(0);
    window.READY = true;
  });
})();
