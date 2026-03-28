# 全自動虛擬財經主播系統

本專案整合 **新聞爬蟲、技術分析、向量檢索（RAG）、OpenAI 講稿生成、Google 文字轉語音、Unity（Live2D）錄影與 Cloudinary 影片拼接**，產出虛擬主播風格的財經播報影片。適合作為畢業專題或開源展示之**實作成果**參考。

> **免責聲明**：系統產出僅供學習與研究，不構成投資建議。

---

## 系統流程概覽

1. **爬蟲**：依股票名稱自多來源抓取新聞（見下方「已接入來源」）。
2. **前處理**：過濾、分析相關性；必要時搭配語意標準化（嵌入管線內）。
3. **嵌入與向量庫**：將新聞分段後向量化，寫入 **FAISS** 索引（輸出於 `output/vector_db/`）。
4. **技術分析**：以 **yfinance** 拉取股價並計算指標，產出圖表（預設目錄 `charts/`）。
5. **RAG + GPT**：依技術分析與檢索到的新聞上下文生成講稿（`generation/`）。
6. **輸出至 Unity**：講稿與分段內容寫入 `ttt/Assets/script/` 等路徑，供場景讀取。
7. **TTS**：呼叫 `word2voice.py`（Google Cloud Text-to-Speech）產生 `ttt/Assets/audio/audio.wav`。
8. **錄影**：透過 `connecttest.py` 以 **Unity Batchmode** 執行 `PlayModeController.EnterPlayMode`，將每段播報錄成 `ttt/Assets/Recordings/*.webm`。
9. **網頁端**：`app.py` 以 **Server-Sent Events (SSE)** 推送各段影片就緒狀態；使用者可再透過 `/api/download` 觸發 `download.py` 上傳至 **Cloudinary** 並拼接最終影片。

**建議主要使用方式**：啟動 `app.py`，瀏覽器開啟首頁操作（命令列 `main.py` 為另一入口，實際行為請以程式碼為準）。

---

## 專案結構（Python 與關鍵目錄）

```
Virtual-Anchor-Generation-System/
├── app.py                 # Flask：首頁、/api/generate、/api/stream、/api/download、靜態影片路徑
├── main.py                # 命令列互動入口（可選）
├── system.py              # VirtualAnchorSystem：完整管線與 Unity/TTS 子程序呼叫
├── download.py            # Cloudinary 上傳與多段 webm 拼接（由 app 以 subprocess 呼叫）
├── connecttest.py         # 啟動 Unity Editor（路徑見檔內常數，需依環境修改）
├── word2voice.py          # Google TTS：讀取 script 產生 wav（路徑／金鑰見檔內與環境變數）
├── templates/index.html   # 前端頁面
├── crawler/               # 爬蟲：Yahoo、MoneyDJ、鉅亨（Anue）
├── preprocessing/         # 新聞過濾、內容分析、語意標準化
├── embedding/             # 分塊、Sentence Transformers 嵌入、FAISS 封裝
├── tech_analysis/         # 技術指標與圖表
├── retrieval/             # RAG 檢索（含 QueryBuilder 於 rag_query.py）
├── generation/            # 提示詞與 GPT 講稿生成
├── output/                # JSON 結果、vector_db、講稿資料夾等（建議勿提交大型產物）
└── ttt/                   # Unity 專案（Live2D、錄影輸出、腳本與音訊資源）
```

---

## 環境需求

| 項目 | 說明 |
|------|------|
| Python | 建議 **3.10+**（3.8+ 可嘗試，依套件為準） |
| 記憶體／磁碟 | 建議 **8GB+ RAM**；首次下載嵌入模型需額外空間 |
| Unity | 與 `connecttest.py` 內 **UNITY_PATH**、**PROJECT_PATH** 一致之本機安裝（範例為 Unity 6） |
| 網路 | 爬蟲、OpenAI、Google Cloud、Cloudinary、模型下載皆需連線 |

---

## 安裝與設定

### 1. 取得程式碼

```bash
git clone <你的儲存庫網址>
cd Virtual-Anchor-Generation-System
```

### 2. 虛擬環境與依賴

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

`requirements.txt` 涵蓋爬蟲、嵌入、FAISS、yfinance、繪圖與 OpenAI 等。**網頁與雲端相關**還需額外安裝（若尚未安裝）：

```bash
pip install flask cloudinary pillow google-cloud-texttospeech
```

- **Flask**：`app.py`
- **cloudinary**：`download.py`
- **Pillow**：`system.py` 將技術分析背景 PNG 轉 JPG 時使用
- **google-cloud-texttospeech**：`word2voice.py`

### 3. 環境變數與金鑰（必讀）

| 變數 / 檔案 | 用途 |
|-------------|------|
| `OPENAI_API_KEY` | GPT 講稿生成（可搭配專案根目錄 `.env` 與 `python-dotenv`） |
| `GOOGLE_APPLICATION_CREDENTIALS` | Google TTS 服務帳號 JSON 路徑；未設定時程式可能 fallback 到專案內預設檔名（**請改為自己的路徑，且勿將金鑰提交至公開 Git**） |
| `FLASK_HOST` / `FLASK_PORT` | 選用；預設 `127.0.0.1:5000` |

**Cloudinary**：目前設定在 `download.py`（`cloudinary.config`）。上線或開源前請改為環境變數或設定檔，並撤下已外洩的金鑰。

**Unity / 本機路徑**：

- `connecttest.py` 內的 `UNITY_PATH`、`PROJECT_PATH` 為作者機器路徑，**clone 後必須改成你的 Unity 與 `ttt` 專案絕對路徑**。
- `system.py` 呼叫子程序時預設使用 `venv/bin/python`；若你的虛擬環境路徑不同，需一併調整。

**`word2voice.py`** 內含輸出資料夾的絕對路徑範例，換機請改為相對於專案根目錄或動態路徑。

---

## 使用方式

### 網頁介面（主要）

```bash
python app.py
```

瀏覽器開啟：**http://127.0.0.1:5000**（或你設定的 `FLASK_HOST`/`FLASK_PORT`）。

- 輸入**股票名稱**（必填）、**股票代號**（建議填寫，例如 `2330`，以利技術分析與檔名；格式與前端一致即可）。
- 前端會取得 `task_id` 並訂閱 **`/api/stream/<task_id>`** 的 SSE，顯示分析與各段 `webm` 就緒與否。
- 分段影片可經由 **`/static/videos/<檔名>`** 對應到 `ttt/Assets/Recordings/`。
- 完成錄影後，可透過介面觸發 **`POST /api/download`**（body 內傳 `stock_symbol`），執行 `download.py` 進行 Cloudinary 上傳與拼接。

### 命令列（可選）

```bash
python main.py
```

依提示輸入股票資訊；實際是否走完整 Unity 管線請對照 `main.py` 與 `system.py` 的呼叫邏輯。

---

## 已接入新聞來源

目前 **`system.py` 註冊至 `CrawlerManager` 的來源**為：

- **Yahoo 財經**（`crawler/yahoo_crawler.py`）
- **MoneyDJ**（`crawler/moneydj_crawler.py`）
- **鉅亨網 Anue**（`crawler/anue.py`）

各來源在每輪會有筆數上限，最終總量受 `news_limit` 等設定節制。

---

## 預設系統參數（`system.VirtualAnchorSystem`）

以下為 `_load_default_config` 精簡摘要，實際以 `system.py` 為準：

| 鍵 | 預設值 | 說明 |
|----|--------|------|
| `output_dir` | `output` | 結果與向量庫根目錄 |
| `embedding_model` | `BAAI/bge-m3` | 多語嵌入模型（維度 1024） |
| `chunk_size` / `chunk_overlap` | `256` / `48` | 分段大小與重疊 |
| `vector_db_type` | `Flat` | FAISS 索引類型 |
| `news_limit` | `15` | 新聞總量上限（概念上） |
| `news_days_range` | `90` | 新聞日期範圍（天） |
| `gpt_model` | `gpt-4.1-mini` | OpenAI 模型名稱 |
| `chart_output_dir` | `charts` | 技術分析圖輸出 |
| `script_output_dir` | `scripts` | 講稿相關輸出子目錄 |

嵌入器類型在程式中固定為 **`sentence_transformer`**（與 `EmbeddingManager` 初始化一致）。

---

## 輸出結果說明

- **`output/`**：每次執行可能產生 `股票名_時間戳.json`、講稿子目錄、`vector_db/`（如 `faiss_index.bin`、`metadata.json`、`chunk_ids.json`、`vectors.npy` 等，依實作分支略有差異）。
- **`charts/`**：技術分析圖（若 `.gitignore` 排除則不會進版控）。
- **`ttt/Assets/script/`**：給 Unity 讀取的講稿與分段檔案。
- **`ttt/Assets/Recordings/`**：Unity Recorder 輸出的 `.webm`。

展示於 GitHub 時，建議在 `.gitignore` 維持忽略大型產物與金鑰，README 中說明「如何在本機產生輸出」即可。

---

## API 摘要（Flask）

| 方法與路徑 | 說明 |
|------------|------|
| `GET /` | 渲染 `templates/index.html` |
| `POST /api/generate` | JSON 或表單：`stock_name`（必填）、`stock_symbol`（選填）；回傳 `task_id` |
| `GET /api/stream/<task_id>` | SSE 串流：狀態、`video_ready`、完成或錯誤 |
| `POST /api/download` | JSON：`stock_symbol`；執行 `download.py` |
| `GET /static/videos/<filename>` | 提供 `ttt/Assets/Recordings/` 內影片 |

---

## 疑難排解

1. **OpenAI 錯誤**：確認 `OPENAI_API_KEY`、額度與模型名稱是否可用。
2. **爬蟲無資料**：目標網站結構或連線變更時需更新對應 `crawler/*.py`。
3. **嵌入／FAISS**：確認 `output/vector_db` 權限與磁碟空間；首次執行需下載模型。
4. **matplotlib 於 macOS**：`app.py` 已設 `matplotlib.use('Agg')` 以避免背景執行緒開窗問題。
5. **Unity 未啟動或立刻結束**：檢查 `connecttest.py` 路徑、`PlayModeController` 是否存在、授權與專案版本。
6. **TTS 失敗**：服務帳號 JSON、API 啟用專案、計費與 `GOOGLE_APPLICATION_CREDENTIALS`。
7. **子程序使用 `venv/bin/python`**：若未使用 `venv` 或路徑不同，請修改 `system.py` 內 `python_path`。

---

## 致謝與第三方套件

- [FAISS](https://github.com/facebookresearch/faiss)、[Sentence Transformers](https://github.com/UKPLab/sentence-transformers)、[OpenAI API](https://openai.com/)、[yfinance](https://github.com/ranaroussi/yfinance)、[Flask](https://flask.palletsprojects.com/)、[Cloudinary](https://cloudinary.com/)、[Google Cloud Text-to-Speech](https://cloud.google.com/text-to-speech)、[Live2D Cubism SDK for Unity](https://www.live2d.com/)（見 `ttt/Assets/Live2D` 授權文件）

---

## 授權與聯絡

- 本倉庫若未附 `LICENSE`，授權條款請由專案負責人自行補上。
- 維護者與聯絡方式請於此處更新為實際資訊。
