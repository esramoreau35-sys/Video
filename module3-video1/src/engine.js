// Moteur de timeline déterministe : render(t) place chaque élément pour l'instant t (secondes).
(function () {
  const C = window.CUES;
  const ICONS = {
    video: '<rect x="2" y="6" width="14" height="12" rx="2.5"/><path d="M16 10.5l6-3.5v10l-6-3.5z"/>',
    download: '<path d="M12 3v12M7 10l5 5 5-5M4 20h16"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    refresh: '<path d="M20 12a8 8 0 1 1-2.6-5.9"/><path d="M20 4v6h-6"/>',
    chat: '<path d="M4 5h16v11H10l-6 4z"/><path d="M8 10h8M8 13h5"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
    bulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.6 1 2.5h6c0-.9.2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    file: '<path d="M6 2h9l5 5v15H6z"/><path d="M14 2v6h6M9 13h7M9 17h5"/>',
    sparkle: '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    pencil: '<path d="M4 20l4-1 11-11-3-3L5 16z"/><path d="M14 6l3 3"/>',
    mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    needle: '<path d="M4 20L18 6"/><ellipse cx="18.5" cy="5.5" rx="1.4" ry="2.4" transform="rotate(45 18.5 5.5)"/><path d="M19 5c3 4-6 6-2 11"/>',
    knot: '<path d="M3 12c3-7 9 7 12 0s3-5 6-2"/><path d="M7 15c2 4 7 1 5-3"/>',
    machine: '<rect x="2" y="17" width="20" height="4" rx="1.5"/><path d="M18 17V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v6h3V9h11"/><path d="M5.5 13v4"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 15-5 16 0"/>',
    arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    check: '<path d="M5 12.5l4.5 4.5L19 7"/>',
    euro: '<path d="M17 6.5a7 7 0 1 0 0 11M4 10h9M4 14h9"/>',
    hand: '<path d="M8 13V5a1.5 1.5 0 0 1 3 0v6M11 10V4a1.5 1.5 0 0 1 3 0v6M14 10V5.5a1.5 1.5 0 0 1 3 0V14c0 4-2.5 7-6 7-3 0-4.5-1.5-6-4l-1.5-3a1.5 1.5 0 0 1 2.6-1.4L8 14"/>',
    eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    message: '<path d="M21 12a8 8 0 0 1-11.5 7.2L4 21l1.8-5.5A8 8 0 1 1 21 12z"/>',
    gift: '<rect x="3" y="8" width="18" height="13" rx="2"/><path d="M12 8v13M3 12h18M12 8c-2-4-6-4-6-1.5S9 8 12 8c3 0 6 .9 6-1.5S14 4 12 8"/>',
    heart: '<path d="M12 20s-8-4.6-8-10a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 5.4-8 10-8 10z"/>',
    target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    scissors: '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M8.5 7.5L20 18M8.5 16.5L20 6"/>',
  };
  const svgIcon = (n) => `<svg viewBox="0 0 24 24">${ICONS[n] || ''}</svg>`;

  // ---------- temps ----------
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
  const ramp = (t, a, b, d = .35) => clamp((t - a) / d) * (1 - clamp((t - b) / d));

  function intervals(attr) {
    if (!attr) return [];
    return attr.split(',').map((s) => s.split('~').map((x) => T(x)));
  }

  let items = [], scenes = [], sfx = [], END = 0;

  function init() {
    END = C['video.end'];
    document.querySelectorAll('i.ic[data-ic], span.ic[data-ic]').forEach((el) => { el.innerHTML = svgIcon(el.dataset.ic); });
    document.querySelectorAll('.chk').forEach((el) => { el.innerHTML = svgIcon('check'); });
    document.querySelectorAll('[data-use]').forEach((el) => {
      const tpl = document.getElementById(el.dataset.use);
      el.appendChild(tpl.content.cloneNode(true));
    });

    document.querySelectorAll('.scene').forEach((el) => {
      scenes.push({ el, tin: T(el.dataset.in), tout: T(el.dataset.out), panel: el.classList.contains('panel') });
      if (el.dataset.sfx) sfx.push({ t: T(el.dataset.in) + parseFloat(el.dataset.sfxAt || 0), type: el.dataset.sfx });
    });

    document.querySelectorAll('.scene [data-in]').forEach((el) => {
      const anim = el.dataset.anim || 'up';
      const it = {
        el, anim, tin: T(el.dataset.in), tout: T(el.dataset.out),
        dur: parseFloat(el.dataset.dur || (anim === 'draw' ? 1.2 : anim === 'pop' ? .55 : .6)),
        dim: intervals(el.dataset.dim), hl: intervals(el.dataset.hl),
      };
      if (anim === 'type') { it.full = el.textContent; it.dur = parseFloat(el.dataset.dur || it.full.length * .035); }
      if (anim === 'draw') { el.setAttribute('pathLength', '1'); el.style.strokeDasharray = '1'; }
      items.push(it);
      if (el.dataset.sfx) sfx.push({ t: it.tin + parseFloat(el.dataset.sfxAt || 0), type: el.dataset.sfx });
    });
    document.querySelectorAll('[data-keys]').forEach((el) => items.push({ el, keys: el.dataset.keys.split(',').map((k) => k.split(':').map(parseFloat)) }));
    document.querySelectorAll('[data-loop]').forEach((el) => items.push({ el, loop: el.dataset.loop, phase: parseFloat(el.dataset.phase || 0), amp: parseFloat(el.dataset.amp || 1) }));
    document.querySelectorAll('.scene [data-dim]:not([data-in]), .scene [data-hl]:not([data-in])').forEach((el) => {
      items.push({ el, anim: 'static', tin: -1, tout: null, dur: 1, dim: intervals(el.dataset.dim), hl: intervals(el.dataset.hl) });
    });
    sfx.sort((a, b) => a.t - b.t);
    window.SFX_EVENTS = sfx;
    window.VIDEO_END = END;

    // stepper
    const dots = document.querySelector('#stepper .dots');
    for (let i = 0; i < 6; i++) dots.appendChild(document.createElement('i'));
  }


  function render(t) {
    // scènes
    for (const s of scenes) {
      const vis = t >= s.tin - .001 && (s.tout == null || t < s.tout + .6);
      s.el.style.display = vis ? (s.panel ? 'flex' : 'block') : 'none';
      if (!vis) continue;
      if (s.panel) {
        const pi = easeInOut(clamp((t - s.tin) / .55)), po = easeInOut(clamp((t - s.tout) / .55));
        s.el.style.clipPath = `inset(0 ${(1 - pi) * 100}% 0 ${po * 100}%)`;
        const inner = s.el.querySelectorAll('.pin');
        inner.forEach((e, i) => {
          const p = easeOut(clamp((t - s.tin - .35 - i * .12) / .6));
          e.style.opacity = p; e.style.transform = `translateX(${(1 - p) * -60}px)`;
        });
      } else {
        const pi = easeOut(clamp((t - s.tin) / .5)), po = s.tout == null ? 0 : clamp((t - s.tout) / .5);
        s.el.style.opacity = pi * (1 - po);
      }
    }
    // éléments
    for (const it of items) {
      const el = it.el;
      if (it.keys) {
        const K = it.keys; let x = K[0][1], y = K[0][2];
        for (let i = 0; i < K.length - 1; i++) {
          if (t >= K[i][0] && t < K[i + 1][0]) { const q = easeInOut((t - K[i][0]) / (K[i + 1][0] - K[i][0])); x = K[i][1] + (K[i + 1][1] - K[i][1]) * q; y = K[i][2] + (K[i + 1][2] - K[i][2]) * q; }
          else if (t >= K[i + 1][0]) { x = K[i + 1][1]; y = K[i + 1][2]; }
        }
        el.setAttribute('transform', `translate(${x} ${y})`);
        continue;
      }
      if (it.loop) {
        const w = t + it.phase, a = it.amp;
        if (it.loop === 'bob') el.style.transform = `translateY(${Math.sin(w * 2.2) * 8 * a}px)`;
        else if (it.loop === 'float') el.style.transform = `translate(${Math.sin(w * .7) * 14 * a}px,${Math.cos(w * .9) * 12 * a}px)`;
        else if (it.loop === 'pulse') el.style.transform = `scale(${1 + Math.sin(w * 3) * .08 * a})`;
        else if (it.loop === 'spin') el.style.transform = `rotate(${(w * 40 * a) % 360}deg)`;
        else if (it.loop === 'blink') el.style.opacity = (Math.floor(w * 1.8) % 2 === 0) ? 1 : 0;
        else if (it.loop === 'needle') el.style.transform = `translateY(${(Math.sin(w * 9) * .5 + .5) * 14 * a}px)`;
        else if (it.loop === 'wiggle') el.style.transform = `rotate(${Math.sin(w * 2.5) * 6 * a}deg)`;
        continue;
      }
      const p = clamp((t - it.tin) / it.dur);
      const po = it.tout == null ? 0 : clamp((t - it.tout) / .4);
      let op = 1, tr = '';
      switch (it.anim) {
        case 'fade': op = easeOut(p); break;
        case 'up': op = easeOut(p); tr = `translateY(${(1 - easeOut(p)) * 46}px)`; break;
        case 'down': op = easeOut(p); tr = `translateY(${(1 - easeOut(p)) * -46}px)`; break;
        case 'left': op = easeOut(p); tr = `translateX(${(1 - easeOut(p)) * -90}px)`; break;
        case 'right': op = easeOut(p); tr = `translateX(${(1 - easeOut(p)) * 90}px)`; break;
        case 'pop': op = clamp(p * 3); tr = `scale(${p <= 0 ? .5 : .5 + .5 * outBack(p)})`; break;
        case 'kb': op = easeOut(clamp((t - it.tin) / .6)); tr = `scale(${1 + .08 * clamp((t - it.tin) / it.dur)})`; break;
        case 'zoom': op = easeOut(p); tr = `scale(${1.06 - .06 * easeOut(p)})`; break;
        case 'wipe': op = p > 0 ? 1 : 0; el.style.clipPath = p >= 1 ? 'none' : `inset(-80px ${(1 - easeInOut(p)) * 100}% -80px -80px)`; break;
        case 'grow': op = p > 0 ? 1 : 0; tr = `scaleX(${easeInOut(p)})`; break;
        case 'draw': op = p > 0 ? 1 : 0; el.style.strokeDashoffset = 1 - easeInOut(p); break;
        case 'type': op = p > 0 ? 1 : 0; el.textContent = it.full.slice(0, Math.round(it.full.length * p)); break;
        case 'check': {
          el.classList.toggle('on', p > 0);
          tr = p > 0 && p < 1 ? `scale(${1 + Math.sin(Math.PI * p) * .3})` : '';
          op = 1; break;
        }
        case 'static': break;
      }
      // mise en avant / atténuation
      let dimK = 0, hlK = 0;
      for (const [a, b] of it.dim) dimK = Math.max(dimK, ramp(t, a, b));
      for (const [a, b] of it.hl) hlK = Math.max(hlK, ramp(t, a, b));
      op *= (1 - po) * (1 - .6 * dimK);
      if (hlK > 0) {
        tr += ` translateY(${-14 * hlK}px) scale(${1 + .03 * hlK})`;
        el.style.boxShadow = `var(--shadow), 0 0 0 ${6 * hlK}px rgba(255,46,147,${hlK})`;
      } else if (it.hl.length) el.style.boxShadow = '';
      el.style.opacity = op;
      el.style.transform = tr;
    }
    // barre du haut
    let cur = 0;
    for (let i = 1; i <= 6; i++) if (t >= C[`s${i}.start`]) cur = i;
    const final = t >= C['final.start'];
    const st = document.getElementById('stepper');
    st.style.opacity = (t < C['s1.speech'] - .3 || final) ? 0 : 1;
    st.querySelectorAll('.dots i').forEach((d, i) => { d.className = i + 1 === cur ? 'on' : i + 1 < cur ? 'done' : ''; });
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
