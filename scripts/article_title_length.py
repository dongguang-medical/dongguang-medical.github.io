#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
article_title_length.py
───────────────────────
數文章標題的字數（確定性計算，不要用目測或 AI 估算）。

規則：每一個字元算 1 字，中文、標點、英文字母、數字、空白都一樣算 1。
英數其實比中文窄，一律算 1 是保守算法：算出來沒超過，電腦版就一定排得進一行。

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

ROOT = Path(__file__).resolve().parent.parent
ARTICLES_DIR = ROOT / "content" / "articles"


def title_length(title):
    """標題字數：先做 NFC 正規化（組合字算一個字），去掉頭尾空白，再數字元。"""
    return len(unicodedata.normalize("NFC", str(title or "")).strip())


def _report(label, title):
    n = title_length(title)
    ok = n <= TITLE_MAX
    mark = "OK  " if ok else "超過"
    print(f"{mark} {n:>3} 字  {label}{title}")
    return ok


def main(argv):
    ok = True
    if argv:
        for title in argv:
            ok &= _report("", title)
    else:
        # 延遲匯入：build_catalog 也會匯入本檔，放在最上面會循環匯入
        from build_catalog import parse_frontmatter
        files = sorted(ARTICLES_DIR.glob("*.md"))
        if not files:
            print("content/articles/ 沒有文章")
        for md_file in files:
            fm, _ = parse_frontmatter(md_file.read_text(encoding="utf-8"))
            ok &= _report(f"{md_file.name}：", str(fm.get("title", "") or ""))
    print(f"上限 {TITLE_MAX} 字（每個字元算 1，標點、英數、空白都算）")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
