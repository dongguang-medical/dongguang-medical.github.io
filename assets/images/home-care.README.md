# 首頁照護情境素材

使用內建 image_gen 生成，供首頁與租賃服務的情境展示，並非實際販售機型的商品照片。商品卡片維持現有實拍與原廠素材；門市區使用既有 `store-front.jpg`。

- `home-care.webp`：桌機用 2172 × 724 橫幅，約 90 KB。
- `home-care-mobile.webp`：手機用 1536 × 1024 構圖，約 90 KB。
- 生成後使用 Pillow 轉換為 WebP，沒有把文字或按鈕烘焙在照片中。
- 圖片由 `scripts/build_catalog.py` 引用，排版由 `assets/css/home.css` 控制。

## 手機構圖生成提示

Generate a PHOTOGRAPHIC WEBSITE HERO ASSET ONLY, not a website screenshot. Reference image shows approved mood and object placement. Create a wide landscape 3:2 photograph, high resolution, natural commercial product editorial photography of a tidy warm home care setting. Right half a realistic black manual wheelchair in three-quarter view, beside a brown walking cane, far right a white digital blood pressure monitor with black cuff on low rounded natural oak side table and a small leafy potted plant. Sage green matte wall, warm oak floor, gentle daylight from unseen window at left creating soft natural shadows. LEFT 45 percent of photograph MUST be completely empty warm ivory wall and floor with subtle natural sunlight, usable negative space for separately rendered HTML text. Keep wheelchair entirely on right half, not in empty area. Objects occupy lower two thirds, full wheelchair wheels visible. Calm trustworthy real Taiwanese medical supply shop editorial mood, no people, no signage, absolutely NO TEXT, NO LOGO, NO BUTTONS, NO UI, NO overlays, NO labels, NO watermark. Accurate plausible wheelchair mechanics, natural proportions. Avoid fake monitor numbers, keep screen small and unobtrusive. Colors #F8F5EE ivory, sage, oak, charcoal. This will be used as actual background image for responsive homepage. Only photo.

## 桌機構圖生成提示

Create a 3:1 EXTRA WIDE PANORAMIC website hero PHOTO, approximately 2400 pixels wide x 800 high. Edit reference into a wider panoramic composition, NOT a tall photo. Preserve the same exact black wheelchair, brown cane, small blood pressure monitor and leafy plant on oak side table, sage wall, warm natural sunlit oak floor. Important: all objects fit fully in RIGHT 50 percent, wheelchair handles and ALL WHEELS fully visible with some margin both top and bottom. LEFT HALF completely EMPTY warm ivory wall and floor for separately rendered HTML text. Full floor baseline and soft shadows. Wheelchair is a medium sized object fully visible at right, not huge and not cut off at any edge. Keep realistic correct wheelchair mechanics and calm same lighting and colors. NO TEXT, NO UI, NO buttons, no logos. This is the final real photo background of a shallow desktop banner, must be EXTRA WIDE 3:1 aspect ratio with objects fitting its shallow height.
