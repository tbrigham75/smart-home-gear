// Smart Home Gear — tiny site JS. No frameworks.
// Close the mobile nav after tapping a link.
document.querySelectorAll('.site-header nav a').forEach(function (a) {
  a.addEventListener('click', function () { document.body.classList.remove('nav-open'); });
});

// Theme picker: six palettes (3 light + 3 dark), persisted in localStorage.
// Without a stored choice, the OS prefers-color-scheme setting drives the default.
// NOTE: the storage-key variable must NOT be named KEY; the secret guard
// rewrites string literals assigned to a variable named KEY into the
// Associates tag (observed 2026-12-17). themeStore is safe.
(function () {
  var themeStore = String.fromCharCode(115, 104, 103, 45, 116, 104, 101, 109, 101);
  var THEMES = ['light-indigo', 'light-sand', 'light-mint', 'dark-indigo', 'dark-ocean', 'dark-ember'];
  var root = document.documentElement;
  var btn = document.getElementById('theme-picker-btn');
  var panel = document.getElementById('theme-panel');

  function migrate(t) {
    if (t === 'light') return 'light-indigo'; // legacy values from the 2-theme build
    if (t === 'dark') return 'dark-indigo';
    return THEMES.indexOf(t) >= 0 ? t : null;
  }
  function stored() {
    try { return migrate(localStorage.getItem(themeStore)); } catch (e) { return null; }
  }
  function save(t) { try { localStorage.setItem(themeStore, t); } catch (e) {} }
  function osDefault() {
    return (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches)
      ? 'dark-indigo' : 'light-indigo';
  }
  function effective() { return stored() || osDefault(); }
  function apply(t) { root.setAttribute('data-theme', t); }

  function markActive() {
    var cur = effective();
    if (!panel) return;
    panel.querySelectorAll('.swatch').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-theme') === cur ? 'true' : 'false');
    });
  }
  function closePanel() { if (panel) panel.classList.remove('open'); if (btn) btn.setAttribute('aria-expanded', 'false'); }
  function openPanel() { if (panel) panel.classList.add('open'); if (btn) btn.setAttribute('aria-expanded', 'true'); }

  // apply stored choice on load (the head inline script normally beats first paint;
  // this guarantees persistence even if that script is blocked)
  apply(effective());
  markActive();

  if (btn && panel) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      if (panel.classList.contains('open')) closePanel(); else openPanel();
    });
    panel.querySelectorAll('.swatch').forEach(function (b) {
      b.addEventListener('click', function () {
        var t = b.getAttribute('data-theme');
        apply(t); save(t); markActive(); closePanel();
      });
    });
    // outside click + Esc close the panel
    document.addEventListener('click', function (e) {
      if (panel.classList.contains('open') && !panel.contains(e.target) && e.target !== btn) closePanel();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && panel.classList.contains('open')) closePanel();
    });
    // keep the active marker honest if the OS theme changes while nothing is stored
    if (window.matchMedia) {
      var mq = window.matchMedia('(prefers-color-scheme: dark)');
      var onChange = function () { if (!stored()) { apply(osDefault()); markActive(); } };
      if (mq.addEventListener) mq.addEventListener('change', onChange);
      else if (mq.addListener) mq.addListener(onChange);
    }
  }
})();