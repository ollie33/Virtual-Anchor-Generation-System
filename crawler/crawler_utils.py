# -*- coding: utf-8 -*-
"""
爬蟲工具模組 - 統一的功能和標準
"""
import re
import time
import random
from datetime import datetime
from typing import List, Set, Optional
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup


class CrawlerUtils:
    """爬蟲工具類 - 提供統一的功能"""
    
    # 股票別名映射表
    STOCK_ALIASES = {
        "台積電": {"台積電", "tsmc", "台灣積體電路", "2330", "台積", "TSMC"},
        "聯發科": {"聯發科", "mediatek", "mtk", "2454", "聯發", "MTK"},
        "鴻海": {"鴻海", "鴻海精密", "foxconn", "富士康", "2317", "鴻海集團"},
        "聯電": {"聯電", "umc", "聯華電子", "2303", "UMC"},
        "中華電": {"中華電", "中華電信", "chunghwa telecom", "cht", "2412", "中華電信公司"},
        "台達電": {"台達電", "delta", "2308", "台達", "Delta"},
        "大立光": {"大立光", "3008", "大立光電"},
        "華碩": {"華碩", "asus", "2357", "ASUS"},
        "宏碁": {"宏碁", "acer", "2353", "Acer"},
        "南亞科": {"南亞科", "nanya", "2408", "南亞科技"},
        "廣達": {"廣達", "quanta", "2382", "廣達電腦"},
        "仁寶": {"仁寶", "compal", "2324", "仁寶電腦"},
        "和碩": {"和碩", "pegatron", "4938", "和碩聯合"},
        "可成": {"可成", "catcher", "2474", "可成科技"},
        "日月光": {"日月光", "ase", "3711", "日月光半導體"},
        "矽品": {"矽品", "spil", "2325", "矽品精密"},
        "台塑": {"台塑", "formosa plastics", "1301", "台塑企業"},
        "中鋼": {"中鋼", "china steel", "2002", "中國鋼鐵"},
        "台泥": {"台泥", "taiwan cement", "1101", "台灣水泥"},
        "統一": {"統一", "unipresident", "1216", "統一企業"},
        # 美股
        "輝達": {"輝達", "英偉達", "nvidia", "nvda", "NVIDIA"},
        "蘋果": {"蘋果", "apple", "aapl", "Apple"},
        "微軟": {"微軟", "microsoft", "msft", "Microsoft"},
        "亞馬遜": {"亞馬遜", "amazon", "amzn", "Amazon"},
        "谷歌": {"谷歌", "google", "alphabet", "goog", "googl", "Google"},
        "特斯拉": {"特斯拉", "tesla", "tsla", "Tesla"},
        "Meta": {"Meta", "facebook", "fb", "Facebook"},
        "Netflix": {"Netflix", "nflx", "網飛"},
    }
    
    @staticmethod
    def get_stock_aliases(stock_name: str) -> Set[str]:
        """獲取股票的所有別名"""
        stock_name = stock_name.strip()
        if stock_name in CrawlerUtils.STOCK_ALIASES:
            return CrawlerUtils.STOCK_ALIASES[stock_name]
        return {stock_name}
    
    @staticmethod
    def is_relevant_news(title: str, content: str, stock_name: str) -> bool:
        """檢查新聞是否與股票相關 - 統一的相關性檢查"""
        if not title or not stock_name:
            return False
        
        combined_text = f"{title} {content}".lower()
        aliases = CrawlerUtils.get_stock_aliases(stock_name)
        
        # 檢查是否包含任何股票別名
        for alias in aliases:
            if alias.lower() in combined_text:
                return True
        
        return False
    
    @staticmethod
    def standardize_date(date_str: str) -> str:
        """標準化日期格式為 YYYY-MM-DD HH:MM:SS"""
        if not date_str:
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            # 嘗試 ISO 格式
            if 'T' in date_str or 'Z' in date_str:
                date_str = date_str.replace('Z', '+00:00')
                dt = datetime.fromisoformat(date_str)
                return dt.strftime("%Y-%m-%d %H:%M:%S")
            
            # 嘗試 YYYY/MM/DD 或 YYYY-MM-DD
            pattern = r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})(?:\s+(\d{1,2}):(\d{2})(?::(\d{2}))?)?'
            match = re.search(pattern, date_str)
            if match:
                year, month, day, hour, minute, second = match.groups()
                hour = hour or "00"
                minute = minute or "00"
                second = second or "00"
                return f"{year}-{int(month):02d}-{int(day):02d} {int(hour):02d}:{int(minute):02d}:{int(second):02d}"
            
            # 嘗試 DD/MM/YYYY
            pattern = r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})'
            match = re.search(pattern, date_str)
            if match:
                day, month, year = match.groups()
                return f"{year}-{int(month):02d}-{int(day):02d} 00:00:00"
            
            # 嘗試 MM/DD/YYYY
            pattern = r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})'
            match = re.search(pattern, date_str)
            if match:
                month, day, year = match.groups()
                return f"{year}-{int(month):02d}-{int(day):02d} 00:00:00"
            
        except Exception:
            pass
        
        # 如果都無法解析，返回當前時間
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    @staticmethod
    def clean_html_content(html_content: str) -> str:
        """清理HTML內容，移除無用標籤"""
        if not html_content:
            return ""
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 移除無用標籤
        for tag in soup.find_all(['script', 'style', 'nav', 'header', 'footer', 
                                 'aside', 'advertisement', 'ads', 'iframe', 
                                 'noscript', 'form', 'button']):
            tag.decompose()
        
        # 獲取純文字
        text = soup.get_text(separator=' ', strip=True)
        
        # 清理多餘空白
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    @staticmethod
    def extract_article_content(soup: BeautifulSoup, min_length: int = 200) -> Optional[str]:
        """提取文章內容，確保達到最小長度要求"""
        content_selectors = [
            'div.article-content', 'article .article-content',
            'div.news-content', 'div.article-body',
            'article', 'div#content', 'div.content',
            'div.entry-content', 'div.post-content',
            'div.news-text', 'div.article-text'
        ]
        
        for selector in content_selectors:
            node = soup.select_one(selector)
            if node:
                content = CrawlerUtils.clean_html_content(str(node))
                if content and len(content) >= min_length:
                    return content
        
        # 備用方案：尋找最長的文字區塊
        all_divs = soup.find_all('div')
        for div in all_divs:
            content = CrawlerUtils.clean_html_content(str(div))
            if content and len(content) >= min_length:
                return content
        
        return None
    
    @staticmethod
    def get_random_headers() -> dict:
        """獲取隨機的請求頭"""
        user_agents = [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0"
        ]
        
        return {
            "User-Agent": random.choice(user_agents),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache"
        }
    
    @staticmethod
    def safe_request(session: requests.Session, url: str, max_retries: int = 3) -> Optional[requests.Response]:
        """安全的HTTP請求，包含重試機制"""
        for attempt in range(max_retries):
            try:
                response = session.get(url, timeout=15)
                if response.status_code == 200 and len(response.text) > 500:
                    return response
                time.sleep(random.uniform(1, 2))
            except Exception as e:
                print(f"⚠️ 請求失敗 (嘗試 {attempt + 1}/{max_retries}): {e}")
                time.sleep(random.uniform(1, 2))
        
        return None
    
    @staticmethod
    def normalize_url(url: str, base_url: str) -> str:
        """標準化URL"""
        if not url:
            return ""
        
        if url.startswith('http'):
            return url
        
        return urljoin(base_url, url)
    
    @staticmethod
    def extract_domain(url: str) -> str:
        """提取網域"""
        try:
            return urlparse(url).netloc
        except:
            return ""
