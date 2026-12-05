#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
article_links.py
────────────────
文章站內連結的確定性檢查：列出可以連的網址、檢查文章裡的連結有沒有連到不存在的頁面。
不要憑分類清單或檔名猜網址：子分類底下沒有上架商品時不會產生頁面，未發布的文章也沒有頁面。

可連的網址以 sitemap.xml 為準（build_catalog.py 每次建置都會重寫它），
所以新增、上下架商品或文章之後，要先跑 python3 scripts/build_catalog.py 再用本程式。

用法：
  python3 scripts/article_links.py list              # 列出全部可連的網址與頁面名稱（含頁內分區錨點）
  python3 scripts/article_links.py list 血壓          # 只列網址或頁面名稱含關鍵字的
  python3 scripts/article_links.py check             # 檢查 content/articles/ 全部文章
  python3 scripts/article_links.py check content/articles/xxx.md   # 只檢查指定文章

check 檢查的項目：
  - 站內頁面連結（/ 開頭，或 https://dongguang-medical.com/ 開頭）要在 sitemap.xml 裡，
    結尾要有斜線（/rental/ 而不是 /rental）
  - 有 # 錨點的（例如 /rental/#walking），該頁要有這個 id
  - 站內檔案連結與圖片（/assets/... 這類有副檔名的）檔案要存在
  - 不能用相對路徑（不是 / 、http(s):、tel:、mailto: 開頭的）
有任何問題時結束代碼為 1。
"""

import html
import re
import signal
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
ARTICLES_DIR = ROOT / "content" / "articles"
SITEMAP = ROOT / "sitemap.xml"
BASE_URL = "https://dongguang-medical.com"

# Markdown 連結與圖片：[文字](網址)、![說明](網址)（與 build_catalog.py 的 _LINK_RE 同一種寫法）
_MD_LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")
_LOC_RE = re.compile(r"<loc>([^<]+)</loc>")
_TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S)
_ID_RE = re.compile(r'\sid="([^"]+)"')
# 頁面自己的頁內連結 <a href="#x">名稱</a>：這些是頁面設計好讓人跳過去的分區（例如租賃專區的分類分頁），
# list 會把它們列成可連的錨點。文章頁的目錄（#sec-1…）跟著小標題順序變，不列出來
_IN_PAGE_LINK_RE = re.compile(r'<a\b[^>]*\shref="#([^"]+)"[^>]*>(.*?)</a>', re.S)

# list 時的分組順序與名稱（依網址第一段）
GROUPS = [
    ("", "首頁與固定頁面"),
    ("category", "分類頁"),
    ("product", "商品頁"),
    ("brand", "品牌頁"),
    ("articles", "文章"),
]


def load_pages():
    """回傳 {網址路徑: 頁面名稱}，網址路徑是解碼後的中文，例如 /category/健康量測/。"""
    if not SITEMAP.is_file():
        sys.exit("找不到 sitemap.xml，請先執行 python3 scripts/build_catalog.py")
    pages = {}
    for loc in _LOC_RE.findall(SITEMAP.read_text(encoding="utf-8")):
        path = unquote(urlsplit(html.unescape(loc.strip())).path) or "/"
        pages[path] = page_title(path)
    return pages


def page_title(path):
    """從產生出來的頁面讀 <title>，去掉「 — 東光醫療器材」這類站名尾巴。"""
    f = ROOT / path.strip("/") / "index.html"
    try:
        m = _TITLE_RE.search(f.read_text(encoding="utf-8"))
    except OSError:
        return ""
    title = html.unescape(m.group(1)).strip() if m else ""
    return re.sub(r"\s*—\s*東光醫療器材$", "", title) if path != "/" else title


def page_html(path):
    try:
        return (ROOT / path.strip("/") / "index.html").read_text(encoding="utf-8")
    except OSError:
        return ""


def page_ids(path, _cache={}):
    """頁面上所有元素的 id。"""
    if path not in _cache:
        _cache[path] = set(_ID_RE.findall(page_html(path)))
    return _cache[path]


def page_anchors(path):
    """頁面設計好的分區錨點 [(id, 名稱)]：頁面自己有 <a href="#id"> 連過去、而且該 id 存在的。"""
    if path.startswith("/articles/"):
        return []
    ids = page_ids(path)
    seen, out = set(), []
    for anchor, inner in _IN_PAGE_LINK_RE.findall(page_html(path)):
        if anchor in ids and anchor not in seen:
            seen.add(anchor)
            out.append((anchor, html.unescape(re.sub(r"<[^>]+>|\s+", "", inner))))
    return out


def group_of(path):
    first = path.strip("/").split("/")[0]
    keys = [k for k, _ in GROUPS]
    return first if first in keys and first else ""


def cmd_list(keyword):
    pages = load_pages()
    shown = 0
    for key, label in GROUPS:
        items = []
        for p, t in pages.items():
            if group_of(p) != key:
                continue
            items.append((p, t))
            items += [(f"{p}#{a}", f"{t}・{name}") for a, name in page_anchors(p)]
        items = [(p, t) for p, t in items if not keyword or keyword in p or keyword in t]
        if not items:
            continue
        print(f"\n## {label}（{len(items)}）")
        for p, t in sorted(items):
            print(f"{p}\t{t}")
        shown += len(items)
    print(f"\n共 {shown} 個可連的網址（以 sitemap.xml 為準；# 後面是頁內分區）")
    return 0


def check_link(url, pages):
    """回傳問題說明；沒問題回傳 None。"""
    if url.startswith(("http://", "https://")):
        if not url.startswith(BASE_URL + "/") and url != BASE_URL:
            return None                        # 外部網站不檢查
        url = url[len(BASE_URL):] or "/"
    elif url.startswith(("tel:", "mailto:", "#")):
        return None
    elif not url.startswith("/"):
        return "相對路徑：站內連結要用 / 開頭的完整路徑"
    parts = urlsplit(url)
    path = unquote(parts.path)
    anchor = unquote(parts.fragment)
    last = path.rstrip("/").rsplit("/", 1)[-1]
    if "." in last:                            # 有副檔名：檔案或圖片
        return None if (ROOT / path.lstrip("/")).is_file() else "檔案不存在"
    if path in pages:
        if anchor and anchor not in page_ids(path):
            return f"這一頁沒有 #{anchor} 這個錨點"
        return None
    if path + "/" in pages:
        return f"結尾少了斜線，應為 {path}/"
    return "頁面不存在（不在 sitemap.xml 裡）"


def cmd_check(files):
    pages = load_pages()
    targets = [Path(f) for f in files] if files else sorted(ARTICLES_DIR.glob("*.md"))
    problems = total = 0
    for md_file in targets:
        text = md_file.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            for bang, label, url in _MD_LINK_RE.findall(line):
                total += 1
                issue = check_link(url, pages)
                if issue:
                    problems += 1
                    kind = "圖片" if bang else "連結"
                    print(f"❌ {md_file.name}:{lineno}  {kind}「{label}」{url} → {issue}")
    print(f"檢查 {len(targets)} 篇文章、{total} 個連結：" +
          (f"{problems} 個有問題" if problems else "全部正常"))
    return 1 if problems else 0


def main(argv):
    if not argv or argv[0] not in ("list", "check"):
        print(__doc__)
        return 2
    if argv[0] == "list":
        return cmd_list(argv[1] if len(argv) > 1 else "")
    return cmd_check(argv[1:])


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"):              # 接 | head 時不噴 BrokenPipeError
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main(sys.argv[1:]))
