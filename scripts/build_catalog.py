#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_catalog.py
────────────────
靜態商品目錄產生器（僅使用 Python 標準庫）。

讀取 content/products/<slug>.md（YAML frontmatter + Markdown 內文），產出：

  index.html（網站根目錄）       首頁＝完整商品目錄（資訊列 + 搜尋 + 九大分類 + 聯絡資訊）
  catalog/index.html            轉址頁（舊網址 → 首頁）
  catalog/search-index.json     前端搜尋用輕量索引
  category/<分類名>/index.html   分類頁（九大分類各一頁，含空分類）
  product/<slug>/index.html     商品頁（圖庫、價格、規格表、說明、CTA、麵包屑、相關商品）
  articles/index.html           文章列表（讀 content/articles/*.md，新的在前）
  articles/<slug>/index.html    文章頁
  subsidy/guide/index.html      民眾版長照補助指南（總覽，三張小卡連到下面兩頁與輔具挑選指南）
  subsidy/guide/apply/index.html  長照補助指南：申請資格與流程
  subsidy/guide/calculate/index.html  長照補助指南：金額與計算（三件事、可選的核定單與試算、兩樣一起買的範例）
  assistive/guide/index.html    輔具挑選指南（三個問題帶到輔具與居家改善）
  rental/index.html             租賃專區（點品項跳出介紹卡片）
  rental/<代稱>/index.html       租賃輔具介紹頁（與彈出卡片同一份內容，讀 content/aids.json＋content/rental.json）
  subsidy/tool/index.html       長照補助文件生成工具（試算＋產生給付證明暨契約書）
  about/index.html              關於我們

版面固定的頁面（首頁、關於我們、補助指南、輔具挑選指南）的 HTML 在 scripts/templates/，
見下方「範本與頁首標題組」。
  sitemap.xml                   首頁 + 分類 + 品牌 + 商品頁 + 文章 + 租賃輔具介紹頁

用法：
  python3 scripts/build_catalog.py        # 在 repo 任意位置執行皆可

frontmatter 欄位契約（與內容編輯流程共用，勿任意更改）：
  name(必填)、category(必填，九選一)、subcategory、price、brand、
  has_variants(布林，後台「有多種價格」開關；關閉時忽略 variants)、
  variants(label/price 清單，多規格商品用；有填則 price 由此推導)、
  specs(label/value 清單)、images(路徑清單，相對網站根目錄)、published(預設 true)

文章 frontmatter（content/articles/<slug>.md，內文為 Markdown）：
  title(必填)、cover(封面圖路徑：列表卡片、分享縮圖與文章頁標題下方的大圖)、
  summary(列表與搜尋結果的摘要，空白時取內文開頭)、
  related_products(相關商品的代碼清單，即 content/products/ 的檔名)、published(預設 true)。
  封面夠橫（ARTICLE_COVER_MIN_RATIO）時文章頁標題上方會放封面大圖；內文最後一段若是
  「封面照片來源：…」，會一併移到圖下當圖說（原稿不用改）。
  沒有日期欄位：建立日期（排序）與最後更新日期（顯示）都由 git 紀錄算出，見 git_dates()
"""

import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

# ── 常數 ────────────────────────────────────────────────

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "content" / "products"
ARTICLES_DIR = ROOT / "content" / "articles"
ARTICLES_TITLE = "文章專區"  # 列表頁標題、麵包屑與頁尾連結共用
BASE_URL = "https://dongguang-medical.com"

def _content_hash(paths):
    """依檔案內容算版本號。

    換行字元先正規化成 LF：Windows 的 git checkout 會把文字檔
    轉成 CRLF，CI 的 Linux 則是 LF。直接雜湊原始位元組會讓
    兩邊算出不同的號碼，產生的頁面就會來回跳。
    """
    blob = b"".join(
        (ROOT / f).read_bytes().replace(b"\r\n", b"\n")
        for f in paths if (ROOT / f).is_file()
    )
    return hashlib.md5(blob).hexdigest()[:10]


# CSS 版本號（內容雜湊）：附加於樣式連結的 ?v=，
# 樣式一有變動網址就不同，訪客瀏覽器不會再拿到舊快取
CSS_VERSION = _content_hash(
    "assets/css/" + f
    for f in ("design-system.css", "intro.css", "catalog.css", "product-card.css", "subsidy.css")
)
# 補助試算頁的資產版本號（前端程式與 Word 範本）：只影響 /subsidy/tool/，
# 不與全站 CSS 版本綁在一起，範本更新時才不會白白讓所有頁面的樣式失效
SUBSIDY_ASSET_VERSION = _content_hash((
    "assets/js/subsidy.js",
    "assets/templates/certificate-template.json",
))
SITE_NAME = "東光醫療器材"
SITE_NAME_FULL = "台南東光醫療器材"  # 頁首、頁尾顯示用店名
PLACEHOLDER = "assets/images/placeholder.svg"
LOGO = "assets/images/logo.png"

# 洽詢電話（全站統一使用店面實際電話）
PHONE_DISPLAY = "(06) 290-7244"
PHONE_TEL = "062907244"

# 租賃預約詢問表單（Google 表單，店裡帳號維護）。
# 卡片連結會在 RENTAL_FORM_PREFILL 後面接上品項名稱，讓表單的「想租的品項」自動選好；
# 表單裡該題的選項文字須與 content/rental.json 的品項名稱一字不差，才帶得進去。
RENTAL_FORM_URL = "https://forms.gle/znqtTEtG6uCsbNHo9"
RENTAL_FORM_PREFILL = ("https://docs.google.com/forms/d/e/"
                       "1FAIpQLSfBj6VuxTzPQbzPh631p8mX7qGQxQ4k0nlDJifYUF7Q7CdLow/"
                       "viewform?usp=pp_url&entry.1370332914=")

# 販售藥商（東光自己）的法定資訊。每個商品都一樣，因此存在這裡由程式附在
# 各商品「法定標示」區塊下方，不逐項寫進 frontmatter。
STORE_REGULATORY = """
販售藥商：東光儀器有限公司
藥商地址：台南市東區崇德路 677、679 號
藥商許可執照字號：南市衛藥販字第6221011898號
諮詢專線：0911465368
消費者使用前應詳閱產品說明書。
"""

# 商品頁電話按鈕下方的門市提示（後台的商品預覽也用這一行）
PRODUCT_CTA_SUB = "門市：崇德路 677 號（台南市立醫院對面）・營業 9:30–21:30"

# 蝦皮總開關。關閉時全站不出現任何蝦皮連結（頁首資訊列、頁尾圖示、商品頁
# 下單按鈕），商品卡片的「線上可購」標記也一併隱藏——沒有可下單的去處時，
# 那個標記等於在騙人。商品的 shopee_url 資料不動，改回 True 就全部回來。
SHOPEE_ENABLED = False
SHOPEE_SHOP_URL = "https://shopee.tw/shop/8642264"

# Google Analytics 4。改追蹤碼只需改這裡，全站頁面一起生效。
# 只有正式網域、真人瀏覽器、非內部人員才載入 GA，避免自己人灌水：
# - 本機、pages.dev 預覽站等非正式網域不送資料
# - 自動控制的瀏覽器（AI 工具、自動化檢查，navigator.webdriver 為 true）不送資料
# - 內部人員：用該裝置的瀏覽器開一次 ?staff=1 就記住、不再送資料；?staff=0 取消
# gtag() 仍照常定義，事件 JS 呼叫它不會出錯，只是資料留在本機不送出。
GA_MEASUREMENT_ID = "G-JYEZY3YK74"
GA_HOSTS = ["dongguang-medical.com", "www.dongguang-medical.com"]
GA_TAG = f"""  <!-- Google tag (gtag.js) -->
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    (function () {{
      var staff = false;
      try {{
        var m = /[?&]staff=([01])(?:&|$)/.exec(location.search);
        if (m) {{
          if (m[1] === '1') localStorage.setItem('dg_staff', '1');
          else localStorage.removeItem('dg_staff');
          alert(m[1] === '1' ? '已標記為內部人員：這個瀏覽器之後不會計入網站流量統計。'
                             : '已取消內部人員標記：這個瀏覽器會重新計入網站流量統計。');
        }}
        staff = localStorage.getItem('dg_staff') === '1';
      }} catch (e) {{}}
      if (staff || navigator.webdriver || {GA_HOSTS!r}.indexOf(location.hostname) === -1) return;
      var s = document.createElement('script');
      s.async = true;
      s.src = 'https://www.googletagmanager.com/gtag/js?id={GA_MEASUREMENT_ID}';
      document.head.appendChild(s);
      gtag('js', new Date());
      gtag('config', '{GA_MEASUREMENT_ID}');
    }})();
  </script>"""

# 九大分類（固定順序）：名稱、簡介、代表圖
CATEGORIES = [
    ("行動輔具", "輪椅、電動代步車、助行器、拐杖與相關配件"),
    ("臥床照護", "電動照護床、氣墊床、移位輔具、管路與臥床照護用品"),
    ("衛浴與居家安全", "便盆椅、洗澡椅、安全扶手、無障礙改善與沐浴清潔"),
    ("呼吸照護", "氧氣製造機、抽痰機、噴霧器、陽壓呼吸器與洗鼻器"),
    ("健康量測", "血壓計、血糖機、體溫計、血氧濃度計等居家量測儀器"),
    ("復健理療", "熱敷墊、電療機、紅外線治療儀、復健器材與護具"),
    ("照護耗材", "成人紙尿褲、看護墊、敷料人工皮、紗布棉棒等消耗品"),
    ("營養保健", "成人營養補充、特殊配方與血糖管理營養品"),
    ("其他", "診所與醫護設備、急救器材、醫療器械與居家生活用品"),
]
CATEGORY_NAMES = [c[0] for c in CATEGORIES]

# 提供方式與購買方式的合法值（與 admin/config.yml 一致）
OFFERINGS = ["線上選購", "門市洽詢"]
SUBSIDIES = ["長照2.0輔具補助", "身障輔具補助"]

PLACEHOLDER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300">
  <rect width="400" height="300" fill="#f0f0f0"/>
  <rect x="150" y="100" width="100" height="80" rx="8" fill="#d0d0d0"/>
  <circle cx="175" cy="125" r="15" fill="#b0b0b0"/>
  <polygon points="150,180 185,140 215,165 240,145 280,180" fill="#c0c0c0"/>
  <text x="200" y="220" font-family="sans-serif" font-size="14" fill="#999" text-anchor="middle">暫無圖片</text>
</svg>
"""


def esc(s):
    return html.escape(str(s), quote=True)


def url_path(path):
    """網站絕對路徑（percent-encode 中文），path 不含開頭斜線。"""
    return "/" + quote(path)


# ── frontmatter 解析（簡易 YAML 子集，不依賴外部套件） ──────────

_KEY_RE = re.compile(r"^([A-Za-z_][\w-]*):\s*(.*)$")


def _strip_comment(val):
    return re.sub(r"\s+#.*$", "", val).strip()


def _scalar(val):
    val = val.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
        return val[1:-1]
    return val


def parse_frontmatter(text):
    """回傳 (dict, body)。

    支援：純量、字串清單、label/value 物件清單，以及 YAML 的區塊字串（`|`）。
    區塊字串是給整段多行文字用的（如法規標示），後台的多行輸入框存檔時也會
    寫成這個格式，因此必須讀得回來。
    """
    if not text.startswith("---"):
        return {}, text.strip()
    lines = text.split("\n")
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, text.strip()

    data = {}
    cur_list = None   # 目前累積中的清單
    cur_dict = None   # 清單中累積中的物件項目
    block_key = None  # 目前累積中的區塊字串
    block_lines = []

    def close_block():
        """把累積的區塊字串收進 data，去掉尾端空行。"""
        while block_lines and not block_lines[-1].strip():
            block_lines.pop()
        data[block_key] = "\n".join(block_lines)

    for raw in lines[1:end]:
        # 區塊字串優先處理：內容裡的空行與 # 都是文字，不能當空行或註解略過
        if block_key is not None:
            if not raw.strip():
                block_lines.append("")
                continue
            if len(raw) - len(raw.lstrip(" ")) >= 2:
                block_lines.append(raw[2:])
                continue
            close_block()
            block_key, block_lines = None, []

        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        m = _KEY_RE.match(line)

        if indent == 0 and m:                       # 頂層 key
            key, val = m.group(1), _strip_comment(m.group(2))
            cur_dict = None
            if val.startswith("|"):                  # 區塊字串，內容在後續縮排行
                block_key, block_lines = key, []
                cur_list = None
                continue
            if val in ("", "[]"):
                data[key] = []                       # 可能接續清單項目
                cur_list = data[key] if val == "" else None
            else:
                data[key] = _scalar(val)
                cur_list = None
        elif line.startswith("- ") or line == "-":   # 清單項目
            if cur_list is None:
                continue
            item = line[1:].strip()
            dm = _KEY_RE.match(item)
            if dm:                                   # 物件項目（如 specs）
                cur_dict = {dm.group(1): _scalar(_strip_comment(dm.group(2)))}
                cur_list.append(cur_dict)
            else:
                cur_dict = None
                if item:
                    cur_list.append(_scalar(_strip_comment(item)))
        elif indent > 0 and m and cur_dict is not None:  # 物件的後續欄位
            cur_dict[m.group(1)] = _scalar(_strip_comment(m.group(2)))

    body = "\n".join(lines[end + 1:]).strip()
    return data, body


# ── Markdown → HTML（段落／粗體／清單／子標題／表格） ─────────────────

# 文章裡以這個字樣開頭的段落是寫給店員的待補充備註（AI 草稿留的），網站上不顯示，
# 後台預覽會用醒目的底色標出來（admin/preview.js 的 STAFF_NOTE_MARK）
STAFF_NOTE_MARK = "【待店員補充"

_BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
# 後台插入圖片時可能帶標題：![說明](網址 "標題")，標題不顯示，但要認得
_IMG_RE = re.compile(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)')
_IMG_ESC_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+&quot;.*?&quot;)?\)")
# 斜體：後台的斜體鈕存成 _文字_ 或 *文字*；前後不能緊貼英數字（中文可以），網址、檔名裡的底線才不會被誤判
_ITALIC_RE = re.compile(r"(?<![\w*])([*_])(?=\S)(.+?)(?<=\S)\1(?![\w*])", re.ASCII)
_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_UL_ITEM_RE = re.compile(r"^[-*]\s+")
_OL_ITEM_RE = re.compile(r"^\d+[.、]\s*")
# 表格（GitHub 寫法）：每一行都以 | 開頭，第二行是 |---|:---:|---:| 這種分隔列（冒號決定對齊）
_TABLE_SEP_CELL_RE = re.compile(r"^:?-{3,}:?$")


def _table_cells(line):
    """| a | b | → ['a', 'b']；儲存格內要放 | 時寫成 \\|。"""
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)]


def _is_table(lines):
    return (len(lines) >= 2 and all(ln.lstrip().startswith("|") for ln in lines)
            and all(_TABLE_SEP_CELL_RE.match(c) for c in _table_cells(lines[1])))


def _table_html(lines):
    """表格外面包一層 .md-table：手機上欄位放不下時可以左右滑，不會把整頁撐寬。
    標題列第一格空白時，第一欄是各列的項目名稱（例如「特點」「適合誰」），輸出成 <th scope="row">。"""
    head = _table_cells(lines[0])
    aligns = []
    for c in _table_cells(lines[1]):
        a = ("center" if c.startswith(":") and c.endswith(":")
             else "right" if c.endswith(":") else "")
        aligns.append(f' style="text-align:{a}"' if a else "")
    n = len(head)
    aligns = (aligns + [""] * n)[:n]
    row_heads = head[0] == ""

    def row(cells, tag):
        cells = (cells + [""] * n)[:n]   # 欄數不齊時補空格或截掉，以標題列為準
        out = []
        for i, (c, al) in enumerate(zip(cells, aligns)):
            if tag == "td" and i == 0 and row_heads:
                out.append(f'<th scope="row"{al}>{_inline(c)}</th>')
            else:
                out.append(f"<{tag}{al}>{_inline(c)}</{tag}>")
        return "<tr>" + "".join(out) + "</tr>"

    body = "".join(row(_table_cells(ln), "td") for ln in lines[2:])
    return (f'<div class="md-table"><table><thead>{row(head, "th")}</thead>'
            f'<tbody>{body}</tbody></table></div>')


def _inline(text):
    out = esc(text)
    out = _BOLD_RE.sub(r"<strong>\1</strong>", out)
    out = _ITALIC_RE.sub(r"<em>\2</em>", out)
    # 圖片要比連結先換：![說明](網址) 去掉驚嘆號後就是連結的寫法
    out = _IMG_ESC_RE.sub(r'<img src="\2" alt="\1" loading="lazy" decoding="async">', out)
    out = _LINK_RE.sub(_md_link, out)
    return out


def _md_link(m):
    """Markdown 連結：句中連結一律 .link-text；外部網址另外開新分頁並加 ↗（.link-ext）。"""
    text, href = m.group(1), m.group(2)
    if href.startswith(("http://", "https://")):
        return f'<a class="link-text link-ext" href="{href}" target="_blank" rel="noopener">{text}</a>'
    return f'<a class="link-text" href="{href}">{text}</a>'


def md_to_html(md, min_heading=3):
    """min_heading：內文標題最大能到幾級。商品頁的商品名是 h1、區塊標題是 h2，
    內文從 h3 起；文章頁只有文章標題是 h1，內文可以用 h2。"""
    if not md:
        return ""
    blocks = re.split(r"\n\s*\n", md.strip())
    parts = []
    for block in blocks:
        lines = [ln.rstrip() for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        if lines[0].lstrip().startswith(STAFF_NOTE_MARK):
            continue          # 給店員的待補充備註，只在後台預覽看得到
        if _is_table(lines):
            parts.append(_table_html(lines))
        elif all(_UL_ITEM_RE.match(ln) for ln in lines):
            items = "".join(
                f"<li>{_inline(_UL_ITEM_RE.sub('', ln))}</li>" for ln in lines)
            parts.append(f"<ul>{items}</ul>")
        elif all(_OL_ITEM_RE.match(ln) for ln in lines):
            items = "".join(
                f"<li>{_inline(_OL_ITEM_RE.sub('', ln))}</li>" for ln in lines)
            parts.append(f"<ol>{items}</ol>")
        elif lines[0].startswith("#"):
            hashes = len(lines[0]) - len(lines[0].lstrip("#"))
            level = max(min(hashes + min_heading - 2, 4), min_heading)
            text = lines[0].lstrip("#").strip()
            parts.append(f"<h{level}>{_inline(text)}</h{level}>")
        else:
            parts.append("<p>" + "<br>\n".join(_inline(ln) for ln in lines) + "</p>")
    return "\n".join(parts)


def md_to_text(md, limit=150):
    """給 meta description 用的純文字摘要。"""
    text = _IMG_RE.sub("", md or "")
    text = _LINK_RE.sub(r"\1", text)   # 連結只留文字，不把網址印進摘要
    text = re.sub(r"[#*>`\[\]()\-|]", "", text)
    text = re.sub(r"\s+", "", text)
    return text[:limit]


# ── 讀取商品 ────────────────────────────────────────────

def load_taxonomy():
    """分類階層的唯一真相來源，用來驗證商品沒有用到已被更名／併走的子分類。"""
    pairs = set()
    path = ROOT / "scripts" / "data" / "taxonomy.tsv"
    if not path.is_file():
        return pairs          # 沒有階層檔時只做主分類檢查，不擋建置
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            cat, _, sub = line.partition("\t")
            pairs.add((cat.strip(), sub.strip()))
    return pairs


def load_brands():
    """{代碼: {…}}。品牌是獨立 collection，商品以代碼指向它。

    代碼就是檔名（後台新增品牌時由名稱自動產生、之後不變），也是品牌頁網址；
    舊資料若還留著 slug 欄位，仍以它為準。
    """
    brands = {}
    brand_dir = ROOT / "content" / "brands"
    if not brand_dir.is_dir():
        return brands
    for md_file in sorted(brand_dir.glob("*.md")):
        fm, _ = parse_frontmatter(md_file.read_text(encoding="utf-8"))
        slug = str(fm.get("slug", "")).strip() or md_file.stem
        name = str(fm.get("name", "")).strip()
        if not name:
            print(f"⚠️  brands/{md_file.name}：缺少 name，略過", file=sys.stderr)
            continue
        brands[slug] = {
            "slug": slug,
            "name": name,
            "url": f"/brand/{quote(slug)}/",
        }
    return brands


def load_products(brands, taxonomy=None):
    taxonomy = taxonomy if taxonomy is not None else load_taxonomy()
    products = []
    if not CONTENT_DIR.is_dir():
        print(f"⚠️  找不到 {CONTENT_DIR}", file=sys.stderr)
        return products
    for md_file in sorted(CONTENT_DIR.glob("*.md")):
        fm, body = parse_frontmatter(md_file.read_text(encoding="utf-8"))

        def s(key):
            v = fm.get(key, "")
            return v.strip() if isinstance(v, str) else ""

        published = str(fm.get("published", "true")).strip().lower()
        if published in ("false", "no", "0"):
            continue

        name = s("name")
        if not name:
            print(f"⚠️  {md_file.name}：缺少 name，略過", file=sys.stderr)
            continue

        # 分類是單一欄位「主分類/子分類」，在此拆開供頁面使用
        taxonomy_value = s("taxonomy")
        category, _, subcategory = taxonomy_value.partition("/")
        if category not in CATEGORY_NAMES:
            print(f"⚠️  {md_file.name}：分類「{taxonomy_value}」不在九大分類中，略過",
                  file=sys.stderr)
            continue
        # 子分類被更名或併走時，舊值會靜靜地在站上長出一個孤兒分頁，在此攔下
        if taxonomy and (category, subcategory) not in taxonomy:
            print(f"⚠️  {md_file.name}：子分類「{category}/{subcategory}」不在 "
                  f"taxonomy.tsv 中，可能是更名後未更新", file=sys.stderr)

        brand_slug = s("brand")
        brand = brands.get(brand_slug, {}).get("name", "")
        if brand_slug and not brand:
            print(f"⚠️  {md_file.name}：找不到品牌「{brand_slug}」，"
                  f"請確認 content/brands/ 內有對應資料", file=sys.stderr)

        specs = [d for d in fm.get("specs", []) or []
                 if isinstance(d, dict) and d.get("label")]

        # 規格與價格一對一。有 variants 時，商品的價格區間由此推導，
        # 不再另外維護上下限欄位——只有一份資料就不會對不起來。
        # 後台的「有多種價格」開關關著時，款式欄位是藏起來的，店員看不到，
        # 裡面殘留的舊資料就不能再影響網站上的價錢。
        has_variants = str(fm.get("has_variants", "false")).strip().lower() \
            in ("true", "yes", "1")
        variants = [{"label": d["label"], "price": parse_price(d.get("price"))}
                    for d in (fm.get("variants", []) or [] if has_variants else [])
                    if isinstance(d, dict) and d.get("label")]
        variant_prices = [v["price"] for v in variants if v["price"] is not None]
        if variant_prices:
            price, price_max = min(variant_prices), max(variant_prices)
        else:
            price = price_max = parse_price(fm.get("price"))
        images = [str(p).lstrip("/") for p in fm.get("images", []) or []
                  if isinstance(p, str) and p.strip()]

        offering = [o for o in fm.get("offering", []) or [] if o in OFFERINGS] \
            or ["門市洽詢"]
        subsidy = [x for x in fm.get("subsidy", []) or [] if x in SUBSIDIES]

        products.append({
            "slug": md_file.stem,
            "name": name,
            "category": category,
            "subcategory": subcategory,
            # price 是數字（供排序與結構化資料），price_text 是顯示用的「NT$3,500」
            "price": price,
            "price_max": price_max,
            "price_text": format_price(price, price_max),
            "variants": variants,
            # 法定標示（許可證字號、品名、持證藥商、製造廠與地址），整段原文照登。
            # 非管制品（碗盤、保健食品等）留空，前台就不顯示該區塊。
            "regulatory": str(fm.get("regulatory", "") or "").strip(),
            "brand": brand,
            "brand_slug": brand_slug if brand else "",
            "offering": offering,
            "rental_price": s("rental_price"),
            # 只在「提供方式」含網購時才有意義，商品頁據此顯示蝦皮購買按鈕
            "shopee_url": s("shopee_url"),
            # 租賃改成獨立開關，不再混在提供方式裡
            "rentable": str(fm.get("rentable", "false")).strip().lower()
                        in ("true", "yes", "1"),
            "subsidy": subsidy,
            "specs": specs,
            "images": images,
            "featured": str(fm.get("featured", "false")).strip().lower()
                        in ("true", "yes", "1"),
            "body": body,
            "url": f"/product/{quote(md_file.stem)}/",
        })
    return products


TAIPEI = timezone(timedelta(hours=8))


def git_dates(path):
    """文章的 (建立日期, 最後更新日期)，台灣時間，由 git 紀錄算出。後台每次存檔都是一次提交，
    所以不必讓店員填日期：第一次提交是建立日、最後一次提交是更新日。

    還沒提交或有未提交的修改（本機編輯中）時，更新日算今天（沒提交過的話建立日也是今天）。
    不在 git 裡、或 git 不能用時回傳 (None, None)。
    CI 的 checkout 必須抓完整歷史（fetch-depth: 0；可搭配 filter: blob:none），
    淺層 clone 會把舊檔案都算成最近一次提交的日期。
    """
    rel = str(path.relative_to(ROOT))

    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.split()

    def day(ts):
        return datetime.fromtimestamp(int(ts), TAIPEI).date()

    try:
        dirty = git("status", "--porcelain", "--", rel)
        # 不加 --follow：追改名要比對舊檔內容，CI 的 blob:none clone 會為此逐一下載舊檔。
        # 文章檔名（代碼）建立後不會變，用不到追改名
        stamps = git("log", "--format=%ct", "--", rel)   # 新到舊
    except (OSError, subprocess.CalledProcessError):
        return None, None
    today = datetime.now(TAIPEI).date()
    created = day(stamps[-1]) if stamps else today
    updated = today if dirty or not stamps else day(stamps[0])
    return created, updated


def load_articles():
    """已發布的文章，依建立日期新的在前（不依更新日期，改個錯字不會讓舊文章跳到最上面）。
    同一天的依檔名排，順序才不會每次建置亂跳。"""
    articles = []
    if not ARTICLES_DIR.is_dir():
        return articles
    for md_file in sorted(ARTICLES_DIR.glob("*.md")):
        fm, body = parse_frontmatter(md_file.read_text(encoding="utf-8"))
        published = str(fm.get("published", "true")).strip().lower()
        if published in ("false", "no", "0"):
            continue
        title = str(fm.get("title", "") or "").strip()
        if not title:
            print(f"⚠️  articles/{md_file.name}：缺少 title，略過", file=sys.stderr)
            continue
        created, updated = git_dates(md_file)
        if created is None:
            # git 不能用時退回檔名開頭的日期（後台新增的文章檔名是 YYYYMMDD-亂數）
            m = re.match(r"(\d{4})(\d{2})(\d{2})-", md_file.stem)
            created = updated = (date(int(m[1]), int(m[2]), int(m[3])) if m
                                 else datetime.now(TAIPEI).date())
        cover = str(fm.get("cover", "") or "").strip().lstrip("/")
        # 沒寫摘要時取內文第一段（略過開頭的標題、圖片），不把整篇擠成一行
        first_para = next((b for b in re.split(r"\n\s*\n", body)
                           if md_to_text(b) and not b.lstrip().startswith("#")), "")
        summary = (str(fm.get("summary", "") or "").strip()
                   or md_to_text(first_para, 80))
        related = [str(x).strip() for x in fm.get("related_products", []) or []
                   if isinstance(x, str) and x.strip()]
        articles.append({
            "slug": md_file.stem,
            "title": title,
            "created": created,   # 建立日期：列表排序用
            "updated": updated,   # 最後更新日期：頁面上顯示的日期
            "cover": cover,
            "summary": summary,
            "related": related,   # 右欄「相關商品」，存商品代碼（檔名）
            "body": body,
            "url": f"/articles/{quote(md_file.stem)}/",
        })
    articles.sort(key=lambda a: a["slug"])
    articles.sort(key=lambda a: a["created"], reverse=True)
    return articles


# ── 共用頁面外框（與 index.html 形象頁同一設計語彙） ──────────────

MAPS_URL = "https://maps.app.goo.gl/oTmmQYBDbMYAwQVXA"

# 同一間店在別的平台上的檔案，供首頁 JSON-LD 的 sameAs 使用。
# Google 商家用 CID 形式的正式網址（取自地圖網址裡的 ftid
# 0x346e7422043970a5:0x7baa323c30ecc871，後半轉十進位），不用會過期的分享短網址
GOOGLE_BUSINESS_URL = "https://maps.google.com/?cid=8910990046806198385"
FACEBOOK_URL = ("https://www.facebook.com/p/"
                "%E6%9D%B1%E5%85%89%E9%86%AB%E7%99%82%E5%99%A8%E6%9D%90-"
                "100063838362289/")

# 蝦皮連結片段：SHOPEE_ENABLED 為 False 時整段變空字串，版面自動收合
BUSINESS_HOURS = "每日營業 9:30–21:30（週日 10:00–17:00）"  # 資訊列與手機選單共用

ICON_PHONE = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.69 12a19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 3.6 1.27h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L7.91 8.91A16 16 0 0 0 16 17l.91-.91a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 23.73 18z"/></svg>'
# LINE 官方標誌（來源：simple-icons），僅用於手機選單的「LINE 詢問」按鈕
ICON_LINE_BRAND = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M19.365 9.863c.349 0 .63.285.63.631 0 .345-.281.63-.63.63H17.61v1.125h1.755c.349 0 .63.283.63.63 0 .344-.281.629-.63.629h-2.386c-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63h2.386c.346 0 .627.285.627.63 0 .349-.281.63-.63.63H17.61v1.125h1.755zm-3.855 3.016c0 .27-.174.51-.432.596-.064.021-.133.031-.199.031-.211 0-.391-.09-.51-.25l-2.443-3.317v2.94c0 .344-.279.629-.631.629-.346 0-.626-.285-.626-.629V8.108c0-.27.173-.51.43-.595.06-.023.136-.033.194-.033.195 0 .375.104.495.254l2.462 3.33V8.108c0-.345.282-.63.63-.63.345 0 .63.285.63.63v4.771zm-5.741 0c0 .344-.282.629-.631.629-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63.346 0 .628.285.628.63v4.771zm-2.466.629H4.917c-.345 0-.63-.285-.63-.629V8.108c0-.345.285-.63.63-.63.348 0 .63.285.63.63v4.141h1.756c.348 0 .629.283.629.63 0 .344-.282.629-.629.629M24 10.314C24 4.943 18.615.572 12 .572S0 4.943 0 10.314c0 4.811 4.27 8.842 10.035 9.608.391.082.923.258 1.058.59.12.301.079.766.038 1.08l-.164 1.02c-.045.301-.24 1.186 1.049.645 1.291-.539 6.916-4.078 9.436-6.975C23.176 14.393 24 12.458 24 10.314"/></svg>'

SHOPEE_INFOBAR_LINK = (f"""
        <a class="intro-infobar-shopee" href="{SHOPEE_SHOP_URL}" target="_blank" rel="noopener">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>
          蝦皮<span class="intro-infobar-shopee-text"> 咚滋商城</span>
        </a>""" if SHOPEE_ENABLED else "")

SHOPEE_FOOTER_LINK = (f"""
          <a href="{SHOPEE_SHOP_URL}" target="_blank" rel="noopener" aria-label="蝦皮商城" title="蝦皮商城：咚滋商城">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M8.2 6.2C8.2 3.9 9.9 2 12 2s3.8 1.9 3.8 4.2"/><path d="M4.5 6.2h15l1 13.6a2.2 2.2 0 0 1-2.2 2.2H5.7a2.2 2.2 0 0 1-2.2-2.2z"/><path d="M14.6 10.9c-.5-.7-1.5-1.2-2.6-1.2-1.4 0-2.6.8-2.6 1.9 0 1.2 1.1 1.6 2.6 2 1.5.4 2.8.9 2.8 2.2 0 1.2-1.3 2-2.8 2-1.2 0-2.3-.5-2.8-1.3"/></svg>
          </a>""" if SHOPEE_ENABLED else "")


def nav_links():
    # 導覽列：九大商品分類＋租賃專區（綠色強調，排在「其他」之後）；
    # 關於我們由頁尾連結（聯絡資訊已由下方橘色資訊列常駐提供）
    return ([("首頁", "/")]
            + [(c, url_path(f"category/{c}/")) for c in CATEGORY_NAMES]
            + [("租賃專區", "/rental/")])


# 主分類 → 有商品的子分類（依 taxonomy.tsv 順序），main() 載入商品後填入，
# 供導覽列下拉選單與分類頁子分類區塊共用
NAV_SUBS = {}


def compute_nav_subs(products):
    have = {(p["category"], p["subcategory"]) for p in products
            if p["subcategory"]}
    subs = {c: [] for c in CATEGORY_NAMES}
    path = ROOT / "scripts" / "data" / "taxonomy.tsv"
    if not path.is_file():
        return subs
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        cat, _, sub = line.partition("\t")
        cat, sub = cat.strip(), sub.strip()
        if cat in subs and (cat, sub) in have:
            subs[cat].append(sub)
    return subs


def page_header(active_url=""):
    items = []
    for t, u in nav_links():
        classes = []
        if u == "/rental/":
            classes.append("nav-rental")
        if u == active_url:
            classes.append("active")
        cls = f' class="{" ".join(classes)}"' if classes else ""
        link = f'<a href="{u}"{cls}>{esc(t)}</a>'
        subs = NAV_SUBS.get(t, [])
        if subs:
            drop = "".join(f'<a href="{u}{quote(s)}/">{esc(s)}</a>'
                           for s in subs)
            items.append('<div class="intro-nav-item">'
                         f'{link}<div class="intro-nav-drop">{drop}</div></div>')
        else:
            items.append(f'<div class="intro-nav-item">{link}</div>')
    desktop = "\n        ".join(items)
    # 行動版選單：分「商品分類」「服務與資訊」兩組（首頁靠 logo 返回，不列入），
    # 所在頁標示 active；底部固定撥號與 LINE 按鈕。
    # 手機版頁尾不顯示文字連結，文章專區與關於我們放在選單裡
    def mob_link(t, u):
        classes = []
        if u == "/rental/":
            classes.append("nav-rental")
        if u == active_url:
            classes.append("active")
        cls = f' class="{" ".join(classes)}"' if classes else ""
        return f'<a href="{u}"{cls} onclick="closeMobileNav()">{esc(t)}</a>'
    links = [(t, u) for t, u in nav_links() if u != "/"]
    cat_links = [(t, u) for t, u in links if u != "/rental/"]
    more_links = ([(t, u) for t, u in links if u == "/rental/"]
                  + [("長照補助指南", "/subsidy/guide/"), (ARTICLES_TITLE, "/articles/"), ("關於我們", "/about/")])
    mobile = (
        '<div class="mnav-group">商品分類</div>\n      '
        + "\n      ".join(mob_link(t, u) for t, u in cat_links)
        + '\n      <div class="mnav-group">服務與資訊</div>\n      '
        + "\n      ".join(mob_link(t, u) for t, u in more_links))
    return f"""  <header class="intro-header">
    <div class="intro-header-inner">
      <a href="/" class="intro-logo" aria-label="{SITE_NAME_FULL} 首頁">
        <img src="/{LOGO}" alt="{SITE_NAME_FULL}" width="40" height="40">
        <div class="intro-logo-name">{SITE_NAME_FULL}</div>
      </a>
      <nav class="intro-nav" aria-label="主要導覽">
        {desktop}
      </nav>
      <button class="intro-hamburger" id="hamburger" aria-label="開啟選單" aria-expanded="false">
        <span></span><span></span><span></span>
      </button>
    </div>
    <div class="intro-infobar">
      <div class="intro-infobar-inner">
      <span class="intro-infobar-status" id="business-status" role="status" aria-live="polite" hidden>
        <span class="business-status-dot" aria-hidden="true"></span>
        <span class="business-status-text"></span>
      </span>
        <a class="intro-infobar-loc" href="{MAPS_URL}" target="_blank" rel="noopener">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
          崇德路677號<span class="intro-infobar-addr">（台南市立醫院對面）</span>
        </a>
        <a class="intro-infobar-tel" href="tel:{PHONE_TEL}">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.69 12a19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 3.6 1.27h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L7.91 8.91A16 16 0 0 0 16 17l.91-.91a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 23.73 18z"/></svg>
          {PHONE_DISPLAY}
        </a>
        <a class="intro-infobar-line" href="https://line.me/ti/p/~{PHONE_TEL}" target="_blank" rel="noopener">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>
          LINE<span class="intro-infobar-line-text"> {PHONE_TEL}</span>
        </a>
{SHOPEE_INFOBAR_LINK}
        <span class="intro-infobar-hours">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          {BUSINESS_HOURS}</span>
      </div>
    </div>
  </header>

  <nav class="intro-nav-mobile" id="mobile-nav" aria-label="行動版導覽">
    <div class="mnav-top">
      <span class="mnav-title">選單</span>
      <button type="button" class="mnav-close" aria-label="關閉選單" onclick="closeMobileNav()">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>
      </button>
    </div>
    <div class="mnav-scroll">
      {mobile}
    </div>
    <div class="mnav-contact">
      <div class="mnav-btns">
        <a class="mnav-btn mnav-btn-call" href="tel:{PHONE_TEL}">{ICON_PHONE}撥打電話</a>
        <a class="mnav-btn mnav-btn-line" href="https://line.me/ti/p/~{PHONE_TEL}" target="_blank" rel="noopener">{ICON_LINE_BRAND}LINE 詢問</a>
      </div>
    </div>
  </nav>
"""


PAGE_FOOTER = f"""  <footer class="intro-footer">
    <div class="intro-footer-inner">
      <div class="intro-footer-col intro-footer-brand-col">
        <div class="intro-footer-brand">
          <img src="/{LOGO}" alt="{SITE_NAME_FULL}" loading="lazy" width="36" height="36">
          <span class="intro-footer-brand-name">{SITE_NAME_FULL}</span>
        </div>
        <div class="intro-footer-social" aria-label="社群與購物連結">
          <a href="https://line.me/ti/p/~{PHONE_TEL}" target="_blank" rel="noopener" aria-label="LINE" title="LINE：{PHONE_TEL}">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" stroke="none"><path d="M19.365 9.863c.349 0 .63.285.63.631 0 .345-.281.63-.63.63H17.61v1.125h1.755c.349 0 .63.283.63.63 0 .344-.281.629-.63.629h-2.386c-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63h2.386c.346 0 .627.285.627.63 0 .349-.281.63-.63.63H17.61v1.125h1.755zm-3.855 3.016c0 .27-.174.51-.432.596-.064.021-.133.031-.199.031-.211 0-.391-.09-.51-.25l-2.443-3.317v2.94c0 .344-.279.629-.631.629-.346 0-.626-.285-.626-.629V8.108c0-.27.173-.51.43-.595.06-.023.136-.033.194-.033.195 0 .375.104.495.254l2.462 3.33V8.108c0-.345.282-.63.63-.63.345 0 .63.285.63.63v4.771zm-5.741 0c0 .344-.282.629-.631.629-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63.346 0 .628.285.628.63v4.771zm-2.466.629H4.917c-.345 0-.63-.285-.63-.629V8.108c0-.345.285-.63.63-.63.348 0 .63.285.63.63v4.141h1.756c.348 0 .629.283.629.63 0 .344-.282.629-.629.629M24 10.314C24 4.943 18.615.572 12 .572S0 4.943 0 10.314c0 4.811 4.27 8.842 10.035 9.608.391.082.923.258 1.058.59.12.301.079.766.038 1.08l-.164 1.02c-.045.301-.24 1.186 1.049.645 1.291-.539 6.916-4.078 9.436-6.975C23.176 14.393 24 12.458 24 10.314"/></svg>
          </a>
{SHOPEE_FOOTER_LINK}
          <a class="intro-footer-social-desktop" href="{FACEBOOK_URL}" target="_blank" rel="noopener" aria-label="Facebook" title="Facebook：{SITE_NAME}">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" stroke="none"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>
          </a>
          <a class="intro-footer-social-desktop" href="mailto:t2907244@seed.net.tw" aria-label="電子信箱" title="電子信箱：t2907244@seed.net.tw">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
          </a>
          <a class="intro-footer-social-mobile" href="tel:{PHONE_TEL}" aria-label="電話 {PHONE_DISPLAY}" title="電話：{PHONE_DISPLAY}">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.69 12a19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 3.6 1.27h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L7.91 8.91A16 16 0 0 0 16 17l.91-.91a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 23.73 18z"/></svg>
          </a>
          <a class="intro-footer-social-mobile" href="{MAPS_URL}" target="_blank" rel="noopener" aria-label="門市位置" title="701 台南市東區崇德路 677 &amp; 679 號（台南市立醫院對面）">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
          </a>
        </div>
        <a class="intro-footer-subsidy" href="/subsidy/tool/">長照補助文件生成工具</a>
      </div>
      <div class="intro-footer-col">
        <h4 class="intro-footer-contact-h4">聯絡資訊</h4>
        <div class="intro-footer-contact-row">
        <ul>
          <li class="intro-footer-phone-li">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.69 12a19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 3.6 1.27h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L7.91 8.91A16 16 0 0 0 16 17l.91-.91a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 23.73 18z"/></svg>
            <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>
          </li>
          <li class="intro-footer-hours-li">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
            <span>週一–週六 9:30–21:30</span>
          </li>
          <li class="intro-footer-hours-li">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="visibility:hidden"><circle cx="12" cy="12" r="10"/></svg>
            <span>週日 10:00–17:00</span>
          </li>
        </ul>
        </div>
      </div>
      <div class="intro-footer-col intro-footer-links-col">
        <h4>更多資訊</h4>
        <ul>
          <li><a href="/subsidy/guide/">長照補助指南</a></li>
          <li><a href="/assistive/guide/">輔具挑選指南</a></li>
          <li><a href="/articles/">{ARTICLES_TITLE}</a></li>
          <li><a href="/about/">關於我們</a></li>
        </ul>
      </div>
      <div class="intro-footer-col intro-footer-map-col">
        <div class="intro-footer-map">
          <iframe
            src="https://maps.google.com/maps?q=%E6%9D%B1%E5%85%89%E5%84%80%E5%99%A8%E6%9C%89%E9%99%90%E5%85%AC%E5%8F%B8&t=&z=16&ie=UTF8&iwloc=&output=embed"
            title="{SITE_NAME}門市位置地圖"
            loading="lazy"
            referrerpolicy="no-referrer-when-downgrade"></iframe>
        </div>
      </div>
    </div>
    <div class="intro-footer-bottom">
      <span>© 台南東光醫療器材醫療輔具租賃. All Rights Reserved.</span>
      <a class="intro-footer-staff" href="/admin/" rel="nofollow">員工登入</a>
    </div>
  </footer>
"""

NAV_JS = """  <script>
    var hamburger = document.getElementById('hamburger');
    var mobileNav = document.getElementById('mobile-nav');
    var businessStatus = document.getElementById('business-status');
    var businessTime = new Intl.DateTimeFormat('en-US', {
      timeZone: 'Asia/Taipei', weekday: 'short',
      hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
    });
    function updateBusinessStatus() {
      var parts = businessTime.formatToParts(new Date());
      var values = {};
      parts.forEach(function (part) { values[part.type] = part.value; });
      var minutes = Number(values.hour) * 60 + Number(values.minute);
      var sunday = values.weekday === 'Sun';
      var isOpen = minutes >= (sunday ? 600 : 570) && minutes < (sunday ? 1020 : 1290);
      businessStatus.dataset.state = isOpen ? 'open' : 'closed';
      businessStatus.querySelector('.business-status-text').textContent = isOpen ? '營業中' : '休息中';
      businessStatus.hidden = false;
    }
    updateBusinessStatus();
    window.setInterval(updateBusinessStatus, 15000);
    document.addEventListener('visibilitychange', function () {
      if (!document.hidden) updateBusinessStatus();
    });
    hamburger.addEventListener('click', function () {
      updateBusinessStatus();
      var isOpen = mobileNav.classList.toggle('open');
      hamburger.setAttribute('aria-expanded', isOpen);
    });
    function closeMobileNav() {
      mobileNav.classList.remove('open');
      hamburger.setAttribute('aria-expanded', 'false');
    }
    document.addEventListener('click', function (e) {
      if (!hamburger.contains(e.target) && !mobileNav.contains(e.target)) closeMobileNav();
    });
    mobileNav.addEventListener('click', function (e) {
      if (e.target === mobileNav) closeMobileNav();
    });

    /* 按上一頁返回時（bfcache 還原），剛點過的 tab 仍保有焦點，下拉選單會停在展開狀態：還原時移除焦點 */
    window.addEventListener('pageshow', function (e) {
      var el = document.activeElement;
      if (e.persisted && el && el.closest && el.closest('.intro-nav')) el.blur();
    });

    /* 向下捲動收起頁首、向上捲動顯示 */
    var siteHeader = document.querySelector('.intro-header');
    var lastScrollY = window.scrollY;
    window.addEventListener('scroll', function () {
      var y = window.scrollY;
      if (mobileNav.classList.contains('open')) { lastScrollY = y; return; }
      if (y > lastScrollY && y > 140) {
        siteHeader.classList.add('header-hidden');
      } else if (y < lastScrollY - 2 || y <= 140) {
        siteHeader.classList.remove('header-hidden');
      }
      lastScrollY = y;
    }, { passive: true });
  </script>
"""


# 輔具補助問答懸浮球：程式在 RAG 專案的 widget/ 打包後複製到 assets/js/rag-widget.js，
# 後端是 Render 上的問答服務。版本號用內容雜湊，換新版時訪客不會拿到舊快取
RAG_WIDGET_TAG = (
    '  <script src="/assets/js/rag-widget.js?v='
    + _content_hash(["assets/js/rag-widget.js"])
    + '" data-api="https://tainan-aid-rag.onrender.com" defer></script>\n'
)


GA_EVENTS_JS = (
    '  <script src="/assets/js/analytics.js?v='
    + _content_hash(["assets/js/analytics.js"])
    + '" defer></script>\n'
)


def render_page(*, title, description, path, og_type, og_image, jsonld,
                main_html, extra_js="", active_url="", extra_head="", extra_css="",
                body_class="", main_class="cat-main", catalog_css=True):
    """組出完整 HTML 頁面。path 為不含開頭斜線的網站路徑（用於 canonical）。
    body_class 會加在 <body> 上，例如 page-bg-warm（保留米白底色，見 design-system.css）。
    main_class：<main> 的 class；cat-main 會在上方留出固定頁首的高度，
    頁面自己的首屏已經留了（例如關於我們）就傳空字串。
    catalog_css：是否載入商品目錄與商品卡樣式（關於我們用不到）。"""
    canonical = BASE_URL + url_path(path)
    catalog_links = (f'\n  <link rel="stylesheet" href="/assets/css/catalog.css?v={CSS_VERSION}">'
                     f'\n  <link rel="stylesheet" href="/assets/css/product-card.css?v={CSS_VERSION}">'
                     if catalog_css else "")
    jsonld_tag = ""
    if jsonld:
        jsonld_tag = ('<script type="application/ld+json">\n'
                      + json.dumps(jsonld, ensure_ascii=False, indent=2)
                      + "\n  </script>")
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
{GA_TAG}
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{canonical}">{extra_head}

  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="台南東光儀器有限公司">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{og_image}">
  <meta property="og:url" content="{canonical}">

  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="96x96" href="/icon-96.png">
  <link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  {jsonld_tag}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/css/design-system.css?v={CSS_VERSION}">
  <link rel="stylesheet" href="/assets/css/intro.css?v={CSS_VERSION}">
{catalog_links}{chr(10) + extra_css if extra_css else ''}
</head>
<body{f' class="{body_class}"' if body_class else ''}>

{page_header(active_url)}
  <main{f' class="{main_class}"' if main_class else ''}>
{main_html}
  </main>

{PAGE_FOOTER}
{NAV_JS}{GA_EVENTS_JS}{extra_js}{RAG_WIDGET_TAG}</body>
</html>
"""


# ── 範本與頁首標題組 ─────────────────────────────────────
#
# 版面固定的頁面（首頁、關於我們、長照補助指南、輔具挑選指南）一律這樣做：
#   HTML 寫在 scripts/templates/<頁面>.html，產生器用 render_template() 填入資料，
#   再交給 render_page() 套上共用的 <head>、頁首、頁尾。
# 範本語法：
#   {{名稱}}            換成產生器傳進來的值（例如 {{breadcrumb}}、{{phone}}）
#   {{heading           頁首標題組（小標／大標／說明／備註，樣式見 design-system.css），
#   小標: …             每行「欄位: 內容」，欄位可省略；內容可以寫 HTML（例如 <br>）。
#   大標: …             另可加「id: …」給大標（h1）一個 id。
#   說明: …             頁面中段的段落也想用同一套標題組時，加「層級: h2」，大標就改用 <h2>（一頁只該有一個 h1）。
#   備註: …
#   }}

TEMPLATES_DIR = ROOT / "scripts" / "templates"
_HEADING_RE = re.compile(r"^([ \t]*)\{\{heading[ \t]*\n(.*?)\n[ \t]*\}\}", re.S | re.M)
_HEADING_FIELDS = {"小標": "eyebrow", "大標": "title", "說明": "lead", "備註": "note", "id": "title_id", "層級": "level"}


def page_heading(eyebrow="", title="", lead="", note="", title_id="", indent="", level="h1"):
    """頁首標題組的 HTML。內容不跳脫（範本可寫 <br>）；從資料來的文字請先 esc()。"""
    parts = []
    if eyebrow:
        parts.append(f'<p class="page-eyebrow">{eyebrow}</p>')
    if title:
        id_attr = f' id="{title_id}"' if title_id else ""
        tag = level if level in ("h1", "h2") else "h1"
        parts.append(f'<{tag}{id_attr} class="page-title">{title}</{tag}>')
    if lead:
        parts.append(f'<p class="page-lead">{lead}</p>')
    if note:
        parts.append(f'<p class="page-note">{note}</p>')
    return indent + ("\n" + indent).join(parts)


def _heading_block(match):
    fields = {}
    for line in match.group(2).splitlines():
        key, sep, val = line.strip().partition(":")
        if not sep:
            continue
        if key.strip() not in _HEADING_FIELDS:
            print(f"⚠️  範本的 heading 有不認得的欄位「{key.strip()}」", file=sys.stderr)
            continue
        fields[_HEADING_FIELDS[key.strip()]] = val.strip()
    return page_heading(indent=match.group(1), **fields)


def render_template(name, values=None):
    """讀 scripts/templates/<name>，填入 values 與頁首標題組後回傳 HTML。
    共用值（每個範本都能用）：{{phone}} 電話撥號用、{{phone-display}} 電話顯示用。"""
    text = (TEMPLATES_DIR / name).read_text(encoding="utf-8")
    all_values = {"phone": PHONE_TEL, "phone-display": PHONE_DISPLAY, **(values or {})}
    for key, val in all_values.items():
        text = text.replace("{{" + key + "}}", val)
    text = _HEADING_RE.sub(_heading_block, text)
    left = sorted(set(re.findall(r"\{\{([^}:]+)\}\}", text)))
    if left:
        print(f"⚠️  範本 {name} 有沒填到的欄位：{', '.join(left)}", file=sys.stderr)
    return text.rstrip("\n")


# ── 片段：麵包屑、商品卡片 ─────────────────────────────────

def breadcrumb(items):
    """items: [(text, url|None)]，最後一項為目前頁。"""
    parts = []
    for i, (text, url) in enumerate(items):
        if i:
            parts.append('<span class="cat-bc-sep">›</span>')
        if url:
            parts.append(f'<a href="{url}">{esc(text)}</a>')
        else:
            parts.append(f'<span class="cat-bc-current">{esc(text)}</span>')
    return ('<nav class="cat-breadcrumb" aria-label="麵包屑">'
            + "".join(parts) + "</nav>")


def breadcrumb_jsonld(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": text,
                **({"item": BASE_URL + url} if url else {}),
            }
            for i, (text, url) in enumerate(items)
        ],
    }


def cover_of(product):
    return product["images"][0] if product["images"] else PLACEHOLDER


def parse_price(raw):
    """把 frontmatter 的售價轉成整數。

    後台現在填純數字，但舊資料是「NT$3,500」這種字串，兩種都要吃得下。
    取不到數字回傳 None（網站顯示「歡迎洽詢」）。
    """
    if raw is None or raw == "":
        return None
    if isinstance(raw, (int, float)):
        return int(raw)
    digits = re.sub(r"[^\d]", "", str(raw))
    return int(digits) if digits else None


def format_price(value, value_max=None):
    """數字轉成網站上顯示的樣子；幣別固定台幣，由這裡統一加上。

    多規格商品（不同尺寸／型號不同價）傳入 value_max 即顯示為區間，
    上限沒填或不大於下限時退回單一價格。
    """
    if value is None:
        return ""
    if value_max is not None and value_max > value:
        return f"NT${value:,}～{value_max:,}"
    return f"NT${value:,}"


def price_html(product, big=False):
    cls = "cat-product-price" if big else "cat-card-price"
    if product["price_text"]:
        return f'<div class="{cls}">{esc(product["price_text"])}</div>'
    return f'<div class="{cls} cat-price-ask">歡迎洽詢</div>'


def badge_spans(product):
    """租賃／補助等關鍵標記，同列同尺寸，僅「可租賃」以實心橘突出。"""
    marks = []
    if product["rentable"]:
        marks.append('<span class="cat-badge cat-badge-rent">可租賃</span>')
    # 蝦皮關閉時站上沒有任何可下單的去處，再標「線上可購」等於誤導
    if SHOPEE_ENABLED and "線上選購" in product["offering"]:
        marks.append('<span class="cat-badge cat-badge-online">線上可購</span>')
    if product["subsidy"]:
        marks.append('<span class="cat-badge cat-badge-subsidy">可申請補助</span>')
    return marks


def thumb_path(img_path):
    """卡片縮圖（480px WebP，見 scripts/make_thumbs.py）。
    縮圖還沒產生時回傳 None，product_card() 會退回原圖。"""
    name = Path(img_path).stem + ".webp"
    return f"/assets/thumbs/{name}" if (ROOT / "assets" / "thumbs" / name).is_file() else None


def analytics_item_attrs(product):
    """Stable product metadata shared by cards and product detail tracking."""
    return " ".join(f'data-item-{key}="{esc(str(value))}"' for key, value in (
        ("id", product["slug"]), ("name", product["name"]),
        ("brand", product["brand"]), ("category", product["category"]),
    ))


def product_card(product):
    pills = badge_spans(product)
    badges = f'<div class="cat-tags">{"".join(pills)}</div>' if pills else ""
    brand = (f'<div class="cat-card-brand">{esc(product["brand"])}</div>'
             if product["brand"] else "")
    cover = cover_of(product)
    # 卡片只有 240px 寬，原圖卻是 800～1024px。支援 WebP 的瀏覽器抓 480px 縮圖，
    # 不支援的退回原圖——不會破圖，也不用再多產一套 JPEG
    thumb = thumb_path(cover)
    img = (f'<img src="{url_path(cover)}" alt="{esc(product["name"])}" '
           f'loading="lazy" decoding="async" width="400" height="300">')
    photo = (f'<picture><source srcset="{thumb}" type="image/webp">{img}</picture>'
             if thumb else img)
    return f"""<a class="cat-card" href="{product['url']}" {analytics_item_attrs(product)}>
  <div class="cat-card-photo">
    {photo}
  </div>
  <div class="cat-card-body">
    <h3>{esc(product['name'])}</h3>
    {brand}
    {badges}
    {price_html(product)}
  </div>
</a>"""


# ── 各頁面產生 ──────────────────────────────────────────

CATALOG_SEARCH_JS = """  <script>
    (function () {
      var input = document.getElementById('cat-search-input');
      if (!input) return;
      var browse = document.getElementById('cat-browse');
      var extras = document.querySelectorAll('.search-hide');
      var resultsWrap = document.getElementById('cat-search-results');
      var grid = document.getElementById('cat-results-grid');
      var empty = document.getElementById('cat-no-results');
      var index = null;

      function esc(s) {
        return String(s).replace(/[&<>"']/g, function (c) {
          return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
        });
      }

      function card(p) {
        var badges = '';
        if (p.rentable) {
          badges += '<span class="cat-badge cat-badge-rent">可租賃</span>';
        }
        if (SHOPEE_ENABLED && (p.offering || []).indexOf('線上選購') !== -1) {
          badges += '<span class="cat-badge cat-badge-online">線上可購</span>';
        }
        if ((p.subsidy || []).length) {
          badges += '<span class="cat-badge cat-badge-subsidy">可申請補助</span>';
        }
        return '<a class="cat-card" href="' + esc(p.url) + '" data-item-id="' + esc(decodeURIComponent(p.url.split('/')[2]))
          + '" data-item-name="' + esc(p.name) + '" data-item-brand="' + esc(p.brand || '')
          + '" data-item-category="' + esc(p.category || '') + '">'
          + '<div class="cat-card-photo"><img src="' + esc(p.image) + '" alt="' + esc(p.name) + '" loading="lazy" width="400" height="300"></div>'
          + '<div class="cat-card-body"><h3>' + esc(p.name) + '</h3>'
          + (p.brand ? '<div class="cat-card-brand">' + esc(p.brand) + '</div>' : '')
          + (badges ? '<div class="cat-tags">' + badges + '</div>' : '')
          + (p.price_text ? '<div class="cat-card-price">' + esc(p.price_text) + '</div>'
                     : '<div class="cat-card-price cat-price-ask">歡迎洽詢</div>')
          + '</div></a>';
      }

      function run() {
        var q = input.value.trim().toLowerCase();
        if (!q) {
          resultsWrap.hidden = true;
          browse.hidden = false;
          extras.forEach(function (el) { el.hidden = false; });
          return;
        }
        if (!index) return;
        var hits = index.filter(function (p) {
          var hay = [p.name, p.brand, p.category, p.subcategory].join(' ').toLowerCase();
          return q.split(/\\s+/).every(function (w) { return hay.indexOf(w) !== -1; });
        });
        grid.innerHTML = hits.map(card).join('');
        empty.hidden = hits.length > 0;
        grid.hidden = hits.length === 0;
        resultsWrap.hidden = false;
        browse.hidden = true;
        extras.forEach(function (el) { el.hidden = true; });
        reportSearch(q, hits.length);
      }

      // 搜尋是純前端的，GA4 內建的站內搜尋追蹤（看網址參數）抓不到，得自己送。
      // run() 每敲一個字就跑一次，等停手再送，否則「輪椅」會拆成兩三筆。
      // results_count 為 0 的關鍵字最有價值：那是客人想買而店裡沒有的東西。
      var searchTimer;
      function reportSearch(term, count) {
        clearTimeout(searchTimer);
        searchTimer = setTimeout(function () {
          if (typeof gtag === 'function') {
            gtag('event', 'search', { search_term: term, results_count: count });
          }
        }, 1200);
      }

      input.addEventListener('input', function () {
        if (index) { run(); return; }
        fetch('/catalog/search-index.json')
          .then(function (r) { return r.json(); })
          .then(function (d) { index = d.products || []; run(); })
          .catch(function () {});
      });
    })();
  </script>
""".replace("SHOPEE_ENABLED", "true" if SHOPEE_ENABLED else "false")
# ↑ 這段是普通字串不是 f-string（內含大量 JS 大括號），故以字面替換注入開關值


# 目前未使用：首頁聯絡資訊區塊已移除（資訊整合至頁尾）。
# 若要復原，把 {HOME_CONTACT_HTML} 插回 build_home_page 的頁面組裝字串即可。
HOME_CONTACT_HTML = f"""    <section class="intro-section home-screen3" id="contact">
      <div class="intro-container">
        <div class="intro-heading">
          <h2>歡迎來電或親自到訪</h2>
          <p>位於台南市立醫院對面，交通便利，歡迎您攜帶家人前來了解適合的器材方案</p>
        </div>
        <div class="intro-contact-grid">

          <div class="intro-contact-cards">

            <a href="tel:{PHONE_TEL}" class="intro-cc-card intro-cc-card-link">
              <div class="intro-cc-icon">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.69 12a19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 3.6 1.27h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L7.91 8.91A16 16 0 0 0 16 17l.91-.91a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 23.73 18z"/></svg>
              </div>
              <div class="intro-cc-body">
                <h4>洽詢電話</h4>
                <p class="intro-cc-main">{PHONE_DISPLAY}</p>
              </div>
            </a>

            <div class="intro-cc-card intro-cc-hours">
              <div class="intro-cc-icon">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
              </div>
              <div class="intro-cc-body">
                <h4>營業時間</h4>
                <div class="intro-hours-rows">
                  <div class="intro-hours-row">
                    <span class="intro-hours-day">週一 – 週六</span>
                    <span class="intro-hours-time">9:30 – 21:30</span>
                  </div>
                  <div class="intro-hours-row">
                    <span class="intro-hours-day">週日</span>
                    <span class="intro-hours-time">10:00 – 17:00</span>
                  </div>
                </div>
              </div>
            </div>

            <a href="https://line.me/ti/p/~{PHONE_TEL}" target="_blank" rel="noopener" class="intro-cc-card intro-cc-card-link">
              <div class="intro-cc-icon intro-cc-icon-line">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" stroke="none"><path d="M22 10.2C22 5.4 17.5 1.5 12 1.5S2 5.4 2 10.2c0 4.3 3.8 8 9.1 8.6.4.1.9.3 1 .6.1.3.1.7 0 1l-.2.9c-.1.3-.3 1.3 1.1.7 1.4-.6 7.6-4.5 10.4-7.6 1.9-2.1 2.6-4.2 2.6-4.2z"/></svg>
              </div>
              <div class="intro-cc-body">
                <h4>LINE</h4>
                <p class="intro-cc-main">ID: {PHONE_TEL}</p>
              </div>
            </a>

            <a href="https://shopee.tw/shop/8642264" target="_blank" rel="noopener" class="intro-cc-card intro-cc-card-link">
              <div class="intro-cc-icon intro-cc-icon-shopee">
                <img src="/assets/images/shopee-icon.png" alt="" width="22" height="22" style="object-fit:contain;">
              </div>
              <div class="intro-cc-body">
                <h4>蝦皮商城</h4>
                <p class="intro-cc-main">咚滋商城</p>
              </div>
            </a>

            <a href="{FACEBOOK_URL}" target="_blank" rel="noopener" class="intro-cc-card intro-cc-card-link">
              <div class="intro-cc-icon intro-cc-icon-fb">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" stroke="none"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>
              </div>
              <div class="intro-cc-body">
                <h4>Facebook</h4>
                <p class="intro-cc-main">{SITE_NAME}</p>
              </div>
            </a>

            <a href="mailto:t2907244@seed.net.tw" class="intro-cc-card intro-cc-card-link">
              <div class="intro-cc-icon">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
              </div>
              <div class="intro-cc-body">
                <h4>電子信箱</h4>
                <p class="intro-cc-main">t2907244@seed.net.tw</p>
              </div>
            </a>

          </div>

          <div class="intro-contact-right">
            <a href="{MAPS_URL}" target="_blank" rel="noopener" class="intro-map-address intro-map-address-link">
              <div class="intro-cc-icon">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
              </div>
              <div>
                <h4>地址</h4>
                <p>701 台南市東區崇德路 677 &amp; 679 號</p>
                <span class="intro-cc-landmark">📍 台南市立醫院對面</span>
              </div>
            </a>
            <div class="intro-map">
              <iframe
                src="https://maps.google.com/maps?q=%E6%9D%B1%E5%85%89%E5%84%80%E5%99%A8%E6%9C%89%E9%99%90%E5%85%AC%E5%8F%B8&t=&z=17&ie=UTF8&iwloc=&output=embed"
                title="東光醫療器材地址地圖"
                loading="lazy"
                referrerpolicy="no-referrer-when-downgrade"
                allowfullscreen>
              </iframe>
            </div>
          </div>

        </div>
      </div>
    </section>
"""

HOME_JSONLD_STORE = {
    "@type": "MedicalSupplyStore",
    "name": "台南東光儀器有限公司",
    "alternateName": SITE_NAME,
    "url": BASE_URL + "/",
    "logo": f"{BASE_URL}/{LOGO}",
    "image": f"{BASE_URL}/{LOGO}",
    "description": "東光醫療器材醫療輔具租賃，秉持認真、負責、專業的態度超過二十年",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "崇德路677號",
        "addressLocality": "東區",
        "addressRegion": "台南市",
        "postalCode": "701",
        "addressCountry": "TW",
    },
    "telephone": "+886-6-290-7244",
    "email": "t2907244@seed.net.tw",
    # 服務範圍、座標與地圖：讓搜尋引擎與 AI 把這個網站和實體店綁成同一個對象
    "areaServed": {"@type": "City", "name": "台南市"},
    "geo": {
        "@type": "GeoCoordinates",
        "latitude": 22.968946,
        "longitude": 120.2275862,
    },
    "hasMap": MAPS_URL,
    # sameAs：同一間店在別的平台上的檔案。缺這個的話，網站與 Google 商家
    # 檔案、FB 粉專會被當成三個互不相干的東西
    "sameAs": [
        GOOGLE_BUSINESS_URL,
        FACEBOOK_URL,
    ],
    "openingHoursSpecification": [
        {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday",
                          "Friday", "Saturday"],
            "opens": "09:30",
            "closes": "21:30",
        },
        {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": "Sunday",
            "opens": "10:00",
            "closes": "17:00",
        },
    ],
}


FEATURED_FALLBACK_COUNT = 8

# 首頁「全部商品」一開始只露出幾項，往下捲再每次補幾項（home-browse.js 讀這個值）。
HOME_BROWSE_STEP = 12

CAROUSEL_JS ="""  <script>
    (function () {
      document.querySelectorAll('.carousel-wrap').forEach(function (wrap) {
        var track = wrap.querySelector('.home-carousel');
        var prev = wrap.querySelector('.car-prev');
        var next = wrap.querySelector('.car-next');
        if (!track || !prev || !next) return;
        if (track.scrollWidth <= track.clientWidth + 4) {
          prev.style.display = 'none';
          next.style.display = 'none';
          return;
        }
        function step() {
          var card = track.querySelector('.cat-card');
          return (card ? card.offsetWidth + 14 : 254) * 2;
        }
        prev.addEventListener('click', function () {
          track.scrollBy({ left: -step(), behavior: 'smooth' });
        });
        next.addEventListener('click', function () {
          track.scrollBy({ left: step(), behavior: 'smooth' });
        });
      });
    })();
  </script>
"""

def pick_featured(products):
    """frontmatter featured: true 的商品；不足時以「可租賃且有標價」遞補。

    首頁輪播只放有圖的商品——擺一整排 placeholder 沒有意義，
    標了 featured 但還沒補圖的商品會自動略過，補上圖之後就會回到輪播。
    """
    feats = [p for p in products if p["featured"] and p["images"]]
    if len(feats) < FEATURED_FALLBACK_COUNT:
        # 多層備援：可租賃且有標價 → 有標價 → 只要有圖。
        # 資料尚在補建時（如 rentable 全空）輪播才不會整個開天窗。
        with_img = [p for p in products if p not in feats and p["images"]]
        # 優先序：可租賃且有標價 → 有標價 → 只要有圖。三層相接後去重，
        # 而不是取第一個非空的清單——否則高優先層只有一兩項時輪播會塌掉。
        seen, pool = set(), []
        for p in ([p for p in with_img if p["rentable"] and p["price"]]
                  + [p for p in with_img if p["price"]]
                  + with_img):
            if p["slug"] not in seen:
                seen.add(p["slug"])
                pool.append(p)
        # 依主分類輪流取，避免整排都是同一類商品——照檔名順序直接取前 N 筆
        # 會讓輪播全是 bedcare-*，首頁看起來像只賣臥床用品。
        buckets = {}
        for p in pool:
            buckets.setdefault(p["category"], []).append(p)
        order = [c for c in CATEGORY_NAMES if c in buckets]
        need = FEATURED_FALLBACK_COUNT - len(feats)
        while need > 0 and order:
            for cat in list(order):
                if not buckets[cat]:
                    order.remove(cat)
                    continue
                feats.append(buckets[cat].pop(0))
                need -= 1
                if need == 0:
                    break
    return feats


CAT_ICONS = {
    "行動輔具": '<circle cx="7" cy="17" r="4"/><circle cx="17" cy="19" r="2"/><path d="M7 13V5h2l5 6h3l2 4"/>',
    "臥床照護": '<path d="M2 17V7"/><path d="M2 13h20v4"/><path d="M2 11h7a3 3 0 0 1 3 3"/><circle cx="6" cy="9" r="1.6"/>',
    "衛浴與居家安全": '<path d="M4 12h16v2a6 6 0 0 1-6 6h-4a6 6 0 0 1-6-6z"/><path d="M6 12V6a3 3 0 0 1 6 0"/><path d="M15 8l1.5-1.5M17 11l2-.5M16 5l.5-2"/>',
    "呼吸照護": '<path d="M9 4v8a4 4 0 0 1-8 0"/><path d="M15 4v8a4 4 0 0 0 8 0"/><path d="M12 3v12"/><circle cx="12" cy="18" r="2.4"/>',
    "健康量測": '<path d="M3 12h4l2-6 4 12 2-6h6"/>',
    "復健理療": '<path d="M6 3v18M18 3v18"/><path d="M6 8h12M6 16h12"/>',
    "照護耗材": '<path d="M4 8l8-5 8 5v8l-8 5-8-5z"/><path d="M4 8l8 5 8-5M12 13v8"/>',
    "營養保健": '<rect x="7" y="8" width="10" height="13" rx="3"/><path d="M9 8V5h6v3M9 13h6"/>',
    "其他": '<circle cx="5" cy="5" r="2"/><circle cx="12" cy="5" r="2"/><circle cx="19" cy="5" r="2"/><circle cx="5" cy="12" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="19" cy="12" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="12" cy="19" r="2"/><circle cx="19" cy="19" r="2"/>',
}


def cat_icon_sm(name):
    """分類名稱左側的小圖示。"""
    path = CAT_ICONS.get(name, "")
    return (f'<span class="intro-cat-ic-sm"><svg width="17" height="17" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="1.9" '
            f'stroke-linecap="round" stroke-linejoin="round">{path}</svg></span>')


def cat_chips(name):
    """子分類標籤：清楚示意每類實際有哪些品項（最多五個，其餘 +N）。"""
    subs = NAV_SUBS.get(name, [])
    if not subs:
        return ""
    shown = subs[:5]
    more = (f'<span class="intro-cat-chip intro-cat-chip-more">+{len(subs)-5}</span>'
            if len(subs) > 5 else "")
    return ('<span class="intro-cat-chips">'
            + "".join(f'<span class="intro-cat-chip">{esc(s)}</span>' for s in shown)
            + more + "</span>")


def category_cards(products):
    """九大分類的卡片（分類頁用）。"""
    counts = {c: sum(1 for p in products if p["category"] == c)
              for c in CATEGORY_NAMES}
    return "\n".join(f"""          <a class="intro-cat-card" href="{url_path(f"category/{name}/")}">
            <h3>{cat_icon_sm(name)}{esc(name)}<span class="intro-cat-count">{counts[name]} 項</span></h3>
            {cat_chips(name)}
            <span class="intro-cat-more link-more">瀏覽商品 →</span>
          </a>""" for name, _desc in CATEGORIES)


def home_category_browser(products):
    """首頁「全部商品」：手機全部展開，平板／桌面以分類目錄切換。

    每類商品全部寫進 HTML，手機與無 JS 時完整展開；圖片原生 lazy loading。
    平板／桌面由 home-browse.js 先露出 HOME_BROWSE_STEP 項，往下捲再補上，
    點目錄切換分類。目錄本身是連到分類頁的連結，JS 失效時照樣能逛。
    依店家要求不顯示任何件數。空分類不輸出。
    """
    tabs, panels = [], []
    for name, _desc in CATEGORIES:
        items = [p for p in products if p["category"] == name]
        if not items:
            continue
        i = len(tabs)
        cat_url = url_path(f"category/{name}/")
        current = ' aria-current="true"' if i == 0 else ""
        tabs.append(f'<a class="hb-tab" href="{cat_url}" data-panel="hb-panel-{i}"{current}>'
                    f'{esc(name)}</a>')
        subs = "・".join(esc(x) for x in NAV_SUBS.get(name, [])[:5])
        cards = "\n".join(product_card(p) for p in items)
        panels.append(f"""            <div class="hb-panel" id="hb-panel-{i}">
              <div class="hb-panel-head">
                <h3>{esc(name)}</h3>
                {f'<span class="hb-subs">{subs}</span>' if subs else ''}
                <a class="hb-link link-more" href="{cat_url}">前往分類頁 →</a>
              </div>
              <div class="hb-grid">
{cards}
              </div>
            </div>""")
    if not tabs:
        return ""
    return f"""        <section class="home-browse" id="browse" data-step="{HOME_BROWSE_STEP}">
          <div class="cat-cat-head"><h2>全部商品</h2></div>
          <div class="hb-layout">
            <nav class="hb-side" aria-label="商品分類">
              {"".join(tabs)}
            </nav>
            <div class="hb-panels">
{chr(10).join(panels)}
              <div class="hb-more" hidden><button type="button">顯示更多</button></div>
            </div>
          </div>
        </section>"""


def build_home_page(products):
    """首頁：主視覺與搜尋 → 熱銷精選 → 全部商品（左側目錄、一次一類）。"""
    featured = pick_featured(products)
    carousel = "\n".join(product_card(p) for p in featured)
    feat_section = ""
    if featured:
        feat_section = f"""        <section class="home-feat" id="featured">
          <div class="cat-cat-head">
            <h2><svg class="home-feat-flame" width="20" height="26" viewBox="0 0 32 40" aria-hidden="true" focusable="false"><path fill="currentColor" d="M13 1c2 7-6 11-8 18C0 30 7 39 16 39s16-7 13-16c-1-4-3-8-5-11 0 6-3 8-5 9C22 11 20 5 13 1Z"/><path class="home-feat-flame-inner" d="M16 20c2 5-4 8-5 12-1 4 2 7 6 7 6 0 9-5 6-10-1-2-3-4-3-6 0 3-2 4-3 5 1-4 0-6-1-8Z"/></svg><span class="home-feat-title">熱銷精選</span></h2>
          </div>
          <div class="dg-product-batch" role="region" aria-label="熱銷精選商品">
            <div class="dg-batch-grid" id="feat-carousel">
{carousel}
            </div>
            <nav class="dg-batch-pages" aria-label="熱銷精選商品分頁" hidden></nav>
            <span class="visually-hidden dg-batch-status" role="status" aria-live="polite"></span>
          </div>
        </section>"""

    # 首頁直接逛各分類的商品（一次一類），不再放分類卡——分類卡只是名稱與
    # 子分類標籤，要看到東西還得再點一層。純分類目錄在 /category/。
    browse = home_category_browser(products)

    # 版面在 scripts/templates/home.html；這裡只填入熱銷精選與分類瀏覽
    main = render_template("home.html", {"featured": feat_section, "browse": browse})
    desc = ("東光醫療器材（台南市立醫院對面）醫療輔具租賃及販售：輪椅、電動床、"
            "氣墊床、製氧機、安全扶手等九大類商品含價格，超過二十年在地服務，"
            f"電話 {PHONE_DISPLAY}。")
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            HOME_JSONLD_STORE,
            {
                "@type": "WebSite",
                "name": "台南東光儀器有限公司",
                "url": BASE_URL + "/",
            },
        ],
    }
    html_out = render_page(
        title=f"{SITE_NAME} — 醫療輔具租賃及販售｜台南市立醫院對面",
        description=desc,
        path="",
        og_type="website",
        og_image=f"{BASE_URL}/{LOGO}",
        jsonld=jsonld,
        main_html=main,
        active_url="/",
        extra_js=CATALOG_SEARCH_JS
                 + f'<script src="/assets/js/home-products.js?v={_content_hash(["assets/js/home-products.js"])}" defer></script>\n'
                 + f'<script src="/assets/js/home-browse.js?v={_content_hash(["assets/js/home-browse.js"])}" defer></script>\n',
        extra_css=f'  <link rel="stylesheet" href="/assets/css/home.css?v={_content_hash(["assets/css/home.css"])}">',
        extra_head=(
            '\n  <link rel="preload" href="/assets/fonts/hero-title-bold.woff2?v='
            + hashlib.sha256((ROOT / "assets/fonts/hero-title-bold.woff2").read_bytes()).hexdigest()[:10]
            + '" as="font" type="font/woff2" crossorigin>'
            + '\n  <meta name="google-site-verification" '
              'content="c2vod6zryQNa5_kj1qKnbEpmSReGXSjPSgtubfUTuUw">'
        ),
    )
    (ROOT / "index.html").write_text(html_out, encoding="utf-8")


def build_categories_page(products):
    """商品分類總覽：九大分類的卡片，各頁麵包屑的「商品分類」落點。"""
    total = len(products)
    bc = [("商品分類", None)]
    main = f"""    <div class="cat-section">
      <div class="cat-container">
        {breadcrumb(bc)}
        <h1 class="visually-hidden">商品分類</h1>
        <div class="intro-cat-grid">
{category_cards(products)}
        </div>
      </div>
    </div>
"""
    desc = (f"東光醫療器材商品分類總覽：行動輔具、臥床照護、衛浴與居家安全、呼吸照護、"
            f"健康量測、復健理療、照護耗材等九大類共 {total} 項商品。"
            f"台南醫療輔具租賃與販售，歡迎來電 {PHONE_DISPLAY} 洽詢。")
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": f"商品分類 — {SITE_NAME}",
                "url": BASE_URL + "/category/",
                "description": desc,
            },
            breadcrumb_jsonld(bc),
        ],
    }
    html_out = render_page(
        title=f"商品分類 — {SITE_NAME}",
        description=desc,
        path="category/",
        og_type="website",
        og_image=f"{BASE_URL}/{LOGO}",
        jsonld=jsonld,
        main_html=main,
    )
    out = ROOT / "category" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_out, encoding="utf-8")


def build_catalog_redirect():
    """/catalog/ 併入首頁後保留轉址，避免外部舊連結 404。
    search-index.json 仍放在 /catalog/ 下，由 build_search_index 產生。"""
    html_out = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <title>商品目錄 — {SITE_NAME}</title>
  <meta http-equiv="refresh" content="0; url=/">
  <link rel="canonical" href="{BASE_URL}/">
</head>
<body>
  <p>商品目錄已併入首頁，<a class="link-text" href="/">點此前往</a>。</p>
</body>
</html>
"""
    out = ROOT / "catalog" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_out, encoding="utf-8")


def build_category_pages(products):
    for cat_name, cat_desc in CATEGORIES:
        items = [p for p in products if p["category"] == cat_name]
        cat_url = url_path(f"category/{cat_name}/")
        subs = NAV_SUBS.get(cat_name, [])
        if items and subs:
            # 依子分類分區（taxonomy 順序），提供 #錨點 給導覽下拉選單
            blocks = []
            grouped = set()
            for sub in subs:
                sub_items = [p for p in items if p["subcategory"] == sub]
                grouped.update(p["slug"] for p in sub_items)
                sub_url = url_path(f"category/{cat_name}/{sub}/")
                blocks.append(f"""<section class="cat-cat-block" id="{esc(sub)}">
  <div class="cat-cat-head">
    <h2><a href="{sub_url}">{esc(sub)}</a><span class="cat-cat-sub">{len(sub_items)} 項</span></h2>
    <a class="cat-cat-more link-more" href="{sub_url}">查看全部 →</a>
  </div>
  <div class="carousel-wrap">
    <button class="car-prev" aria-label="上一批">‹</button>
    <div class="home-carousel cat-sub-carousel">
{chr(10).join(product_card(p) for p in sub_items)}
    </div>
    <button class="car-next" aria-label="下一批">›</button>
  </div>
</section>""")
            rest = [p for p in items if p["slug"] not in grouped]
            if rest:
                blocks.append(f"""<section class="cat-cat-block">
  <div class="cat-cat-head">
    <h2>其他品項<span class="cat-cat-sub">{len(rest)} 項</span></h2>
  </div>
  <div class="carousel-wrap">
    <button class="car-prev" aria-label="上一批">‹</button>
    <div class="home-carousel cat-sub-carousel">
{chr(10).join(product_card(p) for p in rest)}
    </div>
    <button class="car-next" aria-label="下一批">›</button>
  </div>
</section>""")
            content = "\n".join(blocks)
        elif items:
            content = ('<div class="cat-grid">'
                       + "\n".join(product_card(p) for p in items)
                       + "</div>")
        else:
            content = (f'<div class="cat-empty">此分類商品陸續上架中，門市備有多款現貨。<br>'
                       f'歡迎來電 <a class="link-text" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a> 洽詢庫存與租賃方案。</div>')

        bc = [("商品分類", "/category/"), (cat_name, None)]
        main = f"""    <div class="cat-section">
      <div class="cat-container">
        {breadcrumb(bc)}
        {content}
      </div>
    </div>
"""
        desc = (f"東光醫療器材{cat_name}商品目錄：{cat_desc}。"
                f"台南醫療輔具租賃與販售，歡迎來電 {PHONE_DISPLAY} 洽詢。")
        jsonld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "CollectionPage",
                    "name": f"{cat_name} — {SITE_NAME}",
                    "url": BASE_URL + cat_url,
                    "description": desc,
                },
                breadcrumb_jsonld(bc),
            ],
        }
        html_out = render_page(
            title=f"{cat_name} — {SITE_NAME}",
            description=desc,
            path=f"category/{cat_name}/",
            og_type="website",
            og_image=f"{BASE_URL}/{LOGO}",
            jsonld=jsonld,
            main_html=main,
            extra_js=CAROUSEL_JS,
            active_url=cat_url,
        )
        out = ROOT / "category" / cat_name / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html_out, encoding="utf-8")


def build_subcategory_pages(products):
    """子分類獨立頁（導覽下拉選單的落點）：category/<主分類>/<子分類>/"""
    for cat_name in CATEGORY_NAMES:
        cat_url = url_path(f"category/{cat_name}/")
        for sub in NAV_SUBS.get(cat_name, []):
            items = [p for p in products
                     if p["category"] == cat_name and p["subcategory"] == sub]
            sub_url = url_path(f"category/{cat_name}/{sub}/")
            content = ('<div class="cat-grid">'
                       + "\n".join(product_card(p) for p in items)
                       + "</div>")
            bc = [("商品分類", "/category/"), (cat_name, cat_url), (sub, None)]
            main = f"""    <div class="cat-section">
      <div class="cat-container">
        {breadcrumb(bc)}
        {content}
      </div>
    </div>
"""
            desc = (f"東光醫療器材{cat_name}／{sub}商品目錄，共 {len(items)} 項。"
                    f"台南醫療輔具租賃與販售，歡迎來電 {PHONE_DISPLAY} 洽詢。")
            jsonld = {
                "@context": "https://schema.org",
                "@graph": [
                    {
                        "@type": "CollectionPage",
                        "name": f"{sub}（{cat_name}）— {SITE_NAME}",
                        "url": BASE_URL + sub_url,
                        "description": desc,
                    },
                    breadcrumb_jsonld(bc),
                ],
            }
            html_out = render_page(
                title=f"{sub}（{cat_name}）— {SITE_NAME}",
                description=desc,
                path=f"category/{cat_name}/{sub}/",
                og_type="website",
                og_image=f"{BASE_URL}/{LOGO}",
                jsonld=jsonld,
                main_html=main,
                active_url=cat_url,
            )
            out = ROOT / "category" / cat_name / sub / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(html_out, encoding="utf-8")


# ── 輔具介紹資料庫（content/aids.json）與租賃輔具介紹頁 ─────────────
#
# content/aids.json 是輔具介紹資料庫，輔具挑選指南與租賃介紹共用（欄位說明見該檔開頭 _說明）。
# content/rental.json 的租賃品項用 aid 指到資料庫的代稱；同一個輔具可以有多個租賃品項
# （例如製氧機的新機、舊機），介紹頁會把它們列在同一張價目表。
# 介紹內容同一份 HTML 用在兩個地方：
#   /rental/<代稱>/      獨立頁（給搜尋引擎、分享連結、沒有 JS 的瀏覽器）
#   租賃專區的彈出卡片   <template> 裡放同樣的內容，assets/js/rental.js 點卡片時打開，網址列同步換成獨立頁網址
# 樣式在 assets/css/rental.css 的「輔具介紹」區塊。

_AIDS = None
_RENTAL_ITEMS = None


def load_aids():
    global _AIDS
    if _AIDS is None:
        data = json.loads((ROOT / "content/aids.json").read_text(encoding="utf-8"))
        _AIDS = data["aids"]
        for aid_id, aid in _AIDS.items():
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", aid_id):
                raise ValueError(f"content/aids.json 的代稱只能用小寫英文、數字與連字號：{aid_id}")
            if not aid.get("name") or not aid.get("summary"):
                raise ValueError(f"content/aids.json 的 {aid_id} 缺少 name 或 summary")
            img = aid.get("guide_image")
            if img and not (ROOT / img).is_file():
                raise ValueError(f"content/aids.json 的 {aid_id} 找不到照片：{img}")
    return _AIDS


def load_rental_items():
    global _RENTAL_ITEMS
    if _RENTAL_ITEMS is None:
        _RENTAL_ITEMS = json.loads((ROOT / "content/rental.json").read_text(encoding="utf-8"))["items"]
        aids = load_aids()
        for item in _RENTAL_ITEMS:
            if item.get("aid") not in aids:
                raise ValueError(f'content/rental.json 的「{item["name"]}」aid 欄位要填 content/aids.json 裡的代稱'
                                 f'（目前是 {item.get("aid")!r}）')
    return _RENTAL_ITEMS


def rental_by_aid():
    """{輔具代稱: [租賃品項, …]}，依 rental.json 的順序。"""
    out = {}
    for item in load_rental_items():
        out.setdefault(item["aid"], []).append(item)
    return out


def rental_self_pay(item, pct):
    """每月自付金額（算法同 assets/js/rental.js）；沒有補助時回傳 None。"""
    cap = item.get("subsidy")
    if cap is None:
        return None
    base = min(item["rent"], cap)
    gov = base if item.get("subsidy_note") == "免部分負擔" else base - (base * pct // 100)
    return item["rent"] - gov


def rental_aid_faq(aid, items):
    """常見問題：資料庫寫的題目，加上依 rental.json 自動產生的租金、長照補助兩題。"""
    kw = aid.get("keyword") or aid["name"]
    period = "一天" if all(i["unit"] == "日" for i in items) else "一個月"
    prices = "、".join(f'{i["name"]}每{i["unit"]} {i["rent"]:,} 元（押金 {i["deposit"]:,} 元）' for i in items)
    faq = [(f"台南租{kw}{period}多少錢？",
            f"東光醫療器材（台南市立醫院對面）{prices}。租期、配件與運送費用請洽門市確認。")]
    capped = [i for i in items if i.get("subsidy") is not None]
    if capped:
        free = [i for i in capped if i.get("subsidy_note") == "免部分負擔"]
        paid = [i for i in capped if i not in free]
        rules = []
        if paid:
            rules.append("、".join(f'{i["name"]}每月補助上限 {i["subsidy"]:,} 元' for i in paid)
                         + "，上限內依身分自付 0%、10% 或 30%")
        if free:
            rules.append("、".join(f'{i["name"]}每月補助上限 {i["subsidy"]:,} 元' for i in free)
                         + "，上限內全額補助、不用部分負擔")
        pays = "、".join(f'{i["name"]}每月約自付 {rental_self_pay(i, 30):,} 元' for i in capped)
        faq.append((f"租{kw}可以申請長照補助嗎？",
                    "可以。須先由照管專員到府評估，核定為長照失能等級 2～8 級，才能用長照額度補助輔具租賃"
                    f"（還沒申請可撥長照專線 1966）。{'；'.join(rules)}；超過上限的租金自付。"
                    f"以一般戶為例，{pays}。實際金額以核定結果為準。"))
    else:
        faq.append((f"租{kw}可以申請長照補助嗎？", "這項租賃目前沒有長照補助，租金需自付。"))
    return [tuple(q) for q in aid.get("faq", [])] + faq


def rental_aid_detail(aid_id, aid, items, articles_by_slug, sec="h2"):
    """介紹內容（獨立頁與彈出卡片共用）。sec：段落標題的層級（獨立頁 h2、彈出卡片 h3）。"""
    first = items[0]
    illus = "器材示意圖" if first.get("illustration") else ""
    rows = []
    for i in items:
        cap = i.get("subsidy")
        cap_txt = (f'每月最高 {cap:,} 元' + ("<small>免部分負擔</small>" if i.get("subsidy_note") == "免部分負擔" else "")
                   if cap is not None else "無")
        rows.append(f'<tr><th scope="row">{esc(i["name"])}</th>'
                    f'<td><strong>{i["rent"]:,}</strong> 元／{esc(i["unit"])}</td>'
                    f'<td>{i["deposit"]:,} 元</td><td>{cap_txt}</td></tr>')
    forms = "".join(
        f'<a class="rental-card-link" href="{esc(RENTAL_FORM_PREFILL + quote(i["name"]))}" target="_blank" rel="noopener" '
        f'aria-label="填寫預約表單：{esc(i["name"])}（開啟 Google 表單，新視窗）">'
        f'{"填寫預約表單" if len(items) == 1 else "預約" + esc(i["name"])}<span aria-hidden="true">↗</span></a>'
        for i in items)

    def ul(lines):
        return '<ul class="aid-list">' + "".join(f"<li>{esc(t)}</li>" for t in lines) + "</ul>"

    parts = [f'''<div class="aid-top">
  <figure class="aid-photo"><img src="/{esc(first["image"])}" alt="{esc(first["name"])}{illus}" width="400" height="300" loading="lazy" decoding="async">{f"<figcaption>{illus}</figcaption>" if illus else ""}</figure>
  <div class="aid-info">
    <p class="aid-intro">{esc(aid.get("intro") or aid["summary"])}</p>
    <table class="aid-price">
      <thead><tr><th scope="col">品項</th><th scope="col">租金</th><th scope="col">押金</th><th scope="col">長照補助</th></tr></thead>
      <tbody>{"".join(rows)}</tbody>
    </table>
    <p class="aid-price-note">租期、配件與運送費用請洽門市確認；長照補助須先經評估核定。<a class="link-text" href="/subsidy/guide/calculate/">補助怎麼算</a></p>
    <div class="aid-actions">{forms}<a class="aid-call" href="tel:{PHONE_TEL}">來電詢問 {PHONE_DISPLAY}</a></div>
  </div>
</div>''']
    cols = []
    if aid.get("who"):
        cols.append(f'<section class="aid-sec"><{sec}>適合誰</{sec}>{ul(aid["who"])}</section>')
    if aid.get("tips"):
        cols.append(f'<section class="aid-sec"><{sec}>挑選與使用重點</{sec}>{ul(aid["tips"])}</section>')
    if cols:
        parts.append('<div class="aid-cols">' + "".join(cols) + "</div>")
    faq = "".join(f'<details class="aid-faq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>'
                  for q, a in rental_aid_faq(aid, items))
    parts.append(f'<section class="aid-sec"><{sec}>常見問題</{sec}>{faq}</section>')
    more = []
    for slug in aid.get("articles", []):
        art = articles_by_slug.get(slug)
        if art:
            more.append(f'<li><a class="link-text" href="/articles/{slug}/">{esc(art["title"])}</a></li>')
    if aid.get("products"):
        more.append(f'<li><a class="link-text" href="{aid_guide_link(*aid["products"])}">'
                    f'看{esc(aid["products"][-1])}相關商品</a></li>')
    if more:
        parts.append(f'<section class="aid-sec"><{sec}>延伸閱讀</{sec}><ul class="aid-list">{"".join(more)}</ul></section>')
    return f'<div class="aid-detail">\n' + "\n".join(parts) + "\n</div>"


def build_rental_aid_pages(articles):
    """每個有租賃品項的輔具一頁 /rental/<代稱>/；回傳代稱清單（給 sitemap）。"""
    aids, groups = load_aids(), rental_by_aid()
    articles_by_slug = {a["slug"]: a for a in articles}
    for aid_id, items in groups.items():
        aid = aids[aid_id]
        kw = aid.get("keyword") or aid["name"]
        bc = [("首頁", "/"), ("租賃專區", "/rental/"), (f"{kw}租賃", None)]
        others = "".join(
            f'<li><a href="/rental/{o}/">{esc(aids[o].get("keyword") or aids[o]["name"])}</a></li>'
            for o in groups if o != aid_id)
        main = f"""    <div class="cat-section rental-page aid-page">
      <div class="cat-container">
        {breadcrumb(bc)}
        <header class="aid-head">
{page_heading(eyebrow="租賃專區", title=esc(f"{kw}租賃"), lead=esc(aid["summary"]), indent="          ")}
        </header>
        {rental_aid_detail(aid_id, aid, items, articles_by_slug)}
        <nav class="aid-others" aria-label="其他租賃輔具">
          <h2>其他租賃輔具</h2>
          <ul>{others}</ul>
          <p><a class="link-more" href="/rental/">← 回租賃專區</a></p>
        </nav>
      </div>
    </div>
"""
        low = min(i["rent"] for i in items)
        unit = items[0]["unit"]
        desc = (f"台南{kw}出租：{aid['summary']}東光醫療器材租金每{unit} {low:,} 元起"
                + ("，可用長照補助" if any(i.get("subsidy") is not None for i in items) else "")
                + f"。台南市立醫院對面，電話 {PHONE_DISPLAY}。")
        faq = rental_aid_faq(aid, items)
        url = f"{BASE_URL}/rental/{aid_id}/"
        jsonld = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebPage", "name": f"{kw}租賃", "url": url, "description": desc, "inLanguage": "zh-Hant"},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
            breadcrumb_jsonld(bc),
        ]}
        html_out = render_page(
            title=(f"台南{kw}租賃｜租金、押金與長照補助 — {SITE_NAME}"
                   if any(i.get("subsidy") is not None for i in items)
                   else f"台南{kw}租賃｜租金與押金 — {SITE_NAME}"),
            description=desc,
            path=f"rental/{aid_id}/",
            extra_head='\n  <link href="https://fonts.googleapis.com/css2?family=LXGW+WenKai+TC:wght@700&amp;display=swap" rel="stylesheet">',
            og_type="website",
            og_image=f"{BASE_URL}/{items[0]['image']}",
            jsonld=jsonld,
            main_html=main,
            active_url="/rental/",
            extra_css=(f'  <link rel="stylesheet" href="/assets/css/rental.css?v='
                       f'{_content_hash(("assets/css/rental.css",))}">'),
        )
        out = ROOT / "rental" / aid_id / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html_out, encoding="utf-8")
    return list(groups)


def build_rental_page(products, articles=()):
    """獨立租賃價目表，不混用販售商品的價格與 rentable 標記。
    點品項名稱或「看介紹」會跳出該輔具的介紹卡片（內容同 /rental/<代稱>/，見 build_rental_aid_pages）。"""
    items = load_rental_items()
    aids = load_aids()
    # 租賃分類（依此順序顯示）
    categories = ["行動輔具", "步行輔具", "個人照顧", "呼吸與量測"]
    # 分類錨點代稱：租賃頁分類連結為 /rental/#代稱，分享出去的連結靠它，定了就不要改；
    # 新增分類時要在這裡補一個英文代稱（小寫英文與連字號）。
    slugs = {
        "行動輔具": "mobility",
        "步行輔具": "walking",
        "個人照顧": "personal-care",
        "呼吸與量測": "breathing",
    }

    # 預估補助依長照身分別試算，比率同補助試算頁（assets/js/subsidy.js）：
    # 長期照顧服務申請及給付辦法附表五，E、F 碼（含輔具租賃）
    #   第一類 低收入戶 0%、第二類 中低收入戶 10%、第三類 一般戶 30%
    #   核定範圍 = min(租金, 每月補助上限)；自付 = floor(核定範圍 × 比率)；補助 = 核定範圍 − 自付
    # subsidy_note 為「免部分負擔」的品項，補助 = 核定範圍。
    # 靜態頁以「全額自費」輸出，身分切換由 assets/js/rental.js 計算。
    # 選項用客人認得的身分名稱（不寫「第幾類」）：第三類＝一般戶、第二類＝中低收入戶、第一類＝低收入戶
    identities = [("3", "一般戶", 30), ("2", "中低收入戶", 10), ("1", "低收入戶", 0)]

    tabs, panels = [], []
    for i, category in enumerate(categories):
        cat_items = [item for item in items if item["category"] == category]
        if category not in slugs:
            raise ValueError(f'租賃分類缺少英文代稱（build_rental_page 的 slugs）：{category}')
        pid = slugs[category]
        cur = ' aria-current="true"' if i == 0 else ""
        tabs.append(f'<a class="rental-tab" href="#{pid}" data-panel="{pid}"{cur}>'
                    f'{esc(category)}</a>')
        cards = []
        for item in cat_items:
            stock = item["stock"]
            if not isinstance(stock, int) or isinstance(stock, bool) or stock < 0:
                raise ValueError(f'租賃庫存須為非負整數：{item["name"]}')
            image_path = item.get("image", "")
            if not image_path or not (ROOT / image_path).is_file():
                raise ValueError(f'租賃品項缺少圖片：{item["name"]}')
            illus = "器材示意圖" if item.get("illustration") else ""
            figure = (f'<figure class="rental-card-image"><img src="/{esc(image_path)}" '
                      f'alt="{esc(item["name"])}{illus}" width="400" height="300" loading="lazy" decoding="async">'
                      + (f'<figcaption>{illus}</figcaption>' if illus else "") + '</figure>')
            rent, unit, cap = item["rent"], esc(item["unit"]), item["subsidy"]
            if cap is not None:
                attrs = f' data-rent="{rent}" data-cap="{cap}"' + (
                    ' data-free="1"' if item.get("subsidy_note") == "免部分負擔" else "")
                calc = (f'租金 <span>{rent:,}</span> − 補助 <span class="js-gov">0</span>')
            else:
                attrs = ""
                calc = f'租金 <span>{rent:,}</span>・無長照補助'
            stock_txt = f"尚有 {stock} 件" if stock > 0 else "暫無庫存"
            # 庫存標籤疊在照片左上角
            figure = figure.replace("</figure>", f'<span class="rental-stock">{stock_txt}</span></figure>')
            aid_url = f'/rental/{item["aid"]}/'
            # 照片也連到介紹（品名已是同一個連結，照片連結不另外給讀屏與 Tab 鍵）
            figure = figure.replace('<img ', f'<a class="rental-card-photo" href="{aid_url}" data-aid="{item["aid"]}" tabindex="-1" aria-hidden="true"><img ', 1)
            figure = figure.replace('decoding="async">', 'decoding="async"></a>', 1)
            cards.append(f'''<article class="rental-card{'' if stock else ' is-out'}"{attrs}>
                <div class="rental-card-title">
                  <h3><a href="{aid_url}" data-aid="{item["aid"]}">{esc(item["name"])}</a></h3>
                </div>
                {figure}
                <div class="rental-card-body">
                  <p class="rental-price"><span class="rental-price-label js-label">原租金</span><strong><span class="rental-dollar">$</span><span class="js-after">{rent:,}</span></strong><small>元／{unit}</small></p>
                  <p class="rental-calc">{calc}</p>
                  <p class="rental-deposit">押金另計 {item["deposit"]:,} 元</p>
                  <a class="rental-card-link" href="{esc(RENTAL_FORM_PREFILL + quote(item["name"]))}" target="_blank" rel="noopener" aria-label="填寫預約表單：{esc(item["name"])}（開啟 Google 表單，新視窗）">填寫預約表單<span aria-hidden="true">↗</span></a>
                </div>
              </article>''')
        panels.append(f'''<section class="rental-panel" id="{pid}" aria-labelledby="{pid}-title">
              <h2 class="visually-hidden rental-panel-title" id="{pid}-title">{esc(category)}</h2>
              <div class="rental-grid">
              {chr(10).join(cards)}
              </div>
            </section>''')

    # 補助身分：預設「全額自費」（不套補助），選了身分才試算；data-pct 空白表示不套補助。
    # 選單依客人最想看的自付比例排列：原租金在前，再依第一、二、三類由低到高
    id_opts = '<option value="0" data-pct="">原租金（不做補助試算）</option>' + "".join(
        f'<option value="{k}" data-pct="{pct}">自付 {pct}%（長照第{n}類{"／一般戶" if k == "3" else ""}）</option>'
        for n, (k, who, pct) in zip("一二三", reversed(identities)))
    id_list = ("<li>第一類：自付 0%（含列冊低收入戶、列冊中低收入戶）</li>"
               "<li>第二類：自付 10%</li><li>第三類（一般戶）：自付 30%</li>")
    footnote = "圖片為示意，租期、配件與運送費用請洽門市確認。"
    # 彈出卡片的內容：每個輔具一個 <template>，內容與獨立頁相同（標題降一級）
    articles_by_slug = {a["slug"]: a for a in articles}
    aid_templates = "\n".join(
        f'    <template id="aid-tpl-{aid_id}"><p class="page-eyebrow">租賃專區</p>'
        f'<h2 class="aid-dialog-title" id="aid-dialog-title">{esc((aids[aid_id].get("keyword") or aids[aid_id]["name"]) + "租賃")}</h2>'
        f'{rental_aid_detail(aid_id, aids[aid_id], group, articles_by_slug, sec="h3")}</template>'
        for aid_id, group in rental_by_aid().items())
    bc = [("首頁", "/"), ("租賃專區", None)]
    main = f"""    <div class="cat-section rental-page">
      <div class="cat-container">
        {breadcrumb(bc)}
        <h1 class="visually-hidden">租賃專區</h1>
        <div class="rental-layout">
          <aside class="rental-side">
            <h2>器材分類</h2>
            <nav class="rental-tabs" aria-label="器材分類">{''.join(tabs)}</nav>
            <div class="rental-identity">
              <label for="rental-identity">租金試算</label>
              <select id="rental-identity">{id_opts}</select>
              <details class="rental-explain">
                <summary aria-label="試算說明" title="試算說明"><svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="10"/><path d="M12 11v6"/><circle cx="12" cy="7.5" r="1.2" fill="currentColor" stroke="none"/></svg></summary>
                <div>
                  <p><b>要先申請長照才有補助。</b>須由照管專員到府評估，核定為長照失能等級 2～8 級，才能用長照額度補助輔具租賃；還沒申請可撥長照專線 1966。</p>
                  <p><b>核定後的部分負擔</b></p>
                  <ul>{id_list}</ul>
                  <p>補助比例只算在每月補助上限內，超過上限的租金自付。部分品項（如氣墊床）免部分負擔。實際金額以核定結果為準。</p>
                </div>
              </details>
            </div>
            <p class="rental-identity-note"><a class="link-more" href="/subsidy/guide/calculate/">查看補助金額與計算 →</a></p>
            <div class="rental-help">
              <b>不確定怎麼選？</b>
              <a class="link-text" href="tel:{PHONE_TEL}">來電詢問 {PHONE_DISPLAY}</a>
            </div>
          </aside>
          <div class="rental-main">
            {chr(10).join(panels)}
            <p class="rental-footnote">{footnote}</p>
          </div>
        </div>
      </div>
    </div>
    <dialog class="aid-dialog" id="aid-dialog" aria-labelledby="aid-dialog-title">
      <button type="button" class="aid-dialog-close" aria-label="關閉介紹">
        <svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>
      </button>
      <div class="aid-dialog-body"></div>
    </dialog>
{aid_templates}
"""
    desc = (f"台南東光醫療器材租賃專區：{len(items)} 項輪椅、電動床、氣墊床、氧氣機、抽痰機等"
            "輔具的租金、押金與長照補助試算，可線上預約詢問或來電確認庫存。")
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": f"租賃專區 — {SITE_NAME}",
                "url": BASE_URL + "/rental/",
                "description": desc,
            },
            breadcrumb_jsonld(bc),
        ],
    }
    html_out = render_page(
        title=f"台南輪椅、電動床、氣墊床租賃 — {SITE_NAME}",
        description=desc,
        path="rental/",
        og_type="website",
        og_image=f"{BASE_URL}/{LOGO}",
        jsonld=jsonld,
        main_html=main,
        active_url="/rental/",
        extra_css=(f'  <link rel="stylesheet" href="/assets/css/rental.css?v='
                   f'{_content_hash(("assets/css/rental.css",))}">'),
        extra_js=(f'  <script src="/assets/js/rental.js?v='
                  f'{_content_hash(("assets/js/rental.js",))}" defer></script>\n'),
    )
    out = ROOT / "rental" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_out, encoding="utf-8")


GALLERY_JS = """  <script>
    (function () {
      var main = document.getElementById('cat-gallery-img');
      var thumbs = document.querySelectorAll('.cat-gallery-thumbs button');
      thumbs.forEach(function (btn) {
        btn.addEventListener('click', function () {
          main.src = btn.dataset.src;
          thumbs.forEach(function (b) { b.classList.remove('active'); });
          btn.classList.add('active');
        });
      });
    })();
  </script>
"""


LIGHTBOX_JS = """  <script>
    (function () {
      var main = document.getElementById('cat-gallery-img');
      if (!main) return;
      var wrap = main.closest('.cat-gallery-main');

      /* ── 圖片清單（多圖時取縮圖列，否則只有主圖） ── */
      var imgs = Array.prototype.map.call(
        document.querySelectorAll('.cat-gallery-thumbs button'),
        function (b) { return b.dataset.src; });
      if (!imgs.length) imgs = [main.getAttribute('src')];
      var idx = 0;

      /* ── Lightbox ── */
      var overlay = document.createElement('div');
      overlay.className = 'cat-lightbox';
      overlay.innerHTML =
        '<button class="cat-lightbox-close" aria-label="關閉">×</button>'
        + (imgs.length > 1
           ? '<button class="cat-lightbox-nav cat-lightbox-prev" aria-label="上一張">‹</button>'
             + '<button class="cat-lightbox-nav cat-lightbox-next" aria-label="下一張">›</button>'
           : '')
        + '<img alt="">';
      document.body.appendChild(overlay);
      var big = overlay.querySelector('img');

      function show(i) {
        idx = (i + imgs.length) % imgs.length;
        big.src = imgs[idx];
      }
      function close() {
        overlay.classList.remove('open');
        document.body.style.overflow = '';
      }
      main.style.cursor = 'zoom-in';
      main.addEventListener('click', function () {
        var cur = imgs.indexOf(main.getAttribute('src'));
        show(cur < 0 ? 0 : cur);
        big.alt = main.alt;
        overlay.classList.add('open');
        document.body.style.overflow = 'hidden';
      });
      overlay.addEventListener('click', close);
      big.addEventListener('click', function (e) { e.stopPropagation(); });
      var prev = overlay.querySelector('.cat-lightbox-prev');
      var next = overlay.querySelector('.cat-lightbox-next');
      if (prev) {
        prev.addEventListener('click', function (e) { e.stopPropagation(); show(idx - 1); });
        next.addEventListener('click', function (e) { e.stopPropagation(); show(idx + 1); });
      }
      document.addEventListener('keydown', function (e) {
        if (!overlay.classList.contains('open')) return;
        if (e.key === 'Escape') close();
        if (prev && e.key === 'ArrowLeft') show(idx - 1);
        if (prev && e.key === 'ArrowRight') show(idx + 1);
      });

      /* ── 方形放大鏡（滑鼠跟隨，桌機限定） ── */
      if (wrap && window.matchMedia('(hover: hover)').matches) {
        var Z = 2, LS = 190;
        var lens = document.createElement('div');
        lens.className = 'cat-zoom-lens';
        wrap.appendChild(lens);
        wrap.addEventListener('mousemove', function (e) {
          var r = main.getBoundingClientRect();
          var x = e.clientX - r.left, y = e.clientY - r.top;
          if (x < 0 || y < 0 || x > r.width || y > r.height) {
            lens.style.display = 'none';
            return;
          }
          var wr = wrap.getBoundingClientRect();
          lens.style.display = 'block';
          lens.style.left = (e.clientX - wr.left - LS / 2) + 'px';
          lens.style.top = (e.clientY - wr.top - LS / 2) + 'px';
          lens.style.backgroundImage = 'url("' + main.getAttribute('src') + '")';
          lens.style.backgroundSize = (r.width * Z) + 'px ' + (r.height * Z) + 'px';
          lens.style.backgroundPosition =
            (-(x * Z - LS / 2)) + 'px ' + (-(y * Z - LS / 2)) + 'px';
        });
        wrap.addEventListener('mouseleave', function () {
          lens.style.display = 'none';
        });
      }
    })();
  </script>
"""

def product_jsonld(product, bc):
    cover = cover_of(product)
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Product",
                "name": product["name"],
                "url": BASE_URL + product["url"],
                "image": [BASE_URL + url_path(img) for img in product["images"]]
                         or [BASE_URL + url_path(cover)],
                "description": md_to_text(product["body"], 200) or product["name"],
                "category": product["category"],
            },
            breadcrumb_jsonld(bc),
        ],
    }
    prod = data["@graph"][0]
    if product["brand"]:
        prod["brand"] = {"@type": "Brand", "name": product["brand"]}
    if product["price"] is not None:
        price_max = product["price_max"]
        if price_max is not None and price_max > product["price"]:
            # 多規格商品用 AggregateOffer，搜尋結果才會顯示成價格區間；
            # 底下再逐一列出每個規格的報價，讓搜尋引擎拿得到明細
            prod["offers"] = {
                "@type": "AggregateOffer",
                "lowPrice": str(product["price"]),
                "highPrice": str(price_max),
                "priceCurrency": "TWD",
                "offerCount": len(product["variants"]) or None,
                "availability": "https://schema.org/InStock",
                "url": BASE_URL + product["url"],
                "offers": [
                    {
                        "@type": "Offer",
                        "name": v["label"],
                        "price": str(v["price"]),
                        "priceCurrency": "TWD",
                        "availability": "https://schema.org/InStock",
                        "url": BASE_URL + product["url"],
                    }
                    for v in product["variants"] if v["price"] is not None
                ] or None,
            }
            prod["offers"] = {k: v for k, v in prod["offers"].items()
                              if v is not None}
        else:
            prod["offers"] = {
                "@type": "Offer",
                "price": str(product["price"]),
                "priceCurrency": "TWD",
                "availability": "https://schema.org/InStock",
                "url": BASE_URL + product["url"],
            }
    return data


def build_product_pages(products):
    # ⚠️ 後台的商品預覽（admin/preview.js）照這裡的版面用 JS 再畫一次，
    #    改了商品頁的結構或顯示規則，記得一併改那邊。
    for product in products:
        images = product["images"] or [PLACEHOLDER]
        main_img = images[0]
        thumbs = ""
        if len(images) > 1:
            btns = "".join(
                '<button type="button" data-src="{src}"{cls} aria-label="檢視圖片 {n}">'
                '<img src="{src}" alt="{name} 圖片 {n}" loading="lazy" '
                'width="120" height="120"></button>'.format(
                    src=url_path(img), n=i + 1, name=esc(product["name"]),
                    cls=' class="active"' if i == 0 else "")
                for i, img in enumerate(images))
            thumbs = f'<div class="cat-gallery-thumbs">{btns}</div>'

        # 商品規格：可選規格與固定屬性合成同一張卡，全頁只出現一次「規格」。
        # 兩張分開的卡都叫規格，會讓人以為是不同的東西。
        variant_part = specs_part = ""
        variants = product["variants"]
        if variants:
            prices = [v["price"] for v in variants if v["price"] is not None]
            if prices and len(set(prices)) > 1:
                # 價格有差異才值得兩欄表；排在固定屬性之前，那是購買決策
                rows = "".join(
                    f'<tr><th scope="row">{esc(v["label"])}</th>'
                    f'<td>{esc(format_price(v["price"])) or "洽詢"}</td></tr>'
                    for v in variants)
                variant_part = (
                    '            <table class="cat-spec-table cat-variant-table">\n'
                    '              <thead><tr><th scope="col">規格</th>'
                    '<th scope="col">價格</th></tr></thead>\n'
                    f'              <tbody>{rows}</tbody>\n'
                    '            </table>\n')
            else:
                # 全部同價：價格上方已經寫過，這裡只需列出有哪些選項
                specs_part += (
                    '<tr><th scope="row">規格</th>'
                    f'<td>{esc("、".join(v["label"] for v in variants))}</td></tr>')

        specs_part += "".join(
            f'<tr><th scope="row">{esc(d.get("label", ""))}</th>'
            f'<td>{esc(d.get("value", ""))}</td></tr>'
            for d in product["specs"])

        specs_html = ""
        if variant_part or specs_part:
            attr_table = (f'            <table class="cat-spec-table">{specs_part}</table>\n'
                          if specs_part else "")
            specs_html = f"""        <section class="cat-block">
          <h2>商品規格</h2>
          <div style="overflow-x:auto;">
{variant_part}{attr_table}          </div>
        </section>
"""

        # 法定標示：查證用資訊，不是賣點，用小字低對比。商品自己的標示在上，
        # 店家藥商資訊由 STORE_REGULATORY 統一附在下方，不必逐項寫進 frontmatter。
        legal_html = ""
        if product["regulatory"]:
            legal_html = ('        <section class="cat-block cat-legal">\n'
                          '          <h2>法定標示</h2>\n'
                          '          <div class="cat-legal-body">'
                          + "<br>\n".join(esc(ln) for ln
                                          in product["regulatory"].split("\n")
                                          if ln.strip())
                          + '<p class="cat-legal-store">'
                          + "<br>\n".join(esc(ln) for ln
                                          in STORE_REGULATORY.strip().split("\n"))
                          + "</p></div>\n        </section>\n")

        desc_html = ""
        body_html = md_to_html(product["body"])
        if body_html:
            desc_html = f"""        <section class="cat-block">
          <h2>商品說明</h2>
          <div class="cat-desc">
{body_html}
          </div>
        </section>
"""

        # 商品頁不放租賃／補助標記：下方的資訊列講得更精確（租金怎麼算、
        # 是哪一種補助），標記只會讓同一件事在一個畫面出現兩次。
        # 標記留在商品卡片上——那裡沒有空間放資訊列，才需要它來快速掃視。

        # 提供方式：只留資訊列講不完的細節。「購買方式」本身已由下方的
        # 電話按鈕與蝦皮按鈕表達，不再重複一行。
        offer_rows = []
        # 「可租賃」關著時後台會藏起租金欄位，殘留的租金不顯示
        if product["rentable"]:
            offer_rows.append(("租金", product["rental_price"]
                               or "依租期而定，歡迎來電詢價"))
        if product["subsidy"]:
            offer_rows.append(("補助", "、".join(product["subsidy"])))
        offer_html = ""
        if offer_rows:
            offer_html = ('<div class="cat-offer-rows">'
                          + "".join(f'<div class="cat-offer-row">'
                                    f'<span class="cat-offer-label">{esc(k)}</span>'
                                    f'<span>{esc(v)}</span></div>'
                                    for k, v in offer_rows)
                          + "</div>")

        # 可網購且填了連結時，在電話按鈕下方補一個蝦皮下單的次要按鈕
        shopee_cta = ""
        if SHOPEE_ENABLED and "線上選購" in product["offering"] and product["shopee_url"]:
            shopee_cta = (
                f'              <a href="{esc(product["shopee_url"])}" class="cat-cta-shopee"'
                f' target="_blank" rel="noopener noreferrer">\n'
                f'                <svg width="18" height="18" viewBox="0 0 24 24" fill="none"'
                f' stroke="currentColor" stroke-width="2"><path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2'
                f' 0 0 0 2-2V6l-3-4z"/><path d="M3 6h18"/>'
                f'<path d="M16 10a4 4 0 0 1-8 0"/></svg>\n'
                f'                蝦皮下單\n'
                f'              </a>\n')

        brand_html = ""
        if product["brand"]:
            label = f'<strong>{esc(product["brand"])}</strong>'
            if product["brand_slug"]:
                label = (f'<a href="/brand/{quote(product["brand_slug"])}/">'
                         f'{label}</a>')
            brand_html = f'<p class="cat-product-brand">品牌：{label}</p>'

        price_note = ('<p class="cat-price-note">價格如有異動，以門市標示為準。</p>'
                      if product["price"] else
                      '<p class="cat-price-note">此商品採詢價報價，歡迎來電或親臨門市。</p>')

        related = [p for p in products
                   if p["category"] == product["category"] and p["slug"] != product["slug"]][:4]
        related_html = ""
        if related:
            related_html = f"""        <section class="cat-related">
          <h2>{esc(product['category'])}・其他商品</h2>
          <div class="cat-grid">
{chr(10).join(product_card(p) for p in related)}
          </div>
        </section>
"""

        cat_url = url_path(f"category/{product['category']}/")
        bc = [("商品分類", "/category/"),
              (product["category"], cat_url), (product["name"], None)]

        main = f"""    <div class="cat-section">
      <div class="cat-container">
        {breadcrumb(bc)}
        <div class="cat-product-layout">
          <div class="cat-gallery">
            <div class="cat-gallery-main">
              <img id="cat-gallery-img" src="{url_path(main_img)}" alt="{esc(product['name'])}" width="800" height="600">
            </div>
            {thumbs}
            <p class="cat-photo-note">圖片僅供參考，實品請依門市現場為主</p>
          </div>
          <div class="cat-product-info" {analytics_item_attrs(product)}>
            <h1>{esc(product['name'])}</h1>
            {brand_html}
            {price_html(product, big=True)}
            {price_note}
            {offer_html}
            <div class="cat-cta">
              <div class="cat-cta-actions">
                <a href="tel:{PHONE_TEL}" class="cat-cta-call">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.69 12a19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 3.6 1.27h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L7.91 8.91A16 16 0 0 0 16 17l.91-.91a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 23.73 18z"/></svg>
                  電話洽詢
                </a>
{shopee_cta}              </div>
              <p class="cat-cta-sub">{esc(PRODUCT_CTA_SUB)}</p>
            </div>
          </div>
        </div>
{specs_html}{desc_html}{legal_html}{related_html}
      </div>
    </div>
"""
        summary = md_to_text(product["body"], 90)
        desc_parts = [f"{product['name']}"]
        if product["brand"]:
            desc_parts.append(f"品牌 {product['brand']}")
        desc_parts.append(f"售價 {product['price_text']}" if product["price"] else "歡迎洽詢")
        meta_desc = "，".join(desc_parts) + f"。{summary}｜台南東光醫療器材，電話 {PHONE_DISPLAY}。"

        cover = cover_of(product)
        og_image = (BASE_URL + url_path(cover) if product["images"]
                    else f"{BASE_URL}/{LOGO}")
        html_out = render_page(
            title=f"{product['name']} — {SITE_NAME}",
            description=meta_desc,
            path=f"product/{product['slug']}/",
            og_type="product",
            og_image=og_image,
            jsonld=product_jsonld(product, bc),
            main_html=main,
            extra_js=(GALLERY_JS if len(images) > 1 else "")
                     + (LIGHTBOX_JS if images else ""),
            active_url=cat_url,
        )
        out = ROOT / "product" / product["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html_out, encoding="utf-8")


def build_admin_preview_constants():
    """後台商品預覽（admin/preview.js）用到的店家資料與顯示開關。

    預覽是照商品頁用 JavaScript 再畫一次，這些值由這裡輸出，
    改營業時間、藥商資訊或蝦皮開關時預覽會跟著變，不必兩邊各改一次。
    """
    consts = {
        "SHOPEE_ENABLED": SHOPEE_ENABLED,
        "PLACEHOLDER": "/" + PLACEHOLDER,
        "OFFERINGS": OFFERINGS,
        "SUBSIDIES": SUBSIDIES,
        "STORE_REGULATORY": STORE_REGULATORY.strip(),
        "PRODUCT_CTA_SUB": PRODUCT_CTA_SUB,
        "ARTICLE_COVER_MIN_RATIO": ARTICLE_COVER_MIN_RATIO,
    }
    lines = ["// 由 scripts/build_catalog.py 產生，請勿手改。", ""]
    lines += [f"export const {k} = {json.dumps(v, ensure_ascii=False)};"
              for k, v in consts.items()]
    (ROOT / "admin" / "preview-constants.js").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")


def build_brand_pages(products, brands):
    """每個品牌一頁，列出該品牌全部商品。客人常直接搜「台南 康揚輪椅」。"""
    made = []
    for slug, brand in brands.items():
        items = [p for p in products if p["brand_slug"] == slug]
        if not items:
            continue                      # 沒有商品的品牌不產生空頁面
        made.append(slug)

        by_cat = [(c, [p for p in items if p["category"] == c])
                  for c in CATEGORY_NAMES]
        blocks = []
        for cat_name, cat_items in by_cat:
            if not cat_items:
                continue
            blocks.append(f"""<section class="cat-cat-block">
  <div class="cat-cat-head">
    <h2><a href="{url_path(f"category/{cat_name}/")}">{esc(cat_name)}</a></h2>
  </div>
  <div class="cat-grid">
{chr(10).join(product_card(p) for p in cat_items)}
  </div>
</section>""")

        bc = [("商品分類", "/category/"), (brand["name"], None)]
        main = f"""    <div class="cat-section">
      <div class="cat-container">
        {breadcrumb(bc)}
        <div class="cat-page-head">
          <h1>{esc(brand['name'])}</h1>
          <p>共 {len(items)} 項商品</p>
        </div>
{chr(10).join(blocks)}
      </div>
    </div>
"""
        desc = (f"東光醫療器材 {brand['name']} 商品一覽，共 {len(items)} 項。"
                f"台南醫療輔具租賃與販售，歡迎來電 {PHONE_DISPLAY} 洽詢。")
        jsonld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "CollectionPage",
                    "name": f"{brand['name']} — {SITE_NAME}",
                    "url": BASE_URL + brand["url"],
                    "description": desc,
                },
                breadcrumb_jsonld(bc),
            ],
        }
        html_out = render_page(
            title=f"{brand['name']} — {SITE_NAME}",
            description=desc,
            path=f"brand/{slug}/",
            og_type="website",
            og_image=f"{BASE_URL}/{LOGO}",
            jsonld=jsonld,
            main_html=main,
            active_url="/",
        )
        out = ROOT / "brand" / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html_out, encoding="utf-8")
    return made


# ── 文章（/articles/） ────────────────────────────────────────────

def article_date_html(article, key="updated"):
    d = article[key]
    return (f'<time datetime="{d.isoformat()}">'
            f'{d.year} 年 {d.month} 月 {d.day} 日</time>')


def article_card(article):
    cover = ""
    if article["cover"]:
        cover = (f'<div class="art-card-cover"><img src="{url_path(article["cover"])}" '
                 f'alt="{esc(article["title"])}" loading="lazy" decoding="async" '
                 'width="400" height="225"></div>')
    return f"""<a class="art-card" href="{article['url']}">
  {cover}
  <div class="art-card-body">
    <div class="art-date">{article_date_html(article)}</div>
    <h2>{esc(article['title'])}</h2>
    <p>{esc(article['summary'])}</p>
  </div>
</a>"""


def build_articles_page(articles):
    """文章列表：全部文章一頁列完，新的在前。"""
    body = (f'<div class="art-list">\n{chr(10).join(article_card(a) for a in articles)}\n</div>'
            if articles else '<div class="cat-empty">文章準備中，敬請期待。</div>')
    bc = [("首頁", "/"), (ARTICLES_TITLE, None)]
    main = f"""    <div class="cat-section">
      <div class="cat-container">
        {breadcrumb(bc)}
        <div class="cat-page-head">
          <h1>{ARTICLES_TITLE}</h1>
          <p>輔具挑選、居家照護與補助申請的實用資訊</p>
        </div>
        <div class="art-page">
          {body}
        </div>
      </div>
    </div>
"""
    desc = (f"{SITE_NAME}{ARTICLES_TITLE}：輔具挑選、居家照護與長照補助申請的實用資訊，"
            "台南在地醫療器材行整理分享。")
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": f"{ARTICLES_TITLE} — {SITE_NAME}",
                "url": BASE_URL + "/articles/",
                "description": desc,
            },
            breadcrumb_jsonld(bc),
        ],
    }
    html_out = render_page(
        title=f"{ARTICLES_TITLE} — {SITE_NAME}",
        description=desc,
        path="articles/",
        og_type="website",
        og_image=f"{BASE_URL}/{LOGO}",
        jsonld=jsonld,
        main_html=main,
    )
    out = ROOT / "articles" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_out, encoding="utf-8")


ARTICLE_OTHERS_COUNT = 5   # 右欄「其他文章」最多列幾篇

# 封面寬高比（寬 ÷ 高）至少這麼橫，才放到文章頁標題上方（固定 16:9 置中裁切）。
# 4:3 約 1.33；正方形、直式的商品照會被切掉太多，不放。後台預覽 admin/preview.js 用同一個值
ARTICLE_COVER_MIN_RATIO = 1.3

# 內文最後一段的封面照片來源（文章撰寫規則要求的固定格式），封面有放出來時移到圖下當圖說
_COVER_CREDIT_RE = re.compile(r"\n\s*\n\s*((?:封面)?照片來源[:：][^\n]*)\s*$")


def image_size(path):
    """讀 JPEG／PNG／WebP 檔頭取得 (寬, 高)；讀不出來回傳 None。"""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8 ":
            return (int.from_bytes(data[26:28], "little") & 0x3FFF,
                    int.from_bytes(data[28:30], "little") & 0x3FFF)
        if kind == b"VP8L":
            b = int.from_bytes(data[21:25], "little")
            return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
        if kind == b"VP8X":
            return (int.from_bytes(data[24:27], "little") + 1,
                    int.from_bytes(data[27:30], "little") + 1)
        return None
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seg = int.from_bytes(data[i + 2:i + 4], "big")
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                return (int.from_bytes(data[i + 7:i + 9], "big"),
                        int.from_bytes(data[i + 5:i + 7], "big"))
            i += 2 + seg
    return None


def cover_is_wide(article):
    """封面夠橫（見 ARTICLE_COVER_MIN_RATIO）才放在文章頁標題上方。"""
    if not article["cover"]:
        return False
    size = image_size(ROOT / article["cover"])
    return bool(size and size[1] and size[0] / size[1] >= ARTICLE_COVER_MIN_RATIO)


def split_cover_credit(body):
    """回傳 (去掉照片來源的內文, 照片來源那一行 Markdown)；沒有就回傳 (原內文, "")。"""
    m = _COVER_CREDIT_RE.search("\n\n" + body.rstrip())
    if not m:
        return body, ""
    return ("\n\n" + body.rstrip())[:m.start()].strip(), m.group(1).strip()


def article_cover(article, credit_md):
    """標題上方的封面大圖；照片來源縮成圖下的小字。"""
    caption = (f'<figcaption>{_inline(re.sub(r"^封面", "", credit_md))}</figcaption>'
               if credit_md else "")
    return (f'<figure class="art-cover"><img src="{url_path(article["cover"])}" '
            f'alt="{esc(article["title"])}" width="1200" height="675" '
            f'fetchpriority="high" decoding="async">{caption}</figure>')


def article_byline(article):
    """標題下方：發布日期。"""
    return f'<div class="art-byline art-date">發布日期：{article_date_html(article, "created")}</div>'


def article_updated(article):
    """文章最底部：最後更新日期。"""
    return f'<div class="art-updated art-date">最後更新日期：{article_date_html(article)}</div>'

ARTICLE_JS = """  <script>
    (function () {
      // 分享欄的「複製連結」：不支援剪貼簿的瀏覽器改跳出網址讓人自己複製
      var copy = document.querySelector('[data-copy-url]');
      if (copy) {
        copy.addEventListener('click', function () {
          var url = copy.getAttribute('data-copy-url');
          // 圖示按鈕沒有文字，複製成功時在按鈕旁亮出「已複製」兩秒
          var done = function () {
            copy.classList.add('is-copied');
            setTimeout(function () { copy.classList.remove('is-copied'); }, 2000);
          };
          var ask = function () { window.prompt('複製這個網址', url); };
          if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, ask);
          else ask();
        });
      }
      // 目錄：捲到哪一段就亮哪一段
      var links = [].slice.call(document.querySelectorAll('.art-toc a'));
      if (!links.length) return;
      var heads = links.map(function (a) {
        return document.getElementById(a.getAttribute('href').slice(1));
      });
      function update() {
        var cur = 0;
        heads.forEach(function (h, i) {
          if (h && h.getBoundingClientRect().top <= 160) cur = i;
        });
        links.forEach(function (a, i) { a.classList.toggle('active', i === cur); });
      }
      window.addEventListener('scroll', update, { passive: true });
      update();
    })();
  </script>
"""


def article_toc(body_html):
    """替內文的 h2 加上錨點，回傳 (加好錨點的內文, 左欄目錄 HTML)。沒有小標題就沒有目錄。"""
    items = []

    def add_id(m):
        anchor = f"sec-{len(items) + 1}"
        items.append(f'<li><a href="#{anchor}">{re.sub(r"<[^>]+>", "", m.group(1))}</a></li>')
        return f'<h2 id="{anchor}">{m.group(1)}</h2>'

    body_html = re.sub(r"<h2>(.*?)</h2>", add_id, body_html)
    toc = (f'<div class="art-rail-block"><div class="art-rail-h">本文目錄</div>'
           f'<ul class="art-toc">{"".join(items)}</ul></div>' if items else "")
    return body_html, toc


# 分享圖示（LINE、Facebook 與頁尾同一組圖形）
SHARE_ICON_LINE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M19.365 9.863c.349 0 .63.285.63.631 0 .345-.281.63-.63.63H17.61v1.125h1.755c.349 0 .63.283.63.63 0 .344-.281.629-.63.629h-2.386c-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63h2.386c.346 0 .627.285.627.63 0 .349-.281.63-.63.63H17.61v1.125h1.755zm-3.855 3.016c0 .27-.174.51-.432.596-.064.021-.133.031-.199.031-.211 0-.391-.09-.51-.25l-2.443-3.317v2.94c0 .344-.279.629-.631.629-.346 0-.626-.285-.626-.629V8.108c0-.27.173-.51.43-.595.06-.023.136-.033.194-.033.195 0 .375.104.495.254l2.462 3.33V8.108c0-.345.282-.63.63-.63.345 0 .63.285.63.63v4.771zm-5.741 0c0 .344-.282.629-.631.629-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63.346 0 .628.285.628.63v4.771zm-2.466.629H4.917c-.345 0-.63-.285-.63-.629V8.108c0-.345.285-.63.63-.63.348 0 .63.285.63.63v4.141h1.756c.348 0 .629.283.629.63 0 .344-.282.629-.629.629M24 10.314C24 4.943 18.615.572 12 .572S0 4.943 0 10.314c0 4.811 4.27 8.842 10.035 9.608.391.082.923.258 1.058.59.12.301.079.766.038 1.08l-.164 1.02c-.045.301-.24 1.186 1.049.645 1.291-.539 6.916-4.078 9.436-6.975C23.176 14.393 24 12.458 24 10.314"/></svg>'
SHARE_ICON_FB = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>'
SHARE_ICON_LINK = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>'


def article_share(article):
    url = BASE_URL + article["url"]
    enc = quote(url, safe="")
    return f"""<div class="art-rail-block">
            <div class="art-rail-h">分享</div>
            <div class="art-share">
              <a class="art-share-line" href="https://social-plugins.line.me/lineit/share?url={enc}" target="_blank" rel="noopener" aria-label="分享到 LINE" title="分享到 LINE">{SHARE_ICON_LINE}</a>
              <a class="art-share-fb" href="https://www.facebook.com/sharer/sharer.php?u={enc}" target="_blank" rel="noopener" aria-label="分享到 Facebook" title="分享到 Facebook">{SHARE_ICON_FB}</a>
              <button type="button" class="art-share-copy" data-copy-url="{esc(url)}" aria-label="複製連結" title="複製連結">{SHARE_ICON_LINK}</button>
            </div>
          </div>"""


def article_products(article, products_by_slug):
    """右欄「相關商品」：照片＋名稱＋價格，連到商品頁。下架或刪掉的商品略過。"""
    cards = []
    for slug in article["related"]:
        p = products_by_slug.get(slug)
        if not p:
            print(f"⚠️  articles/{article['slug']}.md：相關商品「{slug}」不存在或未上架，略過",
                  file=sys.stderr)
            continue
        cover = cover_of(p)
        thumb = thumb_path(cover)
        img = (f'<img src="{url_path(cover)}" alt="{esc(p["name"])}" '
               'loading="lazy" decoding="async" width="400" height="300">')
        photo = (f'<picture><source srcset="{thumb}" type="image/webp">{img}</picture>'
                 if thumb else img)
        price = (f'<span class="art-prod-price">{esc(p["price_text"])}</span>' if p["price_text"]
                 else '<span class="art-prod-price art-prod-ask">歡迎洽詢</span>')
        cards.append(f'<a class="art-prod" href="{p["url"]}">'
                     f'<span class="art-prod-photo">{photo}</span>'
                     f'<span class="art-prod-name">{esc(p["name"])}</span>{price}</a>')
    if not cards:
        return ""
    return (f'<div class="art-rail-block"><div class="art-rail-h">相關商品</div>'
            f'<div class="art-prods">{"".join(cards)}</div></div>')


def article_others(article, articles):
    others = [o for o in articles if o["slug"] != article["slug"]][:ARTICLE_OTHERS_COUNT]
    if not others:
        return ""
    items = "".join(
        f'<li><a href="{o["url"]}">{esc(o["title"])}</a>'
        f'<span class="art-date">{article_date_html(o)}</span></li>'
        for o in others)
    return (f'<div class="art-rail-block"><div class="art-rail-h">其他文章</div>'
            f'<ul class="art-others">{items}</ul></div>')


def build_article_pages(articles, products):
    """文章頁：中間是閱讀寬度的文章，電腦上左欄放目錄與分享、右欄放相關商品與其他文章；
    螢幕不夠寬時左欄收起，右欄移到文章下方。"""
    # ⚠️ 後台的文章預覽（admin/preview.js 的 ArticlePreview）照這裡的文章版面用 JS 再畫一次，
    #    這裡改了文章本身的版面，那邊要跟著改（左右欄不畫）
    products_by_slug = {p["slug"]: p for p in products}
    for a in articles:
        bc = [("首頁", "/"), (ARTICLES_TITLE, "/articles/"), (a["title"], None)]
        wide = cover_is_wide(a)
        body_md, credit_md = split_cover_credit(a["body"]) if wide else (a["body"], "")
        body_html, toc = article_toc(md_to_html(body_md, min_heading=2))
        main = f"""    <div class="cat-section">
      <div class="cat-container">
        {breadcrumb(bc)}
        <div class="art-layout">
        <aside class="art-rail art-rail-l">
          {toc}
          {article_share(a)}
        </aside>
        <div class="art-main">
        <article class="art-article">
          {article_cover(a, credit_md) if wide else ""}
          <header class="art-head">
            <h1>{esc(a['title'])}</h1>
            {article_byline(a)}
          </header>
          <div class="cat-desc art-body">
{body_html}
          </div>
          {article_updated(a)}
        </article>
        <div class="art-back"><a class="link-more" href="/articles/">← 回{ARTICLES_TITLE}</a></div>
        </div>
        <aside class="art-rail art-rail-r">
          {article_products(a, products_by_slug)}
          {article_others(a, articles)}
        </aside>
        </div>
      </div>
    </div>
"""
        og_image = (BASE_URL + url_path(a["cover"]) if a["cover"]
                    else f"{BASE_URL}/{LOGO}")
        jsonld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Article",
                    "headline": a["title"],
                    "datePublished": a["created"].isoformat(),
                    "dateModified": a["updated"].isoformat(),
                    "image": og_image,
                    "url": BASE_URL + a["url"],
                    "author": {"@type": "Organization", "name": SITE_NAME_FULL},
                    "publisher": {"@type": "Organization", "name": SITE_NAME_FULL},
                },
                breadcrumb_jsonld(bc),
            ],
        }
        html_out = render_page(
            title=f"{a['title']} — {SITE_NAME}",
            description=a["summary"],
            path=f"articles/{a['slug']}/",
            og_type="article",
            og_image=og_image,
            jsonld=jsonld,
            main_html=main,
            extra_js=ARTICLE_JS,
        )
        out = ROOT / "articles" / a["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html_out, encoding="utf-8")


# ── 長照補助文件生成工具（/subsidy/tool/） ────────────────────────────────────
#
# 給付項目、購置價格上限、最低使用年限：
#   長期照顧服務申請及給付辦法「附表四 照顧組合表」第一組（E、F 碼）
# 部分負擔比率：
#   同辦法「附表五」— E、F 碼 第一類 0%、第二類 10%、第三類 30%
#
# 品項資料與計算邏輯都在 assets/js/subsidy.js，不在本檔；
# 法規修正時請一併更新 SUBSIDY_BASIS 的版本日期，讓頁面標示與資料一致。

SUBSIDY_BASIS = "115.07.01 施行版本"
SUBSIDY_UPDATED = "115.08.30"


def build_subsidy_page():
    """長照輔具補助試算頁：試算金額並產生台南市格式之給付證明暨契約書。廠商資料（名稱／地址／代表人）刻意不預設帶入，由使用者輸入後存於自己瀏覽器的 localStorage；本站原始碼為公開 repo，不放公司資料。
    """
    bc = [("首頁", "/"), ("長照補助文件生成工具", None)]

    main = f"""    <div class="cat-section">
      <div class="cat-container">
        {breadcrumb(bc)}
        <div class="sub-wrap">

          <header class="sub-intro">
            <h1>台南長照輔具補助試算</h1>
            <label class="sub-kh"><input type="checkbox" id="sbKaohsiung"> 高雄購買（Word 檔「此致」改為「高雄 縣（市）政府」）</label>
            <p>依中央「長期照顧服務申請及給付辦法」試算長照輔具及居家無障礙環境改善服務（第一組 E、F 碼）的購買與修繕補助金額，並可產生台南市格式的「長照輔具服務給付證明暨契約書」Word 檔。</p>
            <div class="sub-basis">
              <span>第一組 E、F 碼</span>
              <span>每 3 年 4 萬元額度</span>
              <span>依據 {SUBSIDY_BASIS}</span>
              <span>資料更新 {SUBSIDY_UPDATED}</span>
            </div>
          </header>

          <section class="sub-card">
            <h2>申請資料</h2>
            <div class="sub-grid sub-g3">
              <div>
                <label for="sbName">申請人姓名</label>
                <input id="sbName" placeholder="請輸入申請人姓名">
              </div>
              <div>
                <label for="sbId">身分證字號（選填）</label>
                <input id="sbId" placeholder="未填則印空白欄">
              </div>
              <div>
                <label for="sbTel">聯絡電話（選填）</label>
                <input id="sbTel" placeholder="未填則印空白欄">
              </div>
              <div>
                <label for="sbCopay">部分負擔類別</label>
                <select id="sbCopay">
                  <option value="0">第一類　低收入戶（部分負擔 0%）</option>
                  <option value="0.1">第二類　中低收入戶（部分負擔 10%）</option>
                  <option value="0.3" selected>第三類　一般戶（部分負擔 30%）</option>
                </select>
              </div>
              <div>
                <label for="sbQuota">本次可用給付額度（元）</label>
                <input id="sbQuota" type="number" min="0" step="1" value="40000">
              </div>
              <div>
                <label for="sbY">證明書日期（民國）</label>
                <div class="sub-grid sub-g3" style="gap:6px">
                  <input id="sbY" type="number" aria-label="年" placeholder="年">
                  <input id="sbM" type="number" aria-label="月" placeholder="月">
                  <input id="sbD" type="number" aria-label="日" placeholder="日">
                </div>
              </div>
            </div>
          </section>

          <section class="sub-card">
            <h2>
              <span>廠商資料（乙方）</span>
              <button type="button" class="sub-btn-link" id="sbVendorClear">清除已儲存的廠商資料</button>
            </h2>
            <div class="sub-grid sub-g3">
              <div>
                <label for="sbVendorName">廠商名稱</label>
                <input id="sbVendorName" placeholder="販售或修繕之單位名稱">
              </div>
              <div>
                <label for="sbVendorAddr">地址</label>
                <input id="sbVendorAddr" placeholder="廠商地址">
              </div>
              <div>
                <label for="sbVendorRep">代表人</label>
                <input id="sbVendorRep" placeholder="代表人姓名">
              </div>
            </div>
          </section>

          <section class="sub-card">
            <h2>購買／修繕明細</h2>
            <div id="sbRows"></div>
            <button type="button" class="sub-btn-add" id="sbAdd">＋ 新增明細</button>
          </section>

          <section class="sub-card">
            <h2>試算結果</h2>
            <div class="sub-stats">
              <div class="sub-stat"><div class="k">購買總金額</div><div class="v" id="sbSumPrice">0 元</div></div>
              <div class="sub-stat sub-stat-gov"><div class="k">申請給付金額（政府）</div><div class="v" id="sbSumGov">0 元</div></div>
              <div class="sub-stat sub-stat-self"><div class="k">民眾部分負擔（含超額）</div><div class="v" id="sbSumSelf">0 元</div></div>
              <div class="sub-stat sub-stat-over"><div class="k">其中超額自費</div><div class="v" id="sbSumOver">0 元</div></div>
            </div>
            <div class="sub-stats" style="margin-top:12px">
              <div class="sub-stat"><div class="k">本次扣除長照額度</div><div class="v" id="sbSumUse">0 元</div></div>
              <div class="sub-stat"><div class="k">剩餘給付額度</div><div class="v" id="sbSumLeft">0 元</div></div>
            </div>
            <div class="sub-note" id="sbWarn" hidden></div>

            <div class="sub-actions">
              <button type="button" class="sub-btn-main" id="sbWord"
                      data-template="/assets/templates/certificate-template.json?v={SUBSIDY_ASSET_VERSION}">下載 Word 版給付證明</button>
            </div>
            <div class="sub-note" id="sbMsg" hidden></div>
          </section>

          <p class="sub-disclaimer">
            <strong>計算依據</strong>：給付項目、購置價格上限與最低使用年限依「長期照顧服務申請及給付辦法」附表四；部分負擔比率依同辦法附表五，E、F 碼為第一類 0%、第二類 10%、第三類 30%，金額小數點後無條件捨去。長照額度以給付價格（含部分負擔）扣除。<br>
            本試算工具由{SITE_NAME_FULL}自行製作，<strong>非中央機關或台南市政府提供之系統</strong>，僅供初步試算與作業參考。實際給付金額以主管機關核定為準；送件前請以衛生局最新公告之表單格式為準。<br>
            填寫內容僅在您的瀏覽器中計算，不會上傳。試算有疑問歡迎來電
            <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a> 洽詢。
          </p>

        </div>
      </div>
    </div>
"""

    desc = ("台南長照輔具補助試算：依長期照顧服務申請及給付辦法附表四、附表五，"
            "試算輔具購置與居家無障礙環境改善的給付金額、民眾部分負擔與超額自費，"
            "並可產生台南市格式的長照輔具服務給付證明暨契約書。")
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebApplication",
                "name": "長照補助文件生成工具",
                "url": BASE_URL + "/subsidy/tool/",
                "applicationCategory": "FinanceApplication",
                "operatingSystem": "Web",
                "description": desc,
                "offers": {"@type": "Offer", "price": "0",
                           "priceCurrency": "TWD"},
            },
            breadcrumb_jsonld(bc),
        ],
    }
    html_out = render_page(
        title=f"長照補助文件生成工具 — {SITE_NAME}",
        description=desc,
        path="subsidy/tool/",
        og_type="website",
        og_image=f"{BASE_URL}/{LOGO}",
        jsonld=jsonld,
        body_class="page-bg-warm",
        main_html=main,
        extra_head=(f'\n  <link rel="stylesheet" '
                    f'href="/assets/css/subsidy.css?v={CSS_VERSION}">'),
        extra_js=f'  <script src="/assets/js/subsidy.js?v={SUBSIDY_ASSET_VERSION}"></script>\n',
    )
    out = ROOT / "subsidy" / "tool" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_out, encoding="utf-8")


def build_subsidy_guide_page():
    """民眾版指南：與試算頁分開，並隨目錄建置保留共用頁首頁尾。
    總覽頁＋兩個獨立子頁（申請資格與流程、金額與計算），範本各自在 scripts/templates/subsidy-guide*.html；
    互動（額度罐、自付試算等）只在「金額與計算」頁，程式在 assets/js/subsidy-guide.js。"""
    paths = {
        "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 20 20 0 0 1-8.6-3.1 20 20 0 0 1-6-6A20 20 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .3 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
        "clipboard": '<rect x="5" y="4" width="14" height="18" rx="2"/><rect x="9" y="2" width="6" height="4" rx="1"/><path d="M9 11h6m-6 5h6"/>',
        "check-circle": '<circle cx="12" cy="12" r="10"/><path d="m7 12 3 3 7-7"/>',
        "alert": '<path d="m10.3 3.9-8 14a2 2 0 0 0 1.7 3h16a2 2 0 0 0 1.7-3l-8-14a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4m0 4h.01"/>',
        "people": '<circle cx="9" cy="7" r="4"/><path d="M2 21v-2a7 7 0 0 1 14 0v2H2m15-18a4 4 0 0 1 0 8m2 3a7 7 0 0 1 3 5v2h-3"/>',
        "home": '<path d="m2 10 10-8 10 8M5 8v13h14V8M9 21v-8h6v8"/>',
        "cart": '<path d="M2 3h3l3 14h11l3-10H6M9 21h.01M19 21h.01"/><circle cx="9" cy="21" r="1"/><circle cx="19" cy="21" r="1"/>',
        "calendar": '<rect x="3" y="5" width="18" height="17" rx="2"/><path d="M16 2v6M8 2v6M3 11h18M8 15h2m4 0h2m-8 4h2"/>',
        "arrow-down": '<path d="M12 3v18m-7-7 7 7 7-7"/>',
        "chat": '<path d="M21 11a8 8 0 0 1-8 8 9 9 0 0 1-4-1l-6 3 2-6a9 9 0 0 1-1-4 8 8 0 0 1 17 0Z"/>',
    }

    def icon(match):
        return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
                'aria-hidden="true" focusable="false">' + paths[match.group(1)] + '</svg>')

    # (網址, 範本, 麵包屑最後一層, 頁面標題, 說明, 是否載入互動程式)
    pages = [
        ("subsidy/guide/", "subsidy-guide.html", None,
         "台南長照補助指南｜資格、申請流程與自付費用",
         "台南長照輔具及居家無障礙改善怎麼申請？看懂補助什麼、補助多少、怎麼開始，再連到申請資格與流程、金額與計算。先核定再購買、租賃或施工；核定後歡迎洽東光詢問品項與費用。",
         False),
        ("subsidy/guide/apply/", "subsidy-guide-apply.html", "申請資格與流程",
         "長照補助申請資格與流程｜台南長照補助指南",
         "台南長照輔具補助誰可以申請？住在台南、長照等級 2～8 級，加上符合身分就能申請。用圖看懂打 1966 到拿到輔具的 4 個步驟。",
         False),
        ("subsidy/guide/calculate/", "subsidy-guide-calculate.html", "金額與計算",
         "長照補助金額與自付計算｜台南長照補助指南",
         "長照輔具補助能補多少、自己付多少？看身分、給付組別、品項上限三件事，在示意核定單上選一選就能算出自付金額，附兩樣一起買的範例。",
         True),
    ]
    css = ('<link rel="stylesheet" href="/assets/css/subsidy-guide.css?v='
           + _content_hash(["assets/css/subsidy-guide.css"]) + '">')
    js = ('  <script src="/assets/js/subsidy-guide.js?v='
          + _content_hash(["assets/js/subsidy-guide.js"]) + '" defer></script>\n')
    for path, tpl, crumb, title, desc, with_js in pages:
        bc = [("首頁", "/"), ("長照補助指南", "/subsidy/guide/" if crumb else None)]
        if crumb:
            bc.append((crumb, None))
        main = render_template(tpl, {"breadcrumb": breadcrumb(bc)})
        main = re.sub(r"\{\{icon:([a-z-]+)\}\}", icon, main)
        html_out = render_page(
            title=f"{title} — {SITE_NAME}",
            description=desc,
            path=path,
            og_type="website",
            og_image=f"{BASE_URL}/assets/images/home-care.webp",
            jsonld={"@context": "https://schema.org", "@graph": [
                {"@type": "WebPage", "name": title.split("｜")[0],
                 "url": BASE_URL + "/" + path, "dateModified": "2026-12-11",
                 "inLanguage": "zh-Hant"},
                breadcrumb_jsonld(bc),
            ]},
            main_html=main,
            active_url="/subsidy/guide/",
            extra_head='\n  <link href="https://fonts.googleapis.com/css2?family=LXGW+WenKai+TC:wght@700&amp;display=swap" rel="stylesheet">',
            extra_css=css,
            extra_js=js if with_js else "",
        )
        out = ROOT / path / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html_out, encoding="utf-8")


# ── 輔具挑選指南（/assistive/guide/）─────────────────────────
#
# 從三個問題（能不能站→能不能走→能不能走遠）的人字型樹狀圖，帶到對應的輔具與居家改善。
# 文字與品項清單都在下方 AID_GUIDE_RESULTS；樣式在 assets/css/assistive-guide.css，
# 版面是左欄樹狀圖（下方接洽詢區塊）、右欄對應品項；切換在 assets/js/assistive-guide.js（沒有 JS 時右欄全部結果依序顯示）。
# 照片：assets/images/subsidy-guide/、products/ 是店內既有圖；
# assets/images/assistive-guide/ 是 Pixabay 授權圖，來源見同資料夾 README.md。

AID_GUIDE_NAME = "輔具挑選指南"                     # 小標、麵包屑、頁尾連結
AID_GUIDE_TITLE = "要怎麼選擇適合的輔具？"                  # 大標
AID_GUIDE_QUERY = "要怎麼挑選最適合的輔具"          # 民眾搜尋用的問句：放在 <title>、描述與結構化資料
AID_GUIDE_SUBTITLE = "依使用者情況回答三個問題，幫你找到適合的輔具"  # 說明
AID_GUIDE_NOTE = "本指南整理自東光店員多年長照經驗，僅供參考。"

# aids：輔具代稱，名稱、照片、說明、相關商品分類都在 content/aids.json（與租賃介紹共用）；
# 有租賃品項的輔具會加「可租借」標籤，連到該輔具的租賃介紹頁。
# 相關商品：子分類有上架商品時連到子分類頁，否則連主分類頁（見 aid_guide_link()）
AID_GUIDE_RESULTS = [
    {
        "id": "no-stand",
        "scene": ("站不起來，大多躺在床上", "assets/images/subsidy-guide/s-bed.webp",
                  ("使用者大多時間在床上。", "照顧重點是躺得舒服、不長壓瘡，照顧的人也省力、不傷腰。")),
        "aids": ["electric-bed", "air-mattress", "transfer-belt", "wheelchair-reclining", "commode-wheeled"],
        "home": [
            ("移除門檻、架斜坡", "assets/images/assistive-guide/ramp.webp",
             "房間、浴室、大門的門檻是輪椅和便盆椅最大的阻礙，可以拆除、墊平或加斜坡板。"),
            ("騰出床邊與通道空間", "assets/images/subsidy-guide/s-bed.webp",
             "床的兩側留出照顧者站立和輪椅迴轉的空間，常走的路線不要堆雜物、電線。"),
        ],
    },
    {
        "id": "no-walk",
        "scene": ("能站，但沒辦法走", "assets/images/subsidy-guide/s-wc.webp",
                  ("扶著東西站得起來，移動多半靠輪椅。", "重點是安全地站起來，再移到輪椅、馬桶或椅子上。")),
        "aids": ["bed-rail", "walker", "wheelchair", "commode-folding", "shower-chair"],
        "home": [
            ("馬桶、浴室加裝扶手", "assets/images/subsidy-guide/s-bath.webp",
             "馬桶旁、淋浴區裝牢固的扶手，坐下和站起時有地方抓；毛巾架、門把不能代替扶手。"),
            ("移除門檻、架斜坡", "assets/images/assistive-guide/ramp.webp",
             "讓輪椅能順利進出房間、浴室和大門。"),
        ],
    },
    {
        "id": "no-far",
        "scene": ("能走，但走不遠", "assets/images/subsidy-guide/s-walk.webp",
                  ("在家扶著還能走，出門走一段就累。", "家裡多一個支撐，出門備一台輪椅，就能放心出去走走。")),
        "aids": ["quad-cane", "rollator", "wheelchair-lightweight"],
        "home": [
            ("樓梯、走道加扶手", "assets/images/assistive-guide/stair-rail.webp",
             "樓梯兩側和常走的走道裝連續扶手，走累時隨時有地方扶。"),
            ("浴室扶手與防滑", "assets/images/subsidy-guide/s-bath.webp",
             "加裝扶手、鋪防滑墊或做地面防滑處理。"),
        ],
    },
]

# 三題都回答「能」：情境、輔具（格式同上）與居家安全重點
AID_GUIDE_OK_SCENE = ("走得穩，能自己出門", "assets/images/assistive-guide/walk-out.webp",
                      ("行動還不錯！", "現在把家裡的防跌做好，就能繼續自在地過日子。"))
AID_GUIDE_OK_AIDS = ["cane"]
AID_GUIDE_OK = [
    ("地面保持乾燥、不堆雜物", "浴室鋪防滑墊，走道上的電線、地毯邊角、雜物收好。"),
    ("夜間留一盞燈", "床邊到廁所的路線裝小夜燈或感應燈，起夜時看得清楚。"),
    ("穿合腳、防滑的鞋", "不穿拖鞋或太鬆的鞋走動，鞋底要有止滑紋路。"),
]


def aid_guide_link(cat, sub=""):
    if sub and sub in NAV_SUBS.get(cat, []):
        return url_path(f"category/{cat}/{sub}/")
    return url_path(f"category/{cat}/")


def build_aid_guide_page():
    bc = [("首頁", "/"), (AID_GUIDE_NAME, None)]

    aids, rental = load_aids(), rental_by_aid()

    def aid_card(aid_id):
        aid = aids[aid_id]
        if not aid.get("guide_image"):
            raise ValueError(f"content/aids.json 的 {aid_id} 缺少 guide_image（輔具挑選指南要用）")
        return card(aid["name"], aid["guide_image"], aid["summary"],
                    aid_guide_link(*aid["products"]) if aid.get("products") else None,
                    f"/rental/{aid_id}/" if aid_id in rental else None)

    def card(name, img, desc, link=None, rental_url=None):
        badge = (f'<a class="fg-card-badge" href="{rental_url}">可租借</a>' if rental_url else "")
        more = (f'<a class="fg-card-link link-more" href="{link}">看相關商品 →</a>' if link else "")
        return f"""            <li class="fg-card">
              <div class="fg-card-img"><img src="/{img}" alt="{esc(name)}" loading="lazy" width="360" height="270"></div>
              <div class="fg-card-body">
                <h4 class="fg-card-name">{esc(name)}{badge}</h4>
                <p class="fg-card-desc">{esc(desc)}</p>
                {more}
              </div>
            </li>"""

    def scene(title, img, lead):   # lead：照意思分好的兩句，各佔一行
        return f"""          <div class="fg-scene">
            <img class="fg-scene-img" src="/{img}" alt="" loading="lazy" width="480" height="360">
            <div class="fg-scene-text">
              <p class="fg-scene-tag">依你的回答</p>
              <h2 class="fg-scene-title">{esc(title)}</h2>
              <p class="fg-scene-lead">{"".join(f'<span>{esc(t)}</span>' for t in lead)}</p>
            </div>
          </div>"""

    # 右欄：每個結果一個面板，開頭先用情境照片和一句話說明是哪一種狀況
    panels = []
    for r in AID_GUIDE_RESULTS:
        aid_cards = "\n".join(aid_card(a) for a in r["aids"])
        home = "\n".join(card(n, img, d) for n, img, d in r["home"])
        panels.append(f"""        <section class="fg-panel" id="{r['id']}" data-fg-panel>
{scene(*r["scene"])}
          <h3 class="fg-sub">適合的輔具</h3>
          <ul class="fg-cards">
{aid_cards}
          </ul>
          <h3 class="fg-sub">居家環境改善</h3>
          <ul class="fg-cards fg-cards-home">
{home}
          </ul>
        </section>""")
    ok_items = "\n".join(f"            <li><b>{esc(t)}</b>{esc(d)}</li>" for t, d in AID_GUIDE_OK)
    ok_aids = "\n".join(aid_card(a) for a in AID_GUIDE_OK_AIDS)
    panels.append(f"""        <section class="fg-panel" id="ok" data-fg-panel>
{scene(*AID_GUIDE_OK_SCENE)}
          <h3 class="fg-sub">適合的輔具</h3>
          <ul class="fg-cards fg-cards-home">
{ok_aids}
          </ul>
          <h3 class="fg-sub">居家安全重點</h3>
          <ul class="fg-tips">
{ok_items}
          </ul>
        </section>""")

    # 左欄：人字型樹狀圖（SVG）。每一題往下分成左「不能」、右「能」，
    # 「不能」就是結果（可點），「能」往下接下一題；第 3 題的「能」也是結果。
    # 座標：第 i 題的中心 x = 100 + 70i、頂端 y = 176i；兩個答案在題目頂端下方 112px、左右各 70px。
    all_ids = "no-stand no-walk no-far ok"
    questions = ["能自己站起來嗎？", "能走幾步路嗎？", "能走到外面嗎？"]
    no_ids = ["no-stand", "no-walk", "no-far"]
    yes_on = ["no-walk no-far ok", "no-far ok", "ok"]   # 走「能」這一支時要亮起的結果
    q_on = [all_ids, "no-walk no-far ok", "no-far ok"]
    parts = []
    for i, q in enumerate(questions):
        cx, y = 100 + 70 * i, 176 * i
        qw = 16 * len(q) + 32   # 題目框寬度跟著字數，左右各留 16px（字級 16px）
        py = y + 112   # 答案的頂端
        lx, rx = cx - 70, cx + 70
        parts.append(
            f'<path class="fg-t-line" data-on="{no_ids[i]}" d="M{cx} {y + 52} L{lx} {py}"/>'
            f'<path class="fg-t-line" data-on="{yes_on[i]}" d="M{cx} {y + 52} L{rx} {py}"/>')
        if i < 2:   # 「能」往下接下一題
            parts.append(f'<path class="fg-t-line" data-on="{yes_on[i]}" d="M{rx} {py + 32} L{rx} {y + 176}"/>')
        parts.append(
            f'<g class="fg-t-q" data-on="{q_on[i]}">'
            f'<rect x="{cx - qw // 2}" y="{y}" width="{qw}" height="52" rx="10"/>'
            f'<text x="{cx}" y="{y + 32}">{esc(q)}</text>'
            f'<circle cx="{cx - qw // 2}" cy="{y}" r="11"/><text class="fg-t-num" x="{cx - qw // 2}" y="{y + 5}">{i + 1}</text></g>')

        def leaf(x, rid, label, w):
            return (f'<a class="fg-t-leaf" href="#{rid}" data-fg-leaf="{rid}" aria-label="{label}：看適合的輔具">'
                    f'<rect x="{x - w // 2}" y="{py}" width="{w}" height="32" rx="16"/>'
                    f'<text x="{x}" y="{py + 21}">{label} ›</text></a>')
        parts.append(leaf(lx, no_ids[i], "不能", 68))
        if i < 2:
            parts.append(f'<g class="fg-t-yes" data-on="{yes_on[i]}"><rect x="{rx - 24}" y="{py}" width="48" height="32" rx="16"/>'
                         f'<text x="{rx}" y="{py + 21}">能</text></g>')
        else:
            parts.append(leaf(rx, "ok", "能", 56))
    tree = f"""        <nav class="fg-tree" aria-label="判斷流程">
          <svg class="fg-tree-svg" viewBox="-4 -14 348 516" role="group" aria-label="輔具挑選樹狀圖">
            {''.join(parts)}
          </svg>
        </nav>"""

    # 版面在 scripts/templates/assistive-guide.html；這裡只填入文字常數、樹狀圖與右側面板
    main = render_template("assistive-guide.html", {
        "breadcrumb": breadcrumb(bc),
        "name": esc(AID_GUIDE_NAME),
        "title": esc(AID_GUIDE_TITLE),
        "note": esc(AID_GUIDE_NOTE),
        "lead": esc(AID_GUIDE_SUBTITLE),
        "tree": tree,
        "panels": "\n".join(panels),
    })

    html_out = render_page(
        title=f"{AID_GUIDE_QUERY}？{AID_GUIDE_NAME}｜{AID_GUIDE_SUBTITLE} — {SITE_NAME}",
        description=f"{AID_GUIDE_QUERY}？還能不能站、能不能走、能不能走遠，依行動能力找出適合的電動床、輪椅、助行器、拐杖、便盆椅，"
                    "以及扶手、斜坡等居家無障礙改善。台南東光醫療器材可租可買，歡迎到店試用。",
        path="assistive/guide/",
        extra_head='\n  <link href="https://fonts.googleapis.com/css2?family=LXGW+WenKai+TC:wght@700&amp;display=swap" rel="stylesheet">',
        og_type="website",
        og_image=f"{BASE_URL}/assets/images/subsidy-guide/s-walk.webp",
        jsonld={"@context": "https://schema.org", "@graph": [
            {"@type": "WebPage", "name": AID_GUIDE_NAME, "alternateName": AID_GUIDE_QUERY,
             "description": AID_GUIDE_SUBTITLE,
             "url": BASE_URL + "/assistive/guide/", "inLanguage": "zh-Hant"},
            breadcrumb_jsonld(bc),
        ]},
        main_html=main,
        active_url="/assistive/guide/",
        extra_css='<link rel="stylesheet" href="/assets/css/assistive-guide.css?v='
                  + _content_hash(["assets/css/assistive-guide.css"]) + '">',
        extra_js='  <script src="/assets/js/assistive-guide.js?v='
                 + _content_hash(["assets/js/assistive-guide.js"]) + '" defer></script>\n',
    )
    out = ROOT / "assistive" / "guide" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_out, encoding="utf-8")


def build_sitemap(products, brand_slugs=(), articles=(), rental_aids=()):
    today = date.today().isoformat()
    paths = ["", "category/", "rental/", "about/", "subsidy/tool/", "subsidy/guide/", "subsidy/guide/apply/", "subsidy/guide/calculate/", "assistive/guide/", "articles/"]
    paths += [f"category/{c}/" for c in CATEGORY_NAMES]
    paths += [f"category/{c}/{sub}/"
              for c in CATEGORY_NAMES for sub in NAV_SUBS.get(c, [])]
    paths += [f"brand/{s}/" for s in brand_slugs]
    paths += [f"product/{p['slug']}/" for p in products]
    paths += [f"articles/{a['slug']}/" for a in articles]
    paths += [f"rental/{a}/" for a in rental_aids]
    entries = "\n".join(
        f"  <url>\n    <loc>{BASE_URL}{url_path(p) if p else '/'}</loc>\n"
        f"    <lastmod>{today}</lastmod>\n  </url>"
        for p in paths)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           f"{entries}\n</urlset>\n")
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")


def build_robots():
    """robots.txt：全站開放，並指出 sitemap 位置讓搜尋引擎自己找得到。"""
    txt = ("User-agent: *\n"
           "Allow: /\n\n"
           f"Sitemap: {BASE_URL}/sitemap.xml\n")
    (ROOT / "robots.txt").write_text(txt, encoding="utf-8")


def build_search_index(products):
    index = {
        "products": [
            {
                "name": p["name"],
                "brand": p["brand"],
                "category": p["category"],
                "subcategory": p["subcategory"],
                "offering": p["offering"],
                "rentable": p["rentable"],
                "subsidy": p["subsidy"],
                "price": p["price"],
                "price_text": p["price_text"],
                "url": p["url"],
                "image": url_path(cover_of(p)),
            }
            for p in products
        ]
    }
    out = ROOT / "catalog" / "search-index.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(index, ensure_ascii=False, indent=2),
                   encoding="utf-8")


# ── 主流程 ──────────────────────────────────────────────

def build_about_page():
    """關於我們：版面在 scripts/templates/about.html。"""
    bc = [("首頁", "/"), ("關於我們", None)]
    main = render_template("about.html", {"breadcrumb": breadcrumb(bc)})
    html_out = render_page(
        title=f"關於我們 — {SITE_NAME}",
        description="東光醫療器材二十年來以認真、負責、專業的態度服務台南地區，提供醫療器材租賃及販售、"
                    f"輔具補助諮詢、醫用耗材批發零售。台南市東區崇德路677號，電話 {PHONE_DISPLAY}。",
        path="about/",
        og_type="website",
        og_image=f"{BASE_URL}/assets/images/store-banner.jpg",
        jsonld={
            "@context": "https://schema.org",
            "@type": "AboutPage",
            "name": "關於東光醫療器材",
            "url": BASE_URL + "/about/",
            "mainEntity": {
                "@type": "Organization",
                "name": "台南東光儀器有限公司",
                "alternateName": SITE_NAME,
                "url": BASE_URL + "/",
                "logo": f"{BASE_URL}/{LOGO}",
                "description": "東光醫療器材醫療輔具租賃，秉持認真、負責、專業的態度超過二十年",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "崇德路677號",
                    "addressLocality": "東區",
                    "addressRegion": "台南市",
                    "addressCountry": "TW",
                },
                "telephone": "+886-6-290-7244",
            },
        },
        main_html=main,
        active_url="/about/",
        extra_head='\n  <link href="https://fonts.googleapis.com/css2?family=LXGW+WenKai+TC:wght@700&amp;display=swap" rel="stylesheet">',
        main_class="",
        catalog_css=False,
    )
    out = ROOT / "about" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_out, encoding="utf-8")


def sync_admin_scripts():
    """後台 admin/index.html 載入的自製 JS 加上內容版本號。

    GitHub Pages 會讓瀏覽器快取 JS 約 10 分鐘，不加版本號的話，改完
    範例字或欄位規則後店員常常還看到舊版。須在 build_admin_preview_constants()
    之後執行，版本號才涵蓋最新的常數檔。
    """
    path = ROOT / "admin" / "index.html"
    if not path.is_file():
        return
    version = _content_hash("admin/" + f for f in (
        "preview.js", "preview-constants.js", "field-examples.js", "field-rules.js"))
    text = path.read_text(encoding="utf-8")
    text = re.sub(r'src="((?:preview|field-examples|field-rules)\.js)(\?v=\w+)?"',
                  rf'src="\1?v={version}"', text)
    path.write_text(text, encoding="utf-8")


def main():
    # Windows 主控台預設 cp950，直接印中文／emoji 會 UnicodeEncodeError
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    # 確保無圖商品的預設圖存在
    placeholder = ROOT / PLACEHOLDER
    if not placeholder.is_file():
        placeholder.parent.mkdir(parents=True, exist_ok=True)
        placeholder.write_text(PLACEHOLDER_SVG, encoding="utf-8")

    brands = load_brands()
    products = load_products(brands)
    articles = load_articles()
    print(f"讀取 {len(products)} 項已發布商品、{len(brands)} 個品牌、{len(articles)} 篇文章")

    NAV_SUBS.update(compute_nav_subs(products))

    # 重建產出目錄（皆為純產生內容，可安全清除）
    for d in ("catalog", "category", "product", "rental", "brand", "subsidy",
              "articles", "assistive-guide", "assistive", "about"):
        shutil.rmtree(ROOT / d, ignore_errors=True)

    build_home_page(products)
    build_catalog_redirect()
    build_categories_page(products)
    build_category_pages(products)
    build_subcategory_pages(products)
    build_rental_page(products, articles)
    rental_aids = build_rental_aid_pages(articles)
    build_subsidy_page()
    build_subsidy_guide_page()
    build_aid_guide_page()
    build_about_page()
    brand_slugs = build_brand_pages(products, brands)
    build_product_pages(products)
    build_articles_page(articles)
    build_article_pages(articles, products)
    build_search_index(products)
    build_sitemap(products, brand_slugs, articles, rental_aids)
    build_robots()
    build_admin_preview_constants()
    sync_admin_scripts()

    rentable = sum(1 for p in products if p["rentable"])
    pages = 10 + len(CATEGORIES) + len(brand_slugs) + len(products) + len(articles) + len(rental_aids)
    print(f"✅ 產生完成：{pages} 個頁面（首頁 + 1 分類總覽 + 1 租賃專區 + 1 補助試算 + "
          f"3 補助指南 + 1 輔具挑選 + 1 關於我們 + 1 文章列表 + {len(CATEGORIES)} 分類 + {len(brand_slugs)} 品牌 + "
          f"{len(products)} 商品 + {len(articles)} 文章 + {len(rental_aids)} 租賃輔具介紹）、"
          "sitemap.xml、search-index.json")
    print(f"   其中可租賃 {rentable} 項")


if __name__ == "__main__":
    main()
