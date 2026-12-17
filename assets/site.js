// Smart Home Gear — tiny site JS. No frameworks.
// Close the mobile nav after tapping a link.
document.querySelectorAll('.site-header nav a').forEach(function (a) {
  a.addEventListener('click', function () { document.body.classList.remove('nav-open'); });
});

// Theme toggle: manual light/dark, persisted in localStorage.
// Without a stored choice, the OS prefers-color-scheme setting drives the theme.
(function () {
  var KEY = 'thomasbrigham-20';
  var btn = document.getElementById('theme-toggle');
  var root = document.documentElement;

  function stored() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function osDark() { return !!(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches); }
  function effective() { var t = stored(); return (t === 'dark' || t === 'light') ? t : (osDark() ? 'dark' : 'light'); }

  function sync() {
    if (!btn) return;
    var dark = effective() === 'dark';
    btn.textContent = dark ? '☀️' : '🌙';
    var label = dark ? 'Switch to light mode' : 'Switch to dark mode';
    btn.setAttribute('aria-label', label);
    btn.title = label;
  }

  if (btn) {
    btn.addEventListener('click', function () {
      var next = effective() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem(KEY, next); } catch (e) {}
      sync();
    });
    sync();
    // keep the button label honest if the OS theme changes while no manual choice is stored
    if (window.matchMedia) {
      var mq = window.matchMedia('(prefers-color-scheme: dark)');
      var onChange = function () { if (!stored()) sync(); };
      if (mq.addEventListener) mq.addEventListener('change', onChange);
      else if (mq.addListener) mq.addListener(onChange);
    }
  }
})();