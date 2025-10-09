#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速互動式測試腳本
讓使用者輸入股票名稱和代碼，生成完整的播報影片
"""

import os
import sys
from pathlib import Path

# 添加模組路徑
sys.path.append(str(Path(__file__).parent))

from main import VirtualAnchorSystem

def main():
    """主程式"""
    print("🎯 虛擬財經主播系統 - 快速測試")
    print("=" * 50)
    
    # 檢查是否在互動式環境中
    if not sys.stdin.isatty():
        print("❌ 此程式需要在互動式終端機中執行")
        print("💡 請在終端機中直接執行: python quick_interactive.py")
        return
    
    # 初始化系統
    print("🔧 正在初始化系統...")
    try:
        system = VirtualAnchorSystem()
        print("✅ 系統初始化完成！")
    except Exception as e:
        print(f"❌ 系統初始化失敗: {e}")
        return
    
    # 獲取使用者輸入
    print("\n📋 請輸入股票資訊:")
    try:
        stock_name = input("股票名稱 (例如: 第一銅): ").strip()
        if not stock_name:
            print("❌ 股票名稱不能為空")
            return
            
        stock_code = input("股票代碼 (例如: 2009.TW，可選): ").strip()
        if not stock_code:
            print("⚠️ 未提供股票代碼，將無法進行技術分析")
            stock_code = None
        
        print(f"\n🎬 開始分析 {stock_name} ({stock_code or '無代碼'})...")
        print("選擇模式:")
        print("1. 只做分析")
        print("2. 完整流程 (包含影片生成)")
        print("3. 只到圖表生成 (不生成講稿和影片)")
        
        mode = input("請選擇 (1/2/3): ").strip()
        
        # 第一次執行完整流程
        if mode == "1":
            # 只做分析
            print("\n🚀 開始執行分析流程...")
            result = system.run_full_pipeline(stock_name, stock_code)
        elif mode == "2":
            # 完整流程
            print("\n🚀 開始執行完整流程...")
            result = system.run_unity_pipeline(stock_name, stock_code)
        elif mode == "3":
            # 只到圖表生成
            print("\n🚀 開始執行圖表生成流程...")
            result = system.run_chart_only_pipeline(stock_name, stock_code)
        else:
            print("❌ 無效選擇")
            return
        
        # 檢查是否有股票代碼錯誤，如果有則只重新執行技術分析部分
        max_retries = 3
        retry_count = 0
        
        while (result.get('technical_analysis', {}).get('error', '').startswith('無法獲取股票代碼') and 
               retry_count < max_retries):
            retry_count += 1
            print(f"\n🔄 第 {retry_count} 次重試技術分析...")
            stock_code = input("請重新輸入正確的股票代碼 (例如: 2330.TW): ").strip()
            if not stock_code:
                print("❌ 股票代碼不能為空")
                continue
            
            print(f"✅ 使用新的股票代碼: {stock_code}")
            print("🔧 重新執行技術分析...")
            
            # 只重新執行技術分析部分
            try:
                stock_data = system.technical_analyzer.get_stock_data(stock_code, days=90)
                if not stock_data.empty:
                    stock_data_with_indicators = system.technical_analyzer.analyze_all_indicators(stock_data)
                    technical_analysis = system.technical_analyzer.generate_technical_analysis(
                        stock_data_with_indicators, stock_name
                    )
                    result["technical_analysis"] = technical_analysis
                    
                    # 生成圖表
                    if mode in ["1", "3"]:
                        print("\n🎨 重新生成技術分析圖表...")
                        print("  📊 生成第一張圖：收盤價+成交量分析圖")
                        print("  📈 生成第二張圖：K線+MA+MACD+RSI技術分析圖")
                        charts = system.chart_generator.generate_dual_charts(stock_data_with_indicators, stock_name, stock_code)
                        result["charts"] = charts
                    
                    print("✅ 技術分析重新執行成功！")
                    break
                else:
                    print("❌ 仍然無法獲取股票數據")
                    result["technical_analysis"] = {"error": "無法獲取股票數據"}
            except ValueError as e:
                print(f"❌ {e}")
                result["technical_analysis"] = {"error": str(e)}
        
        if retry_count >= max_retries:
            print("❌ 已達到最大重試次數，程式結束")
            return
        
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
            
            # 顯示講稿資訊 (僅模式1和2)
            if mode in ["1", "2"]:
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
                        print(script[:200] + "..." if len(script) > 200 else script)
                        print("-" * 40)
            
            # 顯示圖表資訊 (模式3)
            if mode == "3":
                charts = result.get('charts', {})
                if charts:
                    print(f"\n📊 生成了 {len(charts)} 張圖表")
                    for chart_name, chart_path in charts.items():
                        if chart_path:
                            print(f"  {chart_name}: {Path(chart_path).name}")
                else:
                    print("\n⚠️ 未生成圖表")
            
            # 顯示影片資訊
            if mode == "2" and "segments" in result:
                segments = result["segments"]
                print(f"\n📊 生成了 {len(segments)} 段影片")
                for segment in segments:
                    print(f"  第 {segment['segment']} 段: {segment['video_file']}")
        else:
            print(f"❌ 處理失敗: {result.get('error', '未知錯誤')}")
            
    except KeyboardInterrupt:
        print("\n\n⚠️ 使用者中斷操作")
    except Exception as e:
        print(f"\n❌ 執行過程中發生錯誤: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

