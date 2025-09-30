#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG 檢索模組
實現語意檢索功能
"""

import numpy as np
from typing import List, Dict, Any, Optional
from embedding import EmbeddingManager
from embedding.faiss_helper import VectorDatabase

class RAGRetriever:
    """RAG 檢索器"""
    
    def __init__(self, vector_db_path: str, embedder_type: str = "sentence_transformer"):
        """
        初始化 RAG 檢索器
        
        Args:
            vector_db_path: 向量資料庫路徑
            embedder_type: 嵌入器類型
        """
        self.vector_db_path = vector_db_path
        self.embedder_type = embedder_type
        
        # 初始化嵌入管理器
        self.embedding_manager = EmbeddingManager(embedder_type)
        
        # 載入向量資料庫
        self.vector_db = None
        self._load_vector_database()
    
    def _load_vector_database(self):
        """載入向量資料庫"""
        try:
            # 載入嵌入結果
            embeddings, chunk_ids, metadata = self.embedding_manager.load_embeddings(self.vector_db_path)
            
            # 創建向量資料庫
            embedding_dim = embeddings.shape[1]
            self.vector_db = VectorDatabase(embedding_dim)
            self.vector_db.build_index(embeddings, metadata, chunk_ids)
            
            print(f"✅ 向量資料庫載入成功，包含 {len(chunk_ids)} 個文本塊")
            
        except Exception as e:
            print(f"❌ 載入向量資料庫失敗: {e}")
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
            query: 查詢文本
            stock_name: 股票名稱
            top_k: 返回前k個結果
            
        Returns:
            Dict: 檢索結果和上下文
        """
        # 構建增強查詢
        enhanced_query = f"{stock_name} {query}"
        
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
                "embedder_type": self.embedder_type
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
        stats["embedder_type"] = self.embedder_type
        
        return stats

class QueryBuilder:
    """查詢構建器"""
    
    def __init__(self):
        """初始化查詢構建器"""
        self.query_templates = {
            "technical_analysis": [
                "{stock_name} 技術分析",
                "{stock_name} 技術指標分析",
                "{stock_name} 股價走勢分析",
                "{stock_name} 技術面分析"
            ],
            "news_analysis": [
                "{stock_name} 新聞分析",
                "{stock_name} 市場消息",
                "{stock_name} 財經新聞",
                "{stock_name} 產業動態"
            ],
            "fundamental_analysis": [
                "{stock_name} 基本面分析",
                "{stock_name} 財報分析",
                "{stock_name} 營收獲利",
                "{stock_name} 產業前景"
            ],
            "comprehensive": [
                "{stock_name} 綜合分析",
                "{stock_name} 投資分析",
                "{stock_name} 市場分析",
                "{stock_name} 股票分析"
            ]
        }
    
    def build_query(self, stock_name: str, query_type: str = "comprehensive", 
                   custom_query: str = "") -> str:
        """
        構建查詢
        
        Args:
            stock_name: 股票名稱
            query_type: 查詢類型
            custom_query: 自定義查詢
            
        Returns:
            str: 構建好的查詢
        """
        if custom_query:
            # 如果有自定義查詢，直接使用
            return f"{stock_name} {custom_query}"
        
        # 使用模板構建查詢
        if query_type in self.query_templates:
            import random
            template = random.choice(self.query_templates[query_type])
            return template.format(stock_name=stock_name)
        else:
            # 默認查詢
            return f"{stock_name} 分析"
    
    def build_enhanced_query(self, stock_name: str, technical_analysis: str = "",
                           query_type: str = "comprehensive") -> str:
        """
        構建增強查詢
        
        Args:
            stock_name: 股票名稱
            technical_analysis: 技術分析內容
            query_type: 查詢類型
            
        Returns:
            str: 增強查詢
        """
        base_query = self.build_query(stock_name, query_type)
        
        if technical_analysis:
            # 提取技術分析中的關鍵信息
            key_terms = self._extract_key_terms(technical_analysis)
            if key_terms:
                enhanced_query = f"{base_query} {key_terms}"
            else:
                enhanced_query = f"{base_query} {technical_analysis[:100]}"
        else:
            enhanced_query = base_query
        
        return enhanced_query
    
    def _extract_key_terms(self, text: str) -> str:
        """提取關鍵詞"""
        # 簡單的關鍵詞提取
        key_terms = []
        
        # 技術指標關鍵詞
        technical_keywords = ['MA5', 'MA20', 'MACD', 'RSI', '布林通道', '黃金交叉', '死亡交叉']
        for keyword in technical_keywords:
            if keyword in text:
                key_terms.append(keyword)
        
        # 趨勢關鍵詞
        trend_keywords = ['上升', '下降', '多頭', '空頭', '突破', '跌破', '超買', '超賣']
        for keyword in trend_keywords:
            if keyword in text:
                key_terms.append(keyword)
        
        return " ".join(key_terms[:3])  # 最多取3個關鍵詞

class RAGQueryManager:
    """RAG 查詢管理器"""
    
    def __init__(self, vector_db_path: str, embedder_type: str = "sentence_transformer"):
        """
        初始化 RAG 查詢管理器
        
        Args:
            vector_db_path: 向量資料庫路徑
            embedder_type: 嵌入器類型
        """
        self.retriever = RAGRetriever(vector_db_path, embedder_type)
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