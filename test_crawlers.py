#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
爬蟲測試腳本
測試 Yahoo 和 MoneyDJ 爬蟲功能
"""

import sys
import os

# 添加 crawler 目錄到 Python 路徑
sys.path.append(os.path.join(os.path.dirname(__file__), 'crawler'))

def test_yahoo_crawler():
    """測試 Yahoo 爬蟲"""
    print("=" * 60)
    print("🧪 測試 Yahoo 爬蟲")
    print("=" * 60)
    
    try:
        from yahoo import scrape_yahoo_news
        
        # 測試股票名稱
        test_stocks = ["台積電", "聯發科", "鴻海"]
        
        for stock in test_stocks:
            print(f"\n🔍 測試股票: {stock}")
            print("-" * 40)
            
            # 限制測試數量，避免過度請求
            news_list = scrape_yahoo_news(stock, target_count=2, max_attempts=10)
            
            if news_list:
                print(f"✅ {stock} 測試成功，抓取到 {len(news_list)} 篇新聞")
            else:
                print(f"⚠️ {stock} 測試未抓取到新聞")
            
            print("\n" + "="*60)
            
    except ImportError as e:
        print(f"❌ 無法導入 Yahoo 爬蟲模組: {e}")
    except Exception as e:
        print(f"❌ Yahoo 爬蟲測試失敗: {e}")

def test_moneydj_crawler():
    """測試 MoneyDJ 爬蟲"""
    print("=" * 60)
    print("🧪 測試 MoneyDJ 爬蟲")
    print("=" * 60)
    
    try:
        from moneydj import scrape_tsmc_news_with_content
        
        print("🔍 測試台積電新聞爬取")
        print("-" * 40)
        
        # 執行爬蟲
        news_list = scrape_tsmc_news_with_content()
        
        if news_list:
            print(f"✅ MoneyDJ 爬蟲測試成功，抓取到 {len(news_list)} 篇新聞")
        else:
            print("⚠️ MoneyDJ 爬蟲測試未抓取到新聞")
            
    except ImportError as e:
        print(f"❌ 無法導入 MoneyDJ 爬蟲模組: {e}")
    except Exception as e:
        print(f"❌ MoneyDJ 爬蟲測試失敗: {e}")

def test_individual_crawler():
    """測試單一爬蟲"""
    print("=" * 60)
    print("🧪 選擇要測試的爬蟲")
    print("=" * 60)
    print("1. Yahoo 爬蟲")
    print("2. MoneyDJ 爬蟲")
    print("3. 全部測試")
    print("4. 退出")
    
    while True:
        choice = input("\n請選擇 (1-4): ").strip()
        
        if choice == "1":
            test_yahoo_crawler()
            break
        elif choice == "2":
            test_moneydj_crawler()
            break
        elif choice == "3":
            test_yahoo_crawler()
            test_moneydj_crawler()
            break
        elif choice == "4":
            print("👋 測試結束")
            break
        else:
            print("❌ 無效選擇，請輸入 1-4")

def quick_test():
    """快速測試 - 只測試一個股票"""
    print("=" * 60)
    print("🚀 快速測試模式")
    print("=" * 60)
    
    stock_name = input("請輸入要測試的股票名稱 (預設: 台積電): ").strip()
    if not stock_name:
        stock_name = "台積電"
    
    print(f"\n🔍 快速測試 {stock_name} 的新聞爬取...")
    
    try:
        # 測試 Yahoo 爬蟲
        from yahoo import scrape_yahoo_news
        print(f"\n📰 測試 Yahoo 新聞爬取...")
        yahoo_news = scrape_yahoo_news(stock_name, target_count=2, max_attempts=10)
        
        # 測試 MoneyDJ 爬蟲 (如果股票是台積電)
        if stock_name == "台積電":
            print(f"\n📰 測試 MoneyDJ 新聞爬取...")
            from moneydj import scrape_tsmc_news_with_content
            moneydj_news = scrape_tsmc_news_with_content()
        
        print(f"\n✅ 快速測試完成！")
        print(f"Yahoo 爬蟲: {len(yahoo_news) if 'yahoo_news' in locals() else 0} 篇新聞")
        if stock_name == "台積電" and 'moneydj_news' in locals():
            print(f"MoneyDJ 爬蟲: {len(moneydj_news)} 篇新聞")
        

    except Exception as e:
        print(f"❌ 快速測試失敗: {e}")

def main():
    """主函數"""
    print("🎯 爬蟲測試工具")
    print("=" * 60)
    print("這個工具可以測試 Yahoo 和 MoneyDJ 爬蟲功能")
    print("請選擇測試模式:")
    print("1. 完整測試 (測試多個股票)")
    print("2. 單一爬蟲測試")
    print("3. 快速測試 (單一股票)")
    print("4. 退出")
    
    while True:
        choice = input("\n請選擇測試模式 (1-4): ").strip()
        
        if choice == "1":
            test_yahoo_crawler()
            test_moneydj_crawler()
            break
        elif choice == "2":
            test_individual_crawler()
            break
        elif choice == "3":
            quick_test()
            break
        elif choice == "4":
            print("👋 測試工具結束")
            break
        else:
            print("❌ 無效選擇，請輸入 1-4")
    
    print("\n🎉 測試完成！")

if __name__ == "__main__":
    main()
