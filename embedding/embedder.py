#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文本嵌入模組
提供多種文本嵌入方法
"""

# 在檔案頂部添加
from preprocessing.semantic_normalizer import SemanticNormalizer
from typing import List, Dict, Any, Optional, Union
import numpy as np
import json
import os
from pathlib import Path

# 嘗試導入必要的庫
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("⚠️ sentence-transformers 未安裝，將無法使用 Sentence Transformer 嵌入")

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("⚠️ scikit-learn 未安裝，將無法使用 TF-IDF 嵌入")

from .chunker import SmartChunker

class TextEmbedder:
    """文本嵌入器基類"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        初始化嵌入器
        
        Args:
            model_name: 模型名稱
        """
        self.model_name = model_name
        self.model = None
        self.embedding_dim = 0
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        將文本列表轉換為向量
        
        Args:
            texts: 文本列表
            
        Returns:
            np.ndarray: 向量矩陣，形狀為 (len(texts), embedding_dim)
        """
        raise NotImplementedError("子類必須實現此方法")
    
    def embed_single_text(self, text: str) -> np.ndarray:
        """
        將單個文本轉換為向量
        
        Args:
            text: 文本
            
        Returns:
            np.ndarray: 向量，形狀為 (embedding_dim,)
        """
        return self.embed_texts([text])[0]
    
    def get_embedding_dim(self) -> int:
        """獲取嵌入維度"""
        return self.embedding_dim

class SentenceTransformerEmbedder(TextEmbedder):
    """使用 Sentence Transformers 的嵌入器"""
    
    def __init__(self, model_name: str = "intfloat/multilingual-e5-base"):
        super().__init__(model_name)
        
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError("sentence-transformers 未安裝，請先安裝：pip install sentence-transformers")
        
        try:
            print(f"🔍 正在載入 Sentence Transformer 模型: {model_name}")
            self.model = SentenceTransformer(model_name)
            self.dimension = self.model.get_sentence_embedding_dimension()
            print(f"✅ 模型載入完成，嵌入維度: {self.dimension}")
        except Exception as e:
            print(f"❌ 載入 Sentence Transformer 模型失敗: {e}")
            print("🔄 嘗試載入備用模型...")
            try:
                self.model = SentenceTransformer("all-MiniLM-L6-v2")
                self.dimension = self.model.get_sentence_embedding_dimension()
                print(f"✅ 備用模型載入完成，嵌入維度: {self.dimension}")
            except Exception as e2:
                print(f"❌ 備用模型也載入失敗: {e2}")
                raise e2
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """使用 Sentence Transformers 進行嵌入"""
        if not self.model:
            raise RuntimeError("模型未初始化")
        
        print(f"🔍 正在將 {len(texts)} 個文本轉換為向量...")
        
        # 批量處理文本
        embeddings = self.model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
        
        print(f"✅ 向量化完成！")
        return embeddings

class TFIDFEmbedder(TextEmbedder):
    """使用 TF-IDF 的簡單嵌入器"""
    
    def __init__(self, max_features: int = 1000):
        super().__init__("TF-IDF")
        self.max_features = max_features
        self.vectorizer = None
        self.feature_names = []
        
        # 嘗試導入 jieba 和 jieba.analyse
        try:
            import jieba
            import jieba.analyse
            JIEBA_AVAILABLE = True
        except ImportError:
            JIEBA_AVAILABLE = False
            print("⚠️ jieba 未安裝，將無法使用 TF-IDF 嵌入")
        
        if JIEBA_AVAILABLE:
            self._init_jieba()
    
    def _init_jieba(self):
        """初始化 jieba"""
        jieba.initialize()  # pyright: ignore[reportUndefinedVariable]
        # 添加金融相關詞彙
        finance_words = [
            '股價', '股票', '投資', '財經', '股市', '證券', '基金', '理財',
            '營收', '獲利', '虧損', '股利', '股息', '配息', '除權', '除息',
            '漲停', '跌停', '開盤', '收盤', '成交量', '成交額', '市值',
            '外資', '投信', '自營商', '融資', '融券', '信用交易'
        ]
        for word in finance_words:
            jieba.add_word(word)  # pyright: ignore[reportUndefinedVariable]
    
    def fit(self, texts: List[str]):
        """擬合 TF-IDF 向量器"""
        
        print(f"🔍 正在擬合 TF-IDF 向量器...")
        
        # 預處理文本
        processed_texts = self._preprocess_texts(texts)
        
        # 創建並擬合向量器
        self.vectorizer = TfidfVectorizer(
            max_features=self.max_features,
            stop_words=None,  # 中文停用詞處理
            ngram_range=(1, 2),  # 1-gram 和 2-gram
            min_df=2,  # 最小文檔頻率
            max_df=0.95  # 最大文檔頻率
        )
        
        self.vectorizer.fit(processed_texts)
        self.feature_names = self.vectorizer.get_feature_names_out()
        self.embedding_dim = len(self.feature_names)
        
        print(f"✅ TF-IDF 向量器擬合完成，特徵維度: {self.embedding_dim}")
    
    def _preprocess_texts(self, texts: List[str]) -> List[str]:
        """預處理文本"""
        processed_texts = []
        
        for text in texts:
            if JIEBA_AVAILABLE:  # pyright: ignore[reportUndefinedVariable]
                # 使用 jieba 分詞
                words = jieba.cut(text)  # pyright: ignore[reportUndefinedVariable]
                processed_text = " ".join(words)
            else:
                # 簡單的字符級處理
                processed_text = " ".join(list(text))
            
            processed_texts.append(processed_text)
        
        return processed_texts
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """使用 TF-IDF 進行嵌入"""
        if not self.vectorizer:
            raise RuntimeError("向量器未擬合，請先調用 fit() 方法")
        
        print(f"🔍 正在將 {len(texts)} 個文本轉換為 TF-IDF 向量...")
        
        # 預處理文本
        processed_texts = self._preprocess_texts(texts)
        
        # 轉換為向量
        embeddings = self.vectorizer.transform(processed_texts).toarray()
        
        print(f"✅ TF-IDF 向量化完成！")
        return embeddings

class EmbeddingManager:
    """嵌入管理器，統一管理文本嵌入功能"""
    
    def __init__(self, embedder_type: str = "sentence_transformer", 
             model_name: str = "intfloat/multilingual-e5-base", 
             chunk_size: int = 500, chunk_overlap: int = 50,#系統主要會用main.py裡面chunk_size和 chunk_overlap的參數設定
             use_normalization: bool = True):  # 新增參數
        """
        初始化嵌入管理器
        
        Args:
            embedder_type: 嵌入器類型，默認使用 sentence_transformer
            model_name: 嵌入模型名稱，默認使用 multilingual-e5-base
            chunk_size: 文本塊大小
            chunk_overlap: 文本塊重疊大小
        """
        self.embedder_type = embedder_type
        self.embedder = None
        self._init_embedder(model_name=model_name, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        
        # 初始化語意標準化
        self.use_normalization = use_normalization
        if use_normalization:
            self.normalizer = SemanticNormalizer()
        else:
            self.normalizer = None


    def _init_embedder(self, **kwargs):
        """初始化嵌入器"""
        if self.embedder_type == "sentence_transformer":
            model_name = kwargs.get('model_name', 'intfloat/multilingual-e5-base')
            self.embedder = SentenceTransformerEmbedder(model_name=model_name)
        elif self.embedder_type == "tfidf":
            self.embedder = TFIDFEmbedder()
        else:
            # 如果傳入的是模型名稱而不是嵌入器類型，自動判斷為 sentence_transformer
            if "/" in self.embedder_type or "multilingual" in self.embedder_type:
                model_name = self.embedder_type
                self.embedder_type = "sentence_transformer"
                self.embedder = SentenceTransformerEmbedder(model_name=model_name)
            else:
                raise ValueError(f"不支持的嵌入器類型: {self.embedder_type}")
        
    
    def embed_chunks(self, chunks: List[Dict[str, Any]]) -> tuple:
        """
        嵌入文本塊
        
        Args:
            chunks: 文本塊列表
            
        Returns:
            tuple: (embeddings, chunk_ids, metadata)
        """
        # 在處理 chunks 之前添加標準化邏輯
        if self.normalizer:
            normalized_chunks = []
            for chunk in chunks:
                normalized_text = self.normalizer.normalize_text(chunk["text"])
                normalized_chunk = dict(chunk)
                normalized_chunk["text"] = normalized_text
                normalized_chunks.append(normalized_chunk)
            chunks = normalized_chunks
        if not chunks:
            return np.array([]), [], []
        
        # 提取文本
        texts = [chunk["text"] for chunk in chunks]
        chunk_ids = [chunk["chunk_id"] for chunk in chunks]
        metadata = [dict(chunk["metadata"], text=chunk["text"]) for chunk in chunks]  # ✅ 包含 text
        
        # 如果是 TF-IDF 且未擬合，先擬合
        if isinstance(self.embedder, TFIDFEmbedder) and not self.embedder.vectorizer:
            print("🔍 首次使用 TF-IDF，正在擬合向量器...")
            self.embedder.fit(texts)
        
        # 進行嵌入
        embeddings = self.embedder.embed_texts(texts)
        
        return embeddings, chunk_ids, metadata
    
    def save_embeddings(self, embeddings: np.ndarray, chunk_ids: List[int], 
                        metadata: List[Dict], output_dir: str):
        """保存嵌入結果"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 保存向量
        vectors_path = output_path / "embeddings.npy"
        np.save(vectors_path, embeddings)
        print(f"✅ 向量已保存到: {vectors_path}")
        
        # 保存元數據
        metadata_path = output_path / "metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        print(f"✅ 元數據已保存到: {metadata_path}")
        
        # 保存塊ID
        chunk_ids_path = output_path / "chunk_ids.json"
        with open(chunk_ids_path, 'w', encoding='utf-8') as f:
            json.dump(chunk_ids, f, ensure_ascii=False, indent=2)
        print(f"✅ 塊ID已保存到: {chunk_ids_path}")
        
        # 保存配置信息
        config = {
            "embedder_type": self.embedder_type,
            "model_name": self.embedder.model_name if hasattr(self.embedder, 'model_name') else "TF-IDF",
            "embedding_dim": self.embedder.get_embedding_dim(),
            "total_chunks": len(chunk_ids)
        }
        
        config_path = output_path / "config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        print(f"✅ 配置信息已保存到: {config_path}")
    
    def embed_single_text(self, text: str) -> np.ndarray:
        """
        嵌入單個文本
        
        Args:
            text: 要嵌入的文本
            
        Returns:
            np.ndarray: 文本向量
        """
        if not self.embedder:
            raise RuntimeError("嵌入器未初始化")
        
        return self.embedder.embed_single_text(text)
    
    def load_embeddings(self, input_dir: str) -> tuple:
        """載入嵌入結果"""
        input_path = Path(input_dir)
        
        # 載入向量
        vectors_path = input_path / "embeddings.npy"
        if not vectors_path.exists():
            raise FileNotFoundError(f"向量文件不存在: {vectors_path}")
        
        embeddings = np.load(vectors_path)
        
        # 載入元數據
        metadata_path = input_path / "metadata.json"
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        
        # 載入塊ID
        chunk_ids_path = input_path / "chunk_ids.json"
        with open(chunk_ids_path, 'r', encoding='utf-8') as f:
            chunk_ids = json.load(f)
        
        print(f"✅ 成功載入嵌入結果：{len(chunk_ids)} 個文本塊，維度: {embeddings.shape[1]}")
        return embeddings, chunk_ids, metadata