# 寬螢幕主視覺修正版

- 使用內建 image_gen 參照原本 `home-care.webp` 生成單張照片。
- `home-care-wide.webp`：2172 × 724，約 99 KB。此版增加鏡頭構圖的左右與下方留白，並移除右側牆角；原圖保留。
- 轉為 WebP 使用 Pillow，沒有將文字或搜尋框合成進照片。
- 新構圖重新校準為水平 65%、垂直 67% 焦點；不套用舊圖的焦點數值。
- 主視覺內容使用與商品區相同的 1100px 最大寬度，窄畫面左右保留 16px。
- 以使用者提供的約 1514 × 410 主視覺截圖為垂直構圖基準（約 3.7:1）。原圖是 3:1，因此照片高度固定為區塊高度的 3.7 / 3 倍，保留原本 67% 垂直焦點。輪椅相對高度與上下留白不再因視窗寬度改變。
- 區塊至少 410px 高，超寬螢幕依 3.7:1 等比例增高；窄螢幕只裁切左右，維持水平 65% 焦點。仍使用單張完整照片，沒有分層或遮罩。更換不同長寬比的素材時，須同步更新 `--hero-image-ratio`。
- 已檢查 1920px、2560px、3440px 的寬圖呈現，以及 320px 起的內容對齊與搜尋。

## 生成提示

Edit target: attached existing photographic website hero. Create a NEW EXTRA WIDE PANORAMIC hero asset, ideally 3840x960 pixels, 4:1 landscape (or widest supported landscape). Preserve same real scene/mood, same black manual wheelchair in three-quarter view, brown cane, white blood pressure monitor and black cuff on low round oak side table, leafy plant. This must remain ONE continuous natural photograph, no separated/composited graphic layers. CRITICAL CHANGES: camera pulls back, add significantly more empty wall and oak floor to BOTH LEFT AND RIGHT, and ample floor under all wheels/table legs. ALL objects entirely visible with natural soft contact shadows, object group fully fits in right 35 percent, with at least 8 percent empty margin on the RIGHT, at least 18 percent bottom floor margin, and at least 22 percent top wall margin. Object group occupies ONLY middle ~55 percent of image HEIGHT so a shallow ultra-wide website crop still retains all wheels and table legs. LEFT 60 percent remains empty warm ivory sunlit wall for separate HTML text. Wall smoothly becomes muted sage towards right due room color/light, but ONE flat unbroken back wall, NO visible room corner, NO side wall, NO vertical seams, NO weird warped baseboard or broken geometric edges at right. Horizon/baseboard runs as a perfectly plausible continuous straight horizontal line across the full image, well above bottom margin. Warm oak floor, natural daylight from upper left with soft window shadows, subdued warm ivory/sage palette, same photographic exposure and trustworthy local medical retailer mood. No new props, no people. Full wheelchair handles and wheels, full cane foot, full table legs and plant leaves within frame; no cropping. NO TEXT, NO logos, NO buttons, NO UI, NO watermark. This is actual production background photo for 1920–2560 pixel wide screens with ~410px high hero. Prioritize horizontal breathing room, safe full-object framing under cover crops and a continuous room background.
