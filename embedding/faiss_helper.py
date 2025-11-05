#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FAISS 向量資料庫模組
建立可語意檢索的向量索引
"""

import numpy as np
import json
import os
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import time

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    print("⚠️ FAISS 未安裝，將使用簡單的向量相似度計算")

class FAISSIndex:
    """FAISS 向量索引管理器"""
    
    def __init__(self, dimension: int = 768, index_type: str = "IVF"):
        """
        初始化 FAISS 索引
        
        Args:
            dimension: 向量維度，默認 768 (multilingual-e5-base)
            index_type: 索引類型 ("IVF" 或 "Flat")
        """
        if not FAISS_AVAILABLE:
            raise ImportError("FAISS 未安裝，請先安裝：pip install faiss-cpu 或 pip install faiss-gpu")
        
        self.dimension = dimension
        self.index_type = index_type
        self.index = None
        self.metadata = []
        self.chunk_ids = []
        
        self._create_index()
    
    def _create_index(self):
        """創建 FAISS 索引"""
        print(f"🔍 正在創建 {self.index_type} 類型的 FAISS 索引，維度: {self.dimension}")
        
        if self.index_type == "IVF":
            # IVF (Inverted File Index) - 適合大規模數據
            nlist = min(100, max(1, self.dimension // 10))  # 聚類數量
            # 暫時創建 IVF 索引，在 add_vectors 時會根據實際向量數量決定是否切換
            quantizer = faiss.IndexFlatIP(self.dimension)
            self.index = faiss.IndexIVFFlat(quantizer, self.dimension, nlist, faiss.METRIC_INNER_PRODUCT)
            
        elif self.index_type == "HNSW":
            # HNSW (Hierarchical Navigable Small World) - 高精度，適合小到中等規模
            self.index = faiss.IndexHNSWFlat(self.dimension, 32)  # 32 是每個節點的鄰居數
            self.index.hnsw.efConstruction = 200  # 構建時的搜索深度
            self.index.hnsw.efSearch = 100  # 搜索時的深度
            
        elif self.index_type == "Flat":
            # Flat - 暴力搜索，最準確但最慢
            self.index = faiss.IndexFlatIP(self.dimension)
            
        else:
            raise ValueError(f"不支持的索引類型: {self.index_type}")
        
        print(f"✅ {self.index_type} 索引創建完成")
    
    def add_vectors(self, vectors: np.ndarray, metadata: List[Dict], chunk_ids: List[int]):
        """
        添加向量到索引
        
        Args:
            vectors: 向量矩陣
            metadata: 元數據列表
            chunk_ids: 塊ID列表
        """
        if not self.index:
            raise RuntimeError("索引未初始化")
        
        print(f"🔍 正在添加 {len(vectors)} 個向量到索引...")
        
        # 檢查向量維度
        if vectors.shape[1] != self.dimension:
            raise ValueError(f"向量維度不匹配：期望 {self.dimension}，實際 {vectors.shape[1]}")
        
        # 設置預期向量數量，用於索引類型選擇
        self.expected_vectors = len(vectors)
        
        # 正規化向量（對於內積相似度）
        if self.index_type in ["IVF", "Flat"]:
            vectors = self._normalize_vectors(vectors)
        
        # 添加向量到索引
        if self.index_type == "IVF":
            # 檢查向量數量是否足夠訓練 IVF 索引
            nlist = self.index.nlist  # 獲取聚類數量
            if len(vectors) < nlist * 39:
                print(f"⚠️ 向量數量 ({len(vectors)}) 少於聚類數量 ({nlist})，切換到 Flat 索引")
                # 重新創建 Flat 索引
                self.index_type = "Flat"
                self.index = faiss.IndexFlatIP(self.dimension)
                self.index.add(vectors)
            else:
                if not self.index.is_trained:
                    print("🔍 正在訓練 IVF 索引...")
                    self.index.train(vectors)
                self.index.add(vectors)
        else:
            self.index.add(vectors)
        
        # 保存元數據和塊ID
        self.metadata.extend(metadata)
        self.chunk_ids.extend(chunk_ids)
        
        print(f"✅ 成功添加 {len(vectors)} 個向量到索引")
        print(f"📊 索引統計：總向量數: {self.index.ntotal}")
    
    def _normalize_vectors(self, vectors: np.ndarray) -> np.ndarray:
        """正規化向量"""
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1, norms)  # 避免除零
        return vectors / norms
    
    def search(self, query_vector: np.ndarray, top_k: int = 5) -> Tuple[np.ndarray, np.ndarray, List[Dict]]:
        """
        搜索最相似的向量
        
        Args:
            query_vector: 查詢向量
            top_k: 返回前k個結果
            
        Returns:
            Tuple: (distances, indices, results)
                - distances: 相似度分數
                - indices: 索引位置
                - results: 結果列表，包含文本和元數據
        """
        if not self.index:
            raise RuntimeError("索引未初始化")
        
        # 正規化查詢向量
        if self.index_type in ["IVF", "Flat"]:
            query_vector = self._normalize_vectors(query_vector.reshape(1, -1))
        
        # 執行搜索
        start_time = time.time()
        distances, indices = self.index.search(query_vector, min(top_k, self.index.ntotal))
        search_time = time.time() - start_time
        
        print(f"🔍 搜索完成，耗時: {search_time:.3f}秒")
        
        # 構建結果
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            if idx != -1:  # FAISS 返回 -1 表示無效結果
                result = {
                    "rank": i + 1,
                    "similarity_score": float(distance),
                    "chunk_id": self.chunk_ids[idx],
                    "text": self.metadata[idx].get("text", ""),
                    "metadata": self.metadata[idx]
                }
                results.append(result)
        
        return distances[0], indices, results
    
    def save_index(self, output_dir: str):
        """保存索引和相關數據"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 保存 FAISS 索引
        index_path = output_path / "faiss_index.bin"
        faiss.write_index(self.index, str(index_path))
        print(f"✅ FAISS 索引已保存到: {index_path}")
        
        # 保存元數據
        metadata_path = output_path / "metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)
        print(f"✅ 元數據已保存到: {metadata_path}")
        
        # 保存塊ID
        chunk_ids_path = output_path / "chunk_ids.json"
        with open(chunk_ids_path, 'w', encoding='utf-8') as f:
            json.dump(self.chunk_ids, f, ensure_ascii=False, indent=2)
        print(f"✅ 塊ID已保存到: {chunk_ids_path}")
        
        # 保存索引配置
        config = {
            "index_type": self.index_type,
            "dimension": self.dimension,
            "total_vectors": self.index.ntotal,
            "is_trained": self.index.is_trained if hasattr(self.index, 'is_trained') else True
        }
        
        config_path = output_path / "index_config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        print(f"✅ 索引配置已保存到: {config_path}")
    
    def load_index(self, input_dir: str):
        """載入索引和相關數據"""
        input_path = Path(input_dir)
        
        # 載入 FAISS 索引
        index_path = input_path / "faiss_index.bin"
        if not index_path.exists():
            raise FileNotFoundError(f"索引文件不存在: {index_path}")
        
        self.index = faiss.read_index(str(index_path))
        print(f"✅ FAISS 索引已載入，包含 {self.index.ntotal} 個向量")
        
        # 載入元數據
        metadata_path = input_path / "metadata.json"
        with open(metadata_path, 'r', encoding='utf-8') as f:
            self.metadata = json.load(f)
        
        # 載入塊ID
        chunk_ids_path = input_path / "chunk_ids.json"
        with open(chunk_ids_path, 'r', encoding='utf-8') as f:
            self.chunk_ids = json.load(f)
        
        print(f"✅ 成功載入索引數據：{len(self.chunk_ids)} 個文本塊")
    
    def get_index_stats(self) -> Dict[str, Any]:
        """獲取索引統計信息"""
        if not self.index:
            return {}
        
        stats = {
            "index_type": self.index_type,
            "dimension": self.dimension,
            "total_vectors": self.index.ntotal,
            "is_trained": self.index.is_trained if hasattr(self.index, 'is_trained') else True
        }
        
        # 添加特定索引類型的統計
        if self.index_type == "IVF":
            stats["nlist"] = self.index.nlist
            stats["nprobe"] = self.index.nprobe if hasattr(self.index, 'nprobe') else 1
        
        elif self.index_type == "HNSW":
            stats["max_level"] = self.index.hnsw.max_level
            stats["ef_construction"] = self.index.hnsw.efConstruction
            stats["ef_search"] = self.index.hnsw.efSearch
        
        return stats

class SimpleVectorIndex:
    """簡單的向量索引（當 FAISS 不可用時）"""
    
    def __init__(self, dimension: int):
        self.dimension = dimension
        self.vectors = []
        self.metadata = []
        self.chunk_ids = []
    
    def add_vectors(self, vectors: np.ndarray, metadata: List[Dict], chunk_ids: List[int]):
        """添加向量"""
        self.vectors.extend(vectors)
        self.metadata.extend(metadata)
        self.chunk_ids.extend(chunk_ids)
        print(f"✅ 簡單索引：已添加 {len(vectors)} 個向量")
    
    def search(self, query_vector: np.ndarray, top_k: int = 5) -> Tuple[np.ndarray, np.ndarray, List[Dict]]:
        """簡單的向量相似度搜索"""
        if not self.vectors:
            return np.array([]), np.array([]), []
        
        # 計算餘弦相似度
        similarities = []
        for vector in self.vectors:
            similarity = np.dot(query_vector, vector) / (np.linalg.norm(query_vector) * np.linalg.norm(vector))
            similarities.append(similarity)
        
        # 排序並獲取前k個
        similarities = np.array(similarities)
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # 構建結果
        results = []
        for i, idx in enumerate(top_indices):
            result = {
                "rank": i + 1,
                "similarity_score": float(similarities[idx]),
                "chunk_id": self.chunk_ids[idx],
                "text": self.metadata[idx].get("text", ""),
                "metadata": self.metadata[idx]
            }
            results.append(result)
        
        return similarities[top_indices], top_indices, results
    
    def save_index(self, output_dir: str):
        """保存索引"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 保存向量
        vectors_path = output_path / "vectors.npy"
        np.save(vectors_path, np.array(self.vectors))
        
        # 保存其他數據
        metadata_path = output_path / "metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)
        
        chunk_ids_path = output_path / "chunk_ids.json"
        with open(chunk_ids_path, 'w', encoding='utf-8') as f:
            json.dump(self.chunk_ids, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 簡單索引已保存到: {output_path}")
    
    def load_index(self, input_dir: str):
        """載入索引"""
        input_path = Path(input_dir)
        
        vectors_path = input_path / "vectors.npy"
        self.vectors = list(np.load(vectors_path))
        
        metadata_path = input_path / "metadata.json"
        with open(metadata_path, 'r', encoding='utf-8') as f:
            self.metadata = json.load(f)
        
        chunk_ids_path = input_path / "chunk_ids.json"
        with open(chunk_ids_path, 'r', encoding='utf-8') as f:
            self.chunk_ids = json.load(f)
        
        print(f"✅ 簡單索引已載入：{len(self.vectors)} 個向量")

class VectorDatabase:
    """向量資料庫管理器"""
    
    def __init__(self, dimension: int, index_type: str = "IVF"):
        """
        初始化向量資料庫
        
        Args:
            dimension: 向量維度
            index_type: 索引類型
        """
        self.dimension = dimension
        self.index_type = index_type
        
        # 根據可用性選擇索引類型
        if FAISS_AVAILABLE:
            try:
                self.index = FAISSIndex(dimension, index_type)
                print(f"✅ 使用 FAISS {index_type} 索引")
            except Exception as e:
                print(f"⚠️ FAISS 索引創建失敗: {e}，回退到簡單索引")
                self.index = SimpleVectorIndex(dimension)
        else:
            print("⚠️ FAISS 不可用，使用簡單向量索引")
            self.index = SimpleVectorIndex(dimension)
    
    def build_index(self, vectors: np.ndarray, metadata: List[Dict], chunk_ids: List[int]):
        """構建向量索引"""
        self.index.add_vectors(vectors, metadata, chunk_ids)
    
    def search(self, query_vector: np.ndarray, top_k: int = 5) -> List[Dict]:
        """搜索相似向量"""
        _, _, results = self.index.search(query_vector, top_k)
        return results
    
    def save_database(self, output_dir: str):
        """保存向量資料庫"""
        self.index.save_index(output_dir)
    
    def load_database(self, input_dir: str):
        """載入向量資料庫"""
        self.index.load_index(input_dir)
    
    def get_stats(self) -> Dict[str, Any]:
        """獲取資料庫統計信息"""
        if hasattr(self.index, 'get_index_stats'):
            return self.index.get_index_stats()
        else:
            return {
                "index_type": "simple",
                "dimension": self.dimension,
                "total_vectors": len(self.index.vectors) if hasattr(self.index, 'vectors') else 0
            }