/* 租賃專區
   1. 分類目錄：一次只顯示一類（同首頁「全部商品」）。停用 JS 時全部列出，目錄是頁內錨點。
   2. 補助身分：依所選身分試算補助與自付；「全額自費」不套補助。
      算法同 build_catalog.py 註解：核定範圍 = min(租金, 上限)；自付 = floor(核定範圍 × 比率)。 */
(function () {
  'use strict';
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.rental-tab'));
  var main = document.querySelector('.rental-main');
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  function select(tab, scroll) {
    tabs.forEach(function (t) {
      var on = t === tab;
      if (on) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current');
      var panel = document.getElementById(t.dataset.panel);
      if (panel) panel.hidden = !on;
    });
    if (scroll && main && main.getBoundingClientRect().top < 0) {
      main.scrollIntoView({ block: 'start', behavior: reduced.matches ? 'auto' : 'smooth' });
    }
  }
  tabs.forEach(function (tab) {
    tab.addEventListener('click', function (e) {
      e.preventDefault();
      select(tab, true);
      try { history.replaceState(null, '', '#' + tab.dataset.panel); } catch (err) {}
    });
  });
  if (tabs.length) {
    var fromHash = tabs.filter(function (t) { return '#' + t.dataset.panel === location.hash; })[0];
    select(fromHash || tabs[0], false);
  }

  var sel = document.getElementById('rental-identity');
  if (!sel) return;
  var KEY = 'dg-rental-identity';
  var cards = document.querySelectorAll('.rental-card[data-cap]');
  var fmt = function (n) { return n.toLocaleString('en-US'); };
  function apply() {
    var raw = sel.options[sel.selectedIndex].getAttribute('data-pct');
    var pct = raw === '' ? null : parseInt(raw, 10);
    cards.forEach(function (card) {
      var rent = parseInt(card.dataset.rent, 10);
      var base = Math.min(rent, parseInt(card.dataset.cap, 10));
      var gov = pct === null ? 0 : (card.dataset.free ? base : base - Math.floor(base * pct / 100));
      card.querySelector('.js-gov').textContent = fmt(gov);
      card.querySelector('.js-after').textContent = fmt(rent - gov);
    });
  }
  try {
    var saved = localStorage.getItem(KEY);
    if (saved && sel.querySelector('option[value="' + saved + '"]')) sel.value = saved;
  } catch (e) {}
  apply();
  sel.addEventListener('change', function () {
    apply();
    try { localStorage.setItem(KEY, sel.value); } catch (e) {}
  });
})();
