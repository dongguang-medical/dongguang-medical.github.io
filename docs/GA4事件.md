# GA4 事件

共用追蹤程式：`assets/js/analytics.js`。由 `scripts/build_catalog.py` 載入並更新快取版本；關於我們頁也會同步。商品資料直接來自產生器，搜尋結果則使用搜尋索引。

| 事件 | 觸發時機 | 參數 |
| --- | --- | --- |
| `view_item` | 商品頁載入一次 | `items`，內含 `item_id`、`item_name`、`item_brand`、`item_category` |
| `select_item` | 點商品卡，包含前端搜尋結果 | `items`、`item_list_id`、`item_list_name` |
| `phone_call`、`line_click`、`shopee_click`、`map_click` | 點對應聯絡連結 | `page_name`、`placement`；商品頁另含 `item_id`、`item_name`；租賃卡片另含 `rental_item` |
| `rental_booking_click` | 點租賃頁頂部或品項預約連結 | `page_name`、`placement`；品項連結另含 `rental_item` |
| `share` | 點文章 LINE／Facebook 分享連結 | `method`、`content_type=article`、`item_id`（文章路徑） |
| `search` | 站內商品搜尋，停止打字 1.2 秒後送一次（程式在產生器的 `CATALOG_SEARCH_JS`） | `search_term`、`results_count`（0 表示搜不到） |

`placement`：`header`、`footer`、`product_cta`、`rental_card`、`rental_booking`、`search_empty`、`content`。

`item_list_id`：`home_featured`、`home_category`、`category`、`brand`、`search_results`、`related_products`。

文章 LINE 分享只送 `share`，不列入聯絡店家的 `line_click`。分享代表點擊分享入口，預約代表開啟表單，電話代表點擊撥號，均不代表已成功分享、完成預約或接通。

AI 問答 `aid_chat_*` 由 `assets/js/rag-widget.js` 送出，維持原設定。GA4 加強型評估的「網站搜尋」（看網址參數）抓不到本站搜尋，應在後台關閉，以免與上面的 `search` 混在一起。沒有新增補助試算或 Word 下載追蹤。

## GA4 後台驗證

上線後以 Tag Assistant／DebugView 驗證上述事件及參數。程式測試只能確認送出邏輯，不能保證 GA4 已接收到資料。

若需用報表分析按鈕位置、租賃品項與搜不到的字，建立事件範圍自訂維度 `placement`、`page_name`、`rental_item`、`results_count`（步驟見 `docs/GA4報表使用說明.md`）。自訂維度及重要事件設定需在 GA4 後台另行完成；本站沒有修改後台設定。

執行 `node scripts/test_analytics.cjs` 檢查分流、商品來源及預約參數。

## 不送資料的情況（排除內部流量）

GA 代碼在產生器的 `GA_TAG`，只在下列條件都成立時才載入 gtag.js：

- 網域是 `GA_HOSTS`（`dongguang-medical.com`、`www.dongguang-medical.com`）；本機、`pages.dev` 預覽站不送。
- `navigator.webdriver` 不為真；AI 工具與自動化檢查用的瀏覽器不送。
- 不是內部人員：開 `/?staff=1` 會在該瀏覽器的 localStorage 記住 `dg_staff=1`，之後不送；`/?staff=0` 取消。

`gtag()` 一律有定義，事件程式照常呼叫不會出錯，只是資料不會送出。
