import re
import jieba
import jieba.analyse
from typing import List, Dict, Set
from datetime import datetime, timedelta
from crawler import NewsItem

class NewsFilter:
    """新聞過濾器"""

    def __init__(self):
        # 金融相關關鍵字 (保持 Set 以提高查找效率)
        self.finance_keywords = {
            '股價', '股票', '投資', '財經', '股市', '證券', '基金', '理財',
            '營收', '獲利', '虧損', '股利', '股息', '配息', '除權', '除息',
            '漲停', '跌停', '開盤', '收盤', '成交量', '成交額', '市值',
            '外資', '投信', '自營商', '融資', '融券', '信用交易',
            '財報', '季報', '年報', 'EPS', '本益比', '股價淨值比',
            '技術分析', '均線', 'MACD', 'KD', 'RSI', '布林通道',
            '產業', '供應鏈', '客戶', '訂單', '產能', '擴廠'
        }

        # 無關內容關鍵字 (保持 Set)
        self.irrelevant_keywords = {
            '八卦', '緋聞', '美食', '旅遊', '娛樂', '體育',
            '社會', '犯罪', '車禍', '火災', '地震', '颱風', 
            '購物', '優惠', '折扣', '抽獎', '展覽', '疫情'
        }

        # 初始化 jieba (確保載入自訂詞典)
        self._init_jieba()

# NewsFilter 類別內部
    def _init_jieba(self):
        """初始化 jieba 並載入金融詞彙和標準詞"""
        try:
            jieba.initialize()


            # 2. 從 SemanticNormalizer 複製過來的標準詞彙列表
            #    (理想情況下應從外部配置或傳入，此處為簡化示例)
            semantic_normalizer_standard_terms = [
                # == 公司實體 ==
                "南亞科 (2408.TW)", "華邦電 (2344.TW)", "旺宏 (2337.TW)", "力積電 (6770.TW)",
                "世界先進 (5347.TW)", "聯電 (2303.TW)", "台勝科 (3532.TW)", "環球晶 (6488.TW)",
                "合晶 (6182.TW)", "中美晶 (5483.TW)", "台達電 (2308.TW)", "聯詠 (3034.TW)",
                "瑞昱 (2379.TW)", "日月光投控 (3711.TW)", "國泰金 (2882.TW)", "富邦金 (2881.TW)",
                "中信金 (2891.TW)", "兆豐金 (2886.TW)", "玉山金 (2884.TW)", "開發金 (2883.TW)",
                "華碩 (2357.TW)", "宏碁 (2353.TW)", "技嘉 (2376.TW)", "緯創 (3231.TW)",
                "和碩 (4938.TW)", "英業達 (2356.TW)", "光寶科 (2301.TW)", "台泥 (1101.TW)",
                "亞泥 (1102.TW)", "長榮 (2603.TW)", "陽明 (2609.TW)", "萬海 (2615.TW)",
                "仁寶 (2324.TW)", "台新金 (2887.TW)", "中鋼 (2002.TW)",
                "台積電 (2330.TW)", "聯發科 (2454.TW)", "鴻海 (2317.TW)", "廣達 (2382.TW)",
                "中華電 (2412.TW)", "台灣大 (3045.TW)", "遠傳 (4904.TW)", "大立光 (3008.TW)",
                "矽力-KY (6415.TW)", "欣興 (3037.TW)", "台灣50 (0050.TW)",
                # == 台灣市場術語 ==
                "三大法人", "法說會", "當沖", "存股", "除權息", "量縮", "爆量", "股東會",
                # == 技術指標 ==
                "MA5", "MA10", "MA20", "MA60", "MA120", "MA240", "MACD", "RSI", "KD",
                "布林通道", "威廉指標",
                # == 市場狀態 ==
                "多頭", "空頭", "盤整", "突破", "跌破", "超買", "超賣",
                # == 財報術語 ==
                "營收", "獲利", "成長", "衰退", "毛利率", "淨利率", "ROE", "ROA", "EPS",
                # == 交易術語 ==
                "成交量", "成交額", "漲停", "跌停", "開盤", "收盤", "最高", "最低",
                # == 投資者類型 ==
                "外資", "投信", "自營商", "散戶",
                # == 融資融券 ==
                "融資", "融券", "信用交易",
                # == 股利相關 ==
                "股利", "除權", "除息", "填權", "填息",
                # == 產業術語 ==
                "供應鏈", "產能", "訂單", "客戶", "競爭對手",
                # == 市場情緒 ==
                "樂觀", "悲觀", "謹慎", "恐慌", "貪婪",
                # == 經濟指標 ==
                "通膨", "利率", "匯率", "GDP", "失業率",
                # == 政策相關 ==
                "政策", "法規", "監管", "補助",
                # == 技術分析 ==
                "黃金交叉", "死亡交叉", "支撐", "阻力", "頸線", "趨勢線",
                # == 財報時間 ==
                "季報", "年報", "月報", "財報",
                # == 市場分類 ==
                "主板", "創業板", "科技板", "傳產", "金融", "生技"
            ]
            for word in semantic_normalizer_standard_terms:
                # 增加詞頻，讓 jieba 更傾向於不切開它
                jieba.add_word(word, freq=1000) # 可以調整 freq

            print("✅ Jieba 初始化完成 (NewsFilter)，已載入自訂詞彙")
        except ImportError:
            print("⚠️ jieba 未安裝，部分過濾功能可能受限")
        except Exception as e:
            print(f"❌ Jieba 初始化失敗 (NewsFilter): {e}")


    def filter_news(self, news_list: List[NewsItem], stock_name: str,
                      min_length: int = 100, max_length: int = 5000) -> List[NewsItem]:
        """過濾新聞列表"""
        print(f"🔍 開始過濾 {len(news_list)} 篇新聞 (使用 Jieba 精確匹配)...")
        filtered_news = []
        for i, news in enumerate(news_list):
            print(f"📰 正在過濾第 {i+1}/{len(news_list)} 篇新聞...")
            if self._is_relevant_news(news, stock_name, min_length, max_length):
                cleaned_news = self._clean_news_content(news)
                filtered_news.append(cleaned_news)
                print(f"✅ 保留: {news.title[:50]}...")
            else:
                print(f"❌ 過濾: {news.title[:50]}...")
        print(f"🎉 過濾完成！從 {len(news_list)} 篇過濾到 {len(filtered_news)} 篇")
        return filtered_news


    def _is_relevant_news(self, news: NewsItem, stock_name: str,
                          min_length: int, max_length: int) -> bool:
        """判斷新聞是否相關 (使用 Jieba 精確匹配)"""

        # 0. 基本檢查 (長度、空內容)
        if not news or not news.text or len(news.text) < 10:
            print("   (原因: 內容過短或無效)")
            return False

        # --- 使用 Jieba 進行分詞 (只做一次，提高效率) ---
        try:
            title_words = set(jieba.cut(news.title))
            text_words = set(jieba.cut(news.text))
            all_words = title_words.union(text_words)
        except Exception as e:
            print(f"   (警告: Jieba 分詞失敗 - {e})")
            # 記錄更詳細的信息，方便追蹤問題來源
            print(f"   (失敗新聞 Title: {news.title[:50]}...)")
            print(f"   (失敗新聞 URL: {news.url})")
            print("   (決策: 因無法準確分詞，直接過濾)")
            return False # 直接返回 False，丟棄該新聞

        # 1. 檢查是否包含股票名稱 (精確匹配)
        if stock_name in title_words or stock_name in text_words:
            print("   (原因: 包含股票名稱)")
            return True

        # 2. 檢查是否包含明顯無關內容 (精確匹配)
        if bool(all_words.intersection(self.irrelevant_keywords)):
            print("   (原因: 包含無關關鍵字)")
            return False # 如果包含無關詞，直接判斷為不相關

        # 3. 檢查是否為金融相關內容 (精確匹配)
        if bool(all_words.intersection(self.finance_keywords)):
            print("   (原因: 包含金融關鍵字)")
            return True # 只要包含金融關鍵字，且不包含無關詞，就保留


        print("   (原因: 未匹配任何保留規則)")
        return False # 如果以上條件都不滿足，則過濾

# FIXME: 以下函式在 _is_relevant_news 中已整合，確認沒被其他函式呼叫就可以刪除
    def _contains_finance_keywords(self, title: str, text: str) -> bool:
        """(此函式在 _is_relevant_news 中已整合，但保留供獨立調用)
           檢查是否包含金融關鍵字 (使用 Jieba 精確匹配)"""
        try:
            combined_text = f"{title} {text}"
            words = set(jieba.cut(combined_text))
            return bool(words.intersection(self.finance_keywords))
        except Exception as e:
            print(f"   (警告: Jieba 分詞失敗於 _contains_finance_keywords - {e})")
            # 退回舊方法
            return any(keyword in combined_text for keyword in self.finance_keywords)

# FIXME: 以下函式在 _is_relevant_news 中已整合，確認沒被其他函式呼叫就可以刪除
    def _contains_irrelevant_keywords(self, title: str, text: str) -> bool:
        """(此函式在 _is_relevant_news 中已整合，但保留供獨立調用)
           檢查是否包含無關關鍵字 (使用 Jieba 精確匹配)"""
        try:
            combined_text = f"{title} {text}"
            words = set(jieba.cut(combined_text))
            return bool(words.intersection(self.irrelevant_keywords))
        except Exception as e:
            print(f"   (警告: Jieba 分詞失敗於 _contains_irrelevant_keywords - {e})")
            # 退回舊方法
            return any(keyword in combined_text for keyword in self.irrelevant_keywords)

    def _has_good_content_quality(self, text: str) -> bool:
        # ... (您原有的 jieba.analyse.extract_tags 邏輯) ...
        # 注意：這裡使用的 jieba 實例也會受益於 _init_jieba 加入的詞彙
        try:
             keywords = jieba.analyse.extract_tags(text, topK=20, withWeight=True)
             finance_weight = sum(weight for keyword, weight in keywords if keyword in self.finance_keywords)
             return finance_weight > 0.1
        except Exception as e:
             print(f"   (警告: Jieba 分析失敗於 _has_good_content_quality - {e})")
             return False # 分析失敗時保守處理

    def _clean_news_content(self, news: NewsItem) -> NewsItem:
        # ... (保持您原有的 _clean_text 和 _standardize_date 邏輯) ...
        cleaned_title = self._clean_text(news.title)
        cleaned_text = self._clean_text(news.text)
        standardized_date = self._standardize_date(news.date)
        return NewsItem(
            title=cleaned_title, text=cleaned_text, url=news.url,
            date=standardized_date, source=news.source
        )

    def _clean_text(self, text: str) -> str:
        # ... (保持您原有的 re.sub 邏輯，但可考慮微調特殊符號部分) ...
        if not text: return text
        text = re.sub(r'\s+', ' ', text).strip()
        # 微調：保留數字和常用金融符號 .,%+- $ (您可以根據需要增減)
        text = re.sub(r'[^\w\s\u4e00-\u9fff\u3000-\u303f\uff00-\uffef.,%+\-$]', '', text)
        ad_patterns = [r'廣告', r'贊助', r'點擊', r'訂閱', r'分享', r'按讚', r'追蹤']
        for pattern in ad_patterns: text = re.sub(pattern, '', text)
        return text.strip()

    def _standardize_date(self, date_str: str) -> str:
        # ... (保持您原有的日期解析邏輯) ...
        if not date_str: return datetime.now().strftime("%Y-%m-%d")
        try:
            date_patterns = [
                 r'(\d{4})/(\d{1,2})/(\d{1,2})', r'(\d{1,2})/(\d{1,2})/(\d{4})',
                 r'(\d{4})-(\d{1,2})-(\d{1,2})', r'(\d{1,2})-(\d{1,2})-(\d{4})',
                 r'(\d{4})年(\d{1,2})月(\d{1,2})日', r'(\d{1,2})月(\d{1,2})日(\d{4})年'
            ]
            for pattern in date_patterns:
                 match = re.search(pattern, date_str)
                 if match:
                     groups = match.groups()
                     year, month, day = (groups[0], groups[1], groups[2]) if len(groups[0]) == 4 else (groups[2], groups[1], groups[0])
                     dt = datetime(int(year), int(month), int(day))
                     # 添加日期合理性檢查 (例如: 不超過今天)
                     if dt <= datetime.now() + timedelta(days=1): # 允許明天
                           return dt.strftime("%Y-%m-%d")
            # 嘗試直接解析 ISO 格式或常見格式
            try: return datetime.fromisoformat(date_str.split()[0]).strftime("%Y-%m-%d")
            except: pass
            try: return datetime.strptime(date_str.split()[0], '%Y%m%d').strftime("%Y-%m-%d")
            except: pass

            print(f"   (警告: 無法解析日期 '{date_str}', 使用今天)")
            return datetime.now().strftime("%Y-%m-%d")
        except Exception as e:
            print(f"   (警告: 標準化日期時出錯 '{date_str}' - {e}, 使用今天)")
            return datetime.now().strftime("%Y-%m-%d")


    def _is_high_quality_news(self, title: str, text: str) -> bool:
        # ... (您原有的邏輯，但建議也改用 Jieba 精確匹配) ...
        try:
            combined_text = f"{title} {text}"
            words = set(jieba.cut(combined_text))
            high_value_keywords = {
                '營收', '財報', '季報', '年報', '獲利', '成長', '展望', '預期',
                '技術', '研發', '創新', '合作', '投資', '擴廠', '產能', '訂單',
                '客戶', '市場', '分析', '評論', '預測', '趨勢', '政策', '法規'
            }
            high_value_count = len(words.intersection(high_value_keywords))
            return high_value_count >= 2
        except Exception as e:
            print(f"   (警告: Jieba 分析失敗於 _is_high_quality_news - {e})")
            return False

    def get_filtering_stats(self, original_count: int, filtered_count: int) -> Dict:
        # ... (保持不變) ...
        return {
            "original_count": original_count, "filtered_count": filtered_count,
            "filtered_out_count": original_count - filtered_count,
            "retention_rate": round(filtered_count / original_count * 100, 2) if original_count > 0 else 0
        }

# ContentAnalyzer 類別保持不變
class ContentAnalyzer:
     """內容分析器"""
     def __init__(self, filter_instance: NewsFilter): 
        # 不再自己創建，而是使用傳入的實例
        self.filter = filter_instance 

     def analyze_news_content(self, news_list: List[NewsItem]) -> Dict:
         """分析新聞內容特徵"""
         # ... (保持您原有的統計和 jieba.analyse.extract_tags 邏輯) ...
         if not news_list: return {}
         total_length = sum(len(news.text) for news in news_list)
         avg_length = total_length / len(news_list) if news_list else 0
         source_distribution = {}
         date_distribution = {}
         for news in news_list:
             source_distribution[news.source] = source_distribution.get(news.source, 0) + 1
             date_distribution[news.date] = date_distribution.get(news.date, 0) + 1

         keywords = []
         try:
              all_text = " ".join([f"{news.title} {news.text}" for news in news_list])
              if all_text: # 確保有文本才提取
                   keywords = jieba.analyse.extract_tags(all_text, topK=20, withWeight=True)
         except Exception as e:
              print(f"   (警告: Jieba 提取關鍵字失敗 - {e})")

         return {
             "total_news": len(news_list),
             "average_length": round(avg_length, 2),
             "source_distribution": source_distribution,
             "date_distribution": date_distribution,
             "top_keywords": keywords
         }

