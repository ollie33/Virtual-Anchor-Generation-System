#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全自動虛擬財經主播系統
主程序入口
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

# 載入環境變數
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ 已載入 .env 文件")
except ImportError:
    print("⚠️ python-dotenv 未安裝，將使用系統環境變數")

# 添加模組路徑
sys.path.append(str(Path(__file__).parent))

from crawler import CrawlerManager
from crawler.yahoo_crawler import YahooCrawler
from crawler.moneydj_crawler import MoneyDJCrawler
from preprocessing.filter import NewsFilter, ContentAnalyzer
from embedding.chunker import SmartChunker
from embedding import EmbeddingManager
from embedding.faiss_helper import VectorDatabase
from tech_analysis.indicator_analysis import TechnicalAnalyzer
from tech_analysis.chart_generator import ChartGenerator
from retrieval.rag_query import RAGQueryManager
from generation import ScriptGenerator

class VirtualAnchorSystem:
    """虛擬財經主播系統"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化系統
        
        Args:
            config: 系統配置
        """
        self.config = config or self._load_default_config()
        self.output_dir = Path(self.config.get("output_dir", "output"))
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化各模組
        self._init_modules()
        
        print("🎉 虛擬財經主播系統初始化完成！")
    
    def _load_default_config(self) -> Dict[str, Any]:
        """載入默認配置"""
        return {
            "output_dir": "output",
            "embedding_model": "intfloat/multilingual-e5-base",
            "chunk_size": 512,
            "chunk_overlap": 50,
            "vector_db_type": "IVF",
            "news_limit": 10,
            "chart_output_dir": "charts",
            "script_output_dir": "scripts"
        }
    
    def _init_modules(self):
        """初始化各模組"""
        print("🔧 正在初始化系統模組...")
        
        # 爬蟲管理器
        self.crawler_manager = CrawlerManager()
        self.crawler_manager.register_crawler(YahooCrawler())
        self.crawler_manager.register_crawler(MoneyDJCrawler())
        
        # 新聞過濾器
        self.news_filter = NewsFilter()
        self.content_analyzer = ContentAnalyzer()
        
        # 文本分塊器
        self.chunker = SmartChunker(
            chunk_size=self.config["chunk_size"],
            chunk_overlap=self.config["chunk_overlap"]
        )
        
        # 嵌入管理器
        self.embedding_manager = EmbeddingManager(
            model_name=self.config.get("embedding_model", "intfloat/multilingual-e5-base"),
            chunk_size=self.config["chunk_size"],
            chunk_overlap=self.config["chunk_overlap"]
        )
        
        # 技術分析器
        self.technical_analyzer = TechnicalAnalyzer()
        
        # 圖表生成器
        self.chart_generator = ChartGenerator(
            output_dir=self.config["chart_output_dir"]
        )
        
        # 講稿生成器
        self.script_generator = ScriptGenerator(
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        print("✅ 所有模組初始化完成")
    
    def run_full_pipeline(self, stock_name: str, stock_symbol: str = None) -> Dict[str, Any]:
        """
        運行完整的處理流程
        
        Args:
            stock_name: 股票名稱
            stock_symbol: 股票代號
            
        Returns:
            Dict: 處理結果
        """
        print(f"🚀 開始為 {stock_name} 運行完整處理流程...")
        
        result = {
            "stock_name": stock_name,
            "stock_symbol": stock_symbol,
            "timestamp": datetime.now().isoformat(),
            "status": "processing"
        }
        
        try:
            # 1. 爬取新聞
            print("\n📰 步驟 1: 爬取新聞...")
            news_list = self.crawler_manager.crawl_all_sources(
                stock_name, 
                limit=self.config["news_limit"]
            )
            result["news_count"] = len(news_list)
            
            if not news_list:
                raise Exception("未爬取到任何新聞")
            
            # 2. 過濾新聞
            print("\n🔍 步驟 2: 過濾新聞...")
            filtered_news = self.news_filter.filter_news(news_list, stock_name)
            result["filtered_news_count"] = len(filtered_news)
            
            # 3. 分析新聞內容
            print("\n📊 步驟 3: 分析新聞內容...")
            content_analysis = self.content_analyzer.analyze_news_content(filtered_news)
            result["content_analysis"] = content_analysis
            
            # 4. 文本分塊
            print("\n✂️ 步驟 4: 文本分塊...")
            chunks = self.chunker.chunk_news(filtered_news)
            result["chunk_count"] = len(chunks)
            
            # 5. 文本嵌入
            print("\n🔢 步驟 5: 文本嵌入...")
            embeddings, chunk_ids, metadata = self.embedding_manager.embed_chunks(chunks)
            result["embedding_dim"] = embeddings.shape[1] if len(embeddings) > 0 else 0
            
            # 6. 構建向量資料庫
            print("\n🗄️ 步驟 6: 構建向量資料庫...")
            vector_db_path = self.output_dir / "vector_db"
            self.embedding_manager.save_embeddings(embeddings, chunk_ids, metadata, str(vector_db_path))
            
            vector_db = VectorDatabase(embeddings.shape[1], self.config["vector_db_type"])
            vector_db.build_index(embeddings, metadata, chunk_ids)
            vector_db.save_database(str(vector_db_path))
            
            # 7. 技術分析
            print("\n📈 步驟 7: 技術分析...")
            if stock_symbol:
                stock_data = self.technical_analyzer.get_stock_data(stock_symbol, days=90)
                if not stock_data.empty:
                    stock_data_with_indicators = self.technical_analyzer.analyze_all_indicators(stock_data)
                    technical_analysis = self.technical_analyzer.generate_technical_analysis(
                        stock_data_with_indicators, stock_name
                    )
                    result["technical_analysis"] = technical_analysis
                    
                    # 生成圖表
                    print("\n🎨 步驟 7.1: 生成圖表...")
                    charts = self.chart_generator.generate_all_charts(stock_data_with_indicators, stock_name)
                    result["charts"] = charts
                else:
                    result["technical_analysis"] = {"error": "無法獲取股票數據"}
            else:
                result["technical_analysis"] = {"error": "未提供股票代號"}
            
            # 8. RAG 檢索
            print("\n🔍 步驟 8: RAG 檢索...")
            rag_manager = RAGQueryManager(str(vector_db_path), self.config["embedding_model"])
            
            if "technical_analysis" in result and "error" not in result["technical_analysis"]:
                retrieval_result = rag_manager.query_with_technical_analysis(
                    stock_name, 
                    result["technical_analysis"].get("summary", ""),
                    top_k=5
                )
            else:
                retrieval_result = rag_manager.query(stock_name, top_k=5)
            
            result["retrieval_result"] = retrieval_result
            
            # 9. 生成講稿
            print("\n✍️ 步驟 9: 生成講稿...")
            if "technical_analysis" in result and "error" not in result["technical_analysis"]:
                script_result = self.script_generator.generate_financial_script(
                    stock_name,
                    result["technical_analysis"],
                    retrieval_result.get("retrieved_chunks", [])
                )
            else:
                # 技術分析數據不足，記錄警告
                print("⚠️ 技術分析數據不足，將基於新聞數據生成講稿")
                technical_analysis_summary = {
                    "current_price": None,
                    "price_change": None,
                    "price_change_pct": None,
                    "summary": "技術分析數據不足，主要基於新聞分析"
                }
                script_result = self.script_generator.generate_financial_script(
                    stock_name,
                    technical_analysis_summary,
                    retrieval_result.get("retrieved_chunks", [])
                )
            
            result["script_result"] = script_result
            
            # 10. 保存結果
            print("\n💾 步驟 10: 保存結果...")
            self._save_results(result)
            
            result["status"] = "completed"
            print(f"\n🎉 {stock_name} 的完整處理流程已完成！")
            
        except Exception as e:
            print(f"\n❌ 處理流程失敗: {e}")
            result["status"] = "failed"
            result["error"] = str(e)
        
        return result
    
    def _save_results(self, result: Dict[str, Any]):
        """保存處理結果"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{result['stock_name']}_{timestamp}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 結果已保存到: {filepath}")
    
    def get_system_status(self) -> Dict[str, Any]:
        """獲取系統狀態"""
        return {
            "status": "active",
            "modules": {
                "crawler": "active",
                "filter": "active",
                "chunker": "active",
                "embedding": "active",
                "technical_analysis": "active",
                "chart_generator": "active",
                "script_generator": "active"
            },
            "config": self.config,
            "timestamp": datetime.now().isoformat()
        }

def main():
    """主函數"""
    print("🎯 全自動虛擬財經主播系統")
    print("=" * 60)
    
    # 檢查 API 金鑰
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print("✅ 檢測到 OpenAI API 金鑰")
    else:
        print("⚠️ 未檢測到 OpenAI API 金鑰，將使用模擬模式生成講稿")
        print("💡 提示：您可以設置環境變數 OPENAI_API_KEY 或創建 .env 文件")
    
    # 創建系統實例
    system = VirtualAnchorSystem()
    
    # 獲取用戶輸入
    stock_name = input("請輸入股票名稱 (例如: 台積電): ").strip()
    if not stock_name:
        print("❌ 股票名稱不能為空")
        return
    
    stock_symbol = input("請輸入股票代號 (例如: 2330.TW，可選): ").strip()
    if not stock_symbol:
        stock_symbol = None
        print("⚠️ 未提供股票代號，將使用模擬技術分析數據")
    
    # 運行完整流程
    result = system.run_full_pipeline(stock_name, stock_symbol)
    
    # 顯示結果摘要
    print("\n" + "=" * 60)
    print("📊 處理結果摘要")
    print("=" * 60)
    print(f"股票名稱: {result['stock_name']}")
    print(f"處理狀態: {result['status']}")
    print(f"新聞數量: {result.get('news_count', 0)}")
    print(f"過濾後新聞: {result.get('filtered_news_count', 0)}")
    print(f"文本塊數量: {result.get('chunk_count', 0)}")
    
    if result['status'] == 'completed':
        print(f"嵌入維度: {result.get('embedding_dim', 0)}")
        print(f"圖表數量: {len(result.get('charts', {}))}")
        
        script_result = result.get('script_result', {})
        if script_result.get('success'):
            print(f"講稿生成: 成功")
            print(f"使用模型: {script_result.get('model', 'unknown')}")
            print(f"字數: {len(script_result.get('script', ''))}")
        else:
            print(f"講稿生成: 失敗 - {script_result.get('error', '未知錯誤')}")
    
    elif result['status'] == 'failed':
        print(f"錯誤信息: {result.get('error', '未知錯誤')}")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
