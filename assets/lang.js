/* Idioma (PT/EN), carregado na cabeca de todas as paginas, antes do portao.
   - O seletor do topo e um link comum para a pagina equivalente; aqui ele leva junto a ancora e grava a escolha.
   - A escolha fica no localStorage, com try/catch; nao ha redirect forcado.

   - Sem escolha salva: se o idioma do navegador nao bate com o da pagina, um aviso pequeno no canto oferece a troca.
     Nada de redirect forcado: buscadores e links compartilhados continuam abrindo o idioma pedido.
   Os links rel="alternate" (hreflang) da cabeca sao a fonte do endereco equivalente. */
(function (d, w) {
  var KEY = 'votan-lang', SEEN = 'votan-lang-hint';
  var cur = d.documentElement.lang === 'en' ? 'en' : 'pt';
  var other = cur === 'en' ? 'pt' : 'en';
  var store = function (s, k, v) { try { if (v === undefined) return w[s].getItem(k); w[s].setItem(k, v); } catch (e) { return null; } };
  /* endereco equivalente no mesmo host (funciona tambem em teste local) */
  var altUrl = function (l) {
    var a = d.querySelector('link[rel="alternate"][hreflang="' + (l === 'en' ? 'en' : 'pt-BR') + '"]');
    return a ? new URL(new URL(a.href).pathname, location.origin).href : null;
  };
  var saved = store('localStorage', KEY);

  var TXT = {
    en: { msg: 'This site is also available in English.', go: 'View in English', close: 'Dismiss' },
    pt: { msg: 'Este site também está disponível em português.', go: 'Ver em português', close: 'Fechar' }
  };

  var hint = function () {
    if (saved || store('sessionStorage', SEEN)) return;
    var langs = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || '']);
    var first = String(langs[0] || '').toLowerCase();
    var browserPt = first.indexOf('pt') === 0;
    if (!first || browserPt === (cur === 'pt')) return;
    var url = altUrl(other);
    if (!url) return;
    store('sessionStorage', SEEN, '1');
    var t = TXT[other];
    var box = d.createElement('aside');
    box.className = 'lang-hint';
    box.lang = other === 'en' ? 'en' : 'pt-BR';
    box.setAttribute('aria-label', other === 'en' ? 'Language' : 'Idioma');
    box.innerHTML = '<p></p><a class="lang-hint-go" hreflang="' + box.lang + '"></a><button type="button" class="lang-hint-x"><span aria-hidden="true">×</span></button>';
    box.querySelector('p').textContent = t.msg;
    var go = box.querySelector('a');
    go.href = url;
    go.innerHTML = '<span></span> <span class="arrow" aria-hidden="true">→</span>';
    go.firstChild.textContent = t.go;
    go.setAttribute('data-lang', other);
    var x = box.querySelector('button');
    x.setAttribute('aria-label', t.close);
    var hide = function () { box.classList.remove('on'); setTimeout(function () { box.remove(); }, 400); };
    x.addEventListener('click', function () { store('localStorage', KEY, cur); hide(); });
    d.body.append(box);
    /* entra depois do portao da home (e do titulo), sem disputar a abertura */
    (w.votanGate || Promise.resolve()).then(function () {
      setTimeout(function () { requestAnimationFrame(function () { box.classList.add('on'); }); }, 1400);
    });
  };

  d.addEventListener('DOMContentLoaded', function () {
    /* seletor do topo e link do aviso: grava a escolha e leva a ancora atual */
    d.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[data-lang]');
      if (!a) return;
      store('localStorage', KEY, a.getAttribute('data-lang'));
      if (location.hash && a.getAttribute('data-lang') !== cur) a.href = a.href.split('#')[0] + location.hash;
    });
    hint();
  });
})(document, window);
