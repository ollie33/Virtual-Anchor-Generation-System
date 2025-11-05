#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yahoo 財經新聞爬蟲 - 基於用戶提供的代碼
實現 BaseCrawler 接口
"""

import requests
from bs4 import BeautifulSoup
import urllib.parse
import re
import time
import random
from datetime import datetime
from typing import List, Optional, Set, Dict, Any

from . import BaseCrawler, NewsItem

class YahooCrawler(BaseCrawler):
    """Yahoo 財經新聞爬蟲 - 基於用戶提供的代碼"""
    
    def __init__(self):
        self.name = "Yahoo"
        self.base_url = "https://tw.news.yahoo.com"
        self.session = requests.Session()
        self.session.headers.update(self._get_random_headers())
        self.seen_urls: Set[str] = set()
    
    def _get_random_headers(self) -> Dict[str, str]:
        """獲取隨機請求頭"""
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0'
        ]
        
        return {
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-TW,zh;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
        }
        
    def crawl_news(self, stock_name: str, limit: int = 15, 
                   start_date: Optional[str] = None, 
                   end_date: Optional[str] = None) -> List[NewsItem]:
        """
        爬取 Yahoo 新聞 - 基於用戶提供的代碼
        
        Args:
            stock_name: 股票名稱
            limit: 爬取篇數限制
            start_date: 開始日期 (YYYY-MM-DD 格式)
            end_date: 結束日期 (YYYY-MM-DD 格式)
            
        Returns:
            List[NewsItem]: 新聞列表
        """
        print(f"🔍 開始從Yahoo爬取 {stock_name} 的新聞...")
        
        try:
            all_news = []
                    
            try:
                news_data_list = self._search_news(stock_name, limit)
                
                # 轉換為 NewsItem 格式
                for news_data in news_data_list:
                    if len(all_news) >= limit:
                            break
                        
                    if self._within_date_range(news_data["date"], start_date, end_date):
                        news_item = NewsItem(
                            title=news_data["title"],
                            text=news_data["text"],
                            url=news_data["url"],
                            date=news_data["date"],
                            source="Yahoo"
                        )
                        all_news.append(news_item)
            
            except Exception as e:
                print(f"❌ Yahoo爬取失敗: {e}")
            
            print(f"🎉 Yahoo爬取完成，共獲得 {len(all_news)} 篇相關新聞")
            return all_news
            
        except Exception as e:
            print(f"❌ Yahoo爬取失敗: {e}")
            return []
    
    def is_relevant(self, content: str, stock_name: str) -> bool:
        """關鍵字相關性檢查"""
        if not content:
            return False

        content_lower = content.lower()
        stock_name_lower = stock_name .lower()

        if stock_name_lower in content_lower:
            return True

        variants = {
            '鴻海': ['鴻海精密', 'foxconn', '富士康'],
            '台積電': ['tsmc', '台灣積體電路'],
            '聯發科': ['mediatek'],
            '廣達': ['廣達電腦', 'quanta'],
            '中華電': ['中華電信', 'chunghwa telecom'],
            '聯電': ['umc', '聯華電子']
        }

        if stock_name in variants:
            for variant in variants[stock_name]:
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
      
    
    
    def _search_news(self, stock_name: str, limit: int) -> List[Dict[str, Any]]:
        """搜索新聞
        
        Args:
            stock_name: 股票名稱
            limit: 最大返回數量
            
        Returns:
            List[Dict[str, Any]]: 新聞列表，每則新聞包含標題、內容、URL和日期
            
        注意：
            - 最多嘗試處理30篇新聞
            - 最多返回5篇成功爬取的新聞
        """
        search_url = f"{self.base_url}/search?p={urllib.parse.quote(stock_name)}&fr=news"
        news_list = []
        max_attempts = 30  
        max_success = 5    
        attempt_count = 0  
        
        try:
            response = self.session.get(search_url, timeout=15, headers={
                **self.session.headers,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7',
                'Referer': 'https://tw.news.yahoo.com/'
            })
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
           
            articles = []
            selectors = [
                'div.StreamMegaItem', 
                'div.NewsArticle',   
                'li.js-stream-content',
                'div[data-test-locator="mega"]'
            ]
            
            for selector in selectors:
                articles = soup.select(selector)
                if articles:
                    print(f"🔍 [Yahoo] 找到 {len(articles)} 個新聞連結")
                    break
            
            if not articles:
                print(f"🟡 [Yahoo] 未找到新聞條目，可能是頁面結構已更改")
                return []
            
            # 限制最多處理30篇
            for article in articles[:max_attempts]:
                attempt_count += 1
                if len(news_list) >= max_success:
                    break
                    
                if attempt_count > max_attempts:
                    break
                try:
                    # 嘗試獲取標題和鏈接
                    title_elem = article.select_one('h3 a')
                    if not title_elem:
                        title_elem = article.select_one('a[data-test-locator="headline"]')
                    
                    if not title_elem:
                        continue
                        
                    title = title_elem.get_text(strip=True)
                    url = title_elem.get('href')
                    
                    if not url:
                        continue
                        
                    if not url.startswith('http'):
                        url = urllib.parse.urljoin(self.base_url, url)
                    
                    if url in self.seen_urls:
                        continue
                    
                    # 獲取日期
                    date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    date_elem = article.select_one('time')
                    if date_elem and date_elem.get('datetime'):
                        date_str = date_elem['datetime']
                    else:
                        date_elem = article.select_one('div.source, span[data-test-locator="timestamp"]')
                        if date_elem:
                            date_str = date_elem.get_text(strip=True)
                    
                    date_str = self.standardize_date(date_str)
                    
                    print(f"🟡 [Yahoo] 爬取第 {attempt_count} 篇: {title}")

                    # 獲取內容
                    content = self._get_news_content(url)
                    
                    if not content:
                        print(f"🔴 [Yahoo] 獲取內容錯誤: 無法獲取內容")
                        continue
                        
                    if not self.is_relevant(content, stock_name):
                        print(f"🔴 [Yahoo] 內容無效、過短或不相關")
                        continue
                        
                    news_list.append({
                        'title': title,
                        'text': content,
                        'url': url,
                        'date': date_str
                    })
                    
                    self.seen_urls.add(url)
                    print(f"🟢 [Yahoo] 成功獲取 ({len(news_list)}/{max_success})")
                    
                    time.sleep(1)
                    
                    
                    if len(news_list) >= max_success:
                        break
                        
                except Exception as e:
                    print(f"🔴 [Yahoo] 處理新聞條目時出錯: {str(e)}")
                
                    continue
                                        
        except Exception as e:
            print(f"[Yahoo] 搜索新聞時出錯: {str(e)}")
            import traceback
            print(traceback.format_exc())
            
        return news_list
    
    def _get_news_content(self, url: str) -> Optional[str]:
        try:
            response = self.session.get(
                url, 
                timeout=15,
                headers={
                    **self.session.headers,
                    'Referer': 'https://tw.news.yahoo.com/',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7'
                },
                allow_redirects=True
            )
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for tag in soup.find_all(['script', 'style', 'nav', 'header', 'footer', 'aside', 'iframe', 'img', 'button', 'form']):
                tag.decompose()
            
            content_selectors = [
                'div.caas-body',  # Yahoo 新聞的主要內容區域
                'article',
                'div.article-content',
                'div.content',
                'div.article-body',
                'div.entry-content',
                'div[class*="content"]',
                'div[class*="article"]',
                'div[class*="body"]',
                'div[role="article"]',
                'div[itemprop="articleBody"]'
            ]
            
            content = ""
            for selector in content_selectors:
                try:
                    element = soup.select_one(selector)
                    if element:
                        for unwanted in element.select('.advertisement, .ad, .social-share, .related-news'):
                            unwanted.decompose()
                        
                        text = element.get_text(separator="\n", strip=True)
                        if len(text) > len(content):
                            content = text
                            if len(content) >= 200:  
                                break
                except Exception as e:
                    continue
            
            if not content or len(content) < 200:
                paragraphs = []
                for p in soup.find_all('p'):
                    text = p.get_text(strip=True)
                    if len(text) > 200: 
                        content = text
            
            if content:
                content = re.sub(r'\s+', ' ', content)
                
                footer_phrases = [
                    '更多相關新聞', '相關新聞', '延伸閱讀', '看更多',
                    '更多新聞', '熱門新聞', '你可能還想看', '相關報導',
                    '※ 歡迎投稿', '【更多新聞】', '【相關新聞】',
                    '更多財經相關新聞', '更多財經', '下載APP', '立即下載',
                    '【更多新聞】', '【相關新聞】', '【相關報導】',
                    '【更多財經】', '【財經快訊】', '【財經頭條】',
                    '【即時新聞】', '【最新消息】', '【熱門新聞】',
                    '【焦點新聞】', '【財經焦點】', '【財經要聞】',
                    '【財經快報】', '【財經即時】', '【財經即時報】',
                    '【財經即時新聞】', '【財經即時快報】'
                ]
                
                for phrase in footer_phrases:
                    if phrase in content:
                        content = content.split(phrase)[0].strip()
                
                if len(content) > 2000:
                    content = content[:2000] + "..."
                
                return content

            else:
                print(f"🔴 [Yahoo] 內容無效、過短或不相關")
                return None
            
        except Exception as e:
            print(f"🔴 [Yahoo] 獲取內容錯誤: {str(e)}")
            return ""
    
    def _is_relevant_news(self, title: str, text: str, stock_name: str) -> bool:
        """檢查新聞相關性 (實現 BaseCrawler 抽象方法)
        
        Args:
            title: 新聞標題
            text: 新聞內容
            stock_name: 股票名稱
            
        Returns:
            bool: 如果新聞相關則返回 True，否則返回 False
        """
        if not title or not text:
            return False
        
        return self.is_relevant(f"{title} {text}", stock_name)
        
    def _extract_content(self, url: str) -> str:
        """提取新聞內容 (實現 BaseCrawler 抽象方法)"""
        return self._get_news_content(url, "")
    
    def _within_date_range(self, date_str: str, start_date: Optional[str], end_date: Optional[str]) -> bool:
        """檢查日期是否在指定範圍內"""
        print(f"📅 [Yahoo] 日期範圍: {start_date} 至 {end_date if end_date else '現在'}")
        if start_date is None and end_date is None:
            return True
            
        try:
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
            return False
    


