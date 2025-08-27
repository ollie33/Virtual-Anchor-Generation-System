#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
爬蟲模組統一接口
定義標準的新聞數據結構和爬蟲接口
"""

from typing import List, Dict, Optional, Union
from dataclasses import dataclass
from datetime import datetime
import json

@dataclass
class NewsItem:
    """新聞項目數據結構"""
    title: str
    text: str
    url: str
    date: str
    source: str
    
    def to_dict(self) -> Dict:
        """轉換為字典格式"""
        return {
            "title": self.title,
            "text": self.text,
            "url": self.url,
            "date": self.date,
            "source": self.source
        }
    
    def to_json(self) -> str:
        """轉換為JSON格式"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

class BaseCrawler:
    """爬蟲基類"""
    
    def __init__(self, source_name: str):
        self.source_name = source_name
    
    def crawl_news(self, stock_name: str, limit: int = 10, 
                   start_date: Optional[str] = None, 
                   end_date: Optional[str] = None) -> List[NewsItem]:
        """
        爬取新聞的統一接口
        
        Args:
            stock_name: 股票名稱或代號
            limit: 限制篇數
            start_date: 開始日期 (YYYY-MM-DD)
            end_date: 結束日期 (YYYY-MM-DD)
            
        Returns:
            List[NewsItem]: 新聞列表
        """
        raise NotImplementedError("子類必須實現此方法")

class CrawlerManager:
    """爬蟲管理器"""
    
    def __init__(self):
        self.crawlers: Dict[str, BaseCrawler] = {}
    
    def register_crawler(self, crawler: BaseCrawler):
        """註冊爬蟲"""
        self.crawlers[crawler.source_name] = crawler
    
    def crawl_all_sources(self, stock_name: str, limit: int = 10,
                         start_date: Optional[str] = None,
                         end_date: Optional[str] = None) -> List[NewsItem]:
        """
        從所有來源爬取新聞
        
        Args:
            stock_name: 股票名稱或代號
            limit: 每個來源限制篇數
            start_date: 開始日期
            end_date: 結束日期
            
        Returns:
            List[NewsItem]: 所有來源的新聞列表
        """
        all_news = []
        
        for source_name, crawler in self.crawlers.items():
            try:
                print(f"🔍 正在從 {source_name} 爬取 {stock_name} 的新聞...")
                news_list = crawler.crawl_news(stock_name, limit, start_date, end_date)
                all_news.extend(news_list)
                print(f"✅ {source_name} 爬取完成，獲得 {len(news_list)} 篇新聞")
            except Exception as e:
                print(f"❌ {source_name} 爬取失敗: {e}")
        
        return all_news
    
    def get_news_by_source(self, source_name: str, stock_name: str, 
                          limit: int = 10, start_date: Optional[str] = None,
                          end_date: Optional[str] = None) -> List[NewsItem]:
        """
        從指定來源爬取新聞
        
        Args:
            source_name: 來源名稱
            stock_name: 股票名稱或代號
            limit: 限制篇數
            start_date: 開始日期
            end_date: 結束日期
            
        Returns:
            List[NewsItem]: 新聞列表
        """
        if source_name not in self.crawlers:
            raise ValueError(f"未找到來源: {source_name}")
        
        return self.crawlers[source_name].crawl_news(stock_name, limit, start_date, end_date)

# 導出主要類和函數
__all__ = [
    'NewsItem',
    'BaseCrawler', 
    'CrawlerManager'
]
