const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('assets/js/analytics.js', 'utf8');
function element({ data = {}, classes = [], parents = {}, href = '', queries = {} } = {}) {
  return {
    dataset: data,
    matches: selector => selector.split(', ').some(s => classes.includes(s)),
    closest: selector => parents[selector] || null,
    querySelector: selector => queries[selector] || null,
    getAttribute: name => name === 'href' ? href : null
  };
}
function run(path, product, link, { prevented = false, enabled = true } = {}) {
  const events = [];
  let click;
  const window = { location: { pathname: path, href: 'https://dongguang-medical.com' + path } };
  if (enabled) window.gtag = (...args) => events.push(args);
  vm.runInNewContext(source, {
    window, URL,
    document: {
      title: 'test',
      querySelector: selector => selector.startsWith('.cat-product-info') ? product : null,
      addEventListener: (name, fn) => { click = fn; }
    }
  });
  if (link) click({ defaultPrevented: prevented, target: { closest: () => link } });
  return JSON.parse(JSON.stringify(events));
}
const product = element({ data: { itemId: 'wheelchair', itemName: '輪椅', itemBrand: '品牌', itemCategory: '行動輔具' } });
assert.equal(run('/product/wheelchair/', product)[0][1], 'view_item');
const phone = element({ href: 'tel:062907244', parents: { '.cat-cta': {} } });
const contact = run('/product/wheelchair/', product, phone)[1];
assert.equal(contact[1], 'phone_call');
assert.equal(contact[2].placement, 'product_cta');
assert.equal(contact[2].item_id, 'wheelchair');
const share = element({ href: 'https://social-plugins.line.me/lineit/share?url=test', classes: ['.art-share-line'] });
assert.deepEqual(run('/articles/test/', null, share).map(e => e[1]), ['share']);
assert.equal(run('/', null, element({ href: 'https://line.me/ti/p/~062907244' }))[0][1], 'line_click');
assert.equal(run('/', null, element({ href: 'https://maps.app.goo.gl/test' }))[0][1], 'map_click');
assert.equal(run('/', null, element({ href: 'https://maps.google.com/?cid=123' }))[0][1], 'map_click');
assert.equal(run('/', null, element({ href: 'https://example.com/?url=line.me' })).length, 0);
for (const [parent, expected] of [['#cat-search-results', 'search_results'], ['.cat-related', 'related_products'], ['#feat-carousel', 'home_featured']]) {
  const card = element({ data: product.dataset, classes: ['.cat-card[data-item-id]'], parents: { [parent]: {} } });
  const result = run('/', null, card)[0];
  assert.equal(result[1], 'select_item');
  assert.equal(result[2].item_list_id, expected);
  assert.equal(result[2].items[0].item_id, 'wheelchair');
}
const rental = element({ queries: { h4: { textContent: '輪椅' } } });
const booking = element({ classes: ['.rental-card-link'], parents: { '.rental-card': rental } });
const result = run('/rental/', null, booking)[0];
assert.equal(result[1], 'rental_booking_click');
assert.equal(result[2].rental_item, '輪椅');
assert.equal(run('/', null, phone, { prevented: true }).length, 0);
assert.equal(run('/', null, phone, { enabled: false }).length, 0);
console.log('GA4 interaction checks passed');
