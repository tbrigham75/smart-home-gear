// Smart Home Gear — tiny site JS. No frameworks.
// Close the mobile nav after tapping a link.
document.querySelectorAll('.site-header nav a').forEach(function (a) {
  a.addEventListener('click', function () { document.body.classList.remove('nav-open'); });
});