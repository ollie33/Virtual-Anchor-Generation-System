#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試 GPT-4o 模型
直接指定股票資訊進行測試
"""

import os
import sys
from pathlib import Path

# 添加模組路徑
sys.path.append(str(Path(__file__).parent))

from main import VirtualAnchorSystem

def test_gpt4o():
    """測試 GPT-4o 模型"""
    print("🎯 測試 GPT-4o 模型")
    print("=" * 50)
    
    # 初始化系統
    print("🔧 正在初始化系統...")
    try:
        system = VirtualAnchorSystem()
        print("✅ 系統初始化完成！")
    except Exception as e:
        print(f"❌ 系統初始化失敗: {e}")
        return
    
    # 測試股票資訊
    stock_name = "台積電"
    stock_code = "2330.TW"
    
    print(f"\n🎬 開始分析 {stock_name} ({stock_code})...")
    print("選擇模式: 1. 只做分析")
    
    try:
        # 只做分析
        print("\n🚀 開始執行分析流程...")
        result = system.run_full_pipeline(stock_name, stock_code)
        
        # 顯示結果
        print("\n" + "=" * 60)
        print("📊 處理結果摘要")
        print("=" * 60)
        print(f"股票名稱: {result.get('stock_name', 'N/A')}")
        print(f"處理狀態: {result.get('status', 'N/A')}")
        
        if result.get("status") == "completed":
            print("\n🎉 處理完成！")
            
            # 顯示新聞統計
            print(f"新聞數量: {result.get('news_count', 0)}")
            print(f"過濾後新聞: {result.get('filtered_news_count', 0)}")
            print(f"文本塊數量: {result.get('chunk_count', 0)}")
            
            # 顯示講稿資訊
            script_result = result.get('script_result', {})
            if script_result.get('success'):
                print(f"講稿生成: 成功")
                print(f"使用模型: {script_result.get('model', 'unknown')}")
                print(f"字數: {len(script_result.get('script', ''))}")
                
                # Token 使用量移到最後
                print(f"Token 使用量: {script_result.get('tokens_used', 0)}")
                
                # 顯示講稿預覽
                script = script_result.get('script', '')
                if script:
                    print("\n📝 講稿預覽:")
                    print("-" * 40)
                    print(script[:300] + "..." if len(script) > 300 else script)
                    print("-" * 40)
            else:
                print(f"講稿生成: 失敗 - {script_result.get('error', '未知錯誤')}")
        else:
            print(f"❌ 處理失敗: {result.get('error', '未知錯誤')}")
            
    except Exception as e:
        print(f"\n❌ 執行過程中發生錯誤: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_gpt4o()

