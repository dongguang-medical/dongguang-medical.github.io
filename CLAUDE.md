# 東光醫療器材官網

台南東光醫療器材行的純靜態官網，部署在 GitHub Pages（main 分支）。

## 網站怎麼組成

- 首頁、分類頁、品牌頁、商品頁、租借頁、補助頁、文章頁與 `sitemap.xml` 都由 `scripts/build_catalog.py` 產生（Python 標準庫）。
  這些頁面的文字與版面要改產生器，不要直接改產出的 HTML——下次建置會被覆蓋。
- `about/index.html`（關於我們）是手刻頁，內容直接改它；頁首頁尾由產生器的 `sync_about_chrome()` 同步。
- 樣式在 `assets/css/`；改了樣式，產生器會自動更新版本號。
- 字級一律用 `design-system.css` 的 `--font-size-*` 變數（rem，sm 14／base 16／md 18／lg 22／xl 28／2xl 32／3xl 40px），
  不要再寫死 px 或 rem 數字（隨螢幕縮放的標題用 `clamp(var(--font-size-…), …vw, var(--font-size-…))`）；全站放大縮小改這組變數即可。
- 商品展示卡（`.cat-card`，首頁、分類頁、品牌頁、商品頁相關商品共用）的樣式只寫在 `assets/css/product-card.css`，
  檔案開頭的 `--card-*` 變數控制照片比例、字級與卡片間距；要改卡片外觀改這個檔，不要在各頁另外覆寫。
- 右下角的補助問答懸浮球：程式是 `tainan-aid-rag` 專案打包好的 `assets/js/rag-widget.js`，不要直接改；
  顏色、大小、間距等外觀改 `assets/css/design-system.css` 最下面 `tainan-aid-chat` 區塊的 `--tac-*` 參數。
- 商品資料在 `content/products/*.md`，由後台（Sveltia CMS，`admin/`）維護，欄位契約見產生器開頭註解與 `docs/商品內容整理規則.md`。
- 文章專區（`/articles/`）的文章在 `content/articles/*.md`，同樣由後台維護、由產生器產生列表頁與文章頁。
  撰寫文章（含每日排程）照 `docs/文章撰寫規則.md`，題目從 `docs/文章題目清單.md` 依序取，寫好直接發布（`published: true`）。
- 改完可跑 `python3 scripts/build_catalog.py` 重建；main 上的 CI 也會自動重建並提交產出。

## 色彩修改規則

- 任何涉及顏色的新增或修改（包含生成模擬圖與撰寫 CSS），都必須先查閱 `assets/css/design-system.css` 的色彩變數與註解，再決定沿用既有設定或建立新設定。
- 色彩變數分兩層：「色票」`--palette-*` 是實際色碼，只在 `design-system.css` 出現；寫 CSS 一律用「用途」變數：
  文字 `--text-*`、底色 `--bg-*`、線條 `--line-*`、裝飾 `--accent`。橘色字用 `--text-accent`，
  實心按鈕用 `--bg-button`（品牌橘）配 `--text-on-color`，滑過用 `filter: var(--hover-darken)`（調暗 8%，不另設顏色）；文字不要用 `--accent`（裝飾專用）。
  淺色底只有一個淡橘底 `--bg-tint`（品牌橘 8%＋白，由 `color-mix()` 算出）；放在淡橘底上的東西改用白底 `--bg-card`，不要再疊淡橘。
- 既有變數符合用途時直接沿用，不要另寫相同或近似的色碼；確有不同用途時才新增具語意的變數，並註明用途與影響範圍。全站共用色彩放在 `design-system.css`，僅限單頁或元件的設定則放在對應樣式的作用範圍內。
- 修改後確認文字與底色的對比，以及對其他頁面、互動狀態的影響。

## 分支

修改直接提交並推送到 main，不用另開分支、也不用開 PR（推上 main 就會上線）。
LINE 修改請求不適用這條，照下方守則與它自己的預覽流程走。

## LINE 修改請求守則

> 只適用於 `.github/workflows/line-request.yml`（店裡的人透過 LINE 提出修改）執行時。
> 人在本機開發時不受這一段限制。

**可以改**：網站上的文字、排版、樣式、聯絡資訊、營業時間、關於我們，以及產生這些頁面的 `scripts/build_catalog.py` 裡對應的文字與版面。
補助試算（`/subsidy/`）也可以改，包含品項、給付上限、使用年限、部分負擔比率等法規數字（`assets/js/subsidy.js`）與頁面說明；
法規數字照對方寫的改，summary 列出改了哪些品項或數字、改前改後各是多少。

**不可以改**（遇到就 refused，並說明原因）：
- `admin/`（後台）、`.github/`（自動化設定）、`CLAUDE.md` 本身（這三項與下方的商品資料、網域 `CNAME`、`robots.txt` 就算改了也會被工作流程自動還原）
- `content/products/` 的商品資料：請對方改用商品管理後台，說明文件在 `docs/商品管理後台使用說明.md`
- 追蹤碼（GA4）、網域、`robots.txt`、任何金鑰或帳號設定

全站調整（換顏色、換字體、調整整體間距）也可以做：每件修改都會先出預覽，提出的人確認後在 LINE 按［上線］才會生效。

**做法**：
- 只做對方要求的那件事，不順手「優化」其他地方。
- 顏色、字體、間距優先改 `assets/css/design-system.css` 的變數（換品牌色改「色票」`--palette-orange` 這組；只換某個用途，例如頁面底色，就改 `--bg-page` 的值），
  不要逐頁替換寫死的值。換色時留意文字與底色的對比，若新顏色會讓字變難讀，在 summary 提醒。
- 牽動範圍大的修改（全站換色、刪掉整個區塊或頁面），summary 要講清楚影響到哪些地方。
- 要求不清楚時（例如「那個字改大一點」但不知道是哪裡）就 refused，reason 寫出要反問的問題；不要猜。
- 對方表示要放棄這件修改時回報 cancel，不改檔案；系統會再跟對方確認。
- 對方說預覽沒問題、要上線時，不用再改任何東西：回報 nochange，summary 簡短說明可以按［上線］。不要叫對方去找網站負責人。
- 電話、地址、營業時間、價格這類事實，照對方寫的改，不自行補充或推測。
- summary 寫給不懂程式的店員看：改了哪裡、看起來會怎樣，2～4 句白話。
