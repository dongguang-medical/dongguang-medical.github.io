/* 租賃專區
   1. 分類目錄：一次只顯示一類（同首頁「全部商品」）。手機（≤760px）與停用 JS 時全部列出，目錄是頁內錨點。
   3. 輔具介紹：點品項名稱或「看介紹」跳出介紹卡片，網址列同步換成 /rental/<代稱>/（那是真的獨立頁，
      重新整理或分享出去都打得開）；按上一頁或關閉就回到租賃專區。不支援 <dialog> 的瀏覽器直接開獨立頁。
   2. 補助身分：依所選身分試算補助與自付；預設「全額自費」，不套補助。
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
  // 手機（與 rental.css 同一斷點）不分類切換，全部面板都顯示；轉向或拉寬視窗時再切回一次一類
  var mobile = window.matchMedia('(max-width: 760px)');
  function layout() {
    if (!tabs.length) return;
    if (mobile.matches) {
      tabs.forEach(function (t) {
        var panel = document.getElementById(t.dataset.panel);
        if (panel) panel.hidden = false;
      });
      return;
    }
    var cur = tabs.filter(function (t) { return t.getAttribute('aria-current') === 'true'; })[0];
    var fromHash = tabs.filter(function (t) { return '#' + t.dataset.panel === location.hash; })[0];
    select(fromHash || cur || tabs[0], false);
  }
  layout();
  if (mobile.addEventListener) mobile.addEventListener('change', layout);
  else if (mobile.addListener) mobile.addListener(layout);

  // 試算說明：點頁面其他地方或按 Esc 就收起
  var explain = document.querySelector('.rental-explain');
  if (explain) {
    document.addEventListener('click', function (e) {
      if (explain.open && !explain.contains(e.target)) explain.open = false;
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && explain.open) {
        explain.open = false;
        explain.querySelector('summary').focus();
      }
    });
  }

  // 輔具介紹彈出卡片
  var dlg = document.getElementById('aid-dialog');
  if (dlg && typeof dlg.showModal === 'function') {
    var body = dlg.querySelector('.aid-dialog-body');
    var opener = null;
    var openAid = function (aid, push) {
      var tpl = document.getElementById('aid-tpl-' + aid);
      if (!tpl) return false;
      body.innerHTML = '';
      body.appendChild(tpl.content.cloneNode(true));
      if (!dlg.open) dlg.showModal();
      body.scrollTop = 0;
      if (push) { try { history.pushState({ aid: aid }, '', '/rental/' + aid + '/'); } catch (err) {} }
      return true;
    };
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[data-aid]');
      if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      if (openAid(a.dataset.aid, true)) { e.preventDefault(); opener = a; }
    });
    dlg.querySelector('.aid-dialog-close').addEventListener('click', function () { dlg.close(); });
    // 點卡片外面的遮罩就關閉
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('close', function () {
      if (history.state && history.state.aid) history.back();
      if (opener) { opener.focus(); opener = null; }
    });
    window.addEventListener('popstate', function (e) {
      if (e.state && e.state.aid) openAid(e.state.aid, false);
      else if (dlg.open) dlg.close();
    });
  }

  var sel = document.getElementById('rental-identity');
  if (!sel) return;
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
      card.querySelector('.js-label').textContent = pct === null ? '原租金' : '每月預估自付';
    });
  }
  // 每次進頁都從「全額自費」開始（瀏覽器返回頁面時可能保留上次的選項，一併重設）
  sel.value = '0';
  apply();
  sel.addEventListener('change', apply);
})();
