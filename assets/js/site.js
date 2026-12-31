(function () {
  var d = document.documentElement;
  function save(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  document.getElementById('lang').addEventListener('click', function () {
    var l = d.dataset.lang === 'ko' ? 'en' : 'ko';
    d.dataset.lang = l; d.lang = l; save('lang', l); alts();
  });
  // Picture descriptions: an alt text cannot hold both languages, so swap it
  function alts() {
    document.querySelectorAll('img[data-alt-ko]').forEach(function (i) {
      if (!i.dataset.altEn) i.dataset.altEn = i.alt;
      i.alt = (d.dataset.lang === 'ko' && i.dataset.altKo) || i.dataset.altEn;
    });
  }
  alts();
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

// Tool filters: buttons with data-k (group / when / status / uses / kind) and data-v; empty value = all
document.querySelectorAll('[data-filters]').forEach(function (bar) {
  var scope = document.querySelector(bar.getAttribute('data-filters'));
  if (!scope) return;
  var state = { group: '', when: '', status: '', uses: '', kind: '' };
  function apply() {
    var n = 0;
    scope.querySelectorAll('.card').forEach(function (c) {
      var ok = (!state.group || c.dataset.group === state.group) &&
               (!state.when || (c.dataset.when || '').split(' ').indexOf(state.when) >= 0) &&
               (!state.status || c.dataset.status === state.status) &&
               (!state.kind || c.dataset.kind === state.kind) &&
               (!state.uses || (c.dataset.uses || '').split(' ').indexOf(state.uses) >= 0);
      c.hidden = !ok; if (ok) n++;
    });
    scope.querySelectorAll('[data-section]').forEach(function (s) { s.hidden = !s.querySelector('.card:not([hidden])'); });
    var out = bar.querySelector('[data-count]'); if (out) out.textContent = n;
  }
  bar.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-k]'); if (!b) return;
    state[b.dataset.k] = b.dataset.v;
    bar.querySelectorAll('button[data-k="' + b.dataset.k + '"]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    apply();
  });
  // open with a filter from the address, e.g. /tools/?group=attendance or ?when=weekly
  var q = new URLSearchParams(location.search);
  ['group', 'when', 'status', 'uses'].forEach(function (k) {
    var v = q.get(k), b = v && bar.querySelector('button[data-k="' + k + '"][data-v="' + v + '"]');
    if (b) b.click();
  });
  apply();
});
