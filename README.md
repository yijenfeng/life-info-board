# 生活資訊看板後台

給 Fairphone 4 看板用的資料後台。GitHub Actions 定時抓資料，存成 JSON 放在 `data/`。

## 資料檔

| 檔案 | 內容 |
|---|---|
| `data/weather.json` | 目前天氣、今天、未來 24 小時逐時、7 天預報 |
| `data/air.json` | 空氣品質 AQI、PM2.5、PM10、臭氧 |
| `data/phrases.json` | 每日一句生活英語、日語（每天各 2 句） |
| `data/all.json` | 以上全部合在一起（看板讀這一個就好） |

每個檔都有 `ok`（這次有沒有抓成功）和 `fetched_at`（抓取時間）。抓失敗時保留上一次的資料，並寫上 `error`。

## 資料來源

- 天氣：Open-Meteo（免金鑰）
- 空氣品質：有設 `MOENV_API_KEY` 時用環境部測站即時 AQI（自動選最近的測站），沒設時用 Open-Meteo 模型估算
- 每日一句：`phrases/en.json`、`phrases/ja.json`，依日期輪流（各 2,190 句，每天各 2 句，3 年 1,095 天不重複；看板上英日各有 Next 鍵可換下一天）
- 新聞模組 `scripts/modules/news.py` 還在，想恢復就把 `news` 加回 `config.json` 的 `modules`

## 更新頻率

`.github/workflows/loop.yml` 一次連續跑約 5 小時 40 分，每分鐘抓一次資料，結束前自動接力下一輪；另外每小時有一次備援排程，接力斷掉時會重新啟動。資料有變才會提交。

想暫停：Actions → 每分鐘更新 → ⋯ → Disable workflow。

`.github/workflows/update.yml` 只在改程式或設定時跑一次。

## 設定

- 地點、新聞則數等在 `config.json`
- 環境部金鑰：Settings → Secrets and variables → Actions → New repository secret，名稱 `MOENV_API_KEY`

## 新增資訊種類

在 `scripts/modules/` 新增一個有 `fetch(config)` 函式的檔案，回傳一個 dict，再把檔名加進 `config.json` 的 `modules`，就會多出 `data/<名稱>.json`，也會併進 `all.json`。

## 看板畫面

`index.html` 是看板畫面（橫放），每分鐘讀一次 `data/all.json`。只用 flexbox 和 ES5，iPad 2（iOS 9 Safari）也能跑，並會依螢幕大小自動縮放。開啟 GitHub Pages（Settings → Pages → Deploy from a branch → main / root）後，網址是 `https://yijenfeng.github.io/life-info-board/`。

## 改版

改 `index.html` 時，把裡面的 `VERSION` 和 `version.json` 改成同一個新版本號。看板每 2 分鐘會檢查 `version.json`，發現版本不同就自己重新載入，iPad 主畫面上的看板不用重加。
