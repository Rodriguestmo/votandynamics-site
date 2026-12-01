/* Envio dos formularios do site via Web3Forms. Compartilhado entre PT e EN.
   Uso: <form data-w3f data-subject="..." data-from-name="..."> com campos name="...".
   A access key do Web3Forms e publica por design. */
(function () {
  'use strict';

  var ENDPOINT = 'https://api.web3forms.com/submit';
  var ACCESS_KEY = '9d41b603-69e8-4efc-b33f-daafa07d7b06';
  var FALLBACK_EMAIL = 'info@votandynamics.tech';
  var TIMEOUT_MS = 20000;

  var TEXT = {
    pt: {
      sending: 'Enviando...',
      success: 'Mensagem enviada. Respondemos em breve.',
      error: 'Não foi possível enviar agora. Tente novamente ou ',
      mailto: 'envie pelo seu cliente de e-mail',
      invalid: 'Preencha os campos obrigatórios para enviar.'
    },
    en: {
      sending: 'Sending...',
      success: 'Message sent. We will get back to you shortly.',
      error: 'We could not send your message right now. Try again or ',
      mailto: 'send it from your email client',
      invalid: 'Please fill in the required fields to send.'
    }
  };

  var lang = (document.documentElement.lang || '').toLowerCase().indexOf('pt') === 0 ? 'pt' : 'en';
  var t = TEXT[lang];

  /* Substitui {campo} pelo valor do campo do formulario e limpa separadores soltos. */
  function buildSubject(form) {
    var tpl = form.getAttribute('data-subject') || '';
    return tpl.replace(/\{(\w+)\}/g, function (_, name) {
      var el = form.elements[name];
      return el && el.value ? el.value.trim() : '';
    }).replace(/\s*[-—]\s*$/, '').trim();
  }

  function mailtoFallback(form, subject) {
    var lines = [];
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.name || el.name === 'botcheck' || el.type === 'submit' || !el.value) return;
      lines.push(el.name + ': ' + el.value.trim());
    });
    return 'mailto:' + FALLBACK_EMAIL + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(lines.join('\n'));
  }

  function show(status, kind, text, link) {
    status.className = 'form-status ' + kind;
    status.textContent = text;
    if (link) {
      var a = document.createElement('a');
      a.href = link.href;
      a.textContent = link.label;
      status.appendChild(a);
      status.appendChild(document.createTextNode('.'));
    }
  }

  function setup(form) {
    var status = form.querySelector('.form-status');
    var button = form.querySelector('button[type="submit"]');
    if (!status || !button) return;
    var idleHtml = button.innerHTML;

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (button.disabled) return;
      if (!form.checkValidity()) {
        form.reportValidity();
        show(status, 'err', t.invalid);
        return;
      }

      var subject = buildSubject(form);
      var data = new FormData(form);
      data.set('access_key', ACCESS_KEY);
      data.set('subject', subject);
      data.set('from_name', form.getAttribute('data-from-name') || 'Votan Dynamics');

      button.disabled = true;
      button.setAttribute('aria-busy', 'true');
      button.textContent = t.sending;
      show(status, '', t.sending);

      var ctrl = typeof AbortController === 'function' ? new AbortController() : null;
      var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, TIMEOUT_MS) : null;

      fetch(ENDPOINT, {
        method: 'POST',
        headers: { Accept: 'application/json' },
        body: data,
        signal: ctrl ? ctrl.signal : undefined
      })
        .then(function (res) { return res.json(); })
        .then(function (json) {
          if (!json || json.success !== true) throw new Error('rejected');
          form.reset();
          show(status, 'ok', t.success);
        })
        .catch(function () {
          show(status, 'err', t.error, { href: mailtoFallback(form, subject), label: t.mailto });
        })
        .then(function () {
          if (timer) clearTimeout(timer);
          button.disabled = false;
          button.removeAttribute('aria-busy');
          button.innerHTML = idleHtml;
        });
    });
  }

  Array.prototype.forEach.call(document.querySelectorAll('form[data-w3f]'), setup);
})();
