#!/usr/bin/env python3
"""從 Pixabay 找文章封面、下載並裁成網站用的尺寸。

文章撰寫流程見 docs/文章撰寫規則.md。需要環境變數 PIXABAY_API_KEY，
網路要能連 pixabay.com 與 cdn.pixabay.com。需要 Pillow（CI 與雲端環境都有）。

  python3 scripts/article_cover.py search "wheelchair home"   # 列出候選（含預覽網址）
  python3 scripts/article_cover.py fetch 928653 air-mattress    # 下載指定圖

fetch 會存成 assets/uploads/article-<名稱>-cover.webp：置中裁成 4:3、
縮成 1200×900、WebP，超過 500KB 就降品質重存。最後印出文末要貼的來源標示。

Pixabay 規定不能長期直接連結它的圖片網址，要下載到自己的網站存放，
所以一律下載進 repo，不在文章裡引用 pixabay 的圖片網址。
"""
import io
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "uploads"
API = "https://pixabay.com/api/"
SIZE = (1200, 900)          # 列表卡片固定 4:3（catalog.css 的 .art-card-cover）
MAX_BYTES = 500 * 1024
# Pixabay 前面有 Cloudflare，不帶 User-Agent 會被當成機器人擋掉（403）
HEADERS = {"User-Agent": "dongguang-medical-site/1.0"}


def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def api(**params):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        sys.exit("缺少環境變數 PIXABAY_API_KEY")
    params = {"key": key, "image_type": "photo", "safesearch": "true", **params}
    return json.loads(get(API + "?" + urllib.parse.urlencode(params)))


def search(query):
    data = api(q=query, orientation="horizontal", per_page=20)
    for h in data["hits"]:
        print(f'{h["id"]}\t{h["imageWidth"]}x{h["imageHeight"]}\t{h["user"]}\t{h["tags"]}')
        print(f'\t預覽 {h["previewURL"]}')
        print(f'\t頁面 {h["pageURL"]}')
    print(f'共 {data["totalHits"]} 筆，列出前 {len(data["hits"])} 筆', file=sys.stderr)


def fetch(image_id, name):
    hits = api(id=image_id)["hits"]
    if not hits:
        sys.exit(f"找不到圖片 {image_id}")
    h = hits[0]
    with Image.open(io.BytesIO(get(h["largeImageURL"]))) as im:
        im = im.convert("RGB")
        # 置中裁成 4:3 再縮小
        w, hgt = im.size
        target = SIZE[0] / SIZE[1]
        if w / hgt > target:
            nw = round(hgt * target)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, hgt))
        else:
            nh = round(w / target)
            im = im.crop((0, (hgt - nh) // 2, w, (hgt - nh) // 2 + nh))
        im = im.resize(SIZE, Image.LANCZOS)
        out = OUT_DIR / f"article-{name}-cover.webp"
        for quality in (82, 75, 68, 60):
            buf = io.BytesIO()
            im.save(buf, "WEBP", quality=quality, method=6)
            if buf.tell() <= MAX_BYTES:
                break
        out.write_bytes(buf.getvalue())
    print(f"已存 {out.relative_to(ROOT)}（{out.stat().st_size // 1024} KB）")
    print(f"封面欄位：/{out.relative_to(ROOT).as_posix()}")
    print(f'文末來源：封面照片來源：[Pixabay]({h["pageURL"]})（攝影：{h["user"]}）')


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "search":
        search(" ".join(sys.argv[2:]))
    elif len(sys.argv) == 4 and sys.argv[1] == "fetch":
        fetch(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
