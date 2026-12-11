"""Build the locally hosted LXGW WenKai TC bold subset for the hero title.

Requires fonttools[woff] (asset maintenance only, not the catalog build).
Usage: python scripts/make_hero_font.py path/to/LXGWWenKaiTC-Bold.ttf
The original font is downloaded separately; see assets/fonts/hero-font-origin.txt.
"""
import argparse
import hashlib
import re
import string
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    # 首頁大標寫在首頁範本的頁首標題組（{{heading … 大標: … }}）裡
    source = (ROOT / "scripts/templates/home.html").read_text(encoding="utf-8")
    title = re.search(r"^\s*大標:\s*(.*)$", source, re.M).group(1)
    text = re.sub(r"<[^>]+>", "", title) + string.printable
    options = subset.Options()
    options.flavor = "woff2"
    font = TTFont(args.source, recalcTimestamp=False)
    worker = subset.Subsetter(options=options)
    worker.populate(text=text)
    worker.subset(font)
    # Rename the derivative subset rather than reusing the original family name.
    names = {1: "Dongguang Hero", 2: "Bold", 3: "DongguangHero-Bold-1",
             4: "Dongguang Hero Bold", 6: "DongguangHero-Bold",
             16: "Dongguang Hero", 17: "Bold"}
    for record in font["name"].names:
        if record.nameID in names:
            record.string = names[record.nameID].encode(record.getEncoding())
    if "CFF " in font:
        cff = font["CFF "].cff
        cff.fontNames[0] = "DongguangHero-Bold"
        cff.topDictIndex[0].FamilyName = "Dongguang Hero"
        cff.topDictIndex[0].FullName = "Dongguang Hero Bold"
    font.flavor = "woff2"
    target = ROOT / "assets/fonts/hero-title-bold.woff2"
    font.save(target)
    version = hashlib.sha256(target.read_bytes()).hexdigest()[:10]
    css_path = ROOT / "assets/css/home.css"
    css = css_path.read_text(encoding="utf-8")
    css = re.sub(r"/assets/fonts/hero-title-bold\.woff2(?:\?v=[a-f0-9]+)?",
                 f"/assets/fonts/hero-title-bold.woff2?v={version}", css)
    css_path.write_text(css, encoding="utf-8")
    print(f"Built {target.name}: {target.stat().st_size} bytes")


if __name__ == "__main__":
    main()
