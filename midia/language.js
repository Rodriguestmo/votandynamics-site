(function () {
  'use strict';

  var STORAGE_KEY = 'votan-lang';
  var DISMISSED_KEY = 'votan-lang-suggestion-dismissed';

  function readStorage(key) {
    try { return window.localStorage.getItem(key); } catch (e) { return null; }
  }

  function writeStorage(key, value) {
    try { window.localStorage.setItem(key, value); } catch (e) { /* Storage can be disabled. */ }
  }

  function currentLang() {
    return (document.documentElement.lang || '').toLowerCase().indexOf('pt') === 0 ? 'pt' : 'en';
  }

  function currentHash() { return window.location.hash || ''; }

  function withCurrentHash(url) {
    if (!url) return url;
    var hash = currentHash();
    if (!hash) return url;
    var base = url.split('#')[0];
    return base + hash;
  }

  function alternateUrl(lang) {
    var link = document.querySelector('a[data-lang-link="' + lang + '"]');
    return link ? link.getAttribute('href') : null;
  }

  function saveChoice(lang) { writeStorage(STORAGE_KEY, lang); }

  document.addEventListener('click', function (event) {
    var target = event.target;
    if (!target || !target.closest) return;
    var link = target.closest('a[data-lang-link]');
    if (!link) return;

    var lang = link.getAttribute('data-lang-link');
    if (lang === 'pt' || lang === 'en') saveChoice(lang);

    var href = link.getAttribute('href') || '';
    var base = href.split('#')[0];
    var targetUrl = withCurrentHash(base);
    if (targetUrl && targetUrl !== href) {
      event.preventDefault();
      window.location.href = targetUrl;
    }
  });

  function isPortugueseBrowser() {
    var languages = (navigator.languages && navigator.languages.length)
      ? navigator.languages
      : [navigator.language || ''];
    return languages.some(function (lang) {
      return String(lang).toLowerCase().indexOf('pt') === 0;
    });
  }

  function showEnglishSuggestion() {
    if (currentLang() !== 'pt') return;
    if (readStorage(STORAGE_KEY)) return;
    if (readStorage(DISMISSED_KEY)) return;
    if (isPortugueseBrowser()) return;

    var englishUrl = alternateUrl('en');
    if (!englishUrl) return;

    var banner = document.createElement('div');
    banner.className = 'lang-suggest';
    banner.setAttribute('role', 'region');
    banner.setAttribute('aria-label', 'English version suggestion');
    banner.setAttribute('aria-live', 'polite');

    var message = document.createElement('span');
    message.textContent = 'This page is available in English.';

    var link = document.createElement('a');
    link.href = withCurrentHash(englishUrl.split('#')[0]);
    link.setAttribute('data-lang-link', 'en');
    link.textContent = 'View in English';

    var dismiss = document.createElement('button');
    dismiss.type = 'button';
    dismiss.textContent = 'Dismiss';
    dismiss.addEventListener('click', function () {
      writeStorage(DISMISSED_KEY, '1');
      banner.remove();
    });

    banner.appendChild(message);
    banner.appendChild(link);
    banner.appendChild(dismiss);
    document.body.appendChild(banner);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', showEnglishSuggestion);
  } else {
    showEnglishSuggestion();
  }
})();
