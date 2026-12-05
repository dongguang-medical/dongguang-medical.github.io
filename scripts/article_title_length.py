#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
article_title_length.py
───────────────────────
數文章標題的字數（確定性計算，不要用目測或 AI 估算）。

規則（照標題字型實際量到的寬度，以一個中文字為 1，取略寬的值）：
  - 中文、全形標點（，？、）、全形英數：1
  - 大寫英文 A–Z：1（實測 M、W 約 0.9）
  - 小寫英文 a–z、數字 0–9：0.6（實測約 0.59）
  - 半形空白：0.25（實測約 0.23）
  - 其他半形符號（- ( ) / 等，Unicode 東亞寬度 Na／H）：0.5（實測約 0.4）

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
HALF_WIDTH = ("Na", "H")   # unicodedata.east_asian_width 的半形類別


def char_width(ch):
    """一個字元的寬度（中文字 = 1）。"""
    if "A" <= ch <= "Z":
        return 1
    if "a" <= ch <= "z" or "0" <= ch <= "9":
        return 0.6
    if ch == " ":
        return 0.25
    if unicodedata.east_asian_width(ch) in HALF_WIDTH:
        return 0.5
    return 1

ROOT = Path(__file__).resolve().parent.parent
ARTICLES_DIR = ROOT / "content" / "articles"


def title_length(title):
    """標題字數：先做 NFC 正規化（組合字算一個字），去掉頭尾空白，
    再把每個字元的寬度（char_width）加起來，取到小數兩位。"""
    text = unicodedata.normalize("NFC", str(title or "")).strip()
    return round(sum(char_width(ch) for ch in text), 2)


def fmt(n):
    """22.0 → 22、22.45 → 22.45"""
    return f"{n:g}"


def _report(label, title):
    n = title_length(title)
    ok = n <= TITLE_MAX
    mark = "OK  " if ok else "超過"
    print(f"{mark} {fmt(n):>5} 字  {label}{title}")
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
    print(f"上限 {TITLE_MAX} 字（中文、全形標點、大寫英文 1；小寫英文與數字 0.6；"
          "半形空白 0.25；其他半形符號 0.5）")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
