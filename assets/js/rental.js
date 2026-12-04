/* 分類篩選只增強已完整輸出的頁面；停用 JS 仍可瀏覽所有費用。 */
(function () {
  var filters = document.querySelector('.rental-filters');
  if (!filters) return;
  var buttons = filters.querySelectorAll('button');
  var groups = document.querySelectorAll('[data-rental-group]');
  var status = document.getElementById('rental-result-count');
  filters.hidden = false;
  filters.addEventListener('click', function (event) {
    var button = event.target.closest('button[data-category]');
    if (!button) return;
    var category = button.dataset.category;
    var count = 0;
    buttons.forEach(function (item) {
      item.setAttribute('aria-pressed', String(item === button));
    });
    groups.forEach(function (group) {
      group.hidden = category !== 'all' && group.dataset.rentalGroup !== category;
      if (!group.hidden) count += group.querySelectorAll('.rental-card').length;
    });
    status.textContent = (category === 'all' ? '全部品項' : category) + '，共 ' + count + ' 項';
  });
})();
