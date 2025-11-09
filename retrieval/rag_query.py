#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG 檢索模組
實現語意檢索功能
"""

import numpy as np
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from embedding import EmbeddingManager
from embedding.faiss_helper import VectorDatabase
import re     
import jieba  

class RAGRetriever:
    """RAG 檢索器"""
    
    def __init__(self, vector_db_path: str, embedding_manager: EmbeddingManager):
        """
        初始化 RAG 檢索器
        
        Args:
            vector_db_path: 向量資料庫路徑
            embedding_manager: 已初始化的 EmbeddingManager 實例
        """
        self.vector_db_path = vector_db_path
        
        # 直接使用傳入的 embedding_manager 實例（避免重複初始化）
        self.embedding_manager = embedding_manager
        
        # 載入向量資料庫
        self.vector_db = None
        self._load_vector_database()
    
    def _load_vector_database(self):
        """載入已保存的向量資料庫檔案"""
        try:
            # 1. 獲取嵌入維度（用於初始化空的 DB 物件）
            #    優先使用 dimension 屬性，如果沒有則使用 get_embedding_dim()
            if hasattr(self.embedding_manager.embedder, 'dimension'):
                embed_dim = self.embedding_manager.embedder.dimension
            else:
                embed_dim = self.embedding_manager.embedder.get_embedding_dim()
            
            # 2. 建立一個空的 VectorDatabase 實例（不創建索引，直接載入）
            self.vector_db = VectorDatabase(dimension=embed_dim, index_type="Flat", create_index=False)
            
            # 3. 呼叫 VectorDatabase 的 load_database 方法
            #    這會觸發 FAISSIndex.load_index 載入 faiss_index.bin
            self.vector_db.load_database(self.vector_db_path)
            
            # 4. 手動載入 metadata 和 chunk_ids
            #    (因為 load_database 只載入了索引本身)
            metadata_path = Path(self.vector_db_path) / "metadata.json"
            chunk_ids_path = Path(self.vector_db_path) / "chunk_ids.json"
            
            with open(metadata_path, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            with open(chunk_ids_path, 'r', encoding='utf-8') as f:
                chunk_ids = json.load(f)
            
            # 5. 將 metadata 和 ids 設置回 vector_db 內的 index 物件
            self.vector_db.index.metadata = metadata
            self.vector_db.index.chunk_ids = chunk_ids
            
            print(f"✅ 向量資料庫從檔案載入成功，包含 {len(chunk_ids)} 個文本塊")
            
        except Exception as e:
            print(f"❌ 載入向量資料庫檔案失敗: {e}")
            self.vector_db = None
    
    def retrieve(self, query: str, top_k: int = 5, 
                similarity_threshold: float = 0.5) -> List[Dict[str, Any]]:
        """
        檢索相關文本
        
        Args:
            query: 查詢文本
            top_k: 返回前k個結果
            similarity_threshold: 相似度閾值
            
        Returns:
            List[Dict]: 檢索結果列表
        """
        if not self.vector_db:
            print("❌ 向量資料庫未載入")
            return []
        
        try:
            # 將查詢文本轉換為向量
            query_vector = self.embedding_manager.embed_single_text(query)
            
            # 檢索相似向量
            results = self.vector_db.search(query_vector, top_k)
            
            # 過濾低相似度的結果
            filtered_results = [
                result for result in results 
                if result.get('similarity_score', 0) >= similarity_threshold
            ]
            
            print(f"✅ 檢索完成，找到 {len(filtered_results)} 個相關結果")
            return filtered_results
            
        except Exception as e:
            print(f"❌ 檢索失敗: {e}")
            return []
    
    def retrieve_with_context(self, query: str, stock_name: str, 
                            top_k: int = 5) -> Dict[str, Any]:
        """
        帶上下文的檢索
        
        Args:
            query: 查詢文本（已包含 stock_name，由 RAGQueryManager 構建）
            stock_name: 股票名稱（用於結果元數據）
            top_k: 返回前k個結果
            
        Returns:
            Dict: 檢索結果和上下文
        """
        # 直接使用傳入的 query（RAGQueryManager 已經精心構建，包含 stock_name）
        enhanced_query = query
        
        # 執行檢索
        results = self.retrieve(enhanced_query, top_k)
        
        # 構建檢索結果
        retrieval_result = {
            "query": query,
            "enhanced_query": enhanced_query,
            "stock_name": stock_name,
            "retrieved_chunks": [],
            "total_results": len(results),
            "retrieval_metadata": {
                "vector_db_path": self.vector_db_path,
                "embedder_type": self.embedding_manager.embedder_type
            }
        }
        
        # 處理檢索結果
        for result in results:
            chunk_info = {
                "text": result.get("text", "") or result.get("metadata", {}).get("chunk", ""),
                "title": result.get("metadata", {}).get("title", ""),
                "source": result.get("metadata", {}).get("source", "未知"),
                "url": result.get("metadata", {}).get("url", ""),
                "date": result.get("metadata", {}).get("date", ""),
                "similarity_score": result.get("similarity_score", 0),
                "rank": result.get("rank", 0)
            }
            retrieval_result["retrieved_chunks"].append(chunk_info)
        
        return retrieval_result
    
    def get_retrieval_stats(self) -> Dict[str, Any]:
        """獲取檢索統計信息"""
        if not self.vector_db:
            return {"error": "向量資料庫未載入"}
        
        stats = self.vector_db.get_stats()
        stats["vector_db_path"] = self.vector_db_path
        stats["embedder_type"] = self.embedding_manager.embedder_type
        
        return stats

class QueryBuilder:
    """【優化版】查詢構建器，專注於將技術分析翻譯為消息面查詢"""
    
    def __init__(self):
        """初始化查詢構建器"""
        
        # 1. 【基礎的消息面關鍵詞】
        #    (加入了您清單中的詞)
        self.base_news_keywords = (
            "營收 財報 獲利 訂單 供應鏈 客戶 法說會 外資 投信 展望 "
            "市場 關稅 法人 經理人 龍頭 MSCI 台股權重 布局 分析 產能 投資人"
        )
        
        # 2. 【將「技術趨勢」翻譯為「消息面關鍵詞」的字典】
        #    (加入了 "長線", "短線", "趨勢" 的翻譯)
        self.trend_to_news_keywords = {
            "多頭": "利多 成長 展望 買超 營收 獲利 訂單 法說會",
            "上升": "利多 成長 展望 買超 營收 獲利 訂單 法說會",
            "空頭": "利空 衰退 庫存 賣超 營收 下滑 財報 預警",
            "下降": "利空 衰退 庫存 賣超 營收 下滑 財報 預警",
            "突破": "利多 突破 成長 訂單 新高 目標價",
            "跌破": "利空 跌破 衰退 支撐 庫存 財測",
            "超買": "過熱 修正 乖離 股價 高點 警示",
            "超賣": "超跌 反彈 價值 股價 低點 便宜",
            "長線": "價值 布局 基本面 長期",
            "短線": "題材 籌碼 動能 消息 短期",
            "趨勢": "展望 前景 預期 發展",
            "盤整": "觀望 橫盤 區間 財報前"
        }
        
        # 3. 【用於 _extract_key_terms 的趨勢關鍵詞集合】
        #    (加入了 "長線", "短線", "趨勢")
        self.trend_keywords_set = {
            '上升', '下降', '多頭', '空頭', '突破', '跌破', 
            '超買', '超賣', '盤整', 
            '長線', '短線', '趨勢'
        }
        
        # 4. 【確保 jieba 字典已載入】
        #    (這假設 jieba 已被 NewsFilter 初始化，或在這裡初始化)
        try:
            for word in self.trend_keywords_set:
                jieba.add_word(word)
        except Exception as e:
            # 即使 jieba 未安裝或失敗，re.search 仍然可以運作
            print(f"⚠️ QueryBuilder: Jieba add_word 失敗 (不影響 re.search): {e}")

    def build_query(self, stock_name: str, query_type: str = "comprehensive", 
                   custom_query: str = "") -> str:
        """
        【修改版】構建查詢 (劇本 B：無技術分析)
        永遠使用以「消息面」為主的基礎查詢
        """
        if custom_query:
            return f"{stock_name} {custom_query}"
        
        # 不再使用隨機模板，永遠返回消息面基礎查詢
        return f"{stock_name} {self.base_news_keywords}"
    
    def _extract_key_terms(self, text: str) -> str:
        """
        【修改版】提取「趨勢」關鍵詞（修正 'in' Bug）
        """
        found_terms = set()
        
        # 使用 re.search 和 \b (詞邊界) 來避免子字串錯誤
        for keyword in self.trend_keywords_set:
            try:
                # re.IGNORECASE 忽略大小寫，雖然中文影響不大，但是個好習慣
                if re.search(r'\b' + re.escape(keyword) + r'\b', text, re.IGNORECASE):
                    found_terms.add(keyword)
            except Exception:
                pass # 忽略 re 錯誤
        
        return " ".join(list(found_terms)[:3])  # 最多取3個

    def build_enhanced_query(self, stock_name: str, technical_analysis: str = "",
                           query_type: str = "comprehensive") -> str:
        """
        【修改版】構建增強查詢 (劇本 A：有技術分析)
        使用「翻譯字典」將技術趨勢轉化為消息面關鍵詞
        """
        
        # 1. 提取趨勢關鍵詞 (例如 "多頭 突破")
        #    使用已修正的 _extract_key_terms
        key_trends = self._extract_key_terms(technical_analysis)
        
        # 2. 構建「消息面」查詢
        final_query_parts = [stock_name]
        
        # 3. 加入基礎新聞關鍵詞
        final_query_parts.append(self.base_news_keywords)
        
        # 4. 加入從趨勢「翻譯」過來的關鍵詞
        if key_trends:
            for trend in key_trends.split(): # 遍歷 "多頭", "突破"
                if trend in self.trend_to_news_keywords:
                    final_query_parts.append(self.trend_to_news_keywords[trend])
                    
        # 5. 組合
        enhanced_query = " ".join(final_query_parts)
        
        return enhanced_query

class RAGQueryManager:
    """RAG 查詢管理器"""
    
    def __init__(self, vector_db_path: str, embedding_manager: EmbeddingManager):
        """
        初始化 RAG 查詢管理器
        
        Args:
            vector_db_path: 向量資料庫路徑
            embedding_manager: 已初始化的 EmbeddingManager 實例
        """
        self.retriever = RAGRetriever(vector_db_path, embedding_manager)
        self.query_builder = QueryBuilder()
    
    def query(self, stock_name: str, query_type: str = "comprehensive", 
              custom_query: str = "", top_k: int = 5) -> Dict[str, Any]:
        """
        執行查詢
        
        Args:
            stock_name: 股票名稱
            query_type: 查詢類型
            custom_query: 自定義查詢
            top_k: 返回結果數量
            
        Returns:
            Dict: 查詢結果
        """
        # 構建查詢
        query = self.query_builder.build_query(stock_name, query_type, custom_query)
        
        # 執行檢索
        results = self.retriever.retrieve_with_context(query, stock_name, top_k)
        
        return results
    
    def query_with_technical_analysis(self, stock_name: str, technical_analysis: str,
                                    top_k: int = 5) -> Dict[str, Any]:
        """
        結合技術分析的查詢
        
        Args:
            stock_name: 股票名稱
            technical_analysis: 技術分析內容
            top_k: 返回結果數量
            
        Returns:
            Dict: 查詢結果
        """
        # 構建增強查詢
        enhanced_query = self.query_builder.build_enhanced_query(
            stock_name, technical_analysis, "technical_analysis"
        )
        
        # 執行檢索
        results = self.retriever.retrieve_with_context(enhanced_query, stock_name, top_k)
        
        return results
    
    def get_system_status(self) -> Dict[str, Any]:
        """獲取系統狀態"""
        return {
            "retriever_status": "active" if self.retriever.vector_db else "inactive",
            "vector_db_stats": self.retriever.get_retrieval_stats(),
            "query_builder_templates": list(self.query_builder.query_templates.keys())
        }