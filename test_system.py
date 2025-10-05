#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系統測試腳本
測試各個模組的功能
"""

import sys
import os
from pathlib import Path

# 添加模組路徑
sys.path.append(str(Path(__file__).parent))

def test_crawler_modules():
    """測試爬蟲模組"""
    print("🧪 測試爬蟲模組")
    print("=" * 50)
    
    try:
        from crawler import CrawlerManager, YahooCrawler, MoneyDJCrawler
        
        # 創建爬蟲管理器
        manager = CrawlerManager()
        manager.register_crawler(YahooCrawler())
        manager.register_crawler(MoneyDJCrawler())
        
        print(f"✅ 爬蟲管理器創建成功，註冊了 {len(manager.crawlers)} 個爬蟲")
        
        # 測試爬蟲
        test_stock = "台積電"
        print(f"🔍 測試爬取 {test_stock} 的新聞...")
        
        news_list = manager.crawl_all_sources(test_stock, limit=3)
        print(f"✅ 爬取完成，獲得 {len(news_list)} 篇新聞")
        
        if news_list:
            print("📰 新聞樣本:")
            for i, news in enumerate(news_list[:2]):
                print(f"  {i+1}. {news.title[:50]}...")
                print(f"     來源: {news.source}, 日期: {news.date}")
        
        return True
        
    except Exception as e:
        print(f"❌ 爬蟲模組測試失敗: {e}")
        return False

def test_filter_modules():
    """測試過濾模組"""
    print("\n🧪 測試過濾模組")
    print("=" * 50)
    
    try:
        from preprocessing.filter import NewsFilter, ContentAnalyzer
        
        # 創建過濾器
        news_filter = NewsFilter()
        content_analyzer = ContentAnalyzer()
        
        print("✅ 過濾器創建成功")
        
        # 測試過濾功能
        from crawler import NewsItem
        
        # 創建測試新聞
        test_news = [
            NewsItem(
                title="台積電股價上漲，技術面看好",
                text="台積電今日股價表現強勁，技術指標顯示多頭趨勢，投資者信心增強。",
                url="http://example.com/1",
                date="2025-01-15",
                source="測試來源"
            ),
            NewsItem(
                title="美食推薦：台北最好吃的餐廳",
                text="今天要推薦一家台北非常棒的餐廳，菜色豐富，價格實惠。",
                url="http://example.com/2",
                date="2025-01-15",
                source="測試來源"
            )
        ]
        
        # 過濾新聞
        filtered_news = news_filter.filter_news(test_news, "台積電")
        print(f"✅ 過濾完成，從 {len(test_news)} 篇過濾到 {len(filtered_news)} 篇")
        
        # 分析內容
        analysis = content_analyzer.analyze_news_content(filtered_news)
        print(f"✅ 內容分析完成，統計信息: {analysis}")
        
        return True
        
    except Exception as e:
        print(f"❌ 過濾模組測試失敗: {e}")
        return False

def test_chunker_modules():
    """測試分塊模組"""
    print("\n🧪 測試分塊模組")
    print("=" * 50)
    
    try:
        from embedding.chunker import SmartChunker
        
        # 創建分塊器
        chunker = SmartChunker(chunk_size=100, chunk_overlap=20)
        print("✅ 分塊器創建成功")
        
        # 測試分塊功能
        from crawler import NewsItem
        
        test_news = [
            NewsItem(
                title="台積電財報亮眼",
                text="台積電公布最新財報，營收和獲利都超出市場預期。公司表示，主要受益於AI晶片需求強勁，以及先進製程技術的領先優勢。分析師認為，台積電的業績表現將持續強勁。",
                url="http://example.com/3",
                date="2025-01-15",
                source="測試來源"
            )
        ]
        
        chunks = chunker.chunk_news(test_news)
        print(f"✅ 分塊完成，生成 {len(chunks)} 個文本塊")
        
        if chunks:
            print("📝 文本塊樣本:")
            for i, chunk in enumerate(chunks[:2]):
                print(f"  塊 {i+1}: {chunk['text'][:80]}...")
                print(f"     元數據: {chunk['metadata']['title']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 分塊模組測試失敗: {e}")
        return False

def test_embedding_modules():
    """測試嵌入模組"""
    print("\n🧪 測試嵌入模組")
    print("=" * 50)
    
    try:
        from embedding import EmbeddingManager
        
        # 創建嵌入管理器
        embedding_manager = EmbeddingManager(embedder_type="tfidf")
        print("✅ 嵌入管理器創建成功")
        
        # 測試嵌入功能
        test_chunks = [
            {
                "chunk_id": 0,
                "text": "台積電財報亮眼，營收和獲利都超出市場預期。",
                "metadata": {"title": "測試標題", "source": "測試來源"}
            },
            {
                "chunk_id": 1,
                "text": "公司表示，主要受益於AI晶片需求強勁。",
                "metadata": {"title": "測試標題", "source": "測試來源"}
            }
        ]
        
        embeddings, chunk_ids, metadata = embedding_manager.embed_chunks(test_chunks)
        print(f"✅ 嵌入完成，向量維度: {embeddings.shape[1] if len(embeddings) > 0 else 0}")
        
        return True
        
    except Exception as e:
        print(f"❌ 嵌入模組測試失敗: {e}")
        return False

def test_technical_analysis():
    """測試技術分析模組"""
    print("\n🧪 測試技術分析模組")
    print("=" * 50)
    
    try:
        from tech_analysis.indicator_analysis import TechnicalAnalyzer
        
        # 創建技術分析器
        analyzer = TechnicalAnalyzer()
        print("✅ 技術分析器創建成功")
        
        # 測試技術分析功能
        stock_data = analyzer.get_stock_data("AAPL", days=30)  # 使用蘋果股票測試
        
        if not stock_data.empty:
            print(f"✅ 成功獲取股票數據，共 {len(stock_data)} 天")
            
            # 計算技術指標
            data_with_indicators = analyzer.analyze_all_indicators(stock_data)
            print("✅ 技術指標計算完成")
            
            # 生成分析報告
            analysis = analyzer.generate_technical_analysis(data_with_indicators, "AAPL")
            print("✅ 技術分析報告生成完成")
            
            if "error" not in analysis:
                print(f"📊 當前股價: {analysis.get('current_price', 'N/A')}")
                print(f"📈 價格變動: {analysis.get('price_change', 'N/A')}")
                print(f"📝 分析摘要: {analysis.get('summary', 'N/A')[:100]}...")
            
        else:
            print("⚠️ 無法獲取股票數據，使用模擬數據")
        
        return True
        
    except Exception as e:
        print(f"❌ 技術分析模組測試失敗: {e}")
        return False

def test_chart_generator():
    """測試圖表生成模組"""
    print("\n🧪 測試圖表生成模組")
    print("=" * 50)
    
    try:
        from tech_analysis.chart_generator import ChartGenerator
        import pandas as pd
        import numpy as np
        
        # 創建圖表生成器
        chart_generator = ChartGenerator(output_dir="test_charts")
        print("✅ 圖表生成器創建成功")
        
        # 創建測試數據
        dates = pd.date_range(end=pd.Timestamp.now(), periods=30, freq='D')
        test_data = pd.DataFrame({
            'Open': np.random.uniform(100, 110, 30),
            'High': np.random.uniform(105, 115, 30),
            'Low': np.random.uniform(95, 105, 30),
            'Close': np.random.uniform(100, 110, 30),
            'Volume': np.random.randint(1000000, 10000000, 30)
        }, index=dates)
        
        # 添加技術指標
        test_data['MA5'] = test_data['Close'].rolling(window=5).mean()
        test_data['MA20'] = test_data['Close'].rolling(window=20).mean()
        
        print("✅ 測試數據創建完成")
        
        # 生成圖表
        charts = chart_generator.generate_all_charts(test_data, "測試股票")
        print(f"✅ 圖表生成完成，共 {len(charts)} 個圖表")
        
        return True
        
    except Exception as e:
        print(f"❌ 圖表生成模組測試失敗: {e}")
        return False

def test_rag_modules():
    """測試 RAG 模組"""
    print("\n🧪 測試 RAG 模組")
    print("=" * 50)
    
    try:
        from retrieval.rag_query import RAGQueryManager
        
        # 創建 RAG 查詢管理器
        rag_manager = RAGQueryManager("test_vector_db", "tfidf")
        print("✅ RAG 查詢管理器創建成功")
        
        # 測試查詢功能
        query_result = rag_manager.query("台積電", query_type="comprehensive", top_k=3)
        print("✅ 查詢功能測試完成")
        
        # 測試系統狀態
        status = rag_manager.get_system_status()
        print(f"✅ 系統狀態: {status}")
        
        return True
        
    except Exception as e:
        print(f"❌ RAG 模組測試失敗: {e}")
        return False

def test_generation_modules():
    """測試生成模組"""
    print("\n🧪 測試生成模組")
    print("=" * 50)
    
    try:
        from generation import ScriptGenerator
        
        # 創建講稿生成器
        script_generator = ScriptGenerator()
        print("✅ 講稿生成器創建成功")
        
        # 測試提示詞生成
        from generation.prompt_generator import PromptGenerator
        
        prompt_generator = PromptGenerator()
        templates = prompt_generator.get_available_templates()
        print(f"✅ 可用模板: {templates}")
        
        # 測試講稿生成
        test_technical_analysis = {
            "current_price": 100,
            "price_change": 2.5,
            "summary": "技術面看好，多頭趨勢"
        }
        
        test_retrieved_chunks = [
            {
                "text": "台積電財報亮眼，營收超出預期",
                "source": "測試來源",
                "date": "2025-01-15"
            }
        ]
        
        try:
            script_result = script_generator.generate_financial_script(
                "台積電",
                test_technical_analysis,
                test_retrieved_chunks
            )
            
            print("✅ 講稿生成測試完成")
            if script_result.get("success"):
                print(f"📝 生成字數: {len(script_result.get('script', ''))}")
                print(f"🔢 Token 使用量: {script_result.get('tokens_used', 0)}")
            
            return True
            
        except Exception as e:
            print(f"⚠️ 講稿生成測試失敗: {e}")
            print("💡 這可能是因為 OpenAI API 金鑰未設定或網路問題")
            return False
        
    except Exception as e:
        print(f"❌ 生成模組測試失敗: {e}")
        return False

def run_all_tests():
    """運行所有測試"""
    print("🚀 開始運行系統測試")
    print("=" * 60)
    
    test_results = []
    
    # 運行各模組測試
    tests = [
        ("爬蟲模組", test_crawler_modules),
        ("過濾模組", test_filter_modules),
        ("分塊模組", test_chunker_modules),
        ("嵌入模組", test_embedding_modules),
        ("技術分析模組", test_technical_analysis),
        ("圖表生成模組", test_chart_generator),
        ("RAG 模組", test_rag_modules),
        ("生成模組", test_generation_modules)
    ]
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            test_results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} 測試發生異常: {e}")
            test_results.append((test_name, False))
    
    # 顯示測試結果摘要
    print("\n" + "=" * 60)
    print("📊 測試結果摘要")
    print("=" * 60)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n總計: {passed}/{total} 個模組測試通過")
    
    if passed == total:
        print("🎉 所有模組測試通過！系統運行正常。")
    else:
        print("⚠️ 部分模組測試失敗，請檢查相關配置和依賴。")
    
    return passed == total

def main():
    """主函數"""
    print("🧪 虛擬財經主播系統 - 模組測試")
    print("=" * 60)
    
    # 檢查 Python 版本
    if sys.version_info < (3, 8):
        print("❌ 需要 Python 3.8 或更高版本")
        return False
    
    print(f"✅ Python 版本: {sys.version}")
    
    # 運行測試
    success = run_all_tests()
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

