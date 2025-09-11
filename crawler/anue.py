#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
鉅亨網新聞爬蟲 - 基於用戶提供的代碼
實現 BaseCrawler 接口
"""

import requests
from bs4 import BeautifulSoup
import re
import time
import random
from datetime import datetime
from typing import List, Optional, Set
from urllib.parse import quote

from . import BaseCrawler, NewsItem

class AnueCrawler(BaseCrawler):
    """鉅亨網新聞爬蟲 - 基於用戶提供的代碼"""
    
    def __init__(self):
        self.name = "鉅亨網"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://news.cnyes.com/',
        })
        self.seen_urls: Set[str] = set()
        
    def crawl_news(self, stock_name: str, limit: int = 10,
                   start_date: Optional[str] = None,
                   end_date: Optional[str] = None) -> List[NewsItem]:
        """
        爬取鉅亨網新聞 - 基於用戶提供的代碼
        
        Args:
            stock_name: 股票名稱
            limit: 爬取篇數限制
            start_date: 開始日期 (YYYY-MM-DD 格式)
            end_date: 結束日期 (YYYY-MM-DD 格式)
            
        Returns:
            List[NewsItem]: 新聞列表
        """
        print(f"🔍 開始從鉅亨網爬取 {stock_name} 的新聞...")
        
        try:
            news_data_list, total_attempts = self.search_news_by_keyword(stock_name, max_results=limit)
            
            # 轉換為 NewsItem 格式
            news_items = []
            for news_data in news_data_list:
                # 檢查日期範圍
                if self._within_date_range(news_data["date"], start_date, end_date):
                    news_item = NewsItem(
                        title=news_data["title"],
                        text=news_data["text"],
                        url=news_data["url"],
                        date=news_data["date"],
                        source="鉅亨網"
                    )
                    news_items.append(news_item)
            
            print(f"🎉 鉅亨網爬取完成，共獲得 {len(news_items)} 篇相關新聞")
            return news_items
            
        except Exception as e:
            print(f"❌ 鉅亨網爬取失敗: {e}")
            return []
    
    def is_relevant(self, content: str, keyword: str) -> bool:
        """關鍵字相關性檢查"""
        if not content:
            return False

        content_lower = content.lower()
        keyword_lower = keyword.lower()

        if keyword_lower in content_lower:
            return True

        variants = {
            '鴻海': ['鴻海精密', 'foxconn', '富士康'],
            '台積電': ['tsmc', '台灣積體電路'],
            '聯發科': ['mediatek'],
            '廣達': ['廣達電腦', 'quanta'],
            '中華電': ['中華電信', 'chunghwa telecom'],
            '聯電': ['umc', '聯華電子']
        }

        if keyword in variants:
            for variant in variants[keyword]:
                if variant.lower() in content_lower:
                    return True
        return False

    def standardize_date(self, date_str: str) -> str:
        """統一日期格式處理"""
        try:
            if 'T' in date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    return dt.strftime("%Y-%m-%d %H:%M:%S")
                except:
                    pass

            date_patterns = [
                (r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}', "%Y-%m-%d %H:%M:%S"),
                (r'\d{4}-\d{2}-\d{2}', "%Y-%m-%d"),
                (r'\d{4}/\d{2}/\d{2}', "%Y/%m/%d"),
            ]

            for pattern, format_str in date_patterns:
                match = re.search(pattern, date_str)
                if match:
                    try:
                        dt = datetime.strptime(match.group(), format_str)
                        return dt.strftime("%Y-%m-%d %H:%M:%S")
                    except:
                        continue

            return date_str.strip() if date_str else datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        except Exception as e:
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def get_publish_date(self, news_id: str) -> str:
        """獲取發布日期"""
        try:
            url = f"https://news.cnyes.com/news/id/{news_id}"
            response = self.session.get(url)

            if response.status_code != 200:
                return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            soup = BeautifulSoup(response.text, 'html.parser')

            for selector in ['time', '.time', '.date', '[class*="time"]']:
                time_elem = soup.select_one(selector)
                if time_elem:
                    return time_elem.get_text(strip=True) or time_elem.get('datetime', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        except:
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def get_news_content(self, news_id: str) -> str:
        """獲取新聞內容"""
        try:
            url = f"https://news.cnyes.com/news/id/{news_id}"
            response = self.session.get(url)

            if response.status_code != 200:
                return ""

            soup = BeautifulSoup(response.text, "html.parser")

            for tag in soup.find_all(['script', 'style', 'nav', 'header', 'footer', 'aside']):
                tag.decompose()

            selectors = ["div[class*='story']", "div[class*='content']", "article", ".article-content"]
            content = ""

            for selector in selectors:
                element = soup.select_one(selector)
                if element:
                    content = element.get_text(separator=" ").strip()
                    if len(content) >= 200:
                        break

            if not content or len(content) < 200:
                for div in soup.find_all('div'):
                    text = div.get_text(strip=True)
                    if len(text) >= 200:
                        content = text
                        break

            if content:
                content = re.sub(r'\s+', ' ', content)
                if len(content) > 2000:
                    content = content[:2000] + "..."

            return content
        except Exception as e:
            print(f"🔴 [{self.name}] 獲取內容錯誤: {str(e)}")
            return ""

    def search_news_by_keyword(self, keyword: str, max_results: int = 5) -> tuple:
        """搜尋並爬取新聞"""
        print(f"🔍 [{self.name}] 搜尋「{keyword}」...")

        news_list = []
        total_attempts = 0

        try:
            search_url = f"https://news.cnyes.com/search?q={quote(keyword)}"
            response = self.session.get(search_url)

            if response.status_code != 200:
                print(f"🔴 [{self.name}] 搜尋失敗: {response.status_code}")
                return [], 0

            soup = BeautifulSoup(response.text, 'html.parser')

            news_elements = []
            selectors = ['a[href*="/news/id/"]', 'a[href*="/news/"]', 'h3 a', 'h2 a']

            for selector in selectors:
                elements = soup.select(selector)
                if elements:
                    news_elements = elements
                    break

            unique_elements = []
            for element in news_elements:
                href = element.get('href', '')
                if href and href not in self.seen_urls:
                    self.seen_urls.add(href)
                    unique_elements.append(element)

            print(f"🔍 [{self.name}] 找到 {len(unique_elements)} 個新聞連結")

            for link in unique_elements:
                if len(news_list) >= max_results or total_attempts >= 30:
                    break

                total_attempts += 1
                href = link.get('href', '')

                if href.startswith('/'):
                    href = 'https://news.cnyes.com' + href
                elif not href.startswith('http'):
                    continue

                news_id_match = re.search(r'/news/id/(\d+)', href)
                if not news_id_match:
                    continue

                news_id = news_id_match.group(1)
                title = link.get_text(strip=True) or link.get('title') or "無標題"
                title = re.sub(r'\s+', ' ', title).strip()[:100]

                print(f"🟡 [{self.name}] 爬取第 {total_attempts} 篇: {title}")

                content = self.get_news_content(news_id)

                if content and len(content.strip()) >= 200 and self.is_relevant(content, keyword):
                    date = self.get_publish_date(news_id)
                    date = self.standardize_date(date)
                    news_list.append({
                        "title": title,
                        "url": href,
                        "date": date,
                        "text": content
                    })
                    print(f"🟢 [{self.name}] 成功獲取 ({len(news_list)}/{max_results})")
                else:
                    print(f"🔴 [{self.name}] 內容無效、過短或不相關")

                time.sleep(1)

        except Exception as e:
            print(f"🔴 [{self.name}] 搜尋錯誤: {str(e)}")

        return news_list, total_attempts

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

    def _is_relevant_news(self, news: NewsItem, stock_name: str, 
                          min_length: int, max_length: int) -> bool:
        """實現 BaseCrawler 的抽象方法"""
        if not news or not news.title:
            return False
        
        return self.is_relevant(news.title + " " + (news.text or ""), stock_name)
    
    def _extract_content(self, url: str) -> Optional[str]:
        """提取新聞內容 - 保持與 BaseCrawler 的兼容性"""
        # 從URL中提取news_id
        news_id_match = re.search(r'/news/id/(\d+)', url)
        if news_id_match:
            return self.get_news_content(news_id_match.group(1))
        return ""
    