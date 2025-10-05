from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime, timedelta

@dataclass
class NewsItem:
    """新聞項目數據結構"""
    title: str      # 新聞標題
    text: str       # 完整新聞內文
    url: str        # 新聞原始連結
    date: str       # 發布時間
    source: str     # 來源網站

class BaseCrawler(ABC):
    """爬蟲基類"""
    
    @abstractmethod
    def crawl_news(self, stock_name: str, limit: int = 10, 
                   start_date: Optional[str] = None, 
                   end_date: Optional[str] = None) -> List[NewsItem]:
        """
        爬取新聞
        
        Args:
            stock_name: 股票名稱
            limit: 爬取篇數限制
            start_date: 開始日期 (YYYY-MM-DD 格式)
            end_date: 結束日期 (YYYY-MM-DD 格式)
            
        Returns:
            List[NewsItem]: 新聞列表
        """
        pass
    
    @abstractmethod
    def _extract_content(self, url: str) -> Optional[str]:
        """提取新聞內容"""
        pass
    
    @abstractmethod
    def _is_relevant_news(self, title: str, text: str, stock_name: str) -> bool:
        """檢查新聞相關性"""
        pass

class CrawlerManager:
    """爬蟲管理器"""
    
    def __init__(self):
        self.crawlers: List[BaseCrawler] = []
    
    def register_crawler(self, crawler: BaseCrawler):
        """註冊爬蟲"""
        self.crawlers.append(crawler)
        print(f"✅ 已註冊爬蟲: {crawler.__class__.__name__}")
    
    def crawl_all_sources(self, stock_name: str, limit: int = 10,
                          start_date: Optional[str] = None,
                          end_date: Optional[str] = None) -> List[NewsItem]:
        """
        從所有來源爬取新聞
        
        Args:
            stock_name: 股票名稱
            limit: 總爬取篇數限制
            start_date: 開始日期
            end_date: 結束日期
            
        Returns:
            List[NewsItem]: 所有來源的新聞列表
        """
        all_news = []
        crawlers_count = len(self.crawlers)
        
        if crawlers_count == 0:
            print("⚠️ 沒有註冊任何爬蟲")
            return all_news
        
        # 計算每個爬蟲的篇數限制
        limit_per_crawler = max(1, limit // crawlers_count)
        
        for crawler in self.crawlers:
            try:
                print(f"🔍 正在從 {crawler.__class__.__name__} 爬取 {stock_name} 的新聞...")
                news_list = crawler.crawl_news(
                    stock_name, 
                    limit=limit_per_crawler,
                    start_date=start_date,
                    end_date=end_date
                )
                all_news.extend(news_list)
                print(f"✅ {crawler.__class__.__name__} 爬取完成，獲得 {len(news_list)} 篇新聞")
                
            except Exception as e:
                print(f"❌ {crawler.__class__.__name__} 爬取失敗: {e}")
                continue
        
        # 去重和排序
        unique_news = self._remove_duplicates(all_news)
        unique_news.sort(key=lambda x: x.date, reverse=True)
        
        # 限制總數量
        final_news = unique_news[:limit]
        
        print(f"🎉 所有爬蟲完成，總共獲得 {len(final_news)} 篇新聞")
        return final_news
    
    def _remove_duplicates(self, news_list: List[NewsItem]) -> List[NewsItem]:
        """去除重複新聞"""
        seen_titles = set()
        unique_news = []
        
        for news in news_list:
            # 簡化標題進行去重
            import re
            simple_title = re.sub(r'[^\w\s]', '', news.title.lower())
            if simple_title not in seen_titles:
                seen_titles.add(simple_title)
                unique_news.append(news)
        
        return unique_news

# 導入具體的爬蟲類
from .yahoo_crawler import YahooCrawler
from .moneydj_crawler import MoneyDJCrawler
from .anue import AnueCrawler

__all__ = ['NewsItem', 'BaseCrawler', 'CrawlerManager', 'YahooCrawler', 'MoneyDJCrawler', 'AnueCrawler']
