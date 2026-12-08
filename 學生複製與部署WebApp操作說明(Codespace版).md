# 學生複製與執行臺中租金預測 WebApp 操作說明（Codespace 版）

版本日期：2026-12-08（115-1 W13 版；2026-05-24 初版）

本文件說明如何把老師的範本 WebApp fork 到自己的 GitHub 帳號，在 GitHub Codespaces 中執行，再用瀏覽器操作網頁。用 Codespaces 就不必在自己的電腦安裝 Python、GeoPandas、Git LFS 等環境。

> **115-1 的範圍：只在 Codespace 執行，不部署。** HuggingFace 免費帳號已經不能建立 Docker Space。官方文件寫明，Gradio 與 Docker Space 要 PRO 等付費方案才能建立。本 App 用 Solara 寫成，只能放在 Docker Space，所以本課不部署，也不示範部署。
>
> - **HW13：** 做到第五節，也就是在自己 fork 的 Codespace 執行並操作 App，再把截圖貼進 Notion 筆記。
> - **期末 Web App 加分（不是必要項目）：** 修改方式見第十一節。改完用第七節的步驟 push 到自己的 fork，在 Codespace 執行，期末報告時現場展示。
> - 有 HuggingFace PRO 帳號、想自己部署的人，可參考附錄。本課不要求，也不加分。
> - 想在自己電腦執行的人，見《學生複製與部署WebApp操作說明（本機開發版）》。

整體流程：

```text
Fork 老師的 repo → 在自己的 fork 開 Codespace → 確認大型檔案、安裝套件
→ 啟動 App，在瀏覽器操作 →（期末加分）修改後 push 回自己的 fork
```

範本 repository：

```text
https://github.com/chingmu-kuroro/taichung-rental-lightgbm
```


## 一、為什麼用 Codespaces

本 WebApp 用到 Python、Solara、leafmap、GeoPandas、LightGBM、SHAP、GeoPackage 圖資與 Git LFS。如果每個人都在自己的電腦安裝，常會遇到這些問題：

- Windows 與 macOS 的指令不同，Python 版本也不同。
- GeoPandas、pyogrio、rtree 等空間套件安裝失敗。
- 沒裝 Git LFS，`.gpkg`、`.joblib` 只下載到指標檔。

Codespaces 是 GitHub 提供的雲端開發環境，好處是：

- 在瀏覽器開啟 VS Code 介面，每個人的環境都一樣。
- 不必把專案 clone 到自己的電腦，也不必在自己的電腦安裝套件。
- 終端機可以直接執行 Git、Python 與 Solara。
- 修改後可以直接 `git push` 回自己的 fork。


## 二、需要準備什麼

- **GitHub 帳號（必要）。** 不需要 HuggingFace 帳號。
- **電腦與瀏覽器。** Chrome、Edge、Firefox、Safari 都可以。手機不好操作，請用電腦。
- **Codespaces 免費額度。** 個人帳號每月有 120 核心小時與 15 GB 儲存空間；用 2 核心的機器，約可用 60 小時。課堂加作業綽綽有餘，但不用時請停止（第六節）。


## 三、Fork 並開啟 Codespace

### 1. Fork 老師的 repository

1. 開啟上面的範本 repository 網址。
2. 按右上角 `Fork`。
3. Owner 選自己的 GitHub 帳號，Repository name 保留 `taichung-rental-lightgbm`。
4. 按 `Create fork`。

完成後，你會有自己的 repository，網址是 `https://github.com/<GITHUB_USER>/taichung-rental-lightgbm`（`<GITHUB_USER>` 換成自己的帳號）。頁面上方會顯示 `forked from chingmu-kuroro/taichung-rental-lightgbm`。HW13 要繳交的就是這個連結。


### 2. 從自己的 fork 開啟 Codespace

請務必在**自己的 fork** 開 Codespace，不要在老師的 repository 開。在老師的 repo 開的 Codespace，修改不能 push 回去，作業也證明不了 App 是你自己執行的。

1. 確認網址列是自己的帳號。
2. 按綠色 `Code` 按鈕 → `Codespaces` 頁籤 → `Create codespace on main`。
3. 等 1～3 分鐘，瀏覽器會開啟線上版的 VS Code。左側是專案檔案，底部的 `TERMINAL` 是終端機；沒看到終端機時，按 `` Ctrl + ` `` 叫出來。

之後回來時，同一個 `Code → Codespaces` 頁籤會列出已經建立的 Codespace，點它就能繼續。不要每次都建新的。


## 四、第一次檢查：大型檔案與套件

### 1. 確認位置與工具

在終端機執行：

```bash
pwd
git status
python --version
git lfs version
```

`pwd` 應顯示 `/workspaces/taichung-rental-lightgbm`。`git status` 應顯示 `On branch main`，而且沒有修改。

如果 Codespace 沒有 `git lfs` 指令，先安裝：

```bash
sudo apt-get update && sudo apt-get install -y git-lfs
git lfs install
```


### 2. 確認 Git LFS 大型檔案已下載

本專案的 `.gpkg`（圖資）與 `.joblib`（模型與空間快取）由 Git LFS 管理。Git 裡存的只是三行文字的「指標檔」，真正的檔案要另外下載。請執行：

```bash
git lfs install
git lfs pull
git lfs ls-files
ls -lh artifacts/ POIs/ Taichung_rental_houses_v4.gpkg
```

- **`git lfs ls-files`** 應列出 16 個檔案：13 個 `POIs/*.gpkg`、租屋資料的 gpkg，以及 `artifacts/` 的 2 個 joblib。檔名前的 `*` 表示檔案已下載，`-` 表示只有指標檔。
- **`ls -lh`** 應看到 KB 到 MB 級的大小，例如 `Taichung_rental_houses_v4.gpkg` 約 21 MB、`spatial_cache.joblib` 約 19 MB。只有 130 bytes 左右的就是指標檔，請再執行一次 `git lfs pull`。

建立 Codespace 時通常已經順便下載好大檔，所以 `git lfs pull` 沒有任何輸出是正常的。

**備援：從老師的 HuggingFace Space 下載大檔。** 從 fork 下載 LFS 檔案，用的是原 repo 擁有者（老師）的 Git LFS 流量額度。如果 `git lfs pull` 出現 `over quota` 或一直失敗，可以改從老師的 Space 下載同一批檔案。這樣做有三個好處：

- 下載公開檔案不需要 HuggingFace 帳號。
- 不消耗 GitHub 的額度。
- 檔案會自動放到 `POIs/`、`artifacts/` 等正確位置。

```bash
python -m pip install --upgrade huggingface_hub
hf download Chingmu/taichung-rental-lightgbm --repo-type space --include "*.gpkg" --include "*.joblib" --local-dir .
```

- `--include` 要寫兩次，各接一個樣式。寫成 `--include "*.gpkg" "*.joblib"` 的話，第二個樣式會被當成檔名，下載會失敗。
- 下載完一樣用 `ls -lh` 檢查大小。
- 資料夾裡會多出 `.cache/`，這是下載工具的紀錄。它已經列在 `.gitignore`，不會被 commit。


### 3. 安裝 Python 套件

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

安裝約需 3～5 分鐘，等待時可以先讀第八節的檔案說明。出現 `Successfully installed ...` 就表示裝好了。

- 黃色的 `WARNING` 通常不影響執行。
- 紅色的 `ERROR` 才需要處理：把最後幾行貼給 AI 問原因（見第十三節）。


## 五、執行並操作 App（HW13 做到這裡）

### 1. 啟動

```bash
python -m solara run app.py --host=0.0.0.0 --port=8765
```

- 看到 `Solara server is starting at http://0.0.0.0:8765` 就是啟動了。App 執行期間終端機會一直被占用，這是正常的。
- `--host=0.0.0.0` 讓 Codespaces 能把這個 port 轉發到你的瀏覽器；`--port=8765` 是 App 使用的 port。
- 終端機可能出現 `InconsistentVersionWarning`、`use_reactive found within a loop` 等警告，不影響執行（見第十三節）。


### 2. 開啟網頁

1. 右下角會跳出「Your application running on port 8765 is available」，按 `Open in Browser`。
2. 沒看到提示時，點底部的 `PORTS` 頁籤，在 `8765` 那一列按地球圖示（Open in Browser），或複製 `Forwarded Address`。
3. 網址格式是 `https://<codespace 名稱>-8765.app.github.dev`。

第一次開啟要載入模型與空間快取，約需 30 秒到 1 分鐘，畫面轉圈是正常的，請稍候。Port 預設是 Private，只有登入你 GitHub 帳號的瀏覽器看得到，所以請用同一個瀏覽器開啟。


### 3. 操作 App

**首頁：**

- 模型表現：R²、RMSE 等指標，以及訓練樣本數與訓練時間。
- 特徵變數說明：模型使用的 29 個特徵。
- LightGBM 特徵重要性，以及 SHAP 平均絕對貢獻度。

**地圖預測（點上方的「地圖預測」頁籤）：**

1. 左側地圖顯示臺中市的租屋點位，顏色越紅，代表每坪租金（`ln_rent`）越高。點既有的租屋點，會顯示它的屬性。
2. 在地圖上點一個位置，或拖曳目標標記，就能設定要估算的目標位置。右側會顯示目前的目標座標。
3. 在右側調整房屋屬性：
   - 數值屬性用滑桿調整：坪數、押金月數、管理費、水費、設備指標總和。
   - 類別屬性選「是」或「否」：可養寵物、停車位、電梯大樓、冷氣等。
4. 按「計算預測租金」。下方會顯示三樣結果：
   - 預測的每坪租金（元／坪）。
   - 模型輸出的 `ln_rent`。
   - 各項區位計算結果。
5. 換一個位置或改屬性再算一次，比較預測差了多少。


### 4. HW13 截圖

截兩張圖貼進 Notion 筆記，**網址列都要看得到 `app.github.dev`**，證明 App 是在你的 Codespace 執行：

1. 首頁儀表板。
2. 地圖預測頁按下「計算預測租金」、出現結果的畫面。


### 5. 停止 App

回到終端機按 `Ctrl + C`，Solara server 就會停止，網頁會顯示斷線。要再開，重新執行第 1 步的指令即可。


### 6. 網頁一直轉圈：備援啟動指令

如果等了 2 分鐘以上網頁仍一直轉圈，或地圖與按鈕沒有反應（重新整理也一樣），先按 `Ctrl + C` 停止，再改用下面的指令啟動：

```bash
export SOLARA_APP=app.py
export SOLARA_PRODUCTION=true
python -m uvicorn solara.server.starlette:app --host 0.0.0.0 --port 8765 --proxy-headers --forwarded-allow-ips="*"
```

這組指令有兩個作用：

- 讓 Solara 信任 Codespaces 轉發連線時附上的資訊（`--proxy-headers`）。
- 關閉開發模式的自動重新載入（`SOLARA_PRODUCTION=true`）。

開啟網頁的方式和第 2 步相同。


### 7. 讓別人連到你的 App（期末現場展示用）

Port 預設是 Private，別人打不開。要讓同學或老師在另一台電腦開啟：

1. 在 `PORTS` 面板的 `8765` 按右鍵 → `Port Visibility` → `Public`。
2. 複製 `Forwarded Address` 給對方。
3. 展示完改回 `Private`。

注意：

- Public 代表任何拿到網址的人都能使用你的 App，用完務必改回 Private。
- Codespace 閒置 30 分鐘會自動停止（第六節），停止後網址就打不開。所以**不要把這個網址當作業繳交**，作業請附截圖。


## 六、停止、重新開啟與刪除 Codespace

Codespace 執行中會消耗核心小時額度（第二節），停止後只計算儲存空間。

- **停止：**
  - 到 `https://github.com/codespaces` 找到這個 Codespace，按右側的 `⋯` → `Stop codespace`。
  - 或在 Codespace 裡按 `F1`（或 `Ctrl + Shift + P`），輸入 `Codespaces: Stop Current Codespace`。
- **自動停止：** 閒置 30 分鐘會自動停止。
- **重新開啟：**
  - 回到自己的 fork 按 `Code → Codespaces`，點已經建立的 Codespace；也可以從 `https://github.com/codespaces` 開啟。
  - 已安裝的套件與下載的檔案都還在，只要重新執行第五節第 1 步的 `solara run`。
  - 如果出現 `ModuleNotFoundError`，再執行一次 `python -m pip install -r requirements.txt`。
- **自動刪除：** 停止後超過 30 天沒有使用，GitHub 會自動刪除這個 Codespace，裡面**沒有 push 的修改會一起消失**。做期末加分的組，改完一定要 push（第七節）。
- **刪除：** 作業完成、確定不再使用時，到 `https://github.com/codespaces` 按 `⋯` → `Delete`，釋放儲存空間。刪除不影響你的 fork，之後要用再開新的 Codespace 即可。


## 七、修改後存回自己的 GitHub

HW13 不需要修改程式，本節給期末做 Web App 加分的組使用。

```bash
git status
git add src/ui.py README.md          # 只加入你改過、要保存的檔案
git commit -m "說明這次改了什麼"
git push origin main
```

- **不用另外登入：** Codespace 已經用你的 GitHub 帳號登入，`git push` 不必輸入密碼。push 的目的地 `origin` 就是你的 fork。
- **只加入要保存的檔案：** 先看 `git status`，不要直接 `git add .`。`__pycache__/`、`.venv/` 等暫存檔已由 `.gitignore` 排除。
- **大型資料檔：**
  - 新增的 `.gpkg`、`.joblib` 已由 `.gitattributes` 設定成用 Git LFS 管理。
  - 其他格式的大檔（例如超過幾 MB 的 `.parquet`），先執行 `git lfs track "*.parquet"`，再把 `.gitattributes` 一起加入。
  - 沒用 LFS 的單一檔案超過 100 MB，GitHub 會拒絕 push。
- **不要 commit 密鑰：** token、API key、密碼、`.env` 檔都不要 commit。
- **確認 push 成功：** 到自己的 fork 頁面重新整理，確認看得到這次的 commit。


## 八、主要檔案與資料夾角色

| 檔案或資料夾 | 角色 |
|---|---|
| `app.py` | Solara App 的入口。`solara run app.py` 會從這裡載入 `src/ui.py` 的 `Page`。 |
| `src/__init__.py` | 讓 Python 把 `src` 資料夾視為 package，才能寫 `from src.ui import Page`。檔案裡只有一行說明，沒有程式邏輯。 |
| `src/config.py` | 專案設定：資料與模型的路徑、模型特徵欄位、POI 圖層、座標系統、特徵說明文字。 |
| `src/model.py` | 模型的訓練、載入與預測，也負責計算 `Wy`、`W_pet_friendly` 等空間落後變數。 |
| `src/spatial.py` | 空間運算：依目標座標計算到火車站、捷運站、YouBike、公園、學校等地點的距離，以及 500 公尺環域內的數量。 |
| `src/map_view.py` | leafmap／ipyleaflet 地圖：底圖、租屋點位、目標標記與點選事件。 |
| `src/ui.py` | Solara 介面：首頁、地圖預測頁、右側輸入表單與預測結果。 |
| `scripts/train_model.py` | 重新訓練 LightGBM 模型，輸出 `artifacts/lightgbm_rent_model.joblib`。 |
| `scripts/build_spatial_cache.py` | 重建空間快取 `artifacts/spatial_cache.joblib`。 |
| `artifacts/` | 已訓練的模型與空間快取（Git LFS）。 |
| `POIs/` | POI 與路網圖資（Git LFS），例如捷運站、YouBike、學校、公園、商店、公車站。 |
| `Taichung_rental_houses_v4.gpkg` | 租屋點位與屬性資料（Git LFS）。 |
| `requirements.txt` | Python 套件清單。 |
| `.gitattributes` | 設定 `.gpkg` 與 `.joblib` 用 Git LFS 管理。 |
| `.gitignore` | 排除快取、虛擬環境等不需要 commit 的檔案。 |
| `README.md` | repo 首頁的說明。最上方的 YAML 區塊是部署到 HuggingFace Space 才會用到的設定，執行時用不到，但不要刪。 |
| `Dockerfile`、`HuggingFace部署說明.txt` | 部署到 HuggingFace Docker Space 用的檔案（附錄），本課用不到。 |
| `LICENSE` | MIT 授權條款。 |


## 九、環境變數

App 會讀兩個環境變數，沒有設定時使用預設值：

| 變數 | 預設值 | 作用 |
|---|---|---|
| `APP_MAP_MAX_POINTS` | `15000` | 地圖最多畫幾個租屋點，避免第一次載入太慢；設成 `0` 代表全部畫出。 |
| `APP_MAP_HEIGHT` | `calc(100vh - 96px)` | 地圖高度，也可以寫固定值，例如 `820px`。 |

要在啟動前設定，例如：

```bash
export APP_MAP_MAX_POINTS=5000
solara run app.py --host=0.0.0.0 --port=8765
```

- `export` 只對目前這個終端機有效。
- 如果你的 App 需要 API key 等密鑰，同樣用環境變數讀取（`os.environ.get("名稱")`），不要寫死在程式裡，也不要 commit。
- 密鑰可以存在 GitHub 的 **Settings → Codespaces → Secrets**，指定給自己的 fork 使用；新開的 Codespace 會自動把它設成環境變數。


## 十、用 AI 讀懂與修改程式

任何 AI 工具都可以用，例如網頁版的 ChatGPT、Claude（把程式碼片段貼過去），或是裝在 Codespace 終端機裡的 agent。HW13 不改程式，AI 的角色是解釋專案與錯誤訊息；期末要改程式時，才讓 agent 動手修改。

### 1. 在 Codespace 安裝 agent（選用）

Claude Code（官方安裝腳本）：

```bash
curl -fsSL https://claude.ai/install.sh | bash
claude
```

Codex（Codespace 預設有 Node.js）：

```bash
npm install -g @openai/codex
codex login --device-auth
```

### 2. 沒有瀏覽器可以彈出時怎麼登入

Codespace 的終端機沒辦法自動開啟瀏覽器。兩個工具都會在終端機印出一個網址（Codex 另外有一組裝置代碼），用**自己電腦的瀏覽器**開啟網址、登入並完成授權即可。

Codex 的裝置代碼登入，可能要先到 ChatGPT 的安全性設定中開啟。開不了時，可以改用 API key：`printenv OPENAI_API_KEY | codex login --with-api-key`。key 只用 `export` 設在當下的終端機，不要寫進任何檔案。

### 3. 修改別人寫的專案時的工作方式

1. **第一個 prompt 要先說明、先不動手。** 不要一開始就說「幫我改」，而是請 agent 先讀 `app.py` 與 `src/`，說明計畫、列出會修改的檔案。對照第八節的檔案角色，判斷它的計畫合不合理。
2. **確認計畫後才讓它修改。** 改完立刻執行下面的指令，看它動了哪些檔案、改了什麼：

   ```bash
   git diff --stat
   git diff
   ```

   沒要求的改動要問清楚，或用 `git checkout -- <檔案>` 還原。
3. **重新啟動 Solara 測試。** 確認新功能可用，而且**原本的預測功能沒有壞**。
4. **改了設定要重建。** 改了 `src/spatial.py` 的 POI 圖層，要重新執行 `scripts/build_spatial_cache.py`；改了 `src/config.py` 的特徵清單，要重新執行 `scripts/train_model.py`。否則模型讀到的欄位會對不上。
5. **commit 時指定檔案。** 不要用 `git add .`。

### 4. 不要給 AI 的東西

- **`env`、`printenv` 的整段輸出。** Codespace 自動設定了 `GITHUB_TOKEN` 等變數，它可以存取你的 repo。
- **任何密鑰。** token、API key、密碼都不要給。agent 不需要這些就能改程式，給了可能被寫進檔案或 log。
- **全自動核准。** 不要開「全自動核准」模式讓它執行不熟悉的指令。`sudo`、刪除檔案、改 `requirements.txt` 或升級套件之前，先問清楚它要做什麼。


## 十一、修改成自己的 WebApp（期末加分）

期末 Web App 加分的要求詳見《期末分組專題報告說明》第五節：

- 至少有一個預測或因果分析功能。
- 要有「使用限制」說明。
- 在 Codespace 執行，報告時現場展示。

建議從改動小的地方開始：先加上「使用限制」說明、把首頁換成自己的分析結果。確認能執行並 push 之後，再換資料或重新訓練模型。每改一步就重新啟動 App 測試一次。


### 1. 修改介面文字、加上使用限制

主要修改位置：

```text
src/ui.py
src/map_view.py
```

可以修改的內容包括：

- WebApp 標題與首頁說明文字。
- 模型指標與特徵說明表格。
- 地圖頁籤文字、右側輸入欄位的名稱、預測結果的單位。

**新增「使用限制」頁的做法：**

1. 在 `src/ui.py` 的 `Page()` 裡加一個 `solara.lab.Tab("使用限制")`。
2. 把下面的 `if／else` 改成依 `selected_tab.value` 是 0、1 或 2，顯示不同的頁面。
3. 頁面內容可以用 `solara.Markdown(...)` 寫，包括：
   - 訓練資料的時間與範圍。
   - 誤差大小。
   - 不適用的情況。
   - 預測不等於因果效果。

**因果路線**可以把首頁換成事件研究圖，或合成控制的路徑圖與區間，用 `solara.Image` 顯示存好的圖檔，或用 `solara.FigureMatplotlib` 顯示 matplotlib 圖。不一定要保留地圖預測頁。

只改介面的話，重新啟動 App 就會生效，不必重新訓練。


### 2. 更換資料檔案

目前的主要資料檔是：

```text
Taichung_rental_houses_v4.gpkg
```

有兩種換法：

- 方法一：保留同樣的檔名，直接用自己的資料覆蓋。
- 方法二：使用新的檔名，並修改 `src/config.py` 中的資料路徑。

在 Codespace 加入檔案的方法：

- 從自己的電腦拖曳檔案到 VS Code 左側的 Explorer。
- 用 `wget` 或 `curl` 從雲端下載。

資料是大型檔案時，請照第七節的說明，確認它由 Git LFS 管理。


### 3. 修改特徵變數

主要修改位置：

```text
src/config.py
```

需要檢查：

- `BASE_X`
- `INTER_VARS`
- `SPATIAL_VARS`
- `FEATURE_COLUMNS`
- `FEATURE_DESCRIPTIONS`
- `USER_CONTINUOUS`
- `USER_BINARY`

新增或移除特徵時，以下幾處必須一起修改：

- 模型訓練資料的欄位。
- WebApp 右側的輸入表單（`src/ui.py` 的 `CONT_LABELS`、`BINARY_LABELS`）。
- 特徵說明表格。
- 預測時組合特徵的邏輯。


### 4. 修改 POI 圖層與空間運算

主要修改位置：

```text
src/config.py
src/spatial.py
```

研究區不再是臺中時，通常需要替換這些圖層與邏輯：

- 路網圖層。
- 行政區圖層。
- 捷運、火車站、YouBike、公園、學校、商店、公車站、醫療診所等 POI 圖層。
- 核心區的判定邏輯。

替換 POI 之後，要重新建立空間快取：

```bash
python scripts/build_spatial_cache.py
```


### 5. 重新訓練模型

修改資料或特徵之後，要重新訓練：

```bash
python scripts/train_model.py
```

訓練完成後會更新：

```text
artifacts/lightgbm_rent_model.joblib
```

如果空間圖資也有修改，還要更新：

```text
artifacts/spatial_cache.joblib
```


### 6. 改完後的檢查

1. 按 `Ctrl + C` 停止 App，重新執行 `solara run app.py --host=0.0.0.0 --port=8765`。
2. 操作一次主要功能，並確認使用限制看得到。原本的功能有保留的話，也要確認沒有壞掉。
3. 用 `git status` 確認要保存的檔案，照第七節 push 到自己的 fork。重新訓練過的話，`artifacts/` 的 joblib 也要一起 push。
4. 照第五節第 7 步把 Port 設成 Public，用另一台電腦或手機開一次，確認現場能展示，再改回 Private。


## 十二、課堂最短操作流程

開好自己 fork 的 Codespace 之後，在終端機依序執行：

```bash
git lfs install
git lfs pull
ls -lh artifacts/ POIs/ | head
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
solara run app.py --host=0.0.0.0 --port=8765
```

接著依序完成：

1. 從 `PORTS` 面板開啟 8765。
2. 操作首頁與地圖預測。
3. 截兩張圖，網址列要看得到 `app.github.dev`。
4. 在終端機按 `Ctrl + C` 停止 App。


## 十三、常見問題

### 1. Codespace 開不起來、很慢或額度用完

- 第一次建立要 1～3 分鐘，請耐心等待。
- 到 `https://github.com/codespaces` 停止或刪除不用的 Codespace。
- 課堂用 2 核心的機器就夠了，不需要選更大的機器（更大的機器消耗額度更快）。
- 真的不行，就改用本機開發版的操作說明。


### 2. 讀 gpkg 或 joblib 時出錯

錯誤訊息裡有 `not recognized as a supported file format`、`invalid load key` 或 `UnpicklingError`，通常表示檔案只是 Git LFS 的指標檔。處理方式：

1. 執行 `git lfs pull`。
2. 用 `ls -lh` 確認檔案有 MB 級的大小。
3. 還是不行，就用第四節的備援，從老師的 HuggingFace Space 下載。

**不要改程式跳過這些檔案。** App 需要它們才能預測。


### 3. `git lfs pull` 失敗或很慢

可能是老師的 LFS 流量額度用完了。請改用第四節的備援，從老師的 HuggingFace Space 下載大檔。


### 4. `ModuleNotFoundError`

套件沒裝好。重新執行 `python -m pip install -r requirements.txt`，確認最後出現 `Successfully installed` 或 `Requirement already satisfied`。不要自己改成安裝最新版，或刪掉 `requirements.txt` 的套件。


### 5. 啟動了，但瀏覽器打不開

請確認：

- 啟動指令有 `--host=0.0.0.0`。
- 從 `PORTS` 面板開的是 `8765`。
- 用的是登入你 GitHub 帳號的同一個瀏覽器（Port 預設是 Private）。

不需要為此把 Port 設成 Public。Public 是要讓**別人**連進來時才設定的。


### 6. 網頁一直轉圈

第一次開啟要載入模型，約 30 秒到 1 分鐘。超過 2 分鐘仍在轉，或地圖與按鈕都沒反應，改用第五節第 6 步的備援啟動指令。


### 7. 網頁突然打不開

Codespace 閒置 30 分鐘會自動停止。回到 GitHub 的 Codespaces 頁面重新開啟，再執行一次 `solara run`。


### 8. 終端機出現警告

- **`InconsistentVersionWarning: Trying to unpickle estimator StandardScaler from version 1.6.1 ...`**
  - 模型存檔時用的是 scikit-learn 1.6.1，安裝的是較新版本，所以載入時提醒版本不同。
  - 這裡的 StandardScaler 只用來標準化連續變數，App 可以正常預測。
- **`use_reactive found within a loop`**
  - 這是新版 Solara 對程式寫法的提醒。
  - 這裡的迴圈每次執行的次數都一樣，不影響使用。

不要因為警告就刪掉 `artifacts/`、重新訓練模型或修改 `requirements.txt`。真的想處理，先問 AI 原因，再自己驗證。


### 9. `Address already in use`

8765 已經被占用，通常是上一個 App 還在別的終端機執行。到那個終端機按 `Ctrl + C`，或改用 `--port=8766` 啟動，然後從 `PORTS` 面板開 8766。


### 10. `git push` 被拒絕

最常見的原因是 Codespace 開在老師的 repo 上，你沒有寫入權限。VS Code 可能會詢問要不要建立 fork。最單純的做法是：

1. 到自己的 fork 開一個新的 Codespace。
2. 把改過的檔案複製過去。
3. 在新的 Codespace 裡 push。


### 11. 可以部署到 HuggingFace 嗎

免費帳號建立 Docker Space 會被拒絕。有 PRO 帳號的人可以參考附錄自己部署，但本課不要求，也不加分。期末 App 加分只看在 Codespace 執行與現場展示。


## 十四、檢核表

**HW13（只需在 Codespace 執行）：**

1. 自己的 fork 連結。頁面上方要顯示 `forked from chingmu-kuroro/taichung-rental-lightgbm`。
2. Notion 筆記中的兩張截圖：首頁、地圖預測結果，網址列都要看得到 `app.github.dev`。

**期末 Web App 加分（不是必要項目）：**

1. 自己的修改已經 push 到 fork（第七節），並附上 fork 連結。
2. 至少有一個預測或因果分析功能，以及「使用限制」說明。
3. 說明是否重新訓練模型或重建空間快取。
4. 在 Codespace 執行，期末報告時現場展示（第五節第 7 步）：
   - 把 8765 設為 Public，網址交給老師，在教室電腦開啟。
   - 展示完改回 Private。
5. 報告前一天先用另一台電腦或手機開過 Public 網址，確認別人連得進來。報告當天提早開好 Codespace 並啟動 App，輪到你們之前再確認一次 App 還開著。


## 附錄　部署到 HuggingFace Space（需要 PRO 帳號；本課不做）

本附錄留給有 HuggingFace PRO 帳號的人參考；組織帳號則需要 Team 或 Enterprise 方案。115-1 不要求、不加分，課堂也不示範。免費帳號建立 Docker Space 會被拒絕。

### A-1. 觀念

- **GitHub repository** 保存開發版本與程式碼歷史；**HuggingFace Space** 保存部署版本，負責執行 App。兩邊不會自動同步，每次修改都要分別 push 與上傳。
- **Space 的設定與啟動方式：**
  - Space 依 `README.md` 最上方的 YAML 設定運作，例如 `sdk: docker`、`app_port: 7860`。其中 `emoji` 必須是真正的圖示字元，不能寫成 `home` 這類文字。
  - 容器依 `Dockerfile` 建置，啟動指令是 `solara run app.py --host=0.0.0.0 --port=7860`。
- **用 `hf upload` 上傳：** 初學者建議用 `hf upload`，不要用 `git push`。Space 本身也是 Git repository，已經有初始 commit 時，直接 `git push` 容易遇到歷史紀錄衝突。

### A-2. 建立 Space 與登入

可以在 HuggingFace 網頁按 `New Space` 建立：SDK 選 `Docker`，Hardware 選 `CPU basic`。也可以用 CLI 建立：

```bash
python -m pip install --upgrade huggingface_hub
hf auth login                                   # 貼上有 write 權限的 HuggingFace token
hf auth whoami
export HF_SPACE_ID="<HF_USER>/<SPACE_NAME>"     # 例如 student123/taichung-rental-lightgbm
hf repos create "$HF_SPACE_ID" --repo-type=space --space-sdk=docker --exist-ok
```

- 本文件用的是 `huggingface_hub` 2.x 的 `hf` 指令。舊版的指令叫 `huggingface-cli`，參數不同。
- token 在 `https://huggingface.co/settings/tokens` 建立，不可以寫進程式碼或 commit。
- 不想每次都登入的話，可以把 token 存成 Codespaces secret `HF_TOKEN`（第九節），再用 `hf auth login --token "$HF_TOKEN"` 登入。不要用 `echo` 把它印到畫面上。

### A-3. 上傳（部署）與更新

在 repository 根目錄執行：

```bash
hf upload "$HF_SPACE_ID" . . \
  --repo-type=space \
  --commit-message "Deploy rental prediction WebApp" \
  --exclude ".git/**" \
  --exclude ".venv/**" \
  --exclude "__pycache__/**" \
  --exclude "**/__pycache__/**" \
  --exclude "*.pyc" \
  --exclude "**/*.pyc" \
  --exclude ".ipynb_checkpoints/**" \
  --exclude "*.ipynb"
```

上傳後 HuggingFace 會自動 build。App 網址以 Space 頁面顯示的為準，通常是 `https://<HF_USER>-<SPACE_NAME>.hf.space`。之後每次修改都要再上傳一次，把 commit 訊息換成例如 `"Update deployed WebApp"`。

**build 失敗時**，到 Space 頁面看 `Logs`。常見原因：

- `requirements.txt` 缺少套件。
- `Dockerfile` 寫錯。
- `README.md` 的 YAML 有錯，或 SDK 不是 Docker、`app_port` 不是 7860。
- `POIs/`、`artifacts/` 的大型檔案缺漏，或沒有完整上傳。

### A-4. 密鑰放哪裡

| 用途 | 放哪裡 | 誰讀取 |
|---|---|---|
| 從 Codespace **上傳**到 Space（`hf upload`） | Codespaces secret `HF_TOKEN`，或每次手動 `hf auth login` | 你在終端機執行的 `hf` 指令 |
| App **執行時**呼叫外部服務（例如地理編碼、LLM） | Space 的 **Settings → Variables and secrets** | 容器裡的 Python 程式（`os.environ.get`） |

本專案的 App 執行時不需要任何 Secret。HuggingFace token 只用在上傳端，**不必**放進 Space Secrets，多放一個地方就多一個外洩點。

### A-5. Dockerfile 為什麼以非 root 使用者執行

`Dockerfile` 用 `useradd -m -u 1000 user` 建立 UID 1000 的一般使用者，之後安裝套件、複製程式、啟動 Solara 都以這個身分執行（`USER user`、`COPY --chown=user`）。這是 HuggingFace 官方範例的寫法，也符合**最小權限原則**：萬一程式有漏洞被利用，攻擊者只能動家目錄下的檔案。

log 出現 `PermissionError: [Errno 13] Permission denied` 時，AI 常建議刪掉 `USER user` 或執行 `chmod 777`，請拒絕。正確做法是以下擇一：

- 把寫入路徑改到 `$HOME` 之下。
- 複製檔案時加上 `--chown=user`。
- 在 `USER user` **之前**先執行 `RUN mkdir -p /data && chown user /data`。


## 參考資料

- GitHub Codespaces documentation：`https://docs.github.com/en/codespaces`
- GitHub creating a codespace：`https://docs.github.com/en/codespaces/developing-in-a-codespace/creating-a-codespace-for-a-repository`
- GitHub forwarding ports in your codespace：`https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace`
- GitHub stopping and starting a codespace：`https://docs.github.com/en/codespaces/developing-in-a-codespace/stopping-and-starting-a-codespace`
- GitHub Codespaces secrets：`https://docs.github.com/en/codespaces/managing-your-codespaces/managing-your-account-specific-secrets-for-github-codespaces`
- GitHub fork a repository：`https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/fork-a-repo`
- Git LFS：`https://git-lfs.com`
- Solara documentation：`https://solara.dev/documentation`
- HuggingFace Docker Spaces：`https://huggingface.co/docs/hub/spaces-sdks-docker`
- HuggingFace CLI：`https://huggingface.co/docs/huggingface_hub/en/guides/cli`
- Claude Code setup：`https://code.claude.com/docs/en/setup`
- Codex CLI authentication：`https://developers.openai.com/codex/auth`
