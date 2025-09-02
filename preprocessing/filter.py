#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
資料前處理與過濾模組
清理爬取資料，排除與股票無關或冗餘內容
"""

import re
import jieba
import jieba.analyse
from typing import List, Dict, Set
from datetime import datetime, timedelta
from crawler import NewsItem

class NewsFilter:
    """新聞過濾器"""
    
    def __init__(self):
        # 金融相關關鍵字
        self.finance_keywords = {
            '股價', '股票', '投資', '財經', '股市', '證券', '基金', '理財',
            '營收', '獲利', '虧損', '股利', '股息', '配息', '除權', '除息',
            '漲停', '跌停', '開盤', '收盤', '成交量', '成交額', '市值',
            '外資', '投信', '自營商', '融資', '融券', '信用交易',
            '財報', '季報', '年報', 'EPS', '本益比', '股價淨值比',
            '技術分析', '均線', 'MACD', 'KD', 'RSI', '布林通道',
            '產業', '供應鏈', '客戶', '訂單', '產能', '擴廠'
        }
        
        # 無關內容關鍵字
        self.irrelevant_keywords = {
            '八卦', '緋聞', '美食', '旅遊', '娛樂', '體育', '政治',
            '社會', '犯罪', '車禍', '火災', '地震', '颱風', '疫情',
            '購物', '優惠', '折扣', '抽獎', '活動', '展覽'
        }
        
        # 停用詞
        self.stop_words = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人',
            '都', '一', '一個', '上', '也', '很', '到', '說', '要', '去',
            '你', '會', '著', '沒有', '看', '好', '自己', '這', '那', '他',
            '她', '它', '們', '這個', '那個', '這些', '那些', '什麼', '怎麼',
            '為什麼', '因為', '所以', '但是', '如果', '雖然', '然後', '現在',
            '今天', '明天', '昨天', '時候', '時間', '地方', '東西', '事情'
        }
        
        # 初始化 jieba
        jieba.initialize()
    
    def filter_news(self, news_list: List[NewsItem], stock_name: str, 
                    min_length: int = 100, max_length: int = 5000) -> List[NewsItem]:
        """
        過濾新聞列表
        
        Args:
            news_list: 原始新聞列表
            stock_name: 股票名稱
            min_length: 最小內容長度
            max_length: 最大內容長度
            
        Returns:
            List[NewsItem]: 過濾後的新聞列表
        """
        print(f"🔍 開始過濾 {len(news_list)} 篇新聞...")
        
        filtered_news = []
        
        for i, news in enumerate(news_list):
            print(f"📰 正在過濾第 {i+1}/{len(news_list)} 篇新聞...")
            
            if self._is_relevant_news(news, stock_name, min_length, max_length):
                # 清理和標準化內容
                cleaned_news = self._clean_news_content(news)
                filtered_news.append(cleaned_news)
                print(f"✅ 保留: {news.title[:50]}...")
            else:
                print(f"❌ 過濾: {news.title[:50]}...")
        
        print(f"🎉 過濾完成！從 {len(news_list)} 篇過濾到 {len(filtered_news)} 篇")
        return filtered_news
    
    def _is_relevant_news(self, news: NewsItem, stock_name: str, 
                          min_length: int, max_length: int) -> bool:
        """判斷新聞是否相關 - 放寬規則，只要與股票相關就保留"""
        
        # 1. 檢查內容長度（進一步降低要求）
        if len(news.text) < 10:  # 從 20 降低到 10
            return False
        
        # 2. 檢查標題是否包含股票名稱（優先保留）
        if stock_name in news.title:
            return True
        
        # 3. 檢查內容是否包含股票名稱（優先保留）
        if stock_name in news.text:
            return True
        
        # 4. 檢查是否為金融相關內容（降低門檻）
        if self._contains_finance_keywords(news.title, news.text):
            return True
        
        # 5. 檢查是否包含明顯無關內容（保留這個檢查）
        if self._contains_irrelevant_keywords(news.title, news.text):
            return False
        
        # 6. 如果包含通用財經關鍵字，也保留（適用於所有股票）
        general_finance_keywords = {'財經', '股市', '投資', '股價', '財報', '營收', '獲利', '成長', 
                                   '公告', '股利', '除權', '除息', '漲停', '跌停', '成交量', '成交額'}
        combined_text = f"{news.title} {news.text}"
        if any(keyword in combined_text for keyword in general_finance_keywords):
            return True
        
        # 7. 移除高質量財經新聞的嚴格要求，先保留所有相關內容
        # if self._is_high_quality_news(news.title, news.text):
        #     return True
        
        # 8. 降低長度要求，保留更多內容
        if len(news.text) > 50:  # 從 200 降低到 50
            return True
        
        # 9. 暫時移除低價值內容的過濾，先保留所有相關內容
        # low_value_keywords = {'權證', '認購', '終止', '上市', '排行', '404', '移除', '檔案', '目錄'}
        # if any(keyword in news.title or keyword in news.text for keyword in low_value_keywords):
        #     return False
        
        # 10. 如果沒有明顯問題，保留較短的新聞
        if len(news.text) > 20:
            return True
        
        return False
    
    def _contains_finance_keywords(self, title: str, text: str) -> bool:
        """檢查是否包含金融關鍵字"""
        combined_text = f"{title} {text}"
        
        # 計算金融關鍵字出現次數
        finance_count = sum(1 for keyword in self.finance_keywords if keyword in combined_text)
        
        # 降低要求：如果包含1個以上金融關鍵字，認為相關
        return finance_count >= 1
    
    def _contains_irrelevant_keywords(self, title: str, text: str) -> bool:
        """檢查是否包含無關關鍵字"""
        combined_text = f"{title} {text}"
        
        # 檢查是否包含無關關鍵字
        for keyword in self.irrelevant_keywords:
            if keyword in combined_text:
                return True
        
        return False
    
    def _has_good_content_quality(self, text: str) -> bool:
        """檢查內容質量"""
        # 使用 jieba 提取關鍵字
        keywords = jieba.analyse.extract_tags(text, topK=20, withWeight=True)
        
        # 計算金融關鍵字的權重總和
        finance_weight = 0
        for keyword, weight in keywords:
            if keyword in self.finance_keywords:
                finance_weight += weight
        
        # 如果金融關鍵字權重總和超過閾值，認為質量好
        return finance_weight > 0.1
    
    def _clean_news_content(self, news: NewsItem) -> NewsItem:
        """清理新聞內容"""
        # 清理標題
        cleaned_title = self._clean_text(news.title)
        
        # 清理正文
        cleaned_text = self._clean_text(news.text)
        
        # 標準化日期
        standardized_date = self._standardize_date(news.date)
        
        # 創建新的 NewsItem
        return NewsItem(
            title=cleaned_title,
            text=cleaned_text,
            url=news.url,
            date=standardized_date,
            source=news.source
        )
    
    def _clean_text(self, text: str) -> str:
        """清理文本內容"""
        if not text:
            return text
        
        # 移除多餘的空白字符
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符
        text = re.sub(r'[^\w\s\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]', '', text)
        
        # 移除廣告相關文字
        ad_patterns = [
            r'廣告',
            r'贊助',
            r'點擊',
            r'訂閱',
            r'分享',
            r'按讚',
            r'追蹤'
        ]
        
        for pattern in ad_patterns:
            text = re.sub(pattern, '', text)
        
        # 移除多餘的空白
        text = text.strip()
        
        return text
    
    def _standardize_date(self, date_str: str) -> str:
        """標準化日期格式"""
        if not date_str:
            return datetime.now().strftime("%Y-%m-%d")
        
        try:
            # 嘗試解析常見的日期格式
            date_patterns = [
                r'(\d{4})/(\d{1,2})/(\d{1,2})',
                r'(\d{1,2})/(\d{1,2})/(\d{4})',
                r'(\d{4})-(\d{1,2})-(\d{1,2})',
                r'(\d{1,2})-(\d{1,2})-(\d{4})',
                r'(\d{4})年(\d{1,2})月(\d{1,2})日',
                r'(\d{1,2})月(\d{1,2})日(\d{4})年'
            ]
            
            for pattern in date_patterns:
                match = re.search(pattern, date_str)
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
    
    def _is_high_quality_news(self, title: str, text: str) -> bool:
        """檢查是否為高質量財經新聞"""
        combined_text = f"{title} {text}"
        
        # 高價值關鍵字
        high_value_keywords = {
            '營收', '財報', '季報', '年報', '獲利', '成長', '展望', '預期',
            '技術', '研發', '創新', '合作', '投資', '擴廠', '產能', '訂單',
            '客戶', '市場', '分析', '評論', '預測', '趨勢', '政策', '法規'
        }
        
        # 計算高價值關鍵字出現次數
        high_value_count = sum(1 for keyword in high_value_keywords if keyword in combined_text)
        
        # 如果包含2個以上高價值關鍵字，認為是高質量新聞
        return high_value_count >= 2
    
    def get_filtering_stats(self, original_count: int, filtered_count: int) -> Dict:
        """獲取過濾統計信息"""
        return {
            "original_count": original_count,
            "filtered_count": filtered_count,
            "filtered_out_count": original_count - filtered_count,
            "retention_rate": round(filtered_count / original_count * 100, 2) if original_count > 0 else 0
        }

class ContentAnalyzer:
    """內容分析器"""
    
    def __init__(self):
        self.filter = NewsFilter()
    
    def analyze_news_content(self, news_list: List[NewsItem]) -> Dict:
        """分析新聞內容特徵"""
        if not news_list:
            return {}
        
        total_length = sum(len(news.text) for news in news_list)
        avg_length = total_length / len(news_list)
        
        # 統計來源分布
        source_distribution = {}
        for news in news_list:
            source_distribution[news.source] = source_distribution.get(news.source, 0) + 1
        
        # 統計日期分布
        date_distribution = {}
        for news in news_list:
            date_distribution[news.date] = date_distribution.get(news.date, 0) + 1
        
        # 提取關鍵字
        all_text = " ".join([f"{news.title} {news.text}" for news in news_list])
        keywords = jieba.analyse.extract_tags(all_text, topK=20, withWeight=True)
        
        return {
            "total_news": len(news_list),
            "average_length": round(avg_length, 2),
            "source_distribution": source_distribution,
            "date_distribution": date_distribution,
            "top_keywords": keywords
        }
