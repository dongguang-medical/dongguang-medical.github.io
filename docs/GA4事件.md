# GA4 事件

共用追蹤程式：`assets/js/analytics.js`。由 `scripts/build_catalog.py` 載入並更新快取版本；關於我們頁也會同步。商品資料直接來自產生器，搜尋結果則使用搜尋索引。

| 事件 | 觸發時機 | 參數 |
| --- | --- | --- |
| `view_item` | 商品頁載入一次 | `items`，內含 `item_id`、`item_name`、`item_brand`、`item_category` |
| `select_item` | 點商品卡，包含前端搜尋結果 | `items`、`item_list_id`、`item_list_name` |
| `phone_call`、`line_click`、`shopee_click`、`map_click` | 點對應聯絡連結 | `page_name`、`placement`；商品頁另含 `item_id`、`item_name`；租賃卡片另含 `rental_item` |
| `rental_booking_click` | 點租賃頁頂部或品項預約連結 | `page_name`、`placement`；品項連結另含 `rental_item` |
| `share` | 點文章 LINE／Facebook 分享連結 | `method`、`content_type=article`、`item_id`（文章路徑） |

`placement`：`header`、`footer`、`product_cta`、`rental_card`、`rental_booking`、`search_empty`、`content`。

`item_list_id`：`home_featured`、`home_category`、`category`、`brand`、`search_results`、`related_products`。

文章 LINE 分享只送 `share`，不列入聯絡店家的 `line_click`。分享代表點擊分享入口，預約代表開啟表單，電話代表點擊撥號，均不代表已成功分享、完成預約或接通。

既有搜尋 `search` 與 AI 問答 `aid_chat_*` 維持原設定。沒有新增補助試算或 Word 下載追蹤。

## GA4 後台驗證

上線後以 Tag Assistant／DebugView 驗證上述事件及參數。程式測試只能確認送出邏輯，不能保證 GA4 已接收到資料。

若需用報表分析按鈕位置與租賃品項，建立事件範圍自訂維度 `placement`、`rental_item`（沿用既有 `page_name` 設定如有）。自訂維度及重要事件設定需在 GA4 後台另行完成；本站沒有修改後台設定。

執行 `node scripts/test_analytics.cjs` 檢查分流、商品來源及預約參數。
