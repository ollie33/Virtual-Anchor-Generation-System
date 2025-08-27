#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yahoo 財經新聞爬蟲
實現 BaseCrawler 接口
"""

import requests
from bs4 import BeautifulSoup
import urllib.parse
import re
import time
import random
from datetime import datetime, timedelta
from typing import List, Optional
from . import BaseCrawler, NewsItem

class YahooCrawler(BaseCrawler):
    """Yahoo 財經新聞爬蟲"""
    
    def __init__(self):
        super().__init__("Yahoo")
        self.base_url = "https://tw.news.search.yahoo.com"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
    
    def is_valid_news_url(self, url: str) -> bool:
        """判斷是否為有效的新聞 URL"""
        invalid_patterns = [
            r'search\.yahoo\.com',
            r'login\.yahoo\.com',
            r'preferences\.yahoo\.com',
            r'bid\.yahoo\.com',
            r'dictionary\.yahoo\.com',
            r'images\.search\.yahoo\.com',
            r'video\.search\.yahoo\.com',
            r'\.bcrumb=',
            r'RK=\d+',
            r'RS=[A-Za-z0-9]+',
            r'fr2=',
            r'piv-web',
            r'pref_done=',
            r'\.done=',
            r'pspid=',
            r'activity='
        ]
        
        for pattern in invalid_patterns:
            if re.search(pattern, url):
                return False
        
        valid_patterns = [
            r'tw\.news\.yahoo\.com',
            r'news\.yahoo\.com'
        ]
        
        for pattern in valid_patterns:
            if re.search(pattern, url):
                return True
        
        return False
    
    def get_news_urls(self, stock_name: str, limit: int = 30) -> List[str]:
        """獲取新聞 URL 列表"""
        encoded_name = urllib.parse.quote(stock_name)
        search_url = f"{self.base_url}/search?p={encoded_name}"
        
        try:
            response = requests.get(search_url, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, "html.parser")
            
            raw_links = []
            
            # 尋找 Yahoo 新聞的跳轉連結
            redirect_links = [a["href"] for a in soup.find_all("a", href=True) 
                            if "r.search.yahoo.com" in a["href"]]
            raw_links.extend(redirect_links)
            
            # 直接尋找新聞連結
            news_links = [a["href"] for a in soup.find_all("a", href=True) 
                         if "tw.news.yahoo.com" in a["href"]]
            raw_links.extend(news_links)
            
            # 去重並解析真實 URL
            news_urls = []
            seen = set()
            
            for raw_url in raw_links:
                try:
                    if "r.search.yahoo.com" in raw_url:
                        match = re.search(r"RU=(https%3a%2f%2ftw\.news\.yahoo\.com[^\&]+)", raw_url)
                        if match:
                            real_url = urllib.parse.unquote(match.group(1))
                            if real_url not in seen and self.is_valid_news_url(real_url):
                                seen.add(real_url)
                                news_urls.append(real_url)
                    elif raw_url.startswith("http") and raw_url not in seen and self.is_valid_news_url(raw_url):
                        seen.add(raw_url)
                        news_urls.append(raw_url)
                except Exception:
                    continue
            
            return news_urls[:limit]
            
        except Exception as e:
            print(f"❌ 獲取新聞 URL 失敗: {e}")
            return []
    
    def extract_news_content(self, url: str) -> Optional[tuple]:
        """提取新聞內容"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 提取標題
            title = ""
            title_selectors = [
                'h1',
                'h1.article-title',
                'h1.title',
                'h2.article-title',
                'h2.title'
            ]
            
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    break
            
            if not title:
                title = soup.title.get_text(strip=True) if soup.title else "無標題"
            
            # 提取內容
            content = ""
            content_selectors = [
                'div.article-content',
                'div.content',
                'div#content',
                'div.news-content',
                'div.article-body',
                'div.entry-content',
                'div.article-text'
            ]
            
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    # 移除不必要的標籤
                    for tag in content_elem.find_all(['script', 'style', 'img', 'iframe']):
                        tag.decompose()
                    content = content_elem.get_text(strip=True)
                    break
            
            # 如果沒有找到特定內容區塊，嘗試其他方法
            if not content:
                # 尋找包含大量文字的 div
                all_divs = soup.find_all('div')
                for div in all_divs:
                    text = div.get_text(strip=True)
                    if len(text) > 200:
                        content = text
                        break
            
            # 清理文本
            if content:
                content = re.sub(r'\s+', ' ', content)
                if len(content) > 2000:
                    content = content[:2000] + "..."
            
            # 提取日期
            date = ""
            date_selectors = [
                'time',
                'span.date',
                'span.time',
                'div.date',
                'div.time'
            ]
            
            for selector in date_selectors:
                date_elem = soup.select_one(selector)
                if date_elem:
                    date_text = date_elem.get_text(strip=True)
                    if date_text:
                        date = date_text
                        break
            
            if not date:
                date = datetime.now().strftime("%Y-%m-%d")
            
            return title, content, date
            
        except Exception as e:
            print(f"❌ 提取新聞內容失敗 {url}: {e}")
            return None
    
    def crawl_news(self, stock_name: str, limit: int = 10, 
                   start_date: Optional[str] = None, 
                   end_date: Optional[str] = None) -> List[NewsItem]:
        """
        爬取新聞
        
        Args:
            stock_name: 股票名稱或代號
            limit: 限制篇數
            start_date: 開始日期 (YYYY-MM-DD)
            end_date: 結束日期 (YYYY-MM-DD)
            
        Returns:
            List[NewsItem]: 新聞列表
        """
        print(f"🔍 開始從 Yahoo 爬取 {stock_name} 的新聞...")
        
        news_list = []
        urls = self.get_news_urls(stock_name, limit * 2)  # 獲取更多URL以備過濾
        
        for i, url in enumerate(urls):
            if len(news_list) >= limit:
                break
            
            print(f"📰 正在處理第 {i+1}/{len(urls)} 篇新聞...")
            
            result = self.extract_news_content(url)
            if result:
                title, content, date = result
                
                # 檢查內容是否相關
                if self._is_relevant_content(stock_name, title, content):
                    news_item = NewsItem(
                        title=title,
                        text=content,
                        url=url,
                        date=date,
                        source=self.source_name
                    )
                    news_list.append(news_item)
                    print(f"✅ 成功提取: {title[:50]}...")
                else:
                    print(f"⚠️ 內容不相關，跳過: {title[:50]}...")
            
            # 避免請求過於頻繁
            time.sleep(random.uniform(1, 3))
        
        print(f"🎉 Yahoo 爬取完成，共獲得 {len(news_list)} 篇相關新聞")
        return news_list
    
    def _is_relevant_content(self, stock_name: str, title: str, content: str) -> bool:
        """檢查內容是否與股票相關"""
        # 檢查標題和內容是否包含股票名稱
        if stock_name in title or stock_name in content:
            return True
        
        # 檢查是否為財經相關內容
        finance_keywords = ['股價', '股票', '投資', '財經', '股市', '證券', '基金', '理財']
        for keyword in finance_keywords:
            if keyword in title or keyword in content:
                return True
        
        return False
