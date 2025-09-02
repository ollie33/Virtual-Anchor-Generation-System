#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
導入測試腳本
測試各個模組的導入是否正常
"""

import sys
from pathlib import Path

# 添加模組路徑
sys.path.append(str(Path(__file__).parent))

def test_crawler_import():
    """測試爬蟲模組導入"""
    print("🧪 測試爬蟲模組導入...")
    
    try:
        from crawler import CrawlerManager
        print("✅ CrawlerManager 導入成功")
        
        from crawler.yahoo_crawler import YahooCrawler
        print("✅ YahooCrawler 導入成功")
        
        from crawler.moneydj_crawler import MoneyDJCrawler
        print("✅ MoneyDJCrawler 導入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 爬蟲模組導入失敗: {e}")
        return False

def test_preprocessing_import():
    """測試預處理模組導入"""
    print("\n🧪 測試預處理模組導入...")
    
    try:
        from preprocessing.filter import NewsFilter, ContentAnalyzer
        print("✅ 預處理模組導入成功")
        return True
        
    except Exception as e:
        print(f"❌ 預處理模組導入失敗: {e}")
        return False

def test_embedding_import():
    """測試嵌入模組導入"""
    print("\n🧪 測試嵌入模組導入...")
    
    try:
        from embedding.chunker import SmartChunker
        print("✅ 分塊器導入成功")
        
        from embedding import EmbeddingManager
        print("✅ 嵌入管理器導入成功")
        
        from embedding.faiss_helper import VectorDatabase
        print("✅ 向量資料庫導入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 嵌入模組導入失敗: {e}")
        return False

def test_tech_analysis_import():
    """測試技術分析模組導入"""
    print("\n🧪 測試技術分析模組導入...")
    
    try:
        from tech_analysis.indicator_analysis import TechnicalAnalyzer
        print("✅ 技術分析器導入成功")
        
        from tech_analysis.chart_generator import ChartGenerator
        print("✅ 圖表生成器導入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 技術分析模組導入失敗: {e}")
        return False

def test_retrieval_import():
    """測試檢索模組導入"""
    print("\n🧪 測試檢索模組導入...")
    
    try:
        from retrieval.rag_query import RAGQueryManager
        print("✅ RAG 查詢管理器導入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 檢索模組導入失敗: {e}")
        return False

def test_generation_import():
    """測試生成模組導入"""
    print("\n🧪 測試生成模組導入...")
    
    try:
        from generation import ScriptGenerator
        print("✅ 講稿生成器導入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 生成模組導入失敗: {e}")
        return False

def main():
    """主函數"""
    print("🧪 開始測試模組導入...")
    print("=" * 50)
    
    tests = [
        ("爬蟲模組", test_crawler_import),
        ("預處理模組", test_preprocessing_import),
        ("嵌入模組", test_embedding_import),
        ("技術分析模組", test_tech_analysis_import),
        ("檢索模組", test_retrieval_import),
        ("生成模組", test_generation_import)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} 測試發生異常: {e}")
            results.append((test_name, False))
    
    # 顯示結果
    print("\n" + "=" * 50)
    print("📊 導入測試結果")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n總計: {passed}/{total} 個模組導入成功")
    
    if passed == total:
        print("🎉 所有模組導入成功！系統可以正常運行。")
        return True
    else:
        print("⚠️ 部分模組導入失敗，請檢查相關配置。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

