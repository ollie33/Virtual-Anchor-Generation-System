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
    
    # 初始化系統
    print("🔧 正在初始化系統...")
    system = VirtualAnchorSystem()
    print("✅ 系統初始化完成！")
    
    # 獲取使用者輸入
    print("\n📋 請輸入股票資訊:")
    stock_name = input("股票名稱 (例如: 第一銅): ").strip()
    stock_code = input("股票代碼 (例如: 2009.TW): ").strip()
    
    if not stock_name or not stock_code:
        print("❌ 股票名稱和代碼不能為空")
        return
    
    print(f"\n🎬 開始分析 {stock_name} ({stock_code})...")
    print("選擇模式:")
    print("1. 只做分析")
    print("2. 完整流程 (包含影片生成)")
    
    mode = input("請選擇 (1 或 2): ").strip()
    
    if mode == "1":
        # 只做分析
        result = system.run_full_pipeline(stock_name, stock_code)
    elif mode == "2":
        # 完整流程
        result = system.run_unity_pipeline(stock_name, stock_code)
    else:
        print("❌ 無效選擇")
        return
    
    if result.get("status") == "completed":
        print("\n🎉 處理完成！")
        
        if mode == "2" and "segments" in result:
            segments = result["segments"]
            print(f"📊 生成了 {len(segments)} 段影片")
            for segment in segments:
                print(f"  第 {segment['segment']} 段: {segment['video_file']}")
    else:
        print(f"❌ 處理失敗: {result.get('error')}")

if __name__ == "__main__":
    main()

