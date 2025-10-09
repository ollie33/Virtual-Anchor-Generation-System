#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yahoo 財經新聞爬蟲 - 統一標準版本
實現 BaseCrawler 接口
"""

import requests
from bs4 import BeautifulSoup
import urllib.parse
import re
import time
import random
from datetime import datetime, timedelta
from typing import List, Optional, Set
from . import BaseCrawler, NewsItem
from .crawler_utils import CrawlerUtils

class YahooCrawler(BaseCrawler):
    """Yahoo 財經新聞爬蟲 - 統一標準版本"""
    
    def __init__(self):
        self.base_url = "https://tw.news.yahoo.com"
        self.session = requests.Session()
        self.session.headers.update(CrawlerUtils.get_random_headers())
        
        # 爬取策略配置
        self.max_attempts = 30
        self.max_news = 5
        self.request_interval = 1.0
        
    def crawl_news(self, stock_name: str, limit: int = 5, 
                   start_date: Optional[str] = None, 
                   end_date: Optional[str] = None) -> List[NewsItem]:
        """
        爬取 Yahoo 新聞 - 統一標準版本
        
        Args:
            stock_name: 股票名稱
            limit: 爬取篇數限制
            start_date: 開始日期 (YYYY-MM-DD 格式)
            end_date: 結束日期 (YYYY-MM-DD 格式)
            
        Returns:
            List[NewsItem]: 新聞列表
        """
        print(f"🔍 開始從 Yahoo 爬取 {stock_name} 的新聞...")
        
        try:
            # 構建搜尋關鍵字
            search_keywords = self._build_search_keywords(stock_name)
            
            all_news = []
            seen_urls: Set[str] = set()
            attempts = 0
            
            for keyword in search_keywords[:3]:  # 限制關鍵字數量
                if len(all_news) >= self.max_news or attempts >= self.max_attempts:
                    break
                    
                try:
                    news_list = self._search_news(keyword, self.max_news - len(all_news), 
                                                start_date, end_date, seen_urls)
                    all_news.extend(news_list)
                    attempts += 1
                    time.sleep(self.request_interval)
                except Exception as e:
                    print(f"⚠️ 搜尋關鍵字 '{keyword}' 失敗: {e}")
                    attempts += 1
                    continue
            
            # 去重和排序
            unique_news = self._remove_duplicates(all_news)
            unique_news.sort(key=lambda x: x.date, reverse=True)
            
            # 限制數量
            final_news = unique_news[:limit]
            
            print(f"🎉 Yahoo 爬取完成，共獲得 {len(final_news)} 篇相關新聞")
            return final_news
            
        except Exception as e:
            print(f"❌ Yahoo 爬取失敗: {e}")
            return []
    
    def _build_search_keywords(self, stock_name: str) -> List[str]:
        """構建搜尋關鍵字 - 使用統一的別名系統"""
        aliases = CrawlerUtils.get_stock_aliases(stock_name)
        # 以原始輸入優先，再加常見別名
        ordered = [stock_name]
        # 加入英文/代碼等（避免太多關鍵字造成阻擋，控制在 3~4 個）
        extras = [a for a in aliases if a.lower() != stock_name.lower()]
        # 簡單控量
        ordered.extend(extras[:3])
        return ordered
    
    def _search_news(self, keyword: str, limit: int, 
                     start_date: Optional[str] = None, 
                     end_date: Optional[str] = None,
                     seen_urls: Set[str] = None) -> List[NewsItem]:
        """搜尋新聞 - 統一標準版本"""
        if seen_urls is None:
            seen_urls = set()
            
        news_list = []
        
        try:
            # 構建搜尋 URL
            encoded_keyword = urllib.parse.quote(keyword)
            search_url = f"{self.base_url}/search?p={encoded_keyword}"
            
            print(f"   搜尋 URL: {search_url}")
            
            # 使用統一的請求方法
            response = CrawlerUtils.safe_request(self.session, search_url)
            if not response:
                return news_list
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 解析新聞列表 - 修復選擇器
            news_items = soup.find_all('li', class_='StreamMegaItem') or \
                        soup.find_all('div', class_='news-item') or \
                        soup.find_all('div', class_='item') or \
                        soup.find_all('article')
            
            # 添加調試信息
            print(f"   找到新聞項目: {len(news_items)} 個")
            
            for item in news_items[:limit * 2]:  # 多取一些以備過濾
                try:
                    news_item = self._parse_news_item(item, keyword, start_date, end_date, seen_urls)
                    if news_item and len(news_list) < limit:
                        news_list.append(news_item)
                        seen_urls.add(news_item.url)
                except Exception as e:
                    continue
            
        except Exception as e:
            print(f"⚠️ 搜尋新聞失敗: {e}")
        
        return news_list
    
    def _parse_news_item(self, item, keyword: str, 
                         start_date: Optional[str] = None, 
                         end_date: Optional[str] = None,
                         seen_urls: Set[str] = None) -> Optional[NewsItem]:
        """解析新聞項目 - 統一標準版本"""
        if seen_urls is None:
            seen_urls = set()
            
        try:
            # 嘗試多種可能的標籤結構
            title_elem = item.find('h3') or item.find('h2') or item.find('h1') or \
                        item.find('a', class_='title') or item.find('a')
            
            if not title_elem:
                return None
            
            title = title_elem.get_text(strip=True)
            if not title or len(title) < 5:
                return None
            
            # 獲取連結
            link_elem = item.find('a')
            if not link_elem:
                return None
            
            url = link_elem.get('href')
            if url and not url.startswith('http'):
                url = self.base_url + url
            
            # 檢查是否已存在
            if url in seen_urls:
                return None
            
            # 獲取日期
            date_elem = item.find('time') or item.find('span', class_='date') or \
                        item.find('div', class_='date')
            date_str = date_elem.get_text(strip=True) if date_elem else ""
            parsed_date = CrawlerUtils.standardize_date(date_str)
            
            # 檢查日期範圍
            if not self._within_date_range(parsed_date, start_date, end_date):
                return None
            
            # 獲取摘要
            summary_elem = item.find('p', class_='summary') or item.find('div', class_='summary') or \
                          item.find('p') or item.find('div', class_='content')
            summary = summary_elem.get_text(strip=True) if summary_elem else ""
            
            # 如果沒有摘要，嘗試從標題生成
            if not summary:
                summary = f"{title} - 相關財經新聞"
            
            # 檢查相關性 - 使用統一的相關性檢查
            if not CrawlerUtils.is_relevant_news(title, summary, keyword):
                return None
            
            # 顯示新聞連結
            print(f"🔗 Yahoo 新聞連結: {url}")
            
            # 檢查內容長度 - 統一標準200字
            if len(summary) < 200:
                # 嘗試提取完整內容
                full_content = self._extract_full_content(url)
                if full_content and len(full_content) >= 200:
                    summary = full_content
                elif len(summary) < 200:
                    return None
            
            return NewsItem(
                title=title,
                text=summary,
                url=url,
                date=parsed_date,
                source="Yahoo"
            )
            
        except Exception as e:
            return None
    
    def _extract_full_content(self, url: str) -> Optional[str]:
        """提取完整新聞內容 - 統一標準版本"""
        try:
            response = CrawlerUtils.safe_request(self.session, url)
            if not response:
                return None
                
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 使用統一的內容提取方法
            content = CrawlerUtils.extract_article_content(soup, min_length=200)
            return content
            
        except Exception as e:
            print(f"❌ 提取新聞內容失敗 {url}: {e}")
            return None
    
    def _within_date_range(self, date_str: str, start_date: Optional[str], end_date: Optional[str]) -> bool:
        """檢查日期是否在範圍內"""
        try:
            if not (start_date or end_date):
                return True
                
            news_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
            
            if start_date:
                start_dt = datetime.strptime(start_date + " 00:00:00", "%Y-%m-%d %H:%M:%S")
                if news_date < start_dt:
                    return False
                    
            if end_date:
                end_dt = datetime.strptime(end_date + " 23:59:59", "%Y-%m-%d %H:%M:%S")
                if news_date > end_dt:
                    return False
                    
            return True
        except Exception:
            return True
    
    def _remove_duplicates(self, news_list: List[NewsItem]) -> List[NewsItem]:
        """去除重複新聞 - 統一標準版本"""
        seen_urls: Set[str] = set()
        seen_titles: Set[str] = set()
        unique_news = []
        
        for news in news_list:
            # URL去重
            if news.url in seen_urls:
                continue
                
            # 標題去重
            title_key = re.sub(r'[^\w\s]', '', news.title.lower()).strip()
            if title_key in seen_titles:
                continue
            
            seen_urls.add(news.url)
            seen_titles.add(title_key)
            unique_news.append(news)
        
        return unique_news
    
    def _is_relevant_news(self, news: NewsItem, stock_name: str, 
                          min_length: int, max_length: int) -> bool:
        """實現 BaseCrawler 的抽象方法 - 使用統一的相關性檢查"""
        if not news or not news.title:
            return False
        
        # 使用統一的相關性檢查
        return CrawlerUtils.is_relevant_news(news.title, news.text or '', stock_name)
    
    def _extract_content(self, url: str) -> Optional[str]:
        """提取新聞內容 - 保持與 BaseCrawler 的兼容性"""
        return self._extract_full_content(url)