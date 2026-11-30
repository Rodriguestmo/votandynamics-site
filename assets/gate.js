/* Marca JS ativo (os efeitos de revelacao so escondem conteudo quando ha JS) e decide se a abertura roda: 1a visita da sessao, sem prefers-reduced-motion.
   A sequencia (CSS) fica parada ate o primeiro quadro pintado de uma aba visivel: com a aba aberta em segundo plano ou a
   pagina pre-carregada (o celular pre-carrega o que se digita na barra), ela terminava escondida e o 'visto' ja ficava gravado.
   window.votanGate resolve quando o portao abre (ou na hora, sem abertura): o titulo e o HUD do hero esperam por ela. */
(function (d, w) {
  d.classList.add('js');
  var open;
  w.votanGate = new Promise(function (r) { open = r; });
  try {
    if (d.classList.contains('lang-go') || matchMedia('(prefers-reduced-motion: reduce)').matches || sessionStorage.getItem('votan-intro')) return open();
    d.classList.add('intro-on');
    var t = [];
    var end = function () {
      t.forEach(clearTimeout);
      d.classList.remove('intro-on', 'intro-run', 'intro-skip');
      open();
    };
    var run = function () {
      if (!d.classList.contains('intro-on') || d.classList.contains('intro-run')) return;
      sessionStorage.setItem('votan-intro', '1');
      d.classList.add('intro-run');
      t.push(setTimeout(open, 1050), setTimeout(end, 2000));
    };
    var go = function () {
      if (document.hidden || document.prerendering) return;
      requestAnimationFrame(function () { requestAnimationFrame(run); });
      /* rede de seguranca: se nenhum quadro sair, a camada nunca fica presa sobre o site */
      t.push(setTimeout(function () { if (!d.classList.contains('intro-run')) end(); }, 3000));
    };
    var skip = function () {
      if (!d.classList.contains('intro-on')) return;
      d.classList.add('intro-skip');
      t.push(setTimeout(end, 320));
    };
    document.addEventListener('visibilitychange', go);
    document.addEventListener('prerenderingchange', go);
    document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('#intro')) skip(); });
    document.addEventListener('keydown', skip, { once: true });
    go();
  } catch (e) { d.classList.remove('intro-on'); open(); }
})(document.documentElement, window);
