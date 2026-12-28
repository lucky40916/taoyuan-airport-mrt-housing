---
title: Taoyuan Airport MRT Housing Prices
emoji: 🚇
colorFrom: purple
colorTo: indigo
sdk: docker
app_port: 7860
---

# 機場捷運通車，有影響周邊房價嗎？

桃園機場捷運 A10–A21 站的互動網頁。115-1 計量方法選論（彰化師範大學地理系）第四組期末專題。

## 在 GitHub Codespaces 執行

1. 在這個 repository 按 `Code` → `Codespaces` → `Create codespace`。
2. 在終端機依序執行：

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   python -m solara run app.py --host=0.0.0.0 --port=8765
   ```

3. 從右下角提示或 `PORTS` 面板開啟 8765。

## 六個分頁

| 分頁 | 可以做什麼 |
|---|---|
| 研究介紹 | 封面、研究背景與問題、時間軸、資料來源、清理前後筆數、研究方法和小組分工 |
| 資料概況 | 看全市每 1 公里網格在通車前後的住宅單價；拉動步行距離，看各站每季的交易夠不夠；比較車站周邊和捐贈池在通車前後賣的房子 |
| DiD 檢查 | 拉動處理組、對照組的步行距離，依序看步行範圍、季度房價、事件研究和全部距離組合的檢定結果 |
| 合成控制法 | 切換步行 1,200 公尺（主分析）或 1,000 公尺（範圍比較），從按鈕或地圖選車站和捐贈池，看 SCM、安慰劑檢定和穩健性結果；滑鼠移到地圖格子看權重 |
| 結果與解讀 | 看主要發現、可分析的車站，以及換步行距離和捐贈池後結論會不會變 |
| 限制與結論 | 看結論、不能回答的問題，以及資料來源和參考文獻 |

## 檔案

| 檔案 | 內容 |
|---|---|
| `app.py` | 網頁入口 |
| `src/config.py` | 標題、組員與分工、研究背景、結論文字、顏色 |
| `src/data.py` | 讀取 `data/` |
| `src/did.py` | DiD 的分組、事件研究和聯合檢定 |
| `src/charts.py`、`src/maps.py` | 圖表、地圖 |
| `src/ui.py` | 六個分頁 |
| `src/editorial.css`、`src/editorial.py` | 網頁外觀、首頁的照片和研究區地圖（`src/study_area_map.jpg`，本組繪製） |
| `data/10_*` | 步行 1,000 公尺的 SCM 結果，以及車站、市界等共用圖層 |
| `data/11_*` | DiD 頁即時計算用的資料 |
| `data/13_*` | 步行 1,000 公尺的各站筆數和敘述統計 |
| `data/14_*` | 步行 1,200 公尺的 SCM 結果，以及資料概況頁的敘述統計和組成 |
| `data/15_*` | 步行 500–1,500 公尺，各站每季的筆數 |
| `data/19_*` | 首頁的事件時間軸和每月交易筆數 |
| `data/20_*` | 資料概況頁的全市單價網格（1 公里、住宅、兩期共用分位數 5 級）和行政區界 |

`data/` 由課程專案的 `10_網頁資料匯出.ipynb`、`11_DiD網頁資料匯出.ipynb`、`13_資料探索網頁資料匯出.ipynb`、`14_步行1200m網頁資料匯出.ipynb`、`15_各距離每季筆數網頁資料匯出.ipynb`、`18_資料概況1200m網頁資料匯出.ipynb`、`19_研究背景網頁資料匯出.ipynb` 和 `20_通車前後單價網格網頁資料匯出.ipynb` 產生。

## 資料說明

- 期間是 2014 年 7 月至 2019 年 9 月，單價為名目價格，沒有做物價平減。
- `11_DiD精簡交易.csv.gz` 是住宅交易的精簡資料，不含地址、門牌座標、交易編號和完整日期。原始資料是公開的實價登錄，所以仍可能被比對回原始交易。
- 住宅交易來自內政部不動產交易實價登錄；行政界和地圖底圖來自內政部國土測繪中心；步行路網、機場捷運線位和車站 © OpenStreetMap contributors；首頁研究區地圖的高程來自內政部地政司，臺鐵與高鐵線位來自交通部 GIS-T。

## 使用限制

- `src/mrt_logo.png` 是桃園大眾捷運股份有限公司的標誌，只用來表示研究對象。本站是學生課程作業，不是官方網站。
- `src/hero-panorama.jpg` 是 AI 生成的情境示意圖，不是實地攝影，也不是研究資料（見 `src/HERO_PHOTO_LICENSE.md`）。
- 沒有找到明顯影響，不等於證明沒有影響。
- 結果只代表 A17、A18、A19、A21，不能用來估計單一房屋的價格。
- 主分析用步行 1,200 公尺。本組原本以 1,000 公尺為主，看過兩種距離的結果後才更改；1,000 公尺的結果保留為範圍比較。
- DiD 頁用來檢查前提是否成立，通車後的係數不能當成捷運效果。

## 和課程範本的關係

這個 repository fork 自課程範本 [chingmu-kuroro/taichung-rental-lightgbm](https://github.com/chingmu-kuroro/taichung-rental-lightgbm)。沿用 `app.py` 載入 `src/ui.py` 的架構與 Codespaces 執行方式；研究主題、資料、計算方法和介面都換成本組的內容，沒有使用範本的租金預測模型。
