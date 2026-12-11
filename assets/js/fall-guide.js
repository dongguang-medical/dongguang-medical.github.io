/* 跌倒後輔具挑選指南（/fall-guide/）：左邊樹狀圖點選結果，右邊只顯示對應的面板。
   沒有 JS 時右欄所有結果依序列出，樹狀圖的連結會跳到對應段落。 */
(function () {
  var root = document.querySelector('[data-fg]');
  if (!root) return;
  var leaves = Array.prototype.slice.call(root.querySelectorAll('[data-fg-leaf]'));
  var panels = Array.prototype.slice.call(root.querySelectorAll('[data-fg-panel]'));
  var narrow = window.matchMedia('(max-width: 860px)');
  root.classList.add('fg-js');

  function show(id, scroll) {
    if (!document.getElementById(id)) id = panels[0].id;
    panels.forEach(function (p) { p.hidden = p.id !== id; });
    // 樹上：所選結果與一路經過的「能」分支標成橘色
    root.querySelectorAll('.fg-br.is-on, .fg-qbox.is-on').forEach(function (el) {
      el.classList.remove('is-on');
    });
    leaves.forEach(function (a) {
      var on = a.getAttribute('data-fg-leaf') === id;
      if (on) {
        a.setAttribute('aria-current', 'true');
        var li = a.closest('.fg-br');
        while (li) {
          li.classList.add('is-on');
          var q = li.parentElement.previousElementSibling;
          if (q && q.classList.contains('fg-qbox')) q.classList.add('is-on');
          li = li.parentElement.closest('.fg-br');
        }
      } else {
        a.removeAttribute('aria-current');
      }
    });
    if (scroll && narrow.matches) {
      document.getElementById(id).scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  root.addEventListener('click', function (e) {
    var a = e.target.closest('[data-fg-leaf]');
    if (!a) return;
    e.preventDefault();
    var id = a.getAttribute('data-fg-leaf');
    history.replaceState(null, '', '#' + id);
    show(id, true);
  });

  show(location.hash.slice(1) || panels[0].id, false);
})();
