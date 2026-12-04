# 首頁主標題字型

`hero-title-bold.woff2` 來自霞鶩文楷 TC Bold（LXGW WenKai TC，Google Fonts 收錄版本），來源網址與檔案雜湊見 `hero-font-origin.txt`，授權見 `OFL-LXGWWenKaiTC.txt`。

為減少下載量，僅保留目前首頁主標題與 ASCII 字元。依字型授權將衍生子集的內部家族名稱改為 `Dongguang Hero`，其字形仍來自霞鶩文楷。僅套用於主視覺 h1，其他區域維持原有字型（「關於我們」頁的標題另從 Google Fonts 載入同一套字型）。

修改首頁主標題後，使用原始字型重新產生子集：

```powershell
python scripts/make_hero_font.py path/to/LXGWWenKaiTC-Bold.ttf
```

維護工具需要 `fonttools[woff]`；網站一般建置不需要安裝這些套件。工具會讀取產生器中的主標題文字、產出 WOFF2，並更新 CSS 的字型版本號。

目前字型沒有收錄的新字元會使用既有 Noto Sans TC 等備援字型。請在修改標題時重建子集，以維持一致的字形。
