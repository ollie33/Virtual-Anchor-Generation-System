#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全自動虛擬財經主播系統
主程序入口
"""

import os
from datetime import datetime
from system import VirtualAnchorSystem


def main():
    """主函數"""
    print("🎯 全自動虛擬財經主播系統")
    print("=" * 60)
    
    # 檢查 API 金鑰
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print("✅ 檢測到 OpenAI API 金鑰")
    else:
        print("❌ 未檢測到 OpenAI API 金鑰")
        print("💡 請設置環境變數 OPENAI_API_KEY 或創建 .env 文件")
        print("❌ 系統無法運行，請先配置 API 金鑰")
        return
    
    # 創建系統實例
    system = VirtualAnchorSystem()
    
    # 獲取用戶輸入
    stock_name = input("請輸入股票名稱 (例如: 台積電): ").strip()
    if not stock_name:
        print("❌ 股票名稱不能為空")
        return
    
    stock_symbol = input("請輸入股票代號 (例如: 2330.TW，可選): ").strip()
    if not stock_symbol:
        stock_symbol = None
        print("⚠️ 未提供股票代號，將無法進行技術分析")
    
    # 詢問時間區間
    use_date_range = input("是否要指定時間區間？(y/n，預設 n): ").strip().lower()
    start_date = None
    end_date = None
    
    if use_date_range == 'y':
        start_date = input("請輸入開始日期 (YYYY-MM-DD 格式，可選): ").strip()
        if not start_date:
            start_date = None
        
        end_date = input("請輸入結束日期 (YYYY-MM-DD 格式，可選): ").strip()
        if not end_date:
            end_date = None
        
        # 驗證日期格式
        if start_date:
            try:
                datetime.strptime(start_date, "%Y-%m-%d")
            except ValueError:
                print("❌ 開始日期格式錯誤，使用預設值")
                start_date = None
        
        if end_date:
            try:
                datetime.strptime(end_date, "%Y-%m-%d")
            except ValueError:
                print("❌ 結束日期格式錯誤，使用預設值")
                end_date = None
    
        result = system.run_unity_pipeline(stock_name, stock_symbol)
    
    # 顯示結果摘要
    print("\n" + "=" * 60)
    print("📊 處理結果摘要")
    print("=" * 60)
    print(f"股票名稱: {result['stock_name']}")
    print(f"處理狀態: {result['status']}")
    print(f"新聞數量: {result.get('news_count', 0)}")
    print(f"過濾後新聞: {result.get('filtered_news_count', 0)}")
    print(f"文本塊數量: {result.get('chunk_count', 0)}")
    
    if result['status'] == 'completed':
        print(f"嵌入維度: {result.get('embedding_dim', 0)}")
        print(f"圖表數量: {len(result.get('charts', {}))}")
        
        script_result = result.get('script_result', {})
        if script_result.get('success'):
            print(f"講稿生成: 成功")
            print(f"使用模型: {script_result.get('model', 'unknown')}")
            print(f"字數: {len(script_result.get('script', ''))}")
        else:
            print(f"講稿生成: 失敗 - {script_result.get('error', '未知錯誤')}")
        
        # Token 使用量移到最後
        if script_result.get('success'):
            print(f"Token 使用量: {script_result.get('tokens_used', 0)}")
    
    elif result['status'] == 'failed':
        print(f"錯誤信息: {result.get('error', '未知錯誤')}")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
