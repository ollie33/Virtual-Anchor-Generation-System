#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MoneyDJ 財經新聞爬蟲 - 基於用戶提供的代碼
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

class MoneyDJCrawler(BaseCrawler):
    """MoneyDJ 財經新聞爬蟲 - 基於用戶提供的代碼"""
    
    def __init__(self):
        self.name = "MoneyDJ"
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        })
        self.seen_urls: Set[str] = set()
        
    def crawl_news(self, stock_name: str, limit: int = 5, 
                   start_date: Optional[str] = None, 
                   end_date: Optional[str] = None) -> List[NewsItem]:
        """
        爬取 MoneyDJ 新聞 - 基於用戶提供的代碼
        
        Args:
            stock_name: 股票名稱
            limit: 爬取篇數限制
            start_date: 開始日期 (YYYY-MM-DD 格式)
            end_date: 結束日期 (YYYY-MM-DD 格式)
            
        Returns:
            List[NewsItem]: 新聞列表
        """
        print(f"🔍 開始從 MoneyDJ 爬取 {stock_name} 的新聞...")
        
        try:
            news_data_list = self.scrape_stock_news_with_content(stock_name)
            
            # 轉換為 NewsItem 格式
            news_items = []
            for news_data in news_data_list[:limit]:
                # 檢查日期範圍
                if self._within_date_range(news_data["date"], start_date, end_date):
                    news_item = NewsItem(
                        title=news_data["title"],
                        text=news_data["text"],
                        url=news_data["url"],
                        date=news_data["date"],
                        source="MoneyDJ"
                    )
                    news_items.append(news_item)
            
            print(f"🎉 MoneyDJ 爬取完成，共獲得 {len(news_items)} 篇相關新聞")
            return news_items
            
        except Exception as e:
            print(f"❌ MoneyDJ 爬取失敗: {e}")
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
            '聯電': ['umc', '聯華電子'],
            '臺企銀': ['台灣企銀', '台企銀', '2834'],
            '台灣企銀': ['臺企銀', '台企銀', '2834'],
            '台企銀': ['臺企銀', '台灣企銀', '2834']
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

    def get_news_content(self, url: str, keyword: str) -> str:
        """爬取新聞內容"""
        try:
            response = self.session.get(url, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.content, "html.parser")

            for tag in soup.find_all(['script', 'style', 'img', 'iframe', 'nav', 'header', 'footer', 'aside']):
                tag.decompose()

            content_selectors = [
                'div.article-content',
                'div.content',
                'div#content',
                'div.news-content',
                'div.article-body',
                'div.entry-content'
            ]

            content = ""
            for selector in content_selectors:
                content_div = soup.select_one(selector)
                if content_div:
                    content = content_div.get_text(separator=" ", strip=True)
                    break

            if not content or len(content) < 200:
                all_divs = soup.find_all('div')
                for div in all_divs:
                    text = div.get_text(strip=True)
                    if len(text) > 300:
                        content = text
                        break

            if content:
                content = re.sub(r'\s+', ' ', content)
                if len(content) > 2000:
                    content = content[:2000] + "..."

            return content if content and len(content) >= 200 else ""

        except Exception as e:
            print(f"🔴 [{self.name}] 擷取內容時發生錯誤: {str(e)}")
            return ""

    def scrape_stock_news_with_content(self, stock_name: str) -> List[dict]:
        """爬取指定股票新聞並獲取內容"""
        keyword = stock_name
        url = 'https://www.moneydj.com/kmdj/search/list.aspx?_Query_=' + urllib.parse.quote(keyword.encode('utf-8')) + '&_QueryType_=NW'

        try:
            response = self.session.get(url, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.content, "html.parser")

            getAllNews = soup.find('table', {'class': 'forumgrid'})

            if not getAllNews:
                print(f"🔴 [{self.name}] 找不到新聞區塊")
                return []

            rows = getAllNews.find_all('td')
            news_list = []
            successful_count = 0
            attempt_count = 0

            for i in range(0, len(rows), 2):
                if i + 1 >= len(rows):
                    break

                if attempt_count >= 30 or successful_count >= 5:
                    break

                title_td = rows[i]
                time_td = rows[i + 1]

                a_tag = title_td.find('a')
                if not a_tag:
                    continue

                title = a_tag.text.strip()
                href = a_tag.get('href', '').strip()

                if href and not href.startswith("http"):
                    if href.startswith("../"):
                        href = href.replace("../", "/kmdj/")
                        href = "https://www.moneydj.com" + href
                    elif not href.startswith("/"):
                        href = "https://www.moneydj.com/" + href
                    else:
                        href = "https://www.moneydj.com" + href

                if href in self.seen_urls:
                    continue
                self.seen_urls.add(href)

                date = time_td.text.strip()
                date = self.standardize_date(date)

                if href:
                    attempt_count += 1
                    print(f"🟡 [{self.name}] 正在爬取第 {attempt_count} 篇: {title[:30]}...")
                    print(f"🔗 連結: {href}")

                    content = self.get_news_content(href, keyword)
                    time.sleep(1)

                    if content and len(content.strip()) >= 200 and self.is_relevant(content, keyword):
                        successful_count += 1
                        print(f"🟢 [{self.name}] 成功獲取內容 ({successful_count}/5)")

                        news_data = {
                            "title": title,
                            "url": href,
                            "date": date,
                            "text": content
                        }
                        news_list.append(news_data)
                    else:
                        print(f"🔴 [{self.name}] 內容獲取失敗、過短或不相關")

            print(f"📊 [{self.name}] 爬蟲統計: 嘗試 {attempt_count} 次，成功獲取 {successful_count} 篇有效內容")
            return news_list

        except Exception as e:
            print(f"🔴 [{self.name}] 爬取新聞時發生錯誤: {str(e)}")
            return []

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
        return self.get_news_content(url, "")