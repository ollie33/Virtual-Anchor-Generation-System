#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
爬蟲模組自動化測試腳本 (Yahoo + MoneyDJ)
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from crawler import CrawlerManager
from crawler.yahoo_crawler import YahooCrawler
from crawler.moneydj_crawler import MoneyDJCrawler
# from crawler.anue import AnueCrawler  # 暫時移除鉅亨網爬蟲

def test_crawler_functionality():
    """測試爬蟲功能"""
    print("🧪 開始測試爬蟲模組功能...")
    print("=" * 50)
    
    # 1. 創建爬蟲管理器
    print("1️⃣ 創建爬蟲管理器...")
    manager = CrawlerManager()
    
    # 2. 註冊爬蟲
    print("2️⃣ 註冊爬蟲...")
    manager.register_crawler(YahooCrawler())
    manager.register_crawler(MoneyDJCrawler())
    # manager.register_crawler(AnueCrawler())  # 暫時移除鉅亨網爬蟲
    
    print(f"   ✅ 已註冊 {len(manager.crawlers)} 個爬蟲")
    
    # 3. 測試爬取功能
    print("3️⃣ 測試爬取功能...")
    test_stocks = ['台積電', '聯發科', '鴻海']
    
    for stock in test_stocks:
        print(f"\n🔍 測試股票: {stock}")
        try:
            news_list = manager.crawl_all_sources(stock, limit=3)
            print(f"   📰 爬取到 {len(news_list)} 篇新聞")
            
            # 檢查新聞來源分布
            sources = {}
            for news in news_list:
                sources[news.source] = sources.get(news.source, 0) + 1
            
            print("   📊 各來源分布:")
            for source, count in sources.items():
                print(f"      {source}: {count} 篇")
                
            # 顯示第一篇新聞的詳細信息
            if news_list:
                print("   📰 第一篇新聞詳情:")
                first_news = news_list[0]
                print(f"     標題: {first_news.title[:50]}...")
                print(f"     來源: {first_news.source}")
                print(f"     日期: {first_news.date}")
                print(f"     內容長度: {len(first_news.text)} 字")
                print(f"     URL: {first_news.url[:80]}...")
                
        except Exception as e:
            print(f"   ❌ 爬取失敗: {e}")
    
    print("\n🎉 爬蟲功能測試完成！")

def test_individual_crawlers():
    """測試單個爬蟲"""
    print("\n🔍 測試單個爬蟲...")
    print("=" * 30)
    
    # 測試 Yahoo 爬蟲
    print("1️⃣ 測試 Yahoo 爬蟲...")
    try:
        yahoo = YahooCrawler()
        news = yahoo.crawl_news('台積電', limit=2)
        print(f"   Yahoo 爬取到 {len(news)} 篇新聞")
    except Exception as e:
        print(f"   Yahoo 爬取失敗: {e}")
    
    # 測試 MoneyDJ 爬蟲
    print("2️⃣ 測試 MoneyDJ 爬蟲...")
    try:
        moneydj = MoneyDJCrawler()
        news = moneydj.crawl_news('台積電', limit=2)
        print(f"   MoneyDJ 爬取到 {len(news)} 篇新聞")
    except Exception as e:
        print(f"   MoneyDJ 爬取失敗: {e}")
    
    # 暫時移除鉅亨網爬蟲測試
    # print("3️⃣ 測試鉅亨網爬蟲...")
    # try:
    #     anue = AnueCrawler()
    #     news = anue.crawl_news('台積電', limit=2)
    #     print(f"   鉅亨網爬取到 {len(news)} 篇新聞")
    # except Exception as e:
    #     print(f"   鉅亨網爬取失敗: {e}")

def test_time_range_functionality():
    """測試時間區間功能"""
    print("\n📅 測試時間區間功能...")
    print("=" * 30)
    
    try:
        manager = CrawlerManager()
        manager.register_crawler(YahooCrawler())
        manager.register_crawler(MoneyDJCrawler())
        # manager.register_crawler(AnueCrawler())  # 暫時移除鉅亨網爬蟲
        
        # 測試無時間限制
        print("1️⃣ 測試無時間限制...")
        news_all = manager.crawl_all_sources('台積電', limit=3)
        print(f"   爬取到 {len(news_all)} 篇新聞")
        
        # 測試有時間限制
        print("2️⃣ 測試限制最近 7 天...")
        from datetime import datetime, timedelta
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        news_recent = manager.crawl_all_sources('台積電', limit=3, 
                                               start_date=start_date, end_date=end_date)
        print(f"   爬取到 {len(news_recent)} 篇新聞")
        
        print(f"📊 時間過濾效果: {len(news_all)} -> {len(news_recent)}")
        
    except Exception as e:
        print(f"❌ 時間區間測試失敗: {e}")

if __name__ == "__main__":
    print("🚀 爬蟲模組自動化測試 (Yahoo + MoneyDJ)")
    print("=" * 50)
    
    # 執行所有測試
    test_crawler_functionality()
    test_individual_crawlers()
    test_time_range_functionality()
    
    print("\n🎉 所有測試完成！")
