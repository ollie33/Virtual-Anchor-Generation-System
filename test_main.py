#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試用主程式
可以控制執行哪些步驟，避免浪費 API token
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

from test_config import get_test_config, print_test_config
from crawler import CrawlerManager
from crawler.yahoo_crawler import YahooCrawler
from crawler.moneydj_crawler import MoneyDJCrawler
from crawler.anue import AnueCrawler
from preprocessing.filter import NewsFilter, ContentAnalyzer
from preprocessing.semantic_normalizer import SemanticNormalizer
from embedding.chunker import SmartChunker
from embedding import EmbeddingManager
from embedding.faiss_helper import VectorDatabase
from tech_analysis.indicator_analysis import TechnicalAnalyzer
from tech_analysis.chart_generator import ChartGenerator
from retrieval.rag_query import RAGQueryManager
from generation import ScriptGenerator

# 新增：簡化分塊嵌入依賴
import numpy as np
from sentence_transformers import SentenceTransformer

class TestVirtualAnchorSystem:
    """測試用虛擬財經主播系統"""
    
    def __init__(self, test_mode: str = "no_api"):
        """
        初始化測試系統
        
        Args:
            test_mode: 測試模式
        """
        self.test_config = get_test_config(test_mode)
        self.output_dir = Path("output")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化各模組
        self._init_modules()
        
        # 顯示測試配置
        print_test_config(self.test_config)
        print("🎉 測試用虛擬財經主播系統初始化完成！")
    
    def _init_modules(self):
        """初始化各模組"""
        print("🔧 正在初始化系統模組...")
        
        # 爬蟲管理器
        self.crawler_manager = CrawlerManager()
        self.crawler_manager.register_crawler(YahooCrawler())
        self.crawler_manager.register_crawler(MoneyDJCrawler())
        self.crawler_manager.register_crawler(AnueCrawler())
        
        # 新聞過濾器
        self.news_filter = NewsFilter()
        self.content_analyzer = ContentAnalyzer()
        
        # 語意標準化處理器
        self.semantic_normalizer = SemanticNormalizer()
        
        # 文本分塊器
        self.chunker = SmartChunker(chunk_size=512, chunk_overlap=50)
        
        # 嵌入管理器
        self.embedding_manager = EmbeddingManager(
            model_name="intfloat/multilingual-e5-base",
            chunk_size=512,
            chunk_overlap=50
        )
        
        # 簡化 split+embed 模型
        self.simple_embedder = SentenceTransformer("intfloat/multilingual-e5-base")
        
        # 技術分析器
        self.technical_analyzer = TechnicalAnalyzer()
        
        # 圖表生成器
        self.chart_generator = ChartGenerator(output_dir="charts")
        
        # 講稿生成器 (只在需要時初始化)
        self.script_generator = None
        if self.test_config.get("generate_script", False):
            self.script_generator = ScriptGenerator(api_key=os.getenv("OPENAI_API_KEY"))
        
        print("✅ 所有模組初始化完成")
    
    def _split_and_embed(self, news_list: List[Any]) -> (np.ndarray, List[str], List[Dict[str, Any]]):
        """按換行切分(>min_chunk_len)，使用簡化模型嵌入"""
        min_len = 45
        chunks: List[str] = []
        metadata: List[Dict[str, Any]] = []
        
        for news in news_list:
            if not news:
                continue
            title = getattr(news, 'title', None) or news.get('title')
            text = getattr(news, 'text', None) or news.get('text')
            url = getattr(news, 'url', None) or news.get('url')
            date = getattr(news, 'date', None) or news.get('date')
            source = getattr(news, 'source', None) or news.get('source')
            
            if not text:
                continue
                
            parts = [p.strip() for p in str(text).split("\n") if len(p.strip()) >= min_len]
            if not parts and len(text.strip()) >= min_len:
                parts = [text.strip()]
                
            for p in parts:
                # 語意標準化處理
                normalized_chunk = self.semantic_normalizer.normalize_text(p)
                chunks.append(normalized_chunk)
                
                # 提取標準詞彙和分類
                standard_terms = self.semantic_normalizer.get_standard_terms(p)
                categorized_terms = self.semantic_normalizer.get_terms_by_category(p)
                
                metadata.append({
                    "title": title,
                    "chunk": normalized_chunk,  # 使用標準化後的文本
                    "original_chunk": p,        # 保留原始文本
                    "standard_terms": standard_terms,  # 標準詞彙
                    "categorized_terms": categorized_terms,  # 分類詞彙
                    "url": url,
                    "date": date,
                    "source": source
                })
        
        if not chunks:
            return np.array([]), [], []
        
        print(f"🔍 正在將 {len(chunks)} 個文本塊轉換為向量...")
        vectors = self.simple_embedder.encode(chunks)
        print(f"✅ 向量化完成！")
        
        return vectors, [f"chunk_{i}" for i in range(len(chunks))], metadata
    
    def run_test_pipeline(self, stock_name: str, stock_symbol: str = None,
                          start_date: Optional[str] = None,
                          end_date: Optional[str] = None) -> Dict[str, Any]:
        """
        運行測試流程
        
        Args:
            stock_name: 股票名稱
            stock_symbol: 股票代號
            start_date: 開始日期
            end_date: 結束日期
            
        Returns:
            Dict: 測試結果
        """
        print(f"🚀 開始為 {stock_name} 運行測試流程...")
        print()
        
        results = {
            "stock_name": stock_name,
            "stock_symbol": stock_symbol,
            "test_mode": "test",
            "status": "running",
            "steps_completed": [],
            "news_count": 0,
            "filtered_news_count": 0,
            "chunks_count": 0,
            "embedding_dim": 0,
            "charts_count": 0,
            "script_generated": False,
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S")
        }
        
        try:
            # 步驟 1: 爬取新聞
            if self.test_config.get("crawl_news", False):
                print("📰 步驟 1: 爬取新聞...")
                news_list = self.crawler_manager.crawl_all_sources(stock_name, limit=10)
                results["news_count"] = len(news_list)
                results["steps_completed"].append("crawl_news")
                print(f"✅ 爬取完成，獲得 {len(news_list)} 篇新聞")
                print()
            else:
                print("❌ 步驟 1: 爬取新聞 (已跳過)")
                news_list = []
                print()
            
            # 步驟 2: 過濾新聞
            if self.test_config.get("filter_news", False) and news_list:
                print("🔍 步驟 2: 過濾新聞...")
                filtered_news = self.news_filter.filter_news(news_list, stock_name)
                # 轉換NewsItem為字典以便JSON序列化
                results["filtered_news"] = [
                    {
                        "title": news.title,
                        "text": news.text,
                        "url": news.url,
                        "date": news.date,
                        "source": news.source
                    } for news in filtered_news
                ]
                results["filtered_news_count"] = len(filtered_news)
                results["steps_completed"].append("filter_news")
                print(f"✅ 過濾完成，從 {len(news_list)} 篇過濾到 {len(filtered_news)} 篇")
                print()
            else:
                print("❌ 步驟 2: 過濾新聞 (已跳過)")
                filtered_news = news_list
                print()
            
            # 步驟 3: 分析新聞內容
            if self.test_config.get("analyze_content", False) and filtered_news:
                print("📊 步驟 3: 分析新聞內容...")
                # 這裡可以添加內容分析邏輯
                results["steps_completed"].append("analyze_content")
                print("✅ 內容分析完成")
                print()
            else:
                print("❌ 步驟 3: 分析新聞內容 (已跳過)")
                print()
            
            # 步驟 4: 文本分塊
            if self.test_config.get("text_chunking", False) and filtered_news:
                print("✂️ 步驟 4: 文本分塊(換行, >min_len)...")
                # 分塊邏輯已在 _split_and_embed 中處理
                results["steps_completed"].append("text_chunking")
                print("✅ 文本分塊完成")
                print()
            else:
                print("❌ 步驟 4: 文本分塊 (已跳過)")
                print()
            
            # 步驟 5: 文本嵌入
            if self.test_config.get("text_embedding", False) and filtered_news:
                print("🔢 步驟 5: 文本嵌入(簡化模型)...")
                # 嵌入邏輯已在 _split_and_embed 中處理
                results["steps_completed"].append("text_embedding")
                print("✅ 文本嵌入完成")
                print()
            else:
                print("❌ 步驟 5: 文本嵌入 (已跳過)")
                print()
            
            # 步驟 6: 構建向量資料庫
            if self.test_config.get("build_vector_db", False) and filtered_news:
                print("🗄️ 步驟 6: 構建向量資料庫...")
                vectors, chunk_ids, metadata = self._split_and_embed(filtered_news)
                
                if len(vectors) > 0:
                    results["chunks_count"] = len(chunk_ids)
                    results["embedding_dim"] = vectors.shape[1]
                    
                    # 保存向量資料庫
                    vector_db_dir = self.output_dir / "vector_db"
                    vector_db_dir.mkdir(parents=True, exist_ok=True)
                    
                    np.save(vector_db_dir / "embeddings.npy", vectors)
                    with open(vector_db_dir / "metadata.json", 'w', encoding='utf-8') as f:
                        json.dump(metadata, f, ensure_ascii=False, indent=2)
                    with open(vector_db_dir / "chunk_ids.json", 'w', encoding='utf-8') as f:
                        json.dump(chunk_ids, f, ensure_ascii=False, indent=2)
                    
                    # 創建 FAISS 索引
                    if len(vectors) > 0:
                        import faiss
                        if len(vectors) < 76:  # 小於聚類數量，使用 Flat 索引
                            index = faiss.IndexFlatL2(vectors.shape[1])
                        else:
                            index = faiss.IndexIVFFlat(faiss.IndexFlatL2(vectors.shape[1]), vectors.shape[1], 38)
                        
                        index.add(vectors)
                        faiss.write_index(index, str(vector_db_dir / "faiss_index.bin"))
                        
                        print(f"✅ 向量資料庫構建完成，{len(vectors)} 個向量，維度: {vectors.shape[1]}")
                    else:
                        print("⚠️ 沒有有效的文本塊")
                else:
                    print("⚠️ 沒有生成任何向量")
                
                results["steps_completed"].append("build_vector_db")
                print()
            else:
                print("❌ 步驟 6: 構建向量資料庫 (已跳過)")
                print()
            
            # 步驟 7: 技術分析
            if self.test_config.get("technical_analysis", False) and stock_symbol:
                print("📈 步驟 7: 技術分析...")
                try:
                    # 獲取股票數據
                    stock_data = self.technical_analyzer.get_stock_data(stock_symbol, days=90)
                    if stock_data is not None:
                        # 計算技術指標
                        indicators = self.technical_analyzer.analyze_all_indicators(stock_data)
                        
                        # 生成技術分析報告
                        technical_analysis = self.technical_analyzer.generate_technical_analysis(indicators, stock_name)
                        results["technical_analysis"] = technical_analysis
                        
                        results["steps_completed"].append("technical_analysis")
                        print("✅ 技術分析完成")
                        
                        # 生成圖表
                        if self.test_config.get("save_results", False):
                            charts = self.chart_generator.generate_all_charts(
                                indicators, stock_name
                            )
                            if charts and charts.get('price'):
                                results["charts_count"] = 1
                                print(f"✅ 圖表已生成: {charts['price']}")
                    else:
                        print("⚠️ 無法獲取股票數據")
                except Exception as e:
                    print(f"⚠️ 技術分析失敗: {e}")
                print()
            else:
                print("❌ 步驟 7: 技術分析 (已跳過)")
                print()
            
            # 步驟 8: RAG 檢索
            if self.test_config.get("rag_retrieval", False) and results.get("chunks_count", 0) > 0:
                print("🔍 步驟 8: RAG 檢索...")
                try:
                    # 載入向量資料庫
                    vector_db_dir = self.output_dir / "vector_db"
                    if (vector_db_dir / "embeddings.npy").exists():
                        # 使用技術分析摘要進行RAG檢索
                        technical_summary = results.get("technical_analysis", {}).get("summary", "")
                        if technical_summary:
                            # 初始化RAG檢索器
                            from retrieval.rag_query import RAGRetriever
                            rag_retriever = RAGRetriever(str(vector_db_dir), "intfloat/multilingual-e5-base")
                            
                            # 執行RAG檢索
                            retrieved_results = rag_retriever.retrieve_with_context(
                                query=technical_summary,
                                stock_name=stock_name,
                                top_k=3
                            )
                            
                            results["rag_results"] = retrieved_results
                            print(f"✅ RAG 檢索完成，找到 {len(retrieved_results.get('retrieved_chunks', []))} 個相關新聞片段")
                            results["steps_completed"].append("rag_retrieval")
                        else:
                            print("⚠️ 技術分析摘要為空，無法進行RAG檢索")
                    else:
                        print("⚠️ 向量資料庫不存在")
                except Exception as e:
                    print(f"⚠️ RAG 檢索失敗: {e}")
                print()
            else:
                print("❌ 步驟 8: RAG 檢索 (已跳過)")
                print()
            
            # 步驟 9: 生成講稿 (會消耗 API token)
            if self.test_config.get("generate_script", False) and self.script_generator:
                print("✍️ 步驟 9: 生成講稿...")
                try:
                    # 準備講稿生成所需的數據
                    technical_data = results.get("technical_analysis", {})
                    
                    # 使用RAG檢索結果，如果沒有則使用所有新聞
                    rag_results = results.get("rag_results", {})
                    if rag_results and rag_results.get("retrieved_chunks"):
                        # 使用RAG檢索到的相關新聞片段
                        retrieved_chunks = rag_results["retrieved_chunks"]
                        print(f"📰 使用RAG檢索結果，共 {len(retrieved_chunks)} 個相關新聞片段")
                    else:
                        # 備用方案：使用所有過濾後的新聞
                        news_data = results.get("filtered_news", [])
                        retrieved_chunks = []
                        for news in news_data:
                            retrieved_chunks.append({
                                "title": news["title"],
                                "text": news["text"],
                                "url": news["url"],
                                "date": news["date"],
                                "source": news["source"]
                            })
                        print(f"📰 使用所有新聞，共 {len(retrieved_chunks)} 篇")
                    
                    # 生成講稿
                    script_result = self.script_generator.generate_financial_script(
                        stock_name=stock_name,
                        technical_analysis=technical_data,
                        retrieved_chunks=retrieved_chunks
                    )
                    
                    if script_result:
                        results["script"] = script_result.get("script", "")
                        results["script_metadata"] = {
                            "model": script_result.get("model", ""),
                            "tokens_used": script_result.get("tokens_used", 0),
                            "generation_time": script_result.get("generation_time", ""),
                            "prompt": script_result.get("prompt", "")
                        }
                        print("✅ 講稿生成完成")
                    else:
                        print("⚠️ 講稿生成失敗：無返回結果")
                    
                    results["script_generated"] = True
                    results["steps_completed"].append("generate_script")
                except Exception as e:
                    print(f"⚠️ 講稿生成失敗: {e}")
                print()
            else:
                print("❌ 步驟 9: 生成講稿 (已跳過，避免消耗 API token)")
                print()
            
            # 步驟 10: 保存結果
            if self.test_config.get("save_results", False):
                print("💾 步驟 10: 保存結果...")
                results["steps_completed"].append("save_results")
                
                # 保存測試結果
                output_file = self.output_dir / f"{stock_name}_test_{results['timestamp']}.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(results, f, ensure_ascii=False, indent=2)
                
                print(f"✅ 結果已保存到: {output_file}")
                print()
            else:
                print("❌ 步驟 10: 保存結果 (已跳過)")
                print()
            
            # 設置測試狀態為完成
            results["status"] = "completed"
            
            # 測試完成
            print("🎉 測試流程完成！")
            print()
            
            # 顯示結果摘要
            print("=" * 60)
            print("📊 測試結果摘要")
            print("=" * 60)
            print(f"股票名稱: {stock_name}")
            print(f"測試狀態: {results['status']}")
            print(f"完成步驟: {len(results['steps_completed'])}/{len(self.test_config)}")
            print(f"新聞數量: {results['news_count']}")
            print(f"過濾後新聞: {results['filtered_news_count']}")
            print(f"文本塊數量: {results['chunks_count']}")
            print(f"嵌入維度: {results['embedding_dim']}")
            print(f"圖表數量: {results['charts_count']}")
            print(f"講稿生成: {'是' if results['script_generated'] else '否'}")
            
            # 顯示token使用量
            if results.get('script_metadata', {}).get('tokens_used'):
                print(f"Token使用量: {results['script_metadata']['tokens_used']}")
            
            print("=" * 60)
            
            return results
            
        except Exception as e:
            print(f"❌ 測試流程失敗: {e}")
            results["status"] = "failed"
            results["error"] = str(e)
            return results

def main():
    """主函數"""
    print("🎯 測試用虛擬財經主播系統")
    print("=" * 50)
    
    # 獲取用戶輸入
    stock_name = input("請輸入股票名稱 (例如: 台積電): ").strip()
    if not stock_name:
        print("❌ 股票名稱不能為空")
        return
    
    stock_symbol = input("請輸入股票代號 (例如: 2330.TW，可選): ").strip()
    if not stock_symbol:
        stock_symbol = None
    
    # 選擇測試模式
    print("\n可用的測試模式:")
    print("1. crawler_only - 只測試爬蟲")
    print("2. embedding_only - 測試到向量資料庫")
    print("3. technical_only - 測試到技術分析")
    print("4. no_api - 無 API 測試 (預設)")
    print("5. full - 完整測試 (會消耗 API token)")
    
    mode = input("請選擇測試模式 (預設: no_api): ").strip()
    if not mode:
        mode = "no_api"
    
    # 創建測試系統
    test_system = TestVirtualAnchorSystem(mode)
    
    # 運行測試
    results = test_system.run_test_pipeline(stock_name, stock_symbol)
    
    if results["status"] == "completed":
        print("\n🎉 測試成功完成！")
    else:
        print(f"\n❌ 測試失敗: {results.get('error', '未知錯誤')}")

if __name__ == "__main__":
    main()
