/* Homepage bestsellers: whole batches, segment navigation, and pausable autoplay.
   Cards remain regular links and are all available when JavaScript is disabled. */
(function () {
  'use strict';
  document.querySelectorAll('.dg-product-batch').forEach(function (section) {
    var grid = section.querySelector('.dg-batch-grid');
    var pages = section.querySelector('.dg-batch-pages');
    var status = section.querySelector('.dg-batch-status');
    var cards = Array.from(grid.querySelectorAll('.cat-card'));
    if (!cards.length) return;
    var mobile = window.matchMedia('(max-width: 600px)');
    var size = mobile.matches ? 3 : 4;
    var page = 0;
    var height = 0;
    var start = null;
    var dragging = false;
    var suppressClick = false;
    var heightFrame = 0;
    var reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    var interval = 8000;
    var timer = 0;
    var hovered = false;
    var focused = false;
    var userPaused = false;
    var inView = false;
    var animations = [];
    var outgoing = null;
    var viewport = document.createElement('div');
    viewport.className = 'dg-batch-viewport';
    grid.before(viewport);
    viewport.appendChild(grid);

    function stopAnimation() {
      animations.forEach(function (animation) { animation.cancel(); });
      animations = [];
      if (outgoing) outgoing.remove();
      outgoing = null;
    }

    function canAutoplay() {
      return cards.length > size && !reducedMotion.matches && !userPaused && !hovered && !focused
        && !start && !document.hidden && inView && grid.getClientRects().length > 0;
    }

    function schedule() {
      clearTimeout(timer);
      if (!canAutoplay()) return;
      timer = setTimeout(function () {
        if (canAutoplay()) go((page + 1) % Math.ceil(cards.length / size), true);
      }, interval);
    }

    function reserveHeight() {
      cancelAnimationFrame(heightFrame);
      heightFrame = requestAnimationFrame(function () {
        if (!grid.getClientRects().length) return; // Search temporarily hides browse.
        var visible = cards.filter(function (card) { return !card.hidden; });
        if (!visible.length) return;
        var top = grid.getBoundingClientRect().top;
        var bottom = Math.max.apply(null, visible.map(function (card) {
          return card.getBoundingClientRect().bottom;
        }));
        height = Math.max(height, Math.ceil(bottom - top));
        grid.style.minHeight = height + 'px';
      });
    }

    function render(announce) {
      var count = Math.ceil(cards.length / size);
      page = Math.max(0, Math.min(page, count - 1));
      cards.forEach(function (card, index) {
        card.hidden = index < page * size || index >= (page + 1) * size;
      });
      Array.from(pages.children).forEach(function (button, index) {
        if (index === page) button.setAttribute('aria-current', 'page');
        else button.removeAttribute('aria-current');
      });
      if (announce) {
        status.textContent = '熱銷精選，第 ' + (page + 1) + ' 頁，共 ' + count + ' 頁；顯示第 '
          + (page * size + 1) + ' 至 ' + Math.min((page + 1) * size, cards.length) + ' 件商品';
      }
      reserveHeight();
      updatePauseLabels();
    }

    function createPages() {
      pages.replaceChildren();
      var count = Math.ceil(cards.length / size);
      for (var index = 0; index < count; index++) {
        var button = document.createElement('button');
        button.type = 'button';
        button.className = 'dg-batch-page';
        button.dataset.page = String(index);
        button.setAttribute('aria-label', '熱銷精選，第 ' + (index + 1) + ' 頁，共 ' + count + ' 頁');
        button.setAttribute('aria-controls', grid.id);
        var bar = document.createElement('span');
        bar.setAttribute('aria-hidden', 'true');
        button.appendChild(bar);
        pages.appendChild(button);
      }
      pages.hidden = count <= 1;
    }

    function go(next, automatic) {
      clearTimeout(timer);
      var previous = page;
      next = Math.max(0, Math.min(next, Math.ceil(cards.length / size) - 1));
      if (next === previous) { schedule(); return; }
      stopAnimation();
      if (!reducedMotion.matches && grid.animate && grid.getClientRects().length) {
        outgoing = grid.cloneNode(true);
        outgoing.removeAttribute('id');
        outgoing.querySelectorAll('[id]').forEach(function (element) { element.removeAttribute('id'); });
        outgoing.classList.add('dg-batch-outgoing');
        outgoing.setAttribute('aria-hidden', 'true');
        outgoing.inert = true;
        viewport.appendChild(outgoing);
      }
      page = next;
      render(!automatic);
      if (outgoing) {
        var old = outgoing;
        var direction = automatic || page > previous ? 1 : -1;
        var distance = viewport.clientWidth;
        var options = { duration: 420, easing: 'cubic-bezier(.22,.61,.36,1)' };
        animations = [
          old.animate([{ transform: 'translateX(0)' }, { transform: 'translateX(' + (-direction * distance) + 'px)' }], options),
          grid.animate([{ transform: 'translateX(' + (direction * distance) + 'px)' }, { transform: 'translateX(0)' }], options)
        ];
        var currentAnimations = animations;
        Promise.all(currentAnimations.map(function (animation) {
          return animation.finished.catch(function () {});
        })).then(function () {
          old.remove();
          if (outgoing === old) { outgoing = null; animations = []; }
        });
      }
      schedule();
    }

    pages.addEventListener('click', function (event) {
      var button = event.target.closest('button[data-page]');
      if (!button) return;
      if (Number(button.dataset.page) === page) {
        userPaused = !userPaused;
        section.dataset.autoplayPaused = String(userPaused);
        updatePauseLabels();
        schedule();
      } else go(Number(button.dataset.page));
    });
    pages.addEventListener('keydown', function (event) {
      var button = event.target.closest('button[data-page]');
      if (!button) return;
      var target = Number(button.dataset.page);
      if (event.key === 'ArrowRight') target++;
      else if (event.key === 'ArrowLeft') target--;
      else if (event.key === 'Home') target = 0;
      else if (event.key === 'End') target = pages.children.length - 1;
      else return;
      event.preventDefault();
      target = Math.max(0, Math.min(target, pages.children.length - 1));
      go(target);
      pages.children[target].focus();
    });

    grid.addEventListener('pointerdown', function (event) {
      if (!event.isPrimary || event.button !== 0) return;
      start = { x: event.clientX, y: event.clientY };
      clearTimeout(timer);
      dragging = false;
      suppressClick = false;
    });
    grid.addEventListener('pointermove', function (event) {
      if (!start) return;
      var dx = event.clientX - start.x;
      var dy = event.clientY - start.y;
      if (Math.abs(dx) > 12 && Math.abs(dx) > Math.abs(dy) * 1.4) {
        dragging = true;
        if (event.pointerType === 'mouse') grid.setPointerCapture(event.pointerId);
      }
    });
    grid.addEventListener('pointerup', function (event) {
      if (!start) return;
      var dx = event.clientX - start.x;
      var dy = event.clientY - start.y;
      if (dragging) suppressClick = true;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.4) {
        suppressClick = true;
        go(page + (dx < 0 ? 1 : -1));
      }
      start = null;
      dragging = false;
      setTimeout(function () { suppressClick = false; }, 0);
      schedule();
    });
    grid.addEventListener('pointercancel', function () { start = null; dragging = false; schedule(); });
    grid.addEventListener('dragstart', function (event) { event.preventDefault(); });
    grid.addEventListener('click', function (event) {
      if (suppressClick) { event.preventDefault(); suppressClick = false; }
    }, true);

    var resizeFrame = 0;
    window.addEventListener('resize', function () {
      cancelAnimationFrame(resizeFrame);
      resizeFrame = requestAnimationFrame(function () {
        stopAnimation();
        var first = page * size;
        var nextSize = mobile.matches ? 3 : 4;
        if (nextSize !== size) {
          size = nextSize;
          page = Math.floor(first / size);
          createPages();
        }
        height = 0;
        grid.style.minHeight = '';
        render(false);
        schedule();
      });
    });
    cards.forEach(function (card) {
      var image = card.querySelector('img');
      if (image) image.addEventListener('load', reserveHeight);
    });
    if (window.ResizeObserver) {
      var observer = new ResizeObserver(reserveHeight);
      cards.forEach(function (card) { observer.observe(card); });
    }
    createPages();
    render(false);
    function updatePauseLabels() {
      Array.from(pages.children).forEach(function (button, index) {
        var label = '熱銷精選，第 ' + (index + 1) + ' 頁，共 ' + pages.children.length + ' 頁';
        if (index === page && !reducedMotion.matches) {
          label += userPaused ? '，按一下恢復自動輪播' : '，按一下暫停自動輪播';
        }
        button.setAttribute('aria-label', label);
        button.title = label;
      });
    }
    section.addEventListener('pointerenter', function (event) {
      if (event.pointerType === 'mouse') { hovered = true; schedule(); }
    });
    section.addEventListener('pointerleave', function (event) {
      if (event.pointerType === 'mouse') { hovered = false; schedule(); }
    });
    section.addEventListener('focusin', function () { focused = true; schedule(); });
    section.addEventListener('focusout', function (event) {
      if (!section.contains(event.relatedTarget)) { focused = false; schedule(); }
    });
    document.addEventListener('visibilitychange', schedule);
    reducedMotion.addEventListener('change', function () {
      if (reducedMotion.matches) stopAnimation();
      updatePauseLabels();
      schedule();
    });
    if (window.IntersectionObserver) {
      new IntersectionObserver(function (entries) {
        inView = entries[0].isIntersecting && entries[0].intersectionRatio >= .25;
        schedule();
      }, { threshold: [0, .25] }).observe(section);
    } else { inView = true; }
    updatePauseLabels();
    schedule();
  });
})();
