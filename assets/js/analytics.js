/* Shared GA4 interactions. No form values or chat text are collected. */
(function () {
  'use strict';
  function send(name, params) {
    if (typeof window.gtag === 'function') window.gtag('event', name, params);
  }
  var h1 = document.querySelector('h1');
  var pageName = (h1 ? h1.textContent : document.title).trim();
  var product = document.querySelector('.cat-product-info[data-item-id]');
  function item(element) {
    return {
      item_id: element.dataset.itemId,
      item_name: element.dataset.itemName,
      item_brand: element.dataset.itemBrand || '',
      item_category: element.dataset.itemCategory || ''
    };
  }
  function placement(link) {
    if (link.closest('.rental-card')) return 'rental_card';
    if (link.closest('.cat-cta')) return 'product_cta';
    if (link.closest('.intro-footer')) return 'footer';
    if (link.closest('.intro-infobar')) return 'header';
    if (link.closest('#cat-no-results')) return 'search_empty';
    return 'content';
  }
  function context(link) {
    var params = { page_name: pageName, placement: placement(link) };
    if (product) {
      params.item_id = product.dataset.itemId;
      params.item_name = product.dataset.itemName;
    }
    var rental = link.closest('.rental-card');
    if (rental) {
      var title = rental.querySelector('.rental-card-title h3') || rental.querySelector('h4');
      if (title) params.rental_item = title.textContent.trim();
    }
    return params;
  }
  if (product) send('view_item', { items: [item(product)] });
  document.addEventListener('click', function (event) {
    if (event.defaultPrevented) return;
    var link = event.target && event.target.closest ? event.target.closest('a[href]') : null;
    if (!link) return;
    var href = link.getAttribute('href') || '';
    if (link.matches('.art-share-line, .art-share-fb')) {
      send('share', {
        method: link.matches('.art-share-line') ? 'line' : 'facebook',
        content_type: 'article', item_id: window.location.pathname
      });
      return;
    }
    if (link.matches('.cat-card[data-item-id]')) {
      var list = link.closest('#cat-search-results') ? 'search_results'
        : link.closest('.cat-related') ? 'related_products'
        : link.closest('#feat-carousel') ? 'home_featured'
        : window.location.pathname === '/' ? 'home_category'
        : window.location.pathname.indexOf('/brand/') === 0 ? 'brand' : 'category';
      send('select_item', { item_list_id: list, item_list_name: list, items: [item(link)] });
      return;
    }
    if (link.matches('.rental-booking-btn, .rental-card-link')) {
      var booking = context(link);
      if (link.matches('.rental-booking-btn')) booking.placement = 'rental_booking';
      send('rental_booking_click', booking);
      return;
    }
    var url;
    try { url = new URL(href, window.location.href); } catch (_) { return; }
    var name;
    if (url.protocol === 'tel:') name = 'phone_call';
    else if (/^(line\.me|lin\.ee)$/.test(url.hostname)) name = 'line_click';
    else if (/(^|\.)shopee\.[a-z.]+$/.test(url.hostname)) name = 'shopee_click';
    else if (url.hostname === 'maps.app.goo.gl' || /^maps\.google\.[a-z.]+$/.test(url.hostname) ||
      (/^(www\.)?google\.[a-z.]+$/.test(url.hostname) && /^\/maps(?:\/|$)/.test(url.pathname))) name = 'map_click';
    if (name) send(name, context(link));
  });
})();
