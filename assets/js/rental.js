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
