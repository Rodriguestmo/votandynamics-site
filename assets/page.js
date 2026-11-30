/* Scripts das paginas internas (VT e privacidade, PT e EN). */
const votanMenu = document.documentElement.lang === 'en' ? ['Menu', 'Close'] : ['Menu', 'Fechar'];
try {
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
  menuBtn.textContent = votanMenu[0];
};
menuBtn.addEventListener('click', () => {
  const open = drawer.classList.toggle('open');
  menuBtn.setAttribute('aria-expanded', String(open));
  menuBtn.textContent = open ? votanMenu[1] : votanMenu[0];
});
drawer.querySelectorAll('a').forEach(a => a.addEventListener('click', closeDrawer));
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && drawer.classList.contains('open')) closeDrawer();
});
document.addEventListener('click', e => {
  if (drawer.classList.contains('open') && !drawer.contains(e.target) && !menuBtn.contains(e.target)) closeDrawer();
});
const io = new IntersectionObserver(es => es.forEach(x => {
  if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); }
}), { threshold: .08 });
document.querySelectorAll('.reveal').forEach(el => io.observe(el));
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
  const intro = document.documentElement.classList.contains('intro-on') ? 1150 : 0;
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('on');
    io.unobserve(e.target);
  }), { threshold: .2 });
  document.querySelectorAll('h1, h2').forEach(h => {
    const label = h.textContent.replace(/\s+/g, ' ').trim();
    const words = [];
    wrap(h, words);
    h.setAttribute('aria-label', label);
    h.querySelectorAll('.w').forEach(w => w.setAttribute('aria-hidden', 'true'));
    const base = h.tagName === 'H1' ? intro + 120 : 60;
    words.forEach((s, k) => { s.style.transitionDelay = base + Math.min(k, 14) * 65 + 'ms'; });
    h.classList.add('split');
    io.observe(h);
  });
}
} catch (e) { console.error(e); }
