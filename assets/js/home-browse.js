/* 首頁「全部商品」：手機完整展開所有分類，圖片由原生 lazy loading 按需載入。
   平板／桌面維持目錄切換分類，先露出前 N 項（data-step），捲到底再補。
   目錄是連到分類頁的一般連結：這支程式沒跑時，點了就直接進分類頁。 */
(function () {
  'use strict';
  var section = document.querySelector('.home-browse');
  if (!section) return;
  var step = parseInt(section.getAttribute('data-step'), 10) || 12;
  var tabs = Array.prototype.slice.call(section.querySelectorAll('.hb-tab'));
  var panels = Array.prototype.slice.call(section.querySelectorAll('.hb-panel'));
  var mobile = window.matchMedia('(max-width: 600px)');
  var activeTab = tabs.filter(function (t) { return t.hasAttribute('aria-current'); })[0] || tabs[0];
  var panelsBox = section.querySelector('.hb-panels');
  var moreWrap = section.querySelector('.hb-more');
  var moreBtn = moreWrap.querySelector('button');
  var reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var panel = null;
  var cards = [];
  var shown = 0;
  var hold = 0;   // 換類後畫面自己捲動的那一下，不算客人往下捲

  function render() {
    cards.forEach(function (card, i) { card.hidden = i >= shown; });
    moreWrap.hidden = shown >= cards.length;
  }

  function more() {
    if (shown >= cards.length) return;
    shown = Math.min(shown + step, cards.length);
    render();
  }

  function select(tab, scroll) {
    var next = document.getElementById(tab.getAttribute('data-panel'));
    if (!next) return;
    activeTab = tab;
    tabs.forEach(function (t) {
      if (t === tab) t.setAttribute('aria-current', 'true');
      else t.removeAttribute('aria-current');
    });
    if (panel) panel.hidden = true;
    panel = next;
    panel.hidden = false;
    cards = Array.prototype.slice.call(panel.querySelectorAll('.hb-grid .cat-card'));
    shown = Math.min(step, cards.length);
    hold = Date.now() + 700;
    render();
    // 已經捲到下面才換類時，把畫面帶回這一類的開頭
    if (scroll && panelsBox.getBoundingClientRect().top < 0) {
      panelsBox.scrollIntoView({ block: 'start', behavior: reducedMotion.matches ? 'auto' : 'smooth' });
    }
  }

  // 該類最後一排快進到畫面時才補貨；搜尋中（整區被藏起來）不動作
  function nearEnd() {
    if (mobile.matches || Date.now() < hold || !panel || !section.getClientRects().length) return false;
    var grid = panel.querySelector('.hb-grid');
    return grid.getBoundingClientRect().bottom < window.innerHeight + 200;
  }

  var lastY = window.scrollY;
  var ticking = false;
  window.addEventListener('scroll', function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      var down = window.scrollY > lastY;
      lastY = window.scrollY;
      if (down && nearEnd()) more();
    });
  }, { passive: true });
  // 頁面已經捲到底、捲不動時，滾輪或手指往上推也算往下捲
  window.addEventListener('wheel', function (e) {
    if (e.deltaY > 0 && nearEnd()) more();
  }, { passive: true });
  var touchY = 0;
  window.addEventListener('touchstart', function (e) {
    touchY = e.touches[0].clientY;
  }, { passive: true });
  window.addEventListener('touchmove', function (e) {
    var y = e.touches[0].clientY;
    if (y < touchY - 30 && nearEnd()) { touchY = y; more(); }
  }, { passive: true });

  tabs.forEach(function (tab) {
    tab.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return; // 讓人照樣能另開分類頁
      e.preventDefault();
      select(tab, true);
    });
  });
  moreBtn.addEventListener('click', more);

  function syncLayout() {
    panels.forEach(function (item) {
      item.hidden = !mobile.matches;
      item.querySelectorAll('.cat-card').forEach(function (card) { card.hidden = false; });
    });
    panel = null;
    cards = [];
    if (mobile.matches) {
      moreWrap.hidden = true;
      tabs.forEach(function (tab) { tab.removeAttribute('aria-current'); });
    } else {
      select(activeTab, false);
    }
  }

  mobile.addEventListener('change', syncLayout);
  syncLayout();
})();
