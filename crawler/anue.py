#爬取鉅亨網（Anue）新聞
import requests
from bs4 import BeautifulSoup
import re
import time
import random
from datetime import datetime, timedelta
from typing import List, Optional
from urllib.parse import quote_plus
import json

from . import BaseCrawler, NewsItem

class AnueCrawler(BaseCrawler):
    """鉅亨網新聞爬蟲"""
    
    def __init__(self):
        self.base_url = "https://www.cnyes.com"
        self.search_url = "https://www.cnyes.com/tw/search"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1"
        }
        
    def crawl_news(self, stock_name: str, limit: int = 10, 
                   start_date: Optional[str] = None, 
                   end_date: Optional[str] = None) -> List[NewsItem]:
        """
        爬取鉅亨網新聞
        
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
            
            print(f"🎉 鉅亨網爬取完成，共獲得 {len(final_news)} 篇相關新聞")
            return final_news
            
        except Exception as e:
            print(f"❌ 鉅亨網爬取失敗: {e}")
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
            encoded_keyword = quote_plus(keyword)
            search_url = f"{self.search_url}?q={encoded_keyword}"
            
            response = requests.get(search_url, headers=self.headers, timeout=15)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                print(f"⚠️ 搜尋請求失敗，狀態碼: {response.status_code}")
                return news_list
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 解析新聞列表
            news_items = soup.find_all('div', class_='news-item') or \
                        soup.find_all('div', class_='item') or \
                        soup.find_all('article')
            
            for item in news_items[:limit]:
                try:
                    news_item = self._parse_news_item(item, keyword, start_date, end_date)
                    if news_item:
                        news_list.append(news_item)
                except Exception as e:
                    continue
            
        except Exception as e:
            print(f"⚠️ 搜尋新聞失敗: {e}")
        
        return news_list
    
    def _parse_news_item(self, item, keyword: str, 
                         start_date: Optional[str] = None, 
                         end_date: Optional[str] = None) -> Optional[NewsItem]:
        """解析新聞項目"""
        try:
            # 嘗試多種可能的標籤結構
            title_elem = item.find('h3') or item.find('h2') or item.find('h1') or \
                        item.find('a', class_='title') or item.find('a')
            
            if not title_elem:
                return None
            
            title = title_elem.get_text(strip=True)
            if not title or len(title) < 5:
                return None
            
            # 檢查相關性
            if not self._is_relevant_news(title, "", keyword):
                return None
            
            # 獲取連結
            link_elem = item.find('a')
            if not link_elem:
                return None
            
            url = link_elem.get('href')
            if url and not url.startswith('http'):
                url = self.base_url + url
            
            # 獲取日期
            date_elem = item.find('time') or item.find('span', class_='date') or \
                        item.find('div', class_='date')
            date_str = date_elem.get_text(strip=True) if date_elem else ""
            parsed_date = self._parse_date(date_str)
            
            # 檢查日期範圍
            if start_date and parsed_date < start_date:
                return None
            if end_date and parsed_date > end_date:
                return None
            
            # 獲取摘要
            summary_elem = item.find('p', class_='summary') or item.find('div', class_='summary') or \
                          item.find('p') or item.find('div', class_='content')
            summary = summary_elem.get_text(strip=True) if summary_elem else ""
            
            # 如果沒有摘要，嘗試從標題生成
            if not summary:
                summary = f"{title} - 相關財經新聞"
            
            return NewsItem(
                title=title,
                text=summary,
                url=url,
                date=parsed_date,
                source="鉅亨網"
            )
            
        except Exception as e:
            return None
    
    def _parse_date(self, date_str: str) -> str:
        """解析日期"""
        if not date_str:
            return datetime.now().strftime("%Y-%m-%d")
        
        try:
            # 嘗試多種日期格式
            date_patterns = [
                r'(\d{4})/(\d{1,2})/(\d{1,2})',
                r'(\d{4})-(\d{1,2})-(\d{1,2})',
                r'(\d{1,2})/(\d{1,2})/(\d{4})',
                r'(\d{1,2})-(\d{1,2})-(\d{4})'
            ]
            
            for pattern in date_patterns:
                match = re.search(pattern, date_str)
                if match:
                    if len(match.group(1)) == 4:  # 年份在前
                        year, month, day = match.groups()
                    else:  # 年份在後
                        day, month, year = match.groups()
                    
                    return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
            
            # 如果都無法解析，返回當前日期
            return datetime.now().strftime("%Y-%m-%d")
            
        except Exception:
            return datetime.now().strftime("%Y-%m-%d")
    
    def _is_relevant_news(self, title: str, text: str, stock_name: str) -> bool:
        """檢查新聞相關性"""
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
        
        # 檢查是否為財經相關新聞
        finance_keywords = ['財經', '股市', '投資', '股價', '財報', '營收', '獲利', '成長']
        if any(keyword in title for keyword in finance_keywords):
            return True
        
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
                'div.article-text',
                'div.news-text',
                'div.article-summary'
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
            
            return content
            
        except Exception as e:
            print(f"❌ 提取新聞內容失敗 {url}: {e}")
            return None