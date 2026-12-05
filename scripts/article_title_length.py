#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
article_title_length.py
───────────────────────
數文章標題的字數（確定性計算，不要用目測或 AI 估算）。

規則：
  - 半形字元算 0.5 字：英文字母、數字、半形空白與半形標點（Unicode 東亞寬度 Na／H）
  - 其他字元算 1 字：中文、全形標點（，？、）、全形英數等

上限 TITLE_MAX = 24：文章頁電腦版的標題欄寬 720px、字級 30px，一行剛好放 24 個全形字，
第 25 個字就會掉到第二行（catalog.css 的 .art-head h1）。改了那裡的寬度或字級，這裡要跟著改。

用法：
  python3 scripts/article_title_length.py "氣墊床怎麼選？"   # 數指定的標題（可給多個）
  python3 scripts/article_title_length.py                    # 檢查 content/articles/ 全部文章

有任何標題超過上限時結束代碼為 1。
"""

import sys
import unicodedata
from pathlib import Path

TITLE_MAX = 24
HALF_WIDTH = ("Na", "H")   # unicodedata.east_asian_width 的半形類別，算 0.5 字

ROOT = Path(__file__).resolve().parent.parent
ARTICLES_DIR = ROOT / "content" / "articles"


def title_length(title):
    """標題字數：先做 NFC 正規化（組合字算一個字），去掉頭尾空白，
    半形字元算 0.5、其他算 1。"""
    text = unicodedata.normalize("NFC", str(title or "")).strip()
    return sum(0.5 if unicodedata.east_asian_width(ch) in HALF_WIDTH else 1 for ch in text)


def fmt(n):
    """22.0 → 22、22.5 → 22.5"""
    return f"{n:g}"


def _report(label, title):
    n = title_length(title)
    ok = n <= TITLE_MAX
    mark = "OK  " if ok else "超過"
    print(f"{mark} {fmt(n):>4} 字  {label}{title}")
    return ok


def main(argv):
    ok = True
    if argv:
        for title in argv:
            ok &= _report("", title)
    else:
        from build_catalog import parse_frontmatter   # 與產生器用同一套 frontmatter 解析
        files = sorted(ARTICLES_DIR.glob("*.md"))
        if not files:
            print("content/articles/ 沒有文章")
        for md_file in files:
            fm, _ = parse_frontmatter(md_file.read_text(encoding="utf-8"))
            ok &= _report(f"{md_file.name}：", str(fm.get("title", "") or ""))
    print(f"上限 {TITLE_MAX} 字（中文與全形標點算 1；英文、數字、半形空白與標點算 0.5）")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
