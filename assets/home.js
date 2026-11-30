/* Scripts da home (PT e EN). Cada bloco fica isolado: se um falhar, os outros seguem de pe. */
const votanRoot = new URL('..', document.currentScript.src).href;
/* textos gerados pelo JS, no idioma da pagina (html lang) */
const votanT = document.documentElement.lang === 'en' ? {
  menu: 'Menu', close: 'Close',
  apps: [
    ['Border patrol', 'Persistent coverage of long, remote stretches, including under electromagnetic interference.', 'VT-01'],
    ['Counter-drone defense', 'Protection of bases, convoys and sensitive infrastructure against hostile drones.', 'VT-02'],
    ['Modular precision employment', 'Tactical vector operated from a protected position, with payload and range configurations.', 'VT-03'],
    ['Critical infrastructure', 'Autonomous patrols over power plants, ports, mines and industrial sites.', 'VT-01 · VT-02'],
    ['Search and rescue', 'Operations in valleys, ridgelines and dense forest where satellite signal degrades.', 'VT-01'],
    ['Environmental monitoring', 'Continuous surveillance of large areas against wildfires and illegal incursions.', 'VT-01'],
    ['Industrial inspection', 'Power lines, substations and dams under heavy electromagnetic interference.', 'Visual core'],
    ['Mapping and reconnaissance', 'Terrain survey and reference-map updates for GNSS-free operations.', 'Visual core']
  ],
  name: 'Name', org: 'Organization', none: 'Not provided', interest: 'Interest',
  ready: (href, mail) => `Message ready. <a href="${href}">Open it in your email client</a> or write to ${mail}.`,
  kpDetect: 'Keypoints · detecting', searching: 'Searching for matches', kp: 'Keypoints', correlating: 'Correlating', locked: 'Position estimate · locked'
} : {
  menu: 'Menu', close: 'Fechar',
  apps: [
    ['Patrulha de fronteira', 'Cobertura persistente de faixas extensas e remotas, inclusive sob interferência eletromagnética.', 'VT-01'],
    ['Defesa anti-drone', 'Proteção de bases, comboios e infraestruturas sensíveis contra vetores hostis.', 'VT-02'],
    ['Emprego modular de precisão', 'Vetor tático operado de posição protegida, com configurações de carga e alcance.', 'VT-03'],
    ['Infraestrutura crítica', 'Rondas autônomas em usinas, portos, mineradoras e plantas industriais.', 'VT-01 · VT-02'],
    ['Busca e resgate', 'Operação em vales, serras e mata fechada onde o sinal de satélite degrada.', 'VT-01'],
    ['Monitoramento ambiental', 'Vigilância contínua de grandes áreas contra focos de incêndio e incursões ilegais.', 'VT-01'],
    ['Inspeção industrial', 'Linhas de transmissão, subestações e barragens com forte interferência eletromagnética.', 'Núcleo visual'],
    ['Mapeamento e reconhecimento', 'Levantamento de terreno e atualização de mapas de referência para operação sem GNSS.', 'Núcleo visual']
  ],
  name: 'Nome', org: 'Organização', none: 'Não informada', interest: 'Interesse',
  ready: (href, mail) => `Mensagem preparada. <a href="${href}">Abrir no seu cliente de e-mail</a> ou escrever para ${mail}.`,
  kpDetect: 'Pontos-chave · detectando', searching: 'Buscando correspondências', kp: 'Pontos-chave', correlating: 'Correlacionando', locked: 'Posição estimada · travada'
};

try {
/* ---------- Navegação ---------- */
const topNav = document.getElementById('topNav');
const progress = document.getElementById('progress');
const menuBtn = document.getElementById('menuBtn');
const drawer = document.getElementById('drawer');
const autoHide = !matchMedia('(prefers-reduced-motion: reduce)').matches;
let lastY = window.scrollY;
const onScroll = () => {
  const y = window.scrollY;
  topNav.classList.toggle('scrolled', y > 24);
  const max = document.documentElement.scrollHeight - window.innerHeight;
  progress.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, Math.max(0, y / max)) : 0) + ')';
  /* esconde so depois do hero curto e com folga de 8px, para nao piscar em micro-rolagens */
  if (autoHide && Math.abs(y - lastY) > 8) {
    topNav.classList.toggle('hide', y > lastY && y > 160 && !drawer.classList.contains('open') && !topNav.contains(document.activeElement));
    lastY = y;
  }
};
window.addEventListener('scroll', onScroll, { passive: true });
topNav.addEventListener('focusin', () => topNav.classList.remove('hide'));
onScroll();
const closeDrawer = () => {
  drawer.classList.remove('open');
  menuBtn.setAttribute('aria-expanded', 'false');
  menuBtn.textContent = votanT.menu;
};
menuBtn.addEventListener('click', () => {
  const open = drawer.classList.toggle('open');
  menuBtn.setAttribute('aria-expanded', String(open));
  menuBtn.textContent = open ? votanT.close : votanT.menu;
});
drawer.querySelectorAll('a').forEach(a => a.addEventListener('click', closeDrawer));
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && drawer.classList.contains('open')) closeDrawer();
});
document.addEventListener('click', e => {
  if (drawer.classList.contains('open') && !drawer.contains(e.target) && !menuBtn.contains(e.target)) closeDrawer();
});

const navLinks = [...document.querySelectorAll('.top .links a[href^="#"]')];
const navSections = navLinks
  .map(a => document.querySelector(a.getAttribute('href')))
  .filter(Boolean);
const navObserver = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (!entry.isIntersecting) return;
    const id = '#' + entry.target.id;
    navLinks.forEach(a => a.classList.toggle('active', a.getAttribute('href') === id));
  });
}, { rootMargin: '-42% 0px -52% 0px' });
navSections.forEach(s => navObserver.observe(s));

/* ---------- Pré-seleção de interesse ---------- */
const interest = document.getElementById('fi');
document.addEventListener('click', e => {
  const link = e.target.closest('[data-interest]');
  if (!link || !interest) return;
  const wanted = link.dataset.interest.toLowerCase();
  const opt = [...interest.options].find(o => wanted.includes(o.value.split(' ')[0].toLowerCase()));
  if (opt) interest.value = opt.value;
});

/* ---------- Aplicações ---------- */
const apps = votanT.apps;
const appsEl = document.getElementById('apps');
if (appsEl) {
  appsEl.innerHTML = apps.map((a, idx) =>
    `<a class="app-row" href="#contato" data-interest="${a[2]}">
      <span class="idx">${String(idx + 1).padStart(2, '0')}</span>
      <h3>${a[0]}</h3>
      <span class="sys">${a[2]} ↗</span>
    </a>`
  ).join('');
}

/* ---------- Formulário ---------- */
document.getElementById('f').addEventListener('submit', e => {
  e.preventDefault();
  const nome = document.getElementById('fn').value.trim();
  const org = document.getElementById('fo').value.trim();
  const assunto = document.getElementById('fi').value;
  const msg = document.getElementById('fm').value.trim();
  const subject = encodeURIComponent(`[Votan] ${assunto}${org ? ' — ' + org : ''}`);
  const body = encodeURIComponent(`${votanT.name}: ${nome}\n${votanT.org}: ${org || votanT.none}\n${votanT.interest}: ${assunto}\n\n${msg}`);
  document.getElementById('ok').innerHTML =
    votanT.ready(`mailto:info@votandynamics.tech?subject=${subject}&body=${body}`, 'info@votandynamics.tech');
});


/* ---------- Números: contagem ---------- */
const numSec = document.getElementById('numeros');
const countEls = numSec.querySelectorAll('.n');
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  countEls.forEach(el => { el.textContent = '0'; });
  const countIo = new IntersectionObserver(([x]) => {
    if (!x.isIntersecting) return;
    countIo.disconnect();
    const t0 = performance.now(), dur = 1600;
    const tick = now => {
      const k = Math.min((now - t0) / dur, 1), e = 1 - Math.pow(1 - k, 3);
      countEls.forEach(el => { el.textContent = Math.round(el.dataset.to * e); });
      if (k < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }, { threshold: .4 });
  countIo.observe(numSec.querySelector('.row'));
}
} catch (e) { console.error(e); }

/* ---------- Efeitos: rolagem suave, revelacao e parallax (a abertura vive no script da cabeca) ----------
   Bloco proprio: se o script principal falhar, estes efeitos seguem de pe (e, sem JS, o conteudo ja esta visivel). */
try {
const root = document.documentElement;
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* Revelacao ao rolar: fade + leve subida; titulos e itens de grade em cascata */
document.querySelectorAll('.app-list').forEach(el => el.classList.add('reveal'));
document.querySelectorAll('.pillars, .invest-grid, .phases, .app-list, .faq').forEach(grid =>
  [...grid.children].forEach((c, i) => { c.classList.add('rise'); c.style.setProperty('--i', i); }));
const io = new IntersectionObserver(entries => entries.forEach(x => {
  if (x.isIntersecting) {
    x.target.classList.add('in');
    io.unobserve(x.target);
  }
}), { threshold: .08 });
document.querySelectorAll('.reveal').forEach(el => io.observe(el));

if (!reduce) {
  /* Parallax leve nas fotos dos cards (translate em px, sem reflow) */
  const imgs = [...document.querySelectorAll('.plat-img img')];
  let queued = false;
  const update = () => {
    queued = false;
    const vh = innerHeight;
    imgs.forEach(img => {
      const r = img.parentElement.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      const p = (r.top + r.height / 2 - vh / 2) / (vh / 2 + r.height / 2);
      img.style.setProperty('--py', (p * -14).toFixed(1) + 'px');
    });
  };
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(update); } }, { passive: true });
  addEventListener('resize', update);
  update();

  /* Linha de etapas do fluxo: desenhada pela rolagem, cada etapa acende quando a linha chega nela */
  const flow = document.querySelector('.diagram');
  if (flow) {
    const draw = flow.querySelector('.fdraw');
    const mDraw = flow.querySelector('.fm-draw');
    const mTrack = flow.querySelector('.fm-track');
    const svgSteps = [0, 1, 2].map(k => ['.fbox', '.fnum', '.fnode'].map(c => flow.querySelectorAll('svg ' + c)[k]));
    const mSteps = [...flow.querySelectorAll('.flow-m .step')];
    flow.classList.add('flow-on');
    const drawFlow = () => {
      const r = flow.getBoundingClientRect(), vh = innerHeight;
      /* 0 quando o topo do bloco entra a 85% da tela, 1 quando o fim dele passa de 45% */
      const p = Math.min(1, Math.max(0, (vh * .85 - r.top) / (r.height + vh * .4)));
      if (getComputedStyle(draw.ownerSVGElement).display !== 'none') {
        draw.setAttribute('x2', (p * 1200).toFixed(1));
        [.125, .5, .875].forEach((t, k) => svgSteps[k].forEach(el => el.classList.toggle('lit', p >= t)));
      } else {
        const len = mSteps[mSteps.length - 1].offsetTop;
        mTrack.style.bottom = mDraw.style.bottom = 'auto';
        mTrack.style.height = mDraw.style.height = len + 'px';
        mDraw.style.transform = 'scaleY(' + p.toFixed(3) + ')';
        mSteps.forEach(st => st.classList.toggle('lit', p > 0 && p * len >= st.offsetTop * .94));
      }
    };
    let fq = false;
    addEventListener('scroll', () => { if (!fq) { fq = true; requestAnimationFrame(() => { fq = false; drawFlow(); }); } }, { passive: true });
    addEventListener('resize', drawFlow);
    drawFlow();
  }

  /* Brilho dos cards segue o cursor */
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.querySelectorAll('.plat').forEach(card => card.addEventListener('pointermove', e => {
      const r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left).toFixed(0) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top).toFixed(0) + 'px');
    }));
  }

  /* Rolagem suave nos links internos: easing proprio, compensa o header fixo.
     A rolagem por roda/trackpad continua nativa (inercia do Mac intacta). */
  const nav = document.getElementById('topNav');
  const ease = t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  let raf = 0;
  const stop = () => { cancelAnimationFrame(raf); root.style.scrollBehavior = ''; };
  const glide = y => {
    stop();
    const from = scrollY, dist = y - from;
    if (Math.abs(dist) < 2) return;
    const dur = Math.min(1200, Math.max(550, Math.abs(dist) * .4));
    const t0 = performance.now();
    root.style.scrollBehavior = 'auto';
    const step = now => {
      const k = Math.min((now - t0) / dur, 1);
      scrollTo(0, from + dist * ease(k));
      if (k < 1) raf = requestAnimationFrame(step); else stop();
    };
    raf = requestAnimationFrame(step);
  };
  ['wheel', 'touchstart', 'keydown'].forEach(ev => addEventListener(ev, stop, { passive: true }));
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
    const id = a.getAttribute('href');
    const target = id.length > 1 ? document.getElementById(decodeURIComponent(id.slice(1))) : null;
    if (!target) return;
    e.preventDefault();
    const max = root.scrollHeight - innerHeight;
    glide(Math.min(max, Math.max(0, target.getBoundingClientRect().top + scrollY - (id === '#topo' ? 0 : nav.offsetHeight))));
    history.pushState(null, '', id);
  });
}
} catch (e) { console.error(e); }

/* ---------- Visao da maquina: camera x mapa embarcado ----------
   Os pontos-chave sao detectados de verdade no quadro (Shi-Tomasi simples); a pegada no mapa
   sai da mesma geometria que gera a vista da camera, entao as linhas ligam pontos correspondentes. */
try {
const vz = document.getElementById('vision');
if (vz) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const camP = vz.querySelector('.vz-cam'), mapP = vz.querySelector('.vz-map');
  const cam = camP.querySelector('canvas'), map = mapP.querySelector('canvas');
  const over = vz.querySelector('.vz-over'), lock = vz.querySelector('.vz-lock');
  const tagCam = vz.querySelector('[data-vz="cam"]'), tagMap = vz.querySelector('[data-vz="map"]');
  const NS = 'http://www.w3.org/2000/svg';
  /* imagem 1600x900: o mapa mostra a faixa central 1200x900 (norte para cima);
     a camera ve uma pegada de 500x375 px da mesma imagem, girada conforme o rumo (graus) */
  const MX0 = 200, MW = 1200, FW = 500;
  const poses = [[600, 350, -16], [800, 470, 9], [990, 360, -22], [840, 600, 14], [580, 560, -6]];
  const kps = [], visited = [0];
  let pose = 0, img = null, timers = [], running = false, paused = false;

  const el = (tag, attrs) => { const n = document.createElementNS(NS, tag); for (const k in attrs) n.setAttribute(k, attrs[k]); return n; };
  const fit = c => {
    const r = c.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2);
    c.width = Math.round(r.width * d); c.height = Math.round(r.height * d);
    return [r.width, r.height, d];
  };
  const camToImg = (u, v, W, H, p) => {
    const s = FW / W, a = p[2] * Math.PI / 180, x = (u - W / 2) * s, y = (v - H / 2) * s;
    return [p[0] + x * Math.cos(a) - y * Math.sin(a), p[1] + x * Math.sin(a) + y * Math.cos(a)];
  };
  const drawMap = () => {
    const [W, , d] = fit(map), k = d * W / MW;
    map.getContext('2d').setTransform(k, 0, 0, k, -MX0 * k, 0);
    map.getContext('2d').drawImage(img, 0, 0);
  };
  const drawCam = p => {
    const [W, H, d] = fit(cam), g = cam.getContext('2d'), k = W / FW;
    g.setTransform(d, 0, 0, d, 0, 0);
    g.translate(W / 2, H / 2); g.scale(k, k); g.rotate(-p[2] * Math.PI / 180); g.translate(-p[0], -p[1]);
    g.drawImage(img, 0, 0);
  };
  const detect = () => {
    const w = 160, h = 120, o = document.createElement('canvas');
    o.width = w; o.height = h;
    const g = o.getContext('2d', { willReadFrequently: true });
    g.drawImage(cam, 0, 0, w, h);
    let px;
    try { px = g.getImageData(0, 0, w, h).data; } catch (e) {
      /* canvas bloqueado (ex.: aberto via file://): grade pseudoaleatoria */
      return Array.from({ length: 22 }, (_, i) => [.12 + ((i * 37) % 76) / 100, .2 + ((i * 53) % 60) / 100]);
    }
    const L = new Float32Array(w * h), S = new Float32Array(w * h);
    for (let i = 0; i < w * h; i++) L[i] = px[i * 4] * .3 + px[i * 4 + 1] * .59 + px[i * 4 + 2] * .11;
    for (let y = 2; y < h - 2; y++) for (let x = 2; x < w - 2; x++) {
      let xx = 0, yy = 0, xy = 0;
      for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
        const q = (y + j) * w + x + i, gx = L[q + 1] - L[q - 1], gy = L[q + w] - L[q - w];
        xx += gx * gx; yy += gy * gy; xy += gx * gy;
      }
      S[y * w + x] = (xx + yy) / 2 - Math.sqrt(((xx - yy) / 2) ** 2 + xy * xy);
    }
    /* fora das faixas dos rotulos (topo/base), ate 2 pontos por celula de uma grade 5x3
       (espalha pelo quadro em vez de concentrar na mata) e espacamento minimo entre pontos */
    const cand = [];
    for (let y = 18; y < h - 20; y++) for (let x = 8; x < w - 8; x++) if (S[y * w + x] > 0) cand.push([S[y * w + x], x, y]);
    cand.sort((a, b) => b[0] - a[0]);
    const pts = [], cell = {};
    for (const [, x, y] of cand) {
      const c = Math.min(4, Math.floor((x - 8) / 28.8)) + 5 * Math.min(2, Math.floor((y - 18) / 27.3));
      if ((cell[c] || 0) >= 2 || !pts.every(p => (p[0] - x) ** 2 + (p[1] - y) ** 2 > 120)) continue;
      cell[c] = (cell[c] || 0) + 1;
      pts.push([x, y]);
      if (pts.length >= 26) break;
    }
    /* aparecem em varredura, da esquerda para a direita */
    return pts.sort((p, q) => p[0] - q[0]).map(([x, y]) => [x / w, y / h]);
  };

  const build = () => {
    const vr = vz.getBoundingClientRect(), cr = cam.getBoundingClientRect(), mr = map.getBoundingClientRect();
    const cx = cr.left - vr.left, cy = cr.top - vr.top, mx = mr.left - vr.left, my = mr.top - vr.top;
    const toMap = (u, v, p = poses[pose]) => {
      const [X, Y] = camToImg(u, v, cr.width, cr.height, p), k = mr.width / MW;
      return [mx + (X - MX0) * k, my + Y * k];
    };
    over.setAttribute('viewBox', `0 0 ${vr.width.toFixed(1)} ${vr.height.toFixed(1)}`);
    over.textContent = '';
    const gTrail = el('g', {}), gMain = el('g', {});
    /* rastro das posicoes anteriores no mapa */
    const trail = visited.map(i => toMap(cr.width / 2, cr.height / 2, poses[i]));
    if (trail.length > 1) gTrail.append(el('polyline', { class: 'vz-trail', points: trail.map(t => t.map(n => n.toFixed(1)).join(',')).join(' ') }));
    trail.slice(0, -1).forEach(([a, b]) => gTrail.append(el('circle', { class: 'vz-tr', cx: a, cy: b, r: 2 })));
    kps[pose].forEach(([nu, nv], i) => {
      const u = nu * cr.width, v = nv * cr.height, X = cx + u, Y = cy + v;
      gMain.append(el('rect', { class: 'vz-kp', x: (X - 3).toFixed(1), y: (Y - 3).toFixed(1), width: 6, height: 6, style: `--d:${(.2 + i * .045).toFixed(2)}s` }));
      if (i % 2) return;
      const [M, N] = toMap(u, v), d = 1.3 + i * .055;
      gMain.append(el('line', { class: 'vz-ln', x1: X.toFixed(1), y1: Y.toFixed(1), x2: M.toFixed(1), y2: N.toFixed(1), style: `--len:${Math.hypot(M - X, N - Y).toFixed(1)};--d:${d.toFixed(2)}s` }));
      gMain.append(el('circle', { class: 'vz-mp', cx: M.toFixed(1), cy: N.toFixed(1), r: 2.2, style: `--d:${(d + .55).toFixed(2)}s` }));
    });
    const fp = [[0, 0], [cr.width, 0], [cr.width, cr.height], [0, cr.height]].map(([u, v]) => toMap(u, v));
    gMain.append(el('polygon', { class: 'vz-fp', points: fp.map(t => t.map(n => n.toFixed(1)).join(',')).join(' ') }));
    const [RX, RY] = toMap(cr.width / 2, cr.height / 2), r = 15, b = 6;
    gMain.append(el('path', { class: 'vz-rt', d: `M${RX - r} ${RY - r + b}V${RY - r}H${RX - r + b}M${RX + r - b} ${RY - r}H${RX + r}V${RY - r + b}M${RX + r} ${RY + r - b}V${RY + r}H${RX + r - b}M${RX - r + b} ${RY + r}H${RX - r}V${RY + r - b}M${RX - 5} ${RY}H${RX + 5}M${RX} ${RY - 5}V${RY + 5}` }));
    over.append(gTrail, gMain);
    /* rotulo ao lado da mira, sem sair do painel */
    lock.style.left = '0px'; lock.style.top = '0px';
    const lw = lock.offsetWidth, lh = lock.offsetHeight;
    let lx = RX - mx + r + 10;
    if (lx + lw > mr.width - 8) lx = RX - mx - r - 10 - lw;
    const ly = Math.min(Math.max(RY - my - r - 6, 36), mr.height - lh - 40);
    lock.style.left = lx.toFixed(0) + 'px'; lock.style.top = ly.toFixed(0) + 'px';
  };

  const status = (cam, map, hot) => {
    tagCam.textContent = cam; tagMap.textContent = map;
    tagCam.classList.toggle('hot', hot === 'cam'); tagMap.classList.toggle('hot', hot === 'map');
  };
  const later = (fn, ms) => timers.push(setTimeout(fn, ms));
  const next = () => {
    over.classList.add('out'); vz.classList.add('out'); camP.classList.add('swap');
    later(() => {
      pose = (pose + 1) % poses.length;
      visited.push(pose); if (visited.length > 4) visited.shift();
      drawCam(poses[pose]);
      if (!kps[pose]) kps[pose] = detect();
      camP.classList.remove('swap');
      cycle();
    }, 550);
  };
  const cycle = () => {
    timers.forEach(clearTimeout); timers = [];
    vz.classList.remove('vz-anim', 'out'); over.classList.remove('out');
    build();
    void vz.offsetWidth; /* reinicia as animacoes CSS do rotulo */
    vz.classList.add('vz-anim');
    status(votanT.kpDetect, votanT.searching, 'cam');
    later(() => status(votanT.kp, votanT.correlating), 1400);
    later(() => status(votanT.kp, votanT.locked, 'map'), 4200);
    later(() => { if (running) next(); else paused = true; }, 8200);
  };
  const settle = () => { vz.classList.remove('vz-anim', 'out'); over.classList.remove('out'); build(); status(votanT.kp, votanT.locked, 'map'); };

  const start = () => {
    drawMap(); drawCam(poses[pose]); kps[pose] = detect();
    if (reduce) return settle();
    cycle();
  };
  const near = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) return;
    near.disconnect();
    img = new Image();
    img.decoding = 'async';
    img.onload = start;
    img.src = votanRoot + 'midia/visao-voo.webp';
  }, { rootMargin: '300px 0px' });
  near.observe(vz);
  if (!reduce) new IntersectionObserver(([e]) => {
    running = e.isIntersecting;
    if (running && paused) { paused = false; next(); }
  }, { threshold: .2 }).observe(vz);
  let rz = 0, lastW = innerWidth;
  addEventListener('resize', () => {
    if (!img || !img.complete || innerWidth === lastW) return;
    clearTimeout(rz);
    rz = setTimeout(() => { lastW = innerWidth; drawMap(); drawCam(poses[pose]); settle(); }, 150);
  });
}
} catch (e) { console.error(e); }

/* ---------- Hero: video do voo real + HUD ----------
   O loop (13 s) sai do trecho 48,2-62,7 s do voo de 11/10/2026: 0-11,5 s = fonte 49,7-61,2 s e os
   ultimos 1,5 s fundem 61,2-62,7 s com 48,2-49,7 s (por isso nao ha pulo). Altura relativa e
   velocidades vem da telemetria DJI gravada no video (1 Hz); o rumo (160 graus) e o curso medio
   no solo pelo GPS do mesmo trecho. Coordenadas nao sao mostradas. */
try {
const hero = document.getElementById('topo');
const hud = document.getElementById('hud');
const video = document.getElementById('heroVideo');
if (hero && hud && video) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const NS = 'http://www.w3.org/2000/svg';
  const el = (tag, a) => { const n = document.createElementNS(NS, tag); for (const k in a) n.setAttribute(k, a[k]); return n; };

  /* telemetria por segundo da fonte (48..63): altura relativa (m), vel. horizontal (m/s); vel. vertical foi 0,0 */
  const T0 = 48, H = [375.5, 375.5, 375.4, 375.3, 375.3, 375.3, 375.3, 375.2, 375.2, 375.1, 375.2, 375.2, 375.3, 375.3, 375.3, 375.2];
  const HS = [9.48, 9.72, 9.77, 9.86, 9.95, 9.9, 9.99, 9.92, 9.97, 9.94, 10.0, 9.96, 10.02, 9.99, 9.99, 9.9];
  const at = (arr, s) => { const x = Math.min(arr.length - 1.001, Math.max(0, s - T0 - .5)); const i = Math.floor(x); return arr[i] + (arr[i + 1] - arr[i]) * (x - i); };
  const sample = (arr, t) => {
    const a = at(arr, 49.7 + Math.min(t, 13));
    if (t < 11.5) return a;
    const w = (t - 11.5) / 1.5;
    return a * (1 - w) + at(arr, 48.2 + t - 11.5) * w;
  };

  /* regua de rumo: 135-185 graus, centro 160 */
  const ruler = hud.querySelector('.hud-ruler');
  for (let d = 135; d <= 185; d += 5) {
    const x = 200 + (d - 160) * 7.6, big = d % 10 === 0;
    ruler.append(el('line', { x1: x, x2: x, y1: big ? 16 : 20, y2: 26 }));
    if (big) { const t = el('text', { x, y: 11, 'text-anchor': 'middle' }); t.textContent = String(d).padStart(3, '0'); ruler.append(t); }
  }
  ruler.append(el('path', { d: 'M10 26 H390' }), el('path', { class: 'caret', d: 'M200 29 l-4 -5 h8 z' }));

  /* escada de altitude: 1 risco por metro, rotulo a cada 5 m; 20 px por metro, centro = 375 m */
  const lad = hud.querySelector('.hud-alt .lad');
  const g = el('g', {});
  for (let m = 360; m <= 390; m++) {
    const y = 150 - (m - 375) * 20, big = m % 5 === 0;
    g.append(el('line', { x1: 0, x2: big ? 20 : 10, y1: y, y2: y }));
    if (big) { const t = el('text', { x: 27, y: y + 3 }); t.textContent = m; g.append(t); }
  }
  lad.append(g);

  const out = {};
  hud.querySelectorAll('[data-hud]').forEach(n => { out[n.dataset.hud] = n; });
  const last = {};
  const put = (k, v) => { if (out[k] && last[k] !== v) { out[k].textContent = v; last[k] = v; } };
  const paint = t => {
    const h = sample(H, t), hs = sample(HS, t);
    const hTxt = h.toFixed(1), sTxt = hs.toFixed(1);
    put('alt', hTxt); put('alt2', hTxt); put('alt3', hTxt); put('hs', sTxt); put('hs2', sTxt);
    g.setAttribute('transform', 'translate(0 ' + ((h - 375) * 20).toFixed(2) + ')');
  };
  paint(0);

  /* a faixa de rodape do hero muda de altura (2 linhas no celular): o HUD se apoia nela */
  const foot = hero.querySelector('.hero-foot');
  const fit = () => hud.style.setProperty('--foot', foot.offsetHeight + 'px');
  fit();
  addEventListener('resize', fit, { passive: true });

  /* pontos-chave e trava: so nas faixas laterais (o centro e do texto); derivam com o terreno,
     ~0,6% da largura e ~2,2% da altura por segundo (fluxo medido no proprio video) */
  const pts = hud.querySelector('.hud-pts'), lock = hud.querySelector('.hud-lock');
  const live = [];
  let lockAt = null, lockT = 0;
  const box = () => hud.getBoundingClientRect();
  /* nada do HUD pousa sobre texto: areas proibidas = titulo, subtitulo, botoes, kicker,
     os rotulos do proprio HUD (GNSS/nav visual, regua, telemetria, leitura de altitude) e a faixa de rodape; ocultos (display:none) nao contam */
  const keepOut = [...hero.querySelectorAll('.hero-kicker, .hero h1, .hero-sub, .hero-cta > *, .hud-stat > *, .hud-hdg, .hud-tel, .hud-alt-rd, .hero-foot')];
  const clear = (x, y, dx, dy, pad) => {
    const b = box();
    return keepOut.every(e => {
      const r = e.getBoundingClientRect();
      if (!r.width || !r.height) return true;
      const L = r.left - b.left - pad, T = r.top - b.top - pad;
      return Math.max(x, x + dx) < L || Math.min(x, x + dx) > L + r.width + 2 * pad || Math.max(y, y + dy) < T || Math.min(y, y + dy) > T + r.height + 2 * pad;
    });
  };
  const spawn = now => {
    const b = box(), life = 1400 + Math.random() * 1300;
    let x, y, ok = false;
    for (let k = 0; k < 8 && !ok; k++) {
      const side = Math.random() < .5;
      x = (side ? .05 + Math.random() * .16 : .79 + Math.random() * .16) * b.width;
      y = (.24 + Math.random() * .5) * b.height;
      /* confere o caminho todo da deriva durante a vida do ponto */
      ok = clear(x, y, .006 * b.width * life / 1000, .022 * b.height * life / 1000, 10);
    }
    if (!ok) return;
    const k = el('rect', { class: 'kp', width: 7, height: 7, x: -3.5, y: -3.5, opacity: 0 });
    pts.append(k);
    live.push({ k, x, y, born: now, life });
  };
  const placeLock = now => {
    const b = box();
    for (let k = 0; k < 8; k++) {
      lockAt = { x: (.77 + Math.random() * .07) * b.width, y: (.58 + Math.random() * .13) * b.height };
      if (clear(lockAt.x - 40, lockAt.y - 40, 80 + .006 * b.width * 3.6 + 90, 80 + .022 * b.height * 3.6, 6)) break;
    }
    lockT = now;
    lock.classList.remove('lock');
    lock.style.opacity = 1;
  };
  let prev = 0, nextSpawn = 0, lines = [];
  const frame = now => {
    const dt = prev ? Math.min(.1, (now - prev) / 1000) : 0;
    prev = now;
    const b = box();
    const vx = .006 * b.width * dt, vy = .022 * b.height * dt;
    paint(video.currentTime || 0);
    if (now > nextSpawn && live.length < (b.width < 720 ? 5 : 11)) { spawn(now); nextSpawn = now + 140 + Math.random() * 260; }
    for (let i = live.length - 1; i >= 0; i--) {
      const p = live[i], age = now - p.born;
      p.x += vx; p.y += vy;
      p.k.setAttribute('transform', 'translate(' + p.x.toFixed(1) + ' ' + p.y.toFixed(1) + ')');
      p.k.setAttribute('opacity', age < 250 ? '.9' : age > p.life ? '0' : '.75');
      if (age > p.life + 500) { p.k.remove(); live.splice(i, 1); }
    }
    /* a mira (e suas linhas) so existe onde o CSS a mostra: nao no celular nem deitado */
    if (lock.offsetWidth) {
      if (!lockAt || now - lockT > 3600) placeLock(now);
      lockAt.x += vx; lockAt.y += vy;
      lock.style.transform = 'translate(' + lockAt.x.toFixed(1) + 'px,' + lockAt.y.toFixed(1) + 'px)';
      const locked = now - lockT > 900;
      if (locked && !lock.classList.contains('lock')) {
        lock.classList.add('lock');
        /* linhas de correspondencia: dos pontos vivos da mesma faixa ate a mira travada */
        lines = live.filter(p => p.x > b.width * .6 && Math.hypot(p.x - lockAt.x, p.y - lockAt.y) < 340).slice(0, 4).map(p => {
          const l = el('line', { class: 'ln', x1: p.x, y1: p.y, x2: lockAt.x, y2: lockAt.y, opacity: 1 });
          pts.prepend(l);
          return { l, p };
        });
      }
      lines.forEach(o => { o.l.setAttribute('x1', o.p.x); o.l.setAttribute('y1', o.p.y); o.l.setAttribute('x2', lockAt.x); o.l.setAttribute('y2', lockAt.y); });
      if (now - lockT > 2900) { lock.style.opacity = 0; lines.forEach(o => o.l.setAttribute('opacity', 0)); }
      if (now - lockT > 3500) { lines.forEach(o => o.l.remove()); lines = []; }
    }
    if (running) raf = requestAnimationFrame(frame);
  };

  let running = false, raf = 0, visible = true;
  const start = () => {
    if (running || reduce || !visible || document.hidden) return;
    running = true; prev = 0;
    video.play().catch(() => {});
    raf = requestAnimationFrame(frame);
  };
  const stop = () => { running = false; cancelAnimationFrame(raf); video.pause(); };

  if (reduce) {
    /* quadro parado: poster, numeros do primeiro instante e a mira ja travada, sem movimento */
    const b = box();
    if (b.width >= 720) {
      lock.classList.add('lock');
      lock.style.transform = 'translate(' + (b.width * .84).toFixed(0) + 'px,' + (b.height * .62).toFixed(0) + 'px)';
    }
    hud.classList.add('on');
  } else {
    lock.style.opacity = 0;
    video.preload = 'auto';
    votanGate.then(() => hud.classList.add('on'));
    new IntersectionObserver(es => { visible = es[0].isIntersecting; visible ? start() : stop(); }).observe(hero);
    document.addEventListener('visibilitychange', () => document.hidden ? stop() : start());
    start();
  }
}
} catch (e) { console.error(e); }

/* Titulos grandes: palavra por palavra sob mascara, uma vez ao entrar na tela */
try {
if (!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {
  const wrap = (node, words) => [...node.childNodes].forEach(n => {
    if (n.nodeType === 1) return wrap(n, words);
    if (n.nodeType !== 3) return;
    const frag = document.createDocumentFragment();
    /* so espaco comum separa palavras: &nbsp; continua colando */
    n.textContent.split(/([ \t\n\r]+)/).forEach(t => {
      if (!t) return;
      if (!t.trim()) return frag.append(t);
      const w = document.createElement('span');
      const i = document.createElement('span');
      w.className = 'w';
      i.textContent = t;
      w.append(i);
      words.push(i);
      frag.append(w);
    });
    n.replaceWith(frag);
  });
  /* na 1a visita da home o titulo do hero espera o portao abrir */
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    io.unobserve(e.target);
    (e.target.tagName === 'H1' ? votanGate : Promise.resolve()).then(() => e.target.classList.add('on'));
  }), { threshold: .2 });
  document.querySelectorAll('h1, h2').forEach(h => {
    const label = h.textContent.replace(/\s+/g, ' ').trim();
    const words = [];
    wrap(h, words);
    h.setAttribute('aria-label', label);
    h.querySelectorAll('.w').forEach(w => w.setAttribute('aria-hidden', 'true'));
    const base = h.tagName === 'H1' ? 120 : 60;
    words.forEach((s, k) => { s.style.transitionDelay = base + Math.min(k, 14) * 65 + 'ms'; });
    h.classList.add('split');
    io.observe(h);
  });
}
} catch (e) { console.error(e); }
