#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速模型切換腳本
"""

import os
import sys
from pathlib import Path

# 添加模組路徑
sys.path.append(str(Path(__file__).parent))

from main import VirtualAnchorSystem

def main():
    """主函數"""
    print("🔄 GPT 模型切換工具")
    print("=" * 40)
    
    # 檢查 API 金鑰
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ 未檢測到 OpenAI API 金鑰")
        return
    
    # 顯示可用模型
    models = {
        "1": ("gpt-4o", "最新模型，效果最好，成本最高"),
        "2": ("gpt-4o-mini", "較新模型，效果好，成本中等"),
        "3": ("gpt-3.5-turbo", "較舊模型，效果一般，成本最低"),
        "4": ("gpt-4-turbo", "GPT-4 Turbo 模型"),
        "5": ("gpt-4", "標準 GPT-4 模型")
    }
    
    print("可用的 GPT 模型:")
    for key, (model, desc) in models.items():
        print(f"{key}. {model} - {desc}")
    
    choice = input("\n請選擇模型 (1-5): ").strip()
    
    if choice not in models:
        print("❌ 無效選擇")
        return
    
    selected_model, description = models[choice]
    
    print(f"\n✅ 已選擇模型: {selected_model}")
    print(f"📝 描述: {description}")
    
    # 獲取股票信息
    stock_name = input("\n請輸入股票名稱 (例如: 台積電): ").strip()
    if not stock_name:
        print("❌ 股票名稱不能為空")
        return
    
    stock_symbol = input("請輸入股票代號 (例如: 2330.TW，可選): ").strip()
    if not stock_symbol:
        stock_symbol = None
    
    # 創建使用指定模型的系統
    config = {
        "gpt_model": selected_model,
        "news_limit": 5  # 減少新聞數量以節省 token
    }
    
    print(f"\n🚀 開始使用 {selected_model} 分析 {stock_name}...")
    
    try:
        system = VirtualAnchorSystem(config)
        result = system.run_full_pipeline(stock_name, stock_symbol)
        
        # 顯示結果摘要
        print("\n" + "=" * 60)
        print("📊 處理結果摘要")
        print("=" * 60)
        print(f"股票名稱: {result['stock_name']}")
        print(f"處理狀態: {result['status']}")
        print(f"使用模型: {selected_model}")
        print(f"新聞數量: {result.get('news_count', 0)}")
        print(f"過濾後新聞: {result.get('filtered_news_count', 0)}")
        print(f"文本塊數量: {result.get('chunk_count', 0)}")
        
        if result['status'] == 'completed':
            script_result = result.get('script_result', {})
            if script_result.get('success'):
                print(f"講稿生成: 成功")
                print(f"字數: {len(script_result.get('script', ''))}")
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
        
    except Exception as e:
        print(f"❌ 執行失敗: {e}")

if __name__ == "__main__":
    main()


