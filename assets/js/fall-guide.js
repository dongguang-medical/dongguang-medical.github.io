/* 跌倒後輔具挑選指南（/fall-guide/）：一次只顯示回答到的題目與結果。
   沒有 JS 時所有題目與結果依序列出，連結仍會跳到對應段落。 */
(function () {
  var flow = document.querySelector('[data-fg-flow]');
  if (!flow) return;
  var steps = Array.prototype.slice.call(flow.querySelectorAll('[data-fg-step]'));
  flow.classList.add('fg-js');

  function reset() {
    steps.forEach(function (s) {
      s.hidden = s.hasAttribute('data-fg-later');
      s.querySelectorAll('.fg-opt').forEach(function (o) {
        o.classList.remove('is-picked');
        o.removeAttribute('aria-current');
      });
    });
  }
  reset();
  flow.querySelectorAll('[data-fg-restart]').forEach(function (b) { b.hidden = false; });

  flow.addEventListener('click', function (e) {
    var opt = e.target.closest('[data-fg-go]');
    var restart = e.target.closest('[data-fg-restart]');
    if (restart) {
      reset();
      steps[0].scrollIntoView({ behavior: 'smooth', block: 'start' });
      return;
    }
    if (!opt) return;
    e.preventDefault();
    var from = opt.closest('[data-fg-step]');
    var target = document.getElementById(opt.getAttribute('data-fg-go'));
    var idx = steps.indexOf(from);
    // 改答前面的題目時，後面已展開的題目與結果收起來
    steps.forEach(function (s, i) {
      if (i > idx) {
        s.hidden = true;
        s.querySelectorAll('.fg-opt').forEach(function (o) {
          o.classList.remove('is-picked');
          o.removeAttribute('aria-current');
        });
      }
    });
    from.querySelectorAll('.fg-opt').forEach(function (o) {
      var on = o === opt;
      o.classList.toggle('is-picked', on);
      if (on) o.setAttribute('aria-current', 'true'); else o.removeAttribute('aria-current');
    });
    target.hidden = false;
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
})();
