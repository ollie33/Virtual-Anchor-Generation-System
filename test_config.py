#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試配置模組
控制測試時要執行哪些步驟，避免浪費 API token
"""

# 測試步驟控制
TEST_STEPS = {
    # 步驟 1: 爬取新聞
    "crawl_news": True,
    
    # 步驟 2: 過濾新聞
    "filter_news": True,
    
    # 步驟 3: 分析新聞內容
    "analyze_content": True,
    
    # 步驟 4: 文本分塊
    "text_chunking": True,
    
    # 步驟 5: 文本嵌入
    "text_embedding": True,
    
    # 步驟 6: 構建向量資料庫
    "build_vector_db": True,
    
    # 步驟 7: 技術分析
    "technical_analysis": True,
    
    # 步驟 8: RAG 檢索
    "rag_retrieval": True,
    
    # 步驟 9: 生成講稿 (會消耗 API token)
    "generate_script": False,  # 預設關閉，避免浪費 token
    
    # 步驟 10: 保存結果
    "save_results": True,
}

# 測試模式
TEST_MODE = {
    # 完整測試模式 (所有步驟)
    "full": {
        "crawl_news": True,
        "filter_news": True,
        "analyze_content": True,
        "text_chunking": True,
        "text_embedding": True,
        "build_vector_db": True,
        "technical_analysis": True,
        "rag_retrieval": True,
        "generate_script": True,
        "save_results": True,
    },
    
    # 爬蟲測試模式 (只測試爬蟲和過濾)
    "crawler_only": {
        "crawl_news": True,
        "filter_news": True,
        "analyze_content": False,
        "text_chunking": False,
        "text_embedding": False,
        "build_vector_db": False,
        "technical_analysis": False,
        "rag_retrieval": False,
        "generate_script": False,
        "save_results": False,
    },
    
    # 嵌入測試模式 (測試到向量資料庫)
    "embedding_only": {
        "crawl_news": True,
        "filter_news": True,
        "analyze_content": True,
        "text_chunking": True,
        "text_embedding": True,
        "build_vector_db": True,
        "technical_analysis": False,
        "rag_retrieval": False,
        "generate_script": False,
        "save_results": False,
    },
    
    # 技術分析測試模式 (測試到圖表生成)
    "technical_only": {
        "crawl_news": True,
        "filter_news": True,
        "analyze_content": True,
        "text_chunking": True,
        "text_embedding": True,
        "build_vector_db": True,
        "technical_analysis": True,
        "rag_retrieval": False,
        "generate_script": False,
        "save_results": False,
    },
    
    # 無 API 測試模式 (不消耗 token)
    "no_api": {
        "crawl_news": True,
        "filter_news": True,
        "analyze_content": True,
        "text_chunking": True,
        "text_embedding": True,
        "build_vector_db": True,
        "technical_analysis": True,
        "rag_retrieval": True,
        "generate_script": False,  # 關閉講稿生成
        "save_results": True,
    }
}

def get_test_config(mode="no_api"):
    """
    獲取測試配置
    
    Args:
        mode: 測試模式名稱
        
    Returns:
        dict: 測試步驟配置
    """
    if mode in TEST_MODE:
        return TEST_MODE[mode]
    else:
        print(f"⚠️ 未知的測試模式: {mode}")
        print(f"可用的模式: {list(TEST_MODE.keys())}")
        return TEST_MODE["no_api"]  # 預設使用無 API 模式

def print_test_config(config):
    """
    打印測試配置
    
    Args:
        config: 測試配置字典
    """
    print("🔧 當前測試配置:")
    print("=" * 50)
    
    step_names = {
        "crawl_news": "1. 爬取新聞",
        "filter_news": "2. 過濾新聞", 
        "analyze_content": "3. 分析新聞內容",
        "text_chunking": "4. 文本分塊",
        "text_embedding": "5. 文本嵌入",
        "build_vector_db": "6. 構建向量資料庫",
        "technical_analysis": "7. 技術分析",
        "rag_retrieval": "8. RAG 檢索",
        "generate_script": "9. 生成講稿 (會消耗 API token)",
        "save_results": "10. 保存結果"
    }
    
    for step, enabled in config.items():
        status = "✅ 執行" if enabled else "❌ 跳過"
        print(f"{step_names[step]}: {status}")
    
    print("=" * 50)
    
    if not config.get("generate_script", False):
        print("💡 講稿生成已關閉，不會消耗 API token")
    else:
        print("⚠️ 講稿生成已開啟，會消耗 API token")

if __name__ == "__main__":
    # 測試配置
    print("🎯 測試配置模組")
    print()
    
    # 顯示預設配置
    default_config = get_test_config()
    print_test_config(default_config)
    
    print()
    print("可用的測試模式:")
    for mode in TEST_MODE.keys():
        print(f"  - {mode}")
