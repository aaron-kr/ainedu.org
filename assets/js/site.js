(function () {
  var d = document.documentElement;
  function save(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  document.getElementById('lang').addEventListener('click', function () {
    var l = d.dataset.lang === 'ko' ? 'en' : 'ko';
    d.dataset.lang = l; d.lang = l; save('lang', l);
  });
  document.getElementById('theme').addEventListener('click', function () {
    var t = d.dataset.theme === 'dark' ? 'light' : 'dark';
    d.dataset.theme = t; save('theme', t);
  });
  var b = document.querySelector('.menu-btn'), n = document.getElementById('nav');
  b.addEventListener('click', function () {
    b.setAttribute('aria-expanded', String(n.classList.toggle('open')));
  });
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      navigator.clipboard.writeText(document.getElementById(btn.dataset.copy).innerText.trim()).then(function () {
        btn.classList.add('done'); setTimeout(function () { btn.classList.remove('done'); }, 1600);
      });
    });
  });
})();
