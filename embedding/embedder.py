#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文本嵌入模組
將文本轉換成向量表示
"""

import numpy as np
from typing import List, Dict, Any, Optional
import json
import os
from pathlib import Path

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("⚠️ sentence-transformers 未安裝，將使用簡單的 TF-IDF 向量化")

try:
    import jieba
    import jieba.analyse
    JIEBA_AVAILABLE = True
except ImportError:
    JIEBA_AVAILABLE = False
    print("⚠️ jieba 未安裝，將使用簡單的字符級向量化")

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
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        super().__init__(model_name)
        
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError("sentence-transformers 未安裝，請先安裝：pip install sentence-transformers")
        
        print(f"🔍 正在載入 Sentence Transformer 模型: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        print(f"✅ 模型載入完成，嵌入維度: {self.embedding_dim}")
    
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
        
        if JIEBA_AVAILABLE:
            self._init_jieba()
    
    def _init_jieba(self):
        """初始化 jieba"""
        jieba.initialize()
        # 添加金融相關詞彙
        finance_words = [
            '股價', '股票', '投資', '財經', '股市', '證券', '基金', '理財',
            '營收', '獲利', '虧損', '股利', '股息', '配息', '除權', '除息',
            '漲停', '跌停', '開盤', '收盤', '成交量', '成交額', '市值',
            '外資', '投信', '自營商', '融資', '融券', '信用交易'
        ]
        for word in finance_words:
            jieba.add_word(word)
    
    def fit(self, texts: List[str]):
        """擬合 TF-IDF 向量器"""
        from sklearn.feature_extraction.text import TfidfVectorizer
        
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
            if JIEBA_AVAILABLE:
                # 使用 jieba 分詞
                words = jieba.cut(text)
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
    """嵌入管理器"""
    
    def __init__(self, embedder_type: str = "sentence_transformer", **kwargs):
        """
        初始化嵌入管理器
        
        Args:
            embedder_type: 嵌入器類型 ("sentence_transformer" 或 "tfidf")
            **kwargs: 其他參數
        """
        self.embedder_type = embedder_type
        self.embedder = None
        self._init_embedder(**kwargs)
    
    def _init_embedder(self, **kwargs):
        """初始化嵌入器"""
        if self.embedder_type == "sentence_transformer":
            try:
                self.embedder = SentenceTransformerEmbedder(**kwargs)
            except ImportError:
                print("⚠️ 無法使用 Sentence Transformer，回退到 TF-IDF")
                self.embedder_type = "tfidf"
                self.embedder = TFIDFEmbedder(**kwargs)
        elif self.embedder_type == "tfidf":
            self.embedder = TFIDFEmbedder(**kwargs)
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
        if not chunks:
            return np.array([]), [], []
        
        # 提取文本
        texts = [chunk["text"] for chunk in chunks]
        chunk_ids = [chunk["chunk_id"] for chunk in chunks]
        metadata = [chunk["metadata"] for chunk in chunks]
        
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