#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MoneyDJ 財經新聞爬蟲
實現 BaseCrawler 接口
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
import time
import random
import re
from datetime import datetime
from typing import List, Optional
from . import BaseCrawler, NewsItem

class MoneyDJCrawler(BaseCrawler):
    """MoneyDJ 財經新聞爬蟲"""
    
    def __init__(self):
        self.base_url = "https://www.moneydj.com"
        self.search_url = "https://www.moneydj.com/kmdj/search/list.aspx"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
    
    def crawl_news(self, stock_name: str, limit: int = 10, 
                   start_date: Optional[str] = None, 
                   end_date: Optional[str] = None) -> List[NewsItem]:
        """
        爬取 MoneyDJ 新聞
        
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
            # 構建搜尋關鍵字
            search_keywords = self._build_search_keywords(stock_name)
            
            all_news = []
            for keyword in search_keywords[:3]:  # 限制關鍵字數量
                try:
                    news_list = self._search_news(keyword, limit // len(search_keywords), start_date, end_date)
                    all_news.extend(news_list)
                    time.sleep(random.uniform(1, 2))  # 避免過於頻繁
                except Exception as e:
                    print(f"⚠️ 搜尋關鍵字 '{keyword}' 失敗: {e}")
                    continue
            
            # 去重和排序
            unique_news = self._remove_duplicates(all_news)
            unique_news.sort(key=lambda x: x.date, reverse=True)
            
            # 限制數量
            final_news = unique_news[:limit]
            
            print(f"🎉 MoneyDJ 爬取完成，共獲得 {len(final_news)} 篇相關新聞")
            return final_news
            
        except Exception as e:
            print(f"❌ MoneyDJ 爬取失敗: {e}")
            return []
    
    def _build_search_keywords(self, stock_name: str) -> List[str]:
        """構建搜尋關鍵字"""
        keywords = [stock_name]
        
        # 如果是台積電，添加相關關鍵字
        if "台積電" in stock_name or "TSMC" in stock_name.upper():
            keywords.extend(["台積電", "TSMC", "半導體", "晶圓代工"])
        elif "聯發科" in stock_name or "MTK" in stock_name.upper():
            keywords.extend(["聯發科", "MTK", "IC設計", "手機晶片"])
        elif "鴻海" in stock_name or "Foxconn" in stock_name.upper():
            keywords.extend(["鴻海", "Foxconn", "代工", "電子製造"])
        
        return keywords
    
    def _search_news(self, keyword: str, limit: int, 
                     start_date: Optional[str] = None, 
                     end_date: Optional[str] = None) -> List[NewsItem]:
        """搜尋新聞"""
        news_list = []
        
        try:
            # 構建搜尋 URL
            encoded_keyword = quote(keyword)
            search_url = f"{self.search_url}?_Query_={encoded_keyword}&_QueryType_=NW"
            
            print(f"   搜尋 URL: {search_url}")
            
            response = requests.get(search_url, headers=self.headers, timeout=15)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                print(f"⚠️ 搜尋請求失敗，狀態碼: {response.status_code}")
                return news_list
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 找到新聞表格
            news_table = soup.find('table', {'class': 'forumgrid'})
            
            if news_table:
                rows = news_table.find_all('td')
                print(f"   找到表格行數: {len(rows)}")
                
                # 每篇新聞包含2個td:標題 + 時間
                for i in range(0, len(rows), 2):
                    if i + 1 >= len(rows) or len(news_list) >= limit:
                        break
                    
                    title_td = rows[i]
                    time_td = rows[i + 1]
                    
                    a_tag = title_td.find('a')
                    if not a_tag:
                        continue
                    
                    title = a_tag.text.strip()
                    href = a_tag.get('href', '').strip()
                    time_text = time_td.text.strip() if time_td else ""
                    
                    print(f"   處理標題: {title[:50]}...")
                    
                    # 修正連結格式
                    if href and not href.startswith("http"):
                        if href.startswith("/"):
                            href = self.base_url + href
                        else:
                            href = self.base_url + "/" + href
                    
                    if href and title:
                        # 檢查日期範圍
                        parsed_date = self._parse_date(time_text)
                        if start_date and parsed_date < start_date:
                            continue
                        if end_date and parsed_date > end_date:
                            continue
                        
                        # 檢查相關性（放寬規則）
                        if self._is_relevant_news(title, "", keyword):
                            # 提取內容
                            content = self._extract_content(href)
                            if content:
                                news_item = NewsItem(
                                    title=title,
                                    text=content,
                                    url=href,
                                    date=parsed_date,
                                    source="MoneyDJ"
                                )
                                news_list.append(news_item)
                                print(f"     ✅ 添加新聞: {title[:40]}...")
                            else:
                                print(f"     ⚠️ 內容提取失敗: {title[:40]}...")
                        else:
                            print(f"     ❌ 相關性檢查失敗: {title[:40]}...")
            
        except Exception as e:
            print(f"⚠️ 搜尋新聞失敗: {e}")
        
        return news_list
    
    def _is_relevant_news(self, title: str, text: str, stock_name: str) -> bool:
        """檢查新聞相關性 - 放寬規則，只要與股票相關就保留"""
        if not title or not stock_name:
            return False
        
        # 檢查標題是否包含股票名稱
        if stock_name in title:
            return True
        
        # 檢查是否包含股票代號
        stock_codes = self._get_stock_codes(stock_name)
        for code in stock_codes:
            if code in title:
                return True
        
        # 檢查是否為財經相關新聞（保留這個檢查，但降低門檻）
        finance_keywords = ['財經', '股市', '投資', '股價', '財報', '營收', '獲利', '成長']
        if any(keyword in title for keyword in finance_keywords):
            return True
        
        # 移除低價值內容的過濾，先保留所有相關內容
        # 低價值內容過濾器會在系統層級處理
        
        # 如果標題包含通用財經關鍵字，也保留（適用於所有股票）
        general_finance_keywords = {'財經', '股市', '投資', '股價', '財報', '營收', '獲利', '成長', 
                                   '公告', '股利', '除權', '除息', '漲停', '跌停', '成交量', '成交額'}
        if any(keyword in title for keyword in general_finance_keywords):
            return True
        
        # 如果沒有明顯相關性，返回 False
        return False
    
    def _get_stock_codes(self, stock_name: str) -> List[str]:
        """獲取股票代號"""
        stock_code_map = {
            "台積電": ["2330", "TSMC"],
            "聯發科": ["2454", "MTK"],
            "鴻海": ["2317", "Foxconn"],
            "大立光": ["3008"],
            "聯電": ["2303", "UMC"],
            "中華電": ["2412", "CHT"],
            "台達電": ["2308", "Delta"],
            "南亞科": ["2408", "Nanya"],
            "華碩": ["2357", "ASUS"],
            "宏碁": ["2353", "Acer"]
        }
        
        return stock_code_map.get(stock_name, [])
    
    def _parse_date(self, date_text: str) -> str:
        """解析日期文字"""
        if not date_text:
            return datetime.now().strftime("%Y-%m-%d")
        
        try:
            # 嘗試解析常見的日期格式
            date_patterns = [
                r'(\d{4})/(\d{1,2})/(\d{1,2})',
                r'(\d{1,2})/(\d{1,2})/(\d{4})',
                r'(\d{4})-(\d{1,2})-(\d{1,2})',
                r'(\d{1,2})-(\d{1,2})-(\d{4})'
            ]
            
            for pattern in date_patterns:
                match = re.search(pattern, date_text)
                if match:
                    groups = match.groups()
                    if len(groups[0]) == 4:  # 年份在前
                        year, month, day = groups
                    else:  # 年份在後
                        day, month, year = groups
                    
                    return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
            
            # 如果無法解析，返回當前日期
            return datetime.now().strftime("%Y-%m-%d")
            
        except Exception:
            return datetime.now().strftime("%Y-%m-%d")
    
    def _extract_content(self, url: str) -> Optional[str]:
        """提取新聞內容"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.content, "html.parser")
            
            # 提取內容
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
                    if content:
                        return content[:2000] + "..." if len(content) > 2000 else content
            
            # Fallback: 找到全頁面中文字最多的 <div>
            best_text = ""
            best_len = 0
            for div in soup.find_all('div'):
                txt = div.get_text(strip=True)
                if len(txt) > best_len:
                    best_text = txt
                    best_len = len(txt)
            if best_len >= 50:
                return best_text[:2000] + "..." if best_len > 2000 else best_text
            
            # 再退一步：組合標題與可能的摘要文字
            title_tag = soup.find('h1') or soup.find('title')
            summary_tag = soup.find('p')
            combined = " ".join([t.get_text(strip=True) for t in [title_tag, summary_tag] if t])
            if len(combined) >= 50:
                return combined[:2000]
            
            return None
            
        except Exception as e:
            print(f"❌ 提取新聞內容失敗 {url}: {e}")
            return None
    
    def _remove_duplicates(self, news_list: List[NewsItem]) -> List[NewsItem]:
        """去除重複新聞"""
        seen_titles = set()
        unique_news = []
        
        for news in news_list:
            # 簡化標題進行去重
            simple_title = re.sub(r'[^\w\s]', '', news.title.lower())
            if simple_title not in seen_titles:
                seen_titles.add(simple_title)
                unique_news.append(news)
        
        return unique_news
