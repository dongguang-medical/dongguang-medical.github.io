"""Build the locally hosted Source Han Sans TW bold subset for the hero title.

Requires fonttools[woff] (asset maintenance only, not the catalog build).
Usage: python scripts/make_hero_font.py path/to/SourceHanSansTW-Bold.otf
The original font is downloaded separately; see assets/fonts/source-han-origin.txt.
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
    source = (ROOT / "scripts/build_catalog.py").read_text(encoding="utf-8")
    title = re.search(r'<h1 id="home-title">(.*?)</h1>', source, re.S).group(1)
    text = re.sub(r"<[^>]+>", "", title) + string.printable
    options = subset.Options()
    options.flavor = "woff2"
    font = TTFont(args.source, recalcTimestamp=False)
    worker = subset.Subsetter(options=options)
    worker.populate(text=text)
    worker.subset(font)
    # Rename the derivative subset rather than reusing the original family name.
    names = {1: "Dongguang Hero Sans", 2: "Bold", 3: "DongguangHeroSans-Bold-1",
             4: "Dongguang Hero Sans Bold", 6: "DongguangHeroSans-Bold",
             16: "Dongguang Hero Sans", 17: "Bold"}
    for record in font["name"].names:
        if record.nameID in names:
            record.string = names[record.nameID].encode(record.getEncoding())
    if "CFF " in font:
        cff = font["CFF "].cff
        cff.fontNames[0] = "DongguangHeroSans-Bold"
        cff.topDictIndex[0].FamilyName = "Dongguang Hero Sans"
        cff.topDictIndex[0].FullName = "Dongguang Hero Sans Bold"
    font.flavor = "woff2"
    target = ROOT / "assets/fonts/source-han-hero-bold.woff2"
    font.save(target)
    version = hashlib.sha256(target.read_bytes()).hexdigest()[:10]
    css_path = ROOT / "assets/css/home.css"
    css = css_path.read_text(encoding="utf-8")
    css = re.sub(r"/assets/fonts/source-han-hero-bold\.woff2(?:\?v=[a-f0-9]+)?",
                 f"/assets/fonts/source-han-hero-bold.woff2?v={version}", css)
    css_path.write_text(css, encoding="utf-8")
    print(f"Built {target.name}: {target.stat().st_size} bytes")


if __name__ == "__main__":
    main()
