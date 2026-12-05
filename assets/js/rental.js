/* 分類列：點選平滑捲到該區，捲動時標示目前所在分類。停用 JS 時仍是一般錨點連結。 */
(function () {
  var nav = document.querySelector('.rental-nav');
  if (!nav || !('IntersectionObserver' in window)) return;
  var links = Array.prototype.slice.call(nav.querySelectorAll('a[data-target]'));
  var groups = links.map(function (a) { return document.getElementById(a.dataset.target); });
  function mark(id) {
    links.forEach(function (a) {
      var on = a.dataset.target === id;
      if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
      if (on && nav.scrollWidth > nav.clientWidth) {
        nav.scrollTo({ left: a.offsetLeft - nav.clientWidth / 2 + a.offsetWidth / 2, behavior: 'smooth' });
      }
    });
  }
  var visible = {};
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { visible[e.target.id] = e.isIntersecting; });
    for (var i = 0; i < groups.length; i++) {
      if (visible[groups[i].id]) { mark(groups[i].id); return; }
    }
  }, { rootMargin: '-180px 0px -55% 0px' });
  groups.forEach(function (g) { if (g) io.observe(g); });
})();

/* 補助身分：依所選身分重算每張卡片的預估補助與補助後金額。
   算法同 build_catalog.py：核定範圍 = min(月租, 上限)；自付 = floor(核定範圍 × 比率)。 */
(function () {
  var box = document.querySelector('.rental-identity');
  if (!box) return;
  var KEY = 'dg-rental-identity';
  var cards = document.querySelectorAll('.rental-card[data-cap]');
  function fmt(n) { return n.toLocaleString('en-US'); }
  function apply(input) {
    var pct = parseInt(input.dataset.pct, 10);
    cards.forEach(function (card) {
      var rent = parseInt(card.dataset.rent, 10);
      var base = Math.min(rent, parseInt(card.dataset.cap, 10));
      var gov = card.dataset.free ? base : base - Math.floor(base * pct / 100);
      card.querySelector('.js-gov').textContent = fmt(gov);
      card.querySelector('.js-after').textContent = fmt(rent - gov);
      var tag = card.querySelector('.js-tag');
      if (tag) tag.textContent = input.dataset.label + '試算';
    });
  }
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  var start = saved && box.querySelector('input[value="' + saved + '"]');
  if (start) start.checked = true;
  box.hidden = false;
  apply(box.querySelector('input:checked'));
  box.addEventListener('change', function (e) {
    if (e.target.name !== 'rental-identity') return;
    apply(e.target);
    try { localStorage.setItem(KEY, e.target.value); } catch (err) {}
  });
})();
