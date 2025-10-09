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
from crawler.anue import AnueCrawler  # 重新啟用鉅亨網爬蟲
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
            # 使用 intfloat/multilingual-e5-base (768維) - 多語言模型，中文財經新聞表現穩定
            "embedding_model": "intfloat/multilingual-e5-base",
            "chunk_size": 512,
            "chunk_overlap": 50,
            "vector_db_type": "IVF",
            "news_limit": 10,
            "chart_output_dir": "charts",
            "script_output_dir": "scripts",
            # 簡化 split+embed 流程開關與設定
            "use_simple_split_embed": True,
            "simple_embed_model": "intfloat/multilingual-e5-base",
            "min_chunk_len": 45,
            # GPT 模型配置
            "gpt_model": "gpt-4.1-mini"  # 可選: gpt-4o, gpt-4o-mini, gpt-3.5-turbo
        }
    
    def _init_modules(self):
        """初始化各模組"""
        print("🔧 正在初始化系統模組...")
        
        # 爬蟲管理器
        self.crawler_manager = CrawlerManager()
        self.crawler_manager.register_crawler(YahooCrawler())
        self.crawler_manager.register_crawler(MoneyDJCrawler())
        self.crawler_manager.register_crawler(AnueCrawler())  # 重新啟用鉅亨網爬蟲
        
        # 新聞過濾器
        self.news_filter = NewsFilter()
        self.content_analyzer = ContentAnalyzer()
        
        # 語意標準化處理器
        self.semantic_normalizer = SemanticNormalizer()
        
        # 文本分塊器（保留，以備切換回原流程）
        self.chunker = SmartChunker(
            chunk_size=self.config["chunk_size"],
            chunk_overlap=self.config["chunk_overlap"]
        )
        
        # 嵌入管理器（沿用保存功能）
        self.embedding_manager = EmbeddingManager(
            model_name=self.config.get("embedding_model"),
            chunk_size=self.config["chunk_size"],
            chunk_overlap=self.config["chunk_overlap"]
        )
        
        # 簡化 split+embed 模型
        if self.config.get("use_simple_split_embed", True):
            self.simple_embedder = SentenceTransformer(self.config["simple_embed_model"])
        else:
            self.simple_embedder = None
        
        # 技術分析器
        self.technical_analyzer = TechnicalAnalyzer()
        
        # 圖表生成器
        self.chart_generator = ChartGenerator(
            output_dir=self.config["chart_output_dir"]
        )
        
        # 講稿生成器
        self.script_generator = ScriptGenerator(
            api_key=os.getenv("OPENAI_API_KEY"),
            model=self.config.get("gpt_model", "gpt-4.1-mini")
        )
        
        print("✅ 所有模組初始化完成")
    
    def _split_and_embed(self, news_list: List[Any]) -> (np.ndarray, List[str], List[Dict[str, Any]]):
        """按換行切分(>min_chunk_len)，使用簡化模型嵌入，回傳向量/ID/metadata"""
        min_len = int(self.config.get("min_chunk_len", 20))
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
            return np.empty((0, 0), dtype=np.float32), [], []
            
        vecs = self.simple_embedder.encode(chunks)
        vecs = np.array(vecs, dtype=np.float32)
        chunk_ids = [f"chunk_{i}" for i in range(len(chunks))]
        return vecs, chunk_ids, metadata
    
    def run_full_pipeline(self, stock_name: str, stock_symbol: str = None, 
                          start_date: Optional[str] = None, 
                          end_date: Optional[str] = None) -> Dict[str, Any]:
        """
        運行完整的處理流程
        
        Args:
            stock_name: 股票名稱
            stock_symbol: 股票代號
            start_date: 開始日期 (YYYY-MM-DD 格式)
            end_date: 結束日期 (YYYY-MM-DD 格式)
            
            Returns:
            Dict: 處理結果
        """
        print(f"🚀 開始為 {stock_name} 運行完整處理流程...")
        
        # 顯示時間區間信息
        if start_date or end_date:
            date_range = f"時間區間: {start_date or '不限'} 至 {end_date or '不限'}"
            print(f"📅 {date_range}")
        
        result = {
            "stock_name": stock_name,
            "stock_symbol": stock_symbol,
            "start_date": start_date,
            "end_date": end_date,
            "timestamp": datetime.now().isoformat(),
            "status": "processing"
        }
        
        try:
            # 1. 爬取新聞
            print("\n📰 步驟 1: 爬取新聞...")
            try:
                news_list = self.crawler_manager.crawl_all_sources(
                    stock_name, 
                    limit=self.config["news_limit"],
                    start_date=start_date,
                    end_date=end_date
                )
                result["news_count"] = len(news_list)
                print(f"📊 爬取結果: 獲得 {len(news_list)} 篇新聞")
                
                if not news_list:
                    print("⚠️ 未爬取到任何新聞，將使用模擬數據繼續流程")
                    # 創建模擬新聞數據以繼續流程
                    news_list = [
                        {
                            "title": f"{stock_name} 相關新聞",
                            "text": f"這是關於 {stock_name} 的模擬新聞內容，用於測試系統流程。",
                            "url": "http://example.com/mock",
                            "date": datetime.now().strftime("%Y-%m-%d"),
                            "source": "模擬數據"
                        }
                    ]
                    result["news_count"] = len(news_list)
                    print("✅ 已創建模擬新聞數據")
                
            except Exception as e:
                print(f"❌ 爬取新聞時發生錯誤: {e}")
                print("⚠️ 將使用模擬數據繼續流程")
                # 創建模擬新聞數據
                news_list = [
                    {
                        "title": f"{stock_name} 相關新聞",
                        "text": f"這是關於 {stock_name} 的模擬新聞內容，用於測試系統流程。",
                        "url": "http://example.com/mock",
                        "date": datetime.now().strftime("%Y-%m-%d"),
                        "source": "模擬數據"
                    }
                ]
                result["news_count"] = len(news_list)
                print("✅ 已創建模擬新聞數據")
            
            # 2. 過濾新聞
            print("\n🔍 步驟 2: 過濾新聞...")
            filtered_news = self.news_filter.filter_news(news_list, stock_name)
            result["filtered_news_count"] = len(filtered_news)
            
            # 3. 分析新聞內容
            print("\n📊 步驟 3: 分析新聞內容...")
            content_analysis = self.content_analyzer.analyze_news_content(filtered_news)
            result["content_analysis"] = content_analysis
            
            # 4/5. 分塊 + 嵌入（使用簡化流程）
            if self.config.get("use_simple_split_embed", True):
                print("\n✂️ 步驟 4: 文本分塊(換行, >min_len)...")
                print("\n🔢 步驟 5: 文本嵌入(簡化模型)...")
                embeddings, chunk_ids, metadata = self._split_and_embed(filtered_news)
            else:
                # 回退舊流程
                print("\n✂️ 步驟 4: 文本分塊...")
                chunks = self.chunker.chunk_news(filtered_news)
                result["chunk_count"] = len(chunks)
                print("\n🔢 步驟 5: 文本嵌入...")
                embeddings, chunk_ids, metadata = self.embedding_manager.embed_chunks(chunks)
            
            result["chunk_count"] = int(embeddings.shape[0]) if embeddings.size else 0
            result["embedding_dim"] = int(embeddings.shape[1]) if embeddings.size else 0
            
            # 6. 構建向量資料庫
            print("\n🗄️ 步驟 6: 構建向量資料庫...")
            vector_db_path = self.output_dir / "vector_db"
            self.embedding_manager.save_embeddings(embeddings, chunk_ids, metadata, str(vector_db_path))
            
            vector_db = VectorDatabase(result["embedding_dim"], self.config["vector_db_type"])
            if result["chunk_count"] > 0:
                vector_db.build_index(embeddings, metadata, chunk_ids)
                vector_db.save_database(str(vector_db_path))
            else:
                print("⚠️ 無可用文本塊，略過索引構建")
            
            # 7. 技術分析
            print("\n📈 步驟 7: 技術分析...")
            if stock_symbol:
                try:
                    stock_data = self.technical_analyzer.get_stock_data(stock_symbol, days=90)
                    if not stock_data.empty:
                        stock_data_with_indicators = self.technical_analyzer.analyze_all_indicators(stock_data)
                        technical_analysis = self.technical_analyzer.generate_technical_analysis(
                            stock_data_with_indicators, stock_name
                        )
                        result["technical_analysis"] = technical_analysis
                        
                        # 生成雙圖表
                        print("\n🎨 步驟 7.1: 生成技術分析圖表...")
                        print("  📊 生成第一張圖：收盤價+成交量分析圖")
                        print("  📈 生成第二張圖：MA+MACD+RSI技術分析圖")
                        charts = self.chart_generator.generate_dual_charts(stock_data_with_indicators, stock_name, stock_symbol)
                        result["charts"] = charts
                    else:
                        result["technical_analysis"] = {"error": "無法獲取股票數據"}
                except ValueError as e:
                    print(f"❌ {e}")
                    print("💡 請重新執行並輸入正確的股票代碼格式")
                    print("💡 常見格式: 2330.TW (台積電), AAPL (蘋果), TSLA (特斯拉)")
                    result["technical_analysis"] = {"error": str(e)}
            else:
                result["technical_analysis"] = {"error": "未提供股票代號"}
            
            # 8. RAG 檢索（與簡化模型一致的 embedding_model 已在默認配置調整）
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
            try:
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
            except Exception as e:
                print(f"❌ 講稿生成失敗: {e}")
                raise Exception(f"講稿生成失敗: {e}")
            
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
        
        # 同時保存講稿為 TXT 格式
        if "script_result" in result and "script" in result["script_result"]:
            self._save_script_txt(result)
    
    def _save_script_txt(self, result: Dict[str, Any]):
        """保存講稿為 TXT 格式到 Unity 專案（分段保存）"""
        try:
            script_content = result["script_result"]["script"]
            stock_name = result["stock_name"]
            
            # 解析講稿為四段
            paragraphs = self._parse_script_paragraphs(script_content)
            
            # 保存到 Unity 專案的 script 資料夾
            unity_script_dir = Path("ttt/Assets/script")
            unity_script_dir.mkdir(parents=True, exist_ok=True)
            
            # 保存四段講稿
            for i, paragraph in enumerate(paragraphs, 1):
                script_filename = f"script_part_{i}.txt"
                script_path = unity_script_dir / script_filename
                
                # 在每段最後加上 * 符號（Unity 動作觸發標記）
                paragraph_with_marker = paragraph + "\n*"
                
                with open(script_path, 'w', encoding='utf-8') as f:
                    f.write(paragraph_with_marker)
                
                print(f"✅ 第{i}段講稿已保存到: {script_path}")
            
            # 同時保存完整講稿
            full_script_path = unity_script_dir / "script_full.txt"
            full_script_with_marker = script_content + "\n*"
            with open(full_script_path, 'w', encoding='utf-8') as f:
                f.write(full_script_with_marker)
            print(f"✅ 完整講稿已保存到: {full_script_path}")
            
            # 在 output 目錄保存備份
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_dir = self.output_dir / f"{stock_name}_script_{timestamp}"
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            for i, paragraph in enumerate(paragraphs, 1):
                backup_filename = f"script_part_{i}.txt"
                backup_filepath = backup_dir / backup_filename
                
                paragraph_with_marker = paragraph + "\n*"
                with open(backup_filepath, 'w', encoding='utf-8') as f:
                    f.write(paragraph_with_marker)
            
            # 保存完整講稿備份
            full_backup_path = backup_dir / "script_full.txt"
            with open(full_backup_path, 'w', encoding='utf-8') as f:
                f.write(full_script_with_marker)
            
            print(f"✅ 講稿備份已保存到: {backup_dir}")
            
        except Exception as e:
            print(f"⚠️ 保存講稿 TXT 檔案時發生錯誤: {e}")
    
    def _parse_script_paragraphs(self, script_content: str) -> List[str]:
        """解析講稿為四段"""
        try:
            # 按照段落分割（以雙換行符分割）
            paragraphs = [p.strip() for p in script_content.split('\n\n') if p.strip()]
            
            # 確保有四段
            if len(paragraphs) < 4:
                # 如果段落不足，嘗試其他分割方式
                paragraphs = [p.strip() for p in script_content.split('\n') if p.strip()]
                
                # 如果還是太多段落，合併成四段
                if len(paragraphs) > 4:
                    # 簡單合併：前幾段合併為第一段，最後幾段合併為第四段
                    first_paragraph = ' '.join(paragraphs[:len(paragraphs)//4])
                    second_paragraph = ' '.join(paragraphs[len(paragraphs)//4:len(paragraphs)//2])
                    third_paragraph = ' '.join(paragraphs[len(paragraphs)//2:3*len(paragraphs)//4])
                    fourth_paragraph = ' '.join(paragraphs[3*len(paragraphs)//4:])
                    
                    paragraphs = [first_paragraph, second_paragraph, third_paragraph, fourth_paragraph]
                elif len(paragraphs) < 4:
                    # 如果段落不足，重複最後一段
                    while len(paragraphs) < 4:
                        paragraphs.append(paragraphs[-1] if paragraphs else "內容不足")
            
            return paragraphs[:4]  # 確保只返回四段
            
        except Exception as e:
            print(f"⚠️ 解析講稿段落時發生錯誤: {e}")
            # 返回原始內容作為單一段落
            return [script_content]
    
    def run_unity_pipeline(self, stock_name: str, stock_symbol: str) -> Dict[str, Any]:
        """執行完整流程並分段啟動 Unity 錄影"""
        try:
            print(f"🚀 開始為 {stock_name} 運行完整處理流程...")
            
            # 1. 執行完整分析流程
            result = self.run_full_pipeline(stock_name, stock_symbol)
            
            if result.get("status") != "completed":
                return {
                    "status": "failed",
                    "error": "分析流程失敗",
                    "details": result
                }
            
            # 2. 分段生成影片
            print("🎬 開始分段生成影片...")
            segment_results = self._generate_segmented_videos(stock_name, stock_symbol)
            
            print("✅ 全部流程完成")
            
            # 合併分析結果和影片生成結果
            final_result = result.copy()  # 保留所有分析結果
            final_result.update({
                "message": f"{stock_name} 的完整處理流程已完成，包含分段 Unity 錄影",
                "segments": segment_results
            })
            
            return final_result
            
        except Exception as e:
            print(f"❌ Unity 流程執行失敗: {e}")
            return {
                "status": "failed",
                "error": str(e)
            }
    
    def run_chart_only_pipeline(self, stock_name: str, stock_symbol: str = None, 
                                start_date: Optional[str] = None, 
                                end_date: Optional[str] = None) -> Dict[str, Any]:
        """執行只到圖表生成的流程"""
        try:
            print(f"🚀 開始為 {stock_name} 運行圖表生成流程...")
            
            # 顯示時間區間信息
            if start_date or end_date:
                date_range = f"時間區間: {start_date or '不限'} 至 {end_date or '不限'}"
                print(f"📅 {date_range}")
            
            result = {
                "stock_name": stock_name,
                "stock_symbol": stock_symbol,
                "start_date": start_date,
                "end_date": end_date,
                "timestamp": datetime.now().isoformat(),
                "status": "processing"
            }
            
            # 1. 爬取新聞
            print("\n📰 步驟 1: 爬取新聞...")
            try:
                news_list = self.crawler_manager.crawl_all_sources(
                    stock_name, 
                    limit=self.config["news_limit"],
                    start_date=start_date,
                    end_date=end_date
                )
                result["news_count"] = len(news_list)
                print(f"📊 爬取結果: 獲得 {len(news_list)} 篇新聞")
                
                if not news_list:
                    print("⚠️ 未爬取到任何新聞，將使用模擬數據繼續流程")
                    news_list = [
                        {
                            "title": f"{stock_name} 相關新聞",
                            "text": f"這是關於 {stock_name} 的模擬新聞內容，用於測試系統流程。",
                            "url": "http://example.com/mock",
                            "date": datetime.now().strftime("%Y-%m-%d"),
                            "source": "模擬數據"
                        }
                    ]
                    result["news_count"] = len(news_list)
                    print("✅ 已創建模擬新聞數據")
                
            except Exception as e:
                print(f"❌ 爬取新聞時發生錯誤: {e}")
                print("⚠️ 將使用模擬數據繼續流程")
                news_list = [
                    {
                        "title": f"{stock_name} 相關新聞",
                        "text": f"這是關於 {stock_name} 的模擬新聞內容，用於測試系統流程。",
                        "url": "http://example.com/mock",
                        "date": datetime.now().strftime("%Y-%m-%d"),
                        "source": "模擬數據"
                    }
                ]
                result["news_count"] = len(news_list)
                print("✅ 已創建模擬新聞數據")
            
            # 2. 過濾新聞
            print("\n🔍 步驟 2: 過濾新聞...")
            filtered_news = self.news_filter.filter_news(news_list, stock_name)
            result["filtered_news_count"] = len(filtered_news)
            
            # 3. 分析新聞內容
            print("\n📊 步驟 3: 分析新聞內容...")
            content_analysis = self.content_analyzer.analyze_news_content(filtered_news)
            result["content_analysis"] = content_analysis
            
            # 4/5. 分塊 + 嵌入（使用簡化流程）
            if self.config.get("use_simple_split_embed", True):
                print("\n✂️ 步驟 4: 文本分塊(換行, >min_len)...")
                print("\n🔢 步驟 5: 文本嵌入(簡化模型)...")
                embeddings, chunk_ids, metadata = self._split_and_embed(filtered_news)
            else:
                print("\n✂️ 步驟 4: 文本分塊...")
                chunks = self.chunker.chunk_news(filtered_news)
                result["chunk_count"] = len(chunks)
                print("\n🔢 步驟 5: 文本嵌入...")
                embeddings, chunk_ids, metadata = self.embedding_manager.embed_chunks(chunks)
            
            result["chunk_count"] = int(embeddings.shape[0]) if embeddings.size else 0
            result["embedding_dim"] = int(embeddings.shape[1]) if embeddings.size else 0
            
            # 6. 構建向量資料庫
            print("\n🗄️ 步驟 6: 構建向量資料庫...")
            vector_db_path = self.output_dir / "vector_db"
            self.embedding_manager.save_embeddings(embeddings, chunk_ids, metadata, str(vector_db_path))
            
            vector_db = VectorDatabase(result["embedding_dim"], self.config["vector_db_type"])
            if result["chunk_count"] > 0:
                vector_db.build_index(embeddings, metadata, chunk_ids)
                vector_db.save_database(str(vector_db_path))
            else:
                print("⚠️ 無可用文本塊，略過索引構建")
            
            # 7. 技術分析
            print("\n📈 步驟 7: 技術分析...")
            if stock_symbol:
                try:
                    stock_data = self.technical_analyzer.get_stock_data(stock_symbol, days=90)
                    if not stock_data.empty:
                        stock_data_with_indicators = self.technical_analyzer.analyze_all_indicators(stock_data)
                        technical_analysis = self.technical_analyzer.generate_technical_analysis(
                            stock_data_with_indicators, stock_name
                        )
                        result["technical_analysis"] = technical_analysis
                        
                        # 生成雙圖表
                        print("\n🎨 步驟 7.1: 生成技術分析圖表...")
                        print("  📊 生成第一張圖：收盤價+成交量分析圖")
                        print("  📈 生成第二張圖：K線+MA+MACD+RSI技術分析圖")
                        charts = self.chart_generator.generate_dual_charts(stock_data_with_indicators, stock_name, stock_symbol)
                        result["charts"] = charts
                    else:
                        result["technical_analysis"] = {"error": "無法獲取股票數據"}
                except ValueError as e:
                    print(f"❌ {e}")
                    print("💡 請重新執行並輸入正確的股票代碼格式")
                    print("💡 常見格式: 2330.TW (台積電), AAPL (蘋果), TSLA (特斯拉)")
                    result["technical_analysis"] = {"error": str(e)}
            else:
                result["technical_analysis"] = {"error": "未提供股票代號"}
            
            # 8. 保存結果
            print("\n💾 步驟 8: 保存結果...")
            self._save_results(result)
            
            result["status"] = "completed"
            print(f"\n🎉 {stock_name} 的圖表生成流程已完成！")
            
        except Exception as e:
            print(f"\n❌ 圖表生成流程失敗: {e}")
            result["status"] = "failed"
            result["error"] = str(e)
        
        return result
    
    def _generate_segmented_videos(self, stock_name: str, stock_symbol: str) -> List[Dict[str, Any]]:
        """分段生成影片"""
        try:
            from datetime import datetime
            
            # 獲取講稿內容
            script_content = self._get_latest_script()
            if not script_content:
                raise Exception("無法獲取講稿內容")
            
            # 解析講稿為四段
            paragraphs = self._parse_script_paragraphs(script_content)
            
            # 生成日期和股票代號
            date_str = datetime.now().strftime("%Y%m%d")
            stock_code = stock_symbol.replace(".TW", "")
            
            segment_results = []
            
            # 獲取圖表路徑
            charts = self._get_latest_charts()
            
            # 分段處理
            for i, paragraph in enumerate(paragraphs, 1):
                print(f"🎬 正在處理第 {i} 段講稿...")
                
                # 1. 設置分段背景
                self._set_background_for_segment(i, charts)
                
                # 2. 保存當前段到 script.txt
                self._save_single_segment(paragraph)
                
                # 3. 生成語音檔案
                print(f"🎵 生成第 {i} 段語音...")
                self._generate_audio()
                
                # 4. 啟動 Unity 錄影
                print(f"🎬 啟動 Unity 錄影第 {i} 段...")
                video_filename = f"{date_str}_{stock_code}_{i}.wav"
                self._start_unity_recording_with_filename(video_filename)
                
                # 4. 記錄結果
                segment_result = {
                    "segment": i,
                    "content": paragraph,
                    "video_file": video_filename,
                    "status": "completed"
                }
                segment_results.append(segment_result)
                
                print(f"✅ 第 {i} 段影片生成完成: {video_filename}")
            
            return segment_results
            
        except Exception as e:
            print(f"❌ 分段影片生成失敗: {e}")
            raise
    
    def _get_latest_script(self) -> str:
        """獲取最新的講稿內容"""
        try:
            # 從最新的 JSON 結果中獲取講稿
            output_dir = Path("output")
            json_files = list(output_dir.glob(f"*_{datetime.now().strftime('%Y%m%d')}_*.json"))
            
            if not json_files:
                raise Exception("找不到今日的講稿檔案")
            
            # 獲取最新的檔案
            latest_file = max(json_files, key=lambda x: x.stat().st_mtime)
            
            with open(latest_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return data.get("script_result", {}).get("script", "")
            
        except Exception as e:
            print(f"❌ 獲取講稿內容失敗: {e}")
            return ""
    
    def _get_latest_charts(self) -> Dict[str, str]:
        """獲取最新的圖表路徑"""
        try:
            # 從最新的 JSON 結果中獲取圖表路徑
            output_dir = Path("output")
            json_files = list(output_dir.glob(f"*_{datetime.now().strftime('%Y%m%d')}_*.json"))
            
            if not json_files:
                raise Exception("找不到今日的圖表檔案")
            
            # 獲取最新的檔案
            latest_file = max(json_files, key=lambda x: x.stat().st_mtime)
            
            with open(latest_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            charts = data.get("charts", {})
            return {
                "close_volume": charts.get("ma_volume", ""),
                "ma_macd_rsi": charts.get("macd_rsi", "")
            }
            
        except Exception as e:
            print(f"❌ 獲取圖表路徑失敗: {e}")
            return {"close_volume": "", "ma_macd_rsi": ""}
    
    def _set_background_for_segment(self, segment_number: int, charts: Dict[str, str]):
        """為指定段落設置背景圖"""
        try:
            import shutil
            
            # 選擇背景圖
            if segment_number == 1:
                # 第1段: 收盤價+成交量圖
                background_image = charts.get("close_volume", "")
                print(f"🖼️ 第{segment_number}段使用收盤價+成交量背景")
            else:
                # 第2-4段: MA+MACD+RSI圖
                background_image = charts.get("ma_macd_rsi", "")
                print(f"🖼️ 第{segment_number}段使用MA+MACD+RSI背景")
            
            if not background_image or not Path(background_image).exists():
                print(f"⚠️ 背景圖不存在: {background_image}")
                return
            
            # 複製到Unity背景目錄
            unity_bg_path = Path("ttt/Assets/backgrounds/1.jpg")
            unity_bg_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 將PNG轉換為JPG並複製
            if background_image.endswith('.png'):
                # 如果原圖是PNG，需要轉換為JPG
                from PIL import Image
                img = Image.open(background_image)
                img = img.convert('RGB')
                img.save(unity_bg_path, 'JPEG', quality=95)
                print(f"✅ 背景圖已轉換並保存: {unity_bg_path}")
            else:
                # 直接複製
                shutil.copy2(background_image, unity_bg_path)
                print(f"✅ 背景圖已複製: {unity_bg_path}")
                
        except Exception as e:
            print(f"❌ 設置背景圖失敗: {e}")
    
    def _save_single_segment(self, segment_content: str):
        """保存單段講稿到 script.txt"""
        try:
            unity_script_path = Path("ttt/Assets/script/script.txt")
            unity_script_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 在講稿最後加上 * 符號（Unity 動作觸發標記）
            segment_with_marker = segment_content + "\n*"
            
            with open(unity_script_path, 'w', encoding='utf-8') as f:
                f.write(segment_with_marker)
            
            print(f"✅ 講稿已保存到: {unity_script_path}")
            
        except Exception as e:
            print(f"❌ 保存講稿失敗: {e}")
            raise
    
    def _generate_audio(self):
        """生成語音檔案"""
        try:
            import subprocess
            import os
            
            # 設定環境變數
            env = os.environ.copy()
            base_dir = Path(__file__).parent
            # 使用環境變數或預設路徑
            google_creds = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", f"{base_dir}/bright-vision-451909-v0-7172b08f6d9e.json")
            env["GOOGLE_APPLICATION_CREDENTIALS"] = google_creds
            
            # 執行文字轉語音
            python_path = f"{base_dir}/venv/bin/python"
            word2voice_path = f"{base_dir}/word2voice.py"
            
            result = subprocess.run(
                [python_path, word2voice_path], 
                check=True, 
                env=env,
                capture_output=True,
                text=True
            )
            
            print("✅ 語音檔案生成完成")
            
        except subprocess.CalledProcessError as e:
            print(f"❌ 語音生成失敗: {e}")
            raise
        except Exception as e:
            print(f"❌ 語音生成過程發生錯誤: {e}")
            raise
    
    def _start_unity_recording_with_filename(self, video_filename: str):
        """啟動 Unity 錄影並指定檔案名稱"""
        try:
            import subprocess
            import os
            
            # 設定環境變數，包含影片檔案名稱
            env = os.environ.copy()
            env["VIDEO_FILENAME"] = video_filename
            
            # 執行 Unity 錄影
            base_dir = Path(__file__).parent
            python_path = f"{base_dir}/venv/bin/python"
            connecttest_path = f"{base_dir}/connecttest.py"
            
            result = subprocess.run(
                [python_path, connecttest_path], 
                check=True,
                env=env,
                capture_output=True,
                text=True
            )
            
            print(f"✅ Unity 錄影完成: {video_filename}")
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Unity 錄影失敗: {e}")
            raise
        except Exception as e:
            print(f"❌ Unity 錄影過程發生錯誤: {e}")
            raise
    
    def _start_unity_recording(self):
        """啟動 Unity 錄影（保持向後兼容）"""
        try:
            import subprocess
            
            # 執行 Unity 錄影
            base_dir = Path(__file__).parent
            python_path = f"{base_dir}/venv/bin/python"
            connecttest_path = f"{base_dir}/connecttest.py"
            
            result = subprocess.run(
                [python_path, connecttest_path], 
                check=True,
                capture_output=True,
                text=True
            )
            
            print("✅ Unity 錄影完成")
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Unity 錄影失敗: {e}")
            raise
        except Exception as e:
            print(f"❌ Unity 錄影過程發生錯誤: {e}")
            raise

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
        print("❌ 未檢測到 OpenAI API 金鑰")
        print("💡 請設置環境變數 OPENAI_API_KEY 或創建 .env 文件")
        print("❌ 系統無法運行，請先配置 API 金鑰")
        return
    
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
        print("⚠️ 未提供股票代號，將無法進行技術分析")
    
    # 詢問時間區間
    use_date_range = input("是否要指定時間區間？(y/n，預設 n): ").strip().lower()
    start_date = None
    end_date = None
    
    if use_date_range == 'y':
        start_date = input("請輸入開始日期 (YYYY-MM-DD 格式，可選): ").strip()
        if not start_date:
            start_date = None
        
        end_date = input("請輸入結束日期 (YYYY-MM-DD 格式，可選): ").strip()
        if not end_date:
            end_date = None
        
        # 驗證日期格式
        if start_date:
            try:
                datetime.strptime(start_date, "%Y-%m-%d")
            except ValueError:
                print("❌ 開始日期格式錯誤，使用預設值")
                start_date = None
        
        if end_date:
            try:
                datetime.strptime(end_date, "%Y-%m-%d")
            except ValueError:
                print("❌ 結束日期格式錯誤，使用預設值")
                end_date = None
    
    # 選擇執行模式
    print("\n選擇執行模式:")
    print("1. 只做分析 (不生成影片)")
    print("2. 完整流程 (包含影片生成)")
    print("3. 只到圖表生成 (不生成講稿和影片)")
    
    mode = input("請選擇模式 (1/2/3，預設 1): ").strip()
    if not mode:
        mode = "1"
    
    # 第一次執行完整流程
    if mode == "1":
        # 只做分析
        result = system.run_full_pipeline(stock_name, stock_symbol, start_date, end_date)
    elif mode == "2":
        # 完整流程
        result = system.run_unity_pipeline(stock_name, stock_symbol)
    elif mode == "3":
        # 只到圖表生成
        result = system.run_chart_only_pipeline(stock_name, stock_symbol, start_date, end_date)
    else:
        print("❌ 無效選擇，使用預設模式 1")
        result = system.run_full_pipeline(stock_name, stock_symbol, start_date, end_date)
    
    # 檢查是否有股票代碼錯誤，如果有則只重新執行技術分析部分
    max_retries = 3
    retry_count = 0
    
    while (result.get('technical_analysis', {}).get('error', '').startswith('無法獲取股票代碼') and 
           retry_count < max_retries):
        retry_count += 1
        print(f"\n🔄 第 {retry_count} 次重試技術分析...")
        stock_symbol = input("請重新輸入正確的股票代碼 (例如: 2330.TW): ").strip()
        if not stock_symbol:
            print("❌ 股票代碼不能為空")
            continue
        
        print(f"✅ 使用新的股票代碼: {stock_symbol}")
        print("🔧 重新執行技術分析...")
        
        # 只重新執行技術分析部分
        try:
            stock_data = system.technical_analyzer.get_stock_data(stock_symbol, days=90)
            if not stock_data.empty:
                stock_data_with_indicators = system.technical_analyzer.analyze_all_indicators(stock_data)
                technical_analysis = system.technical_analyzer.generate_technical_analysis(
                    stock_data_with_indicators, stock_name
                )
                result["technical_analysis"] = technical_analysis
                
                # 生成圖表
                if mode in ["1", "3"]:
                    print("\n🎨 重新生成技術分析圖表...")
                    print("  📊 生成第一張圖：收盤價+成交量分析圖")
                    print("  📈 生成第二張圖：K線+MA+MACD+RSI技術分析圖")
                    charts = system.chart_generator.generate_dual_charts(stock_data_with_indicators, stock_name, stock_symbol)
                    result["charts"] = charts
                
                print("✅ 技術分析重新執行成功！")
                break
            else:
                print("❌ 仍然無法獲取股票數據")
                result["technical_analysis"] = {"error": "無法獲取股票數據"}
        except ValueError as e:
            print(f"❌ {e}")
            result["technical_analysis"] = {"error": str(e)}
    
    if retry_count >= max_retries:
        print("❌ 已達到最大重試次數，程式結束")
        return
    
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
        
        # Token 使用量移到最後
        if script_result.get('success'):
            print(f"Token 使用量: {script_result.get('tokens_used', 0)}")
    
    elif result['status'] == 'failed':
        print(f"錯誤信息: {result.get('error', '未知錯誤')}")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
