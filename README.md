# 全自動虛擬財經主播系統

## 系統概述

本系統是一套全自動虛擬財經主播系統，能夠從股市新聞與公告中擷取資訊，結合技術圖表分析與 RAG（檢索增強生成），最後由大型語言模型（LLM）生成財經播報講稿，並進一步轉換成語音與影片。

## 🎯 主要功能

### 1. 多來源新聞與公告爬蟲模組
- **支援來源**: Yahoo財經、MoneyDJ、鉅亨網等
- **自動化爬取**: 根據股票名稱自動搜尋相關新聞
- **內容提取**: 智能提取新聞標題、正文、日期、來源等

### 2. 資料前處理與過濾模組
- **智能過濾**: 根據股票名稱、關鍵字、內容長度過濾新聞
- **內容清理**: 移除廣告、無關內容，標準化格式
- **質量評估**: 基於金融關鍵字密度評估內容相關性

### 3. 文本嵌入與 FAISS 向量資料庫
- **文本分塊**: 智能分段，保持語義完整性
- **向量化**: 支援 Sentence Transformers 和 TF-IDF 兩種方式
- **向量索引**: 使用 FAISS 建立高效的語意檢索系統

### 4. 技術圖分析模組
- **技術指標**: 計算 MA5/MA20、MACD、RSI、布林通道等
- **圖表生成**: 自動生成專業的技術分析圖表
- **分析報告**: 生成自然語言的技術分析描述

### 5. RAG 檢索增強生成
- **語意檢索**: 結合技術分析內容進行智能檢索
- **相關性排序**: 基於向量相似度排序檢索結果
- **上下文增強**: 構建增強查詢提升檢索準確性

### 6. GPT 撰稿模組
- **智能提示詞**: 根據內容自動生成專業提示詞
- **多風格支援**: 財經主播、技術分析師、市場評論員等風格
- **講稿生成**: 生成專業的財經播報講稿

## 🏗️ 系統架構

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   新聞爬蟲模組   │    │   資料過濾模組   │    │   文本分塊模組   │
│                 │───▶│                 │───▶│                 │
│ • Yahoo財經     │    │ • 內容過濾      │    │ • 智能分段      │
│ • MoneyDJ       │    │ • 質量評估      │    │ • 語義保持      │
│ • 鉅亨網        │    │ • 格式標準化    │    │ • 重疊處理      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   圖表生成模組   │    │   RAG檢索模組    │    │   GPT撰稿模組    │
│                 │    │                 │    │                 │
│ • 技術指標圖    │    │ • 語意檢索      │    │ • 提示詞生成    │
│ • 價格走勢圖    │    │ • 相關性排序    │    │ • 講稿生成      │
│ • 成交量圖      │    │ • 上下文增強    │    │ • 多風格支援    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
        │                       │                       │
        └───────────────────────┼───────────────────────┘
                                │
                    ┌─────────────────┐
                    │   主控制模組     │
                    │                 │
                    │ • 流程控制      │
                    │ • 結果整合      │
                    │ • 輸出管理      │
                    └─────────────────┘
```

## 🚀 快速開始

### 環境要求
- Python 3.8+
- 8GB+ RAM
- 2GB+ 硬碟空間

### 安裝步驟

1. **克隆專案**
```bash
git clone <repository-url>
cd Virtual-Anchor-Generation-System
```

2. **創建虛擬環境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows
```

3. **安裝依賴**(有錯誤時可刪除註解)
```bash
pip install -r requirements.txt
pip install flask
```

4. **配置環境變數** (可選)
```bash
創建.env檔(檔內輸入OPENAI_API_KEY="妳的OPENAI金鑰")
```

### 基本使用

1. **運行主程序**
```bash
python app.py
```
2. **開啟前端頁面**
- "127.0.0.1:5000"

3. **輸入股票信息**
- 股票名稱: 例如 "台積電"
- 股票代號: 例如 "2330.TW" (可選)

4. **等待處理完成**
系統將自動執行完整的處理流程

## 📊 輸出結果

### 文件結構
```
output/
├── vector_db/           # 向量資料庫
│   ├── embeddings.npy   # 文本向量
│   ├── metadata.json    # 元數據
│   └── faiss_index.bin # FAISS索引
├── charts/              # 技術分析圖表
│   └── *.png           # 各種圖表文件
├── scripts/             # 生成的講稿
│   └── *.json          # 講稿和元數據
└── *.json              # 完整處理結果
```

### 結果示例
```json
{
  "stock_name": "台積電",
  "status": "completed",
  "news_count": 15,
  "filtered_news_count": 12,
  "chunk_count": 48,
  "embedding_dim": 384,
  "charts": {
    "price": "charts/台積電_chart_20250115.png"
  },
  "script_result": {
    "success": true,
    "script": "【財經播報稿】\n\n觀眾朋友大家好...",
    "model": "gpt-4o"
  }
}
```

## ⚙️ 配置選項

### 系統配置
```python
config = {
    "output_dir": "output",              # 輸出目錄
    "embedder_type": "sentence_transformer",  # 嵌入器類型
    "chunk_size": 512,                   # 文本塊大小
    "chunk_overlap": 50,                 # 重疊字符數
    "vector_db_type": "IVF",             # 向量索引類型
    "news_limit": 10,                    # 新聞數量限制
    "chart_output_dir": "charts",        # 圖表輸出目錄
    "script_output_dir": "scripts"       # 講稿輸出目錄
}
```

### 支援的嵌入器類型
- `sentence_transformer`: 使用 Sentence Transformers (推薦)
- `tfidf`: 使用 TF-IDF 向量化 (輕量級)

### 支援的向量索引類型
- `IVF`: 倒排文件索引 (適合大規模數據)
- `HNSW`: 分層導航小世界 (高精度)
- `Flat`: 暴力搜索 (最準確但最慢)

## 🔧 進階使用

### 自定義爬蟲
```python
from crawler import BaseCrawler, NewsItem

class CustomCrawler(BaseCrawler):
    def crawl_news(self, stock_name: str, limit: int = 10, 
                   start_date: str = None, end_date: str = None) -> List[NewsItem]:
        # 實現自定義爬蟲邏輯
        pass
```

### 自定義過濾規則
```python
from preprocessing.filter import NewsFilter

filter = NewsFilter()
# 可以修改過濾關鍵字
filter.finance_keywords.add("新關鍵字")
filter.irrelevant_keywords.add("新無關關鍵字")
```

### 自定義提示詞模板
```python
from generation.prompt_generator import PromptGenerator

generator = PromptGenerator()
# 添加新的提示詞模板
generator.base_templates["custom_style"] = {
    "role": "自定義角色描述",
    "style": "自定義風格描述",
    "format": "自定義格式要求",
    "tone": "自定義語氣要求"
}
```

## 🐛 故障排除

### 常見問題

1. **OpenAI API 錯誤**
   - 檢查 API 金鑰是否正確
   - 確認帳戶餘額是否充足
   - 檢查網路連接

2. **爬蟲失敗**
   - 檢查目標網站是否可訪問
   - 確認網路連接正常
   - 可能需要調整請求間隔

3. **向量化失敗**
   - 檢查文本數據是否為空
   - 確認依賴包版本兼容性
   - 檢查記憶體是否充足

4. **圖表生成失敗**
   - 檢查 matplotlib 字體設置
   - 確認股票數據是否有效
   - 檢查輸出目錄權限

### 調試模式
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 性能優化

### 記憶體優化
- 調整 `chunk_size` 參數
- 使用較小的嵌入維度
- 分批處理大量數據

### 速度優化
- 使用 GPU 加速 (如果可用)
- 調整向量索引類型
- 並行處理多個股票

### 準確性優化
- 調整相似度閾值
- 優化過濾規則
- 改進提示詞模板

## 🤝 貢獻指南

歡迎提交 Issue 和 Pull Request！

### 開發環境設置
1. Fork 專案
2. 創建功能分支
3. 提交變更
4. 創建 Pull Request

### 代碼規範
- 遵循 PEP 8 風格指南
- 添加適當的註釋和文檔
- 包含單元測試
- 更新相關文檔

## 📄 授權條款

本專案採用 MIT 授權條款，詳見 [LICENSE](LICENSE) 文件。

## 📞 聯繫方式

- 專案維護者: [Your Name]
- 電子郵件: [your.email@example.com]
- 專案頁面: [GitHub Repository URL]

## 🙏 致謝

感謝以下開源專案的支援：
- [FAISS](https://github.com/facebookresearch/faiss) - 向量相似性搜索
- [Sentence Transformers](https://github.com/UKPLab/sentence-transformers) - 文本嵌入
- [OpenAI](https://openai.com/) - 語言模型 API
- [yfinance](https://github.com/ranaroussi/yfinance) - 股票數據
- [matplotlib](https://matplotlib.org/) - 圖表生成

---

**注意**: 本系統僅供學習和研究使用，不構成投資建議。投資有風險，入市需謹慎。
