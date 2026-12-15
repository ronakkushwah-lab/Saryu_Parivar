(function () {
  var STORAGE_KEY = 'sp_lang';

  function getLang() {
    try {
      var saved = localStorage.getItem(STORAGE_KEY);
      return saved === 'hi' ? 'hi' : 'en';
    } catch (e) {
      return 'en';
    }
  }

  function setGoogTransCookie(val) {
    document.cookie = 'googtrans=' + val + '; path=/';
    if (location.hostname && location.hostname.indexOf('.') !== -1) {
      document.cookie = 'googtrans=' + val + '; domain=.' + location.hostname + '; path=/';
    }
  }

  function updateToggleUI(lang) {
    document.documentElement.lang = lang;
    document.querySelectorAll('[data-lang-toggle]').forEach(function (btn) {
      var enSpan = btn.querySelector('[data-lang-opt="en"]');
      var hiSpan = btn.querySelector('[data-lang-opt="hi"]');
      if (enSpan && hiSpan) {
        if (lang === 'hi') {
          hiSpan.style.background = '#EA6A1A';
          hiSpan.style.color = '#ffffff';
          enSpan.style.background = 'transparent';
          enSpan.style.color = '#475569';
        } else {
          enSpan.style.background = '#EA6A1A';
          enSpan.style.color = '#ffffff';
          hiSpan.style.background = 'transparent';
          hiSpan.style.color = '#475569';
        }
      }
    });
  }

  function injectStyles() {
    if (document.getElementById('sp-gt-styles')) return;
    var style = document.createElement('style');
    style.id = 'sp-gt-styles';
    style.textContent = [
      '.goog-te-banner-frame.skiptranslate, iframe.skiptranslate, #google_translate_element, .goog-te-gadget, #goog-gt-tt, .goog-te-balloon-frame, .VIpgJd-ZVi9od-aZ2wEe-wOHMyf, .goog-te-spinner-pos, .VIpgJd-ZVi9od-ORHb-OEVmcd, .VIpgJd-ZVi9od-l4eHX-hSRGPd { display: none !important; visibility: hidden !important; opacity: 0 !important; pointer-events: none !important; }',
      'body { top: 0px !important; position: static !important; }',
      '.goog-text-highlight { background: transparent !important; box-shadow: none !important; }'
    ].join('\n');
    document.head.appendChild(style);
  }

  function initGoogleTranslate(lang) {
    if (!document.getElementById('google_translate_element')) {
      var holder = document.createElement('div');
      holder.id = 'google_translate_element';
      holder.style.display = 'none';
      document.body.appendChild(holder);
    }

    // Flip source pageLanguage based on target so mixed English+Hindi pages translate 100% both ways
    var pageLang = lang === 'hi' ? 'en' : 'hi';
    var targetCookie = '/' + pageLang + '/' + lang;
    if (document.cookie.indexOf('googtrans=' + targetCookie) === -1) {
      setGoogTransCookie(targetCookie);
    }

    window.googleTranslateElementInit = function () {
      if (!window.google || !window.google.translate) return;
      new window.google.translate.TranslateElement(
        {
          pageLanguage: pageLang,
          includedLanguages: 'en,hi',
          autoDisplay: false
        },
        'google_translate_element'
      );
    };

    if (!document.getElementById('sp-gt-script')) {
      var s = document.createElement('script');
      s.id = 'sp-gt-script';
      s.src = 'https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit';
      s.async = true;
      document.head.appendChild(s);
    }
  }

  function setLang(lang) {
    var target = lang === 'hi' ? 'hi' : 'en';
    try {
      localStorage.setItem(STORAGE_KEY, target);
    } catch (e) {}
    var pageLang = target === 'hi' ? 'en' : 'hi';
    setGoogTransCookie('/' + pageLang + '/' + target);
    window.location.reload();
  }

  function toggleLang() {
    setLang(getLang() === 'hi' ? 'en' : 'hi');
  }

  window.SaryuI18n = {
    getLang: getLang,
    setLang: setLang,
    toggleLang: toggleLang,
    apply: function () { updateToggleUI(getLang()); }
  };

  injectStyles();

  document.addEventListener('DOMContentLoaded', function () {
    var lang = getLang();
    updateToggleUI(lang);
    initGoogleTranslate(lang);
    document.querySelectorAll('[data-lang-toggle]').forEach(function (btn) {
      btn.addEventListener('click', toggleLang);
    });
  });
})();
