#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
語意標準化模組
統一財經術語表達，提升 RAG 檢索準確性
"""

import re
from typing import List, Dict, Set, Tuple, Any
from collections import defaultdict

class SemanticNormalizer:
    """語意標準化處理器"""
    
    def __init__(self):
        """初始化標準化處理器"""
        self.term_mapping = self._build_term_mapping()
        self.reverse_mapping = self._build_reverse_mapping()
        self.category_mapping = self._build_category_mapping()
        
        print("✅ 語意標準化處理器初始化完成")
        print(f"📚 已載入 {len(self.term_mapping)} 個標準詞彙")
    
    def _build_term_mapping(self) -> Dict[str, List[str]]:
        """建立標準化詞典"""
        return {
            # ===== 技術指標類 =====
            "MA5": ["5日均線", "5日移動平均線", "5日均價", "5日線", "五日線", "五日均線"],
            "MA10": ["10日均線", "10日移動平均線", "10日均價", "10日線", "十日線", "十日均線"],
            "MA20": ["20日均線", "20日移動平均線", "20日均價", "20日線", "月線", "二十日線"],
            "MA60": ["60日均線", "60日移動平均線", "60日均價", "60日線", "季線", "六十日線"],
            "MA120": ["120日均線", "120日移動平均線", "120日均價", "120日線", "半年線"],
            "MA240": ["240日均線", "240日移動平均線", "240日均價", "240日線", "年線"],
            
            "MACD": ["指數平滑異同移動平均線", "MACD指標", "MACD線", "指數平滑異同"],
            "RSI": ["相對強弱指標", "RSI指標", "相對強弱", "強弱指標"],
            "KD": ["隨機指標", "KD指標", "KD線", "隨機"],
            "布林通道": ["布林帶", "布林線", "布林通道", "布林指標", "Bollinger Bands"],
            "威廉指標": ["威廉指標", "威廉線", "W%R", "威廉"],
            
            # ===== 市場狀態類 =====
            "多頭": ["牛市", "上升趨勢", "上漲趨勢", "樂觀", "看多", "多頭市場", "上升市場"],
            "空頭": ["熊市", "下跌趨勢", "下降趨勢", "悲觀", "看空", "空頭市場", "下跌市場"],
            "盤整": ["橫盤", "震盪", "整理", "盤整", "橫向整理", "震盪整理"],
            "突破": ["突破", "衝破", "穿過", "突破關卡", "突破阻力"],
            "跌破": ["跌破", "跌破支撐", "跌破關卡", "跌破防線"],
            "超買": ["超買", "過度買入", "買超", "過熱"],
            "超賣": ["超賣", "過度賣出", "賣超", "過冷"],
            
            # ===== 財報術語類 =====
            "營收": ["營業收入", "營收金額", "營業額", "營收", "營業收入"],
            "獲利": ["利潤", "盈餘", "淨利", "EPS", "每股盈餘", "每股收益"],
            "成長": ["增加", "提升", "擴張", "上升", "增長", "成長"],
            "衰退": ["減少", "下降", "萎縮", "下滑", "衰退", "負成長"],
            "毛利率": ["毛利率", "毛利", "毛利益率", "毛利益"],
            "淨利率": ["淨利率", "淨利", "淨利益率", "淨利益"],
            "ROE": ["股東權益報酬率", "ROE", "權益報酬率", "股東報酬率"],
            "ROA": ["資產報酬率", "ROA", "總資產報酬率"],
            
            # ===== 交易術語類 =====
            "成交量": ["成交量", "成交股數", "交易量", "量能", "量"],
            "成交額": ["成交金額", "成交額", "交易金額", "交易額"],
            "漲停": ["漲停", "漲停板", "漲停價", "漲停限制"],
            "跌停": ["跌停", "跌停板", "跌停價", "跌停限制"],
            "開盤": ["開盤", "開盤價", "開市", "開市價"],
            "收盤": ["收盤", "收盤價", "收市", "收市價"],
            "最高": ["最高", "最高價", "最高點", "高點"],
            "最低": ["最低", "最低價", "最低點", "低點"],
            
            # ===== 投資者類型類 =====
            "外資": ["外資", "外國投資者", "外國資金", "外資法人"],
            "投信": ["投信", "投信公司", "投信法人", "投信資金"],
            "自營商": ["自營商", "自營", "自營商資金", "自營商法人"],
            "散戶": ["散戶", "個人投資者", "小額投資者", "散戶投資者"],
            
            # ===== 融資融券類 =====
            "融資": ["融資", "融資餘額", "融資買進", "融資交易"],
            "融券": ["融券", "融券餘額", "融券賣出", "融券交易"],
            "信用交易": ["信用交易", "融資融券", "信用"],
            
            # ===== 股利相關類 =====
            "股利": ["股利", "股息", "配息", "現金股利", "股票股利"],
            "除權": ["除權", "除權日", "除權基準日"],
            "除息": ["除息", "除息日", "除息基準日"],
            "填權": ["填權", "填權行情", "填權走勢"],
            "填息": ["填息", "填息行情", "填息走勢"],
            
            # ===== 產業術語類 =====
            "供應鏈": ["供應鏈", "產業鏈", "價值鏈", "供應網絡"],
            "產能": ["產能", "生產能力", "產能利用率", "產能擴充"],
            "訂單": ["訂單", "訂單量", "訂單金額", "接單"],
            "客戶": ["客戶", "客戶群", "客戶基礎", "客戶結構"],
            "競爭對手": ["競爭對手", "競爭者", "同業", "對手"],
            
            # ===== 市場情緒類 =====
            "樂觀": ["樂觀", "看好", "正面", "積極", "樂觀預期"],
            "悲觀": ["悲觀", "看壞", "負面", "消極", "悲觀預期"],
            "謹慎": ["謹慎", "保守", "觀望", "謹慎樂觀", "保守預期"],
            "恐慌": ["恐慌", "恐慌性賣出", "恐慌情緒", "恐慌性拋售"],
            "貪婪": ["貪婪", "貪婪性買入", "貪婪情緒", "過度樂觀"],
            
            # ===== 經濟指標類 =====
            "通膨": ["通貨膨脹", "通膨", "物價上漲", "通膨率"],
            "利率": ["利率", "基準利率", "存款利率", "貸款利率"],
            "匯率": ["匯率", "匯價", "外匯匯率", "匯率走勢"],
            "GDP": ["國內生產毛額", "GDP", "經濟成長率", "經濟成長"],
            "失業率": ["失業率", "就業率", "勞動市場", "就業情況"],
            
            # ===== 政策相關類 =====
            "政策": ["政策", "政策面", "政策方向", "政策影響"],
            "法規": ["法規", "法規面", "法規變更", "法規影響"],
            "監管": ["監管", "監管政策", "監管要求", "監管影響"],
            "補助": ["補助", "補助政策", "政府補助", "補助措施"],
            
            # ===== 技術分析類 =====
            "黃金交叉": ["黃金交叉", "金叉", "多頭交叉", "向上交叉"],
            "死亡交叉": ["死亡交叉", "死叉", "空頭交叉", "向下交叉"],
            "支撐": ["支撐", "支撐位", "支撐點", "支撐線"],
            "阻力": ["阻力", "阻力位", "阻力點", "阻力線"],
            "頸線": ["頸線", "頸線位", "頸線突破", "頸線支撐"],
            "趨勢線": ["趨勢線", "趨勢", "趨勢方向", "趨勢分析"],
            
            # ===== 財報時間類 =====
            "季報": ["季報", "季度財報", "Q1", "Q2", "Q3", "Q4", "第一季", "第二季", "第三季", "第四季"],
            "年報": ["年報", "年度財報", "年度報告", "年報"],
            "月報": ["月報", "月度報告", "月報", "月度財報"],
            "財報": ["財報", "財務報告", "財務報表", "財報"],
            
            # ===== 市場分類類 =====
            "主板": ["主板", "主機板", "主要市場", "主要板塊"],
            "創業板": ["創業板", "創業市場", "新創板", "創業板塊"],
            "科技板": ["科技板", "科技股", "科技類股", "科技板塊"],
            "傳產": ["傳產", "傳統產業", "傳統類股", "傳產股"],
            "金融": ["金融", "金融股", "金融類股", "金融板塊"],
            "生技": ["生技", "生技股", "生技類股", "生技板塊"]
        }
    
    def _build_reverse_mapping(self) -> Dict[str, str]:
        """建立反向映射（同義詞 -> 標準詞彙）"""
        reverse_map = {}
        for standard_term, synonyms in self.term_mapping.items():
            for synonym in synonyms:
                reverse_map[synonym] = standard_term
        return reverse_map
    
    def _build_category_mapping(self) -> Dict[str, List[str]]:
        """建立分類映射（標準詞彙 -> 分類）"""
        categories = {
            "技術指標": ["MA5", "MA10", "MA20", "MA60", "MA120", "MA240", "MACD", "RSI", "KD", "布林通道", "威廉指標"],
            "市場狀態": ["多頭", "空頭", "盤整", "突破", "跌破", "超買", "超賣"],
            "財報術語": ["營收", "獲利", "成長", "衰退", "毛利率", "淨利率", "ROE", "ROA"],
            "交易術語": ["成交量", "成交額", "漲停", "跌停", "開盤", "收盤", "最高", "最低"],
            "投資者類型": ["外資", "投信", "自營商", "散戶"],
            "融資融券": ["融資", "融券", "信用交易"],
            "股利相關": ["股利", "除權", "除息", "填權", "填息"],
            "產業術語": ["供應鏈", "產能", "訂單", "客戶", "競爭對手"],
            "市場情緒": ["樂觀", "悲觀", "謹慎", "恐慌", "貪婪"],
            "經濟指標": ["通膨", "利率", "匯率", "GDP", "失業率"],
            "政策相關": ["政策", "法規", "監管", "補助"],
            "技術分析": ["黃金交叉", "死亡交叉", "支撐", "阻力", "頸線", "趨勢線"],
            "財報時間": ["季報", "年報", "月報", "財報"],
            "市場分類": ["主板", "創業板", "科技板", "傳產", "金融", "生技"]
        }
        
        # 建立標準詞彙到分類的映射
        category_map = {}
        for category, terms in categories.items():
            for term in terms:
                if term in self.term_mapping:
                    category_map[term] = category
        
        return category_map
    
    def normalize_text(self, text: str) -> str:
        """
        標準化文本
        
        Args:
            text: 原始文本
            
        Returns:
            str: 標準化後的文本
        """
        if not text:
            return text
        
        normalized_text = text
        
        # 替換同義詞為標準詞彙
        for standard_term, synonyms in self.term_mapping.items():
            for synonym in synonyms:
                # 使用正則表達式確保完整詞彙匹配
                pattern = r'\b' + re.escape(synonym) + r'\b'
                normalized_text = re.sub(pattern, standard_term, normalized_text)
        
        return normalized_text
    
    def get_standard_terms(self, text: str) -> List[str]:
        """
        提取文本中的標準詞彙
        
        Args:
            text: 文本內容
            
        Returns:
            List[str]: 找到的標準詞彙列表
        """
        found_terms = []
        
        for standard_term, synonyms in self.term_mapping.items():
            # 檢查標準詞彙
            if standard_term in text:
                found_terms.append(standard_term)
                continue
            
            # 檢查同義詞
            for synonym in synonyms:
                if synonym in text:
                    found_terms.append(standard_term)
                    break
        
        return list(set(found_terms))  # 去重
    
    def get_terms_by_category(self, text: str, category: str = None) -> Dict[str, List[str]]:
        """
        按分類提取標準詞彙
        
        Args:
            text: 文本內容
            category: 指定分類（可選）
            
        Returns:
            Dict[str, List[str]]: 分類 -> 詞彙列表的映射
        """
        standard_terms = self.get_standard_terms(text)
        
        if category:
            # 只返回指定分類的詞彙
            return {
                category: [term for term in standard_terms 
                          if term in self.category_mapping and self.category_mapping[term] == category]
            }
        else:
            # 返回所有分類的詞彙
            categorized_terms = defaultdict(list)
            for term in standard_terms:
                if term in self.category_mapping:
                    cat = self.category_mapping[term]
                    categorized_terms[cat].append(term)
            
            return dict(categorized_terms)
    
    def get_text_analysis(self, text: str) -> Dict[str, Any]:
        """
        獲取文本的語意分析結果
        
        Args:
            text: 文本內容
            
        Returns:
            Dict: 包含標準化文本、標準詞彙、分類等信息的字典
        """
        normalized_text = self.normalize_text(text)
        standard_terms = self.get_standard_terms(text)
        categorized_terms = self.get_terms_by_category(text)
        
        return {
            "original_text": text,
            "normalized_text": normalized_text,
            "standard_terms": standard_terms,
            "categorized_terms": categorized_terms,
            "total_standard_terms": len(standard_terms),
            "categories_count": len(categorized_terms)
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """獲取標準化詞典統計信息"""
        total_terms = len(self.term_mapping)
        total_synonyms = sum(len(synonyms) for synonyms in self.term_mapping.values())
        total_categories = len(set(self.category_mapping.values()))
        
        return {
            "total_standard_terms": total_terms,
            "total_synonyms": total_synonyms,
            "total_categories": total_categories,
            "categories": list(set(self.category_mapping.values())),
            "average_synonyms_per_term": total_synonyms / total_terms if total_terms > 0 else 0
        }

def test_normalizer():
    """測試標準化處理器"""
    print("🧪 測試語意標準化處理器")
    print("=" * 50)
    
    normalizer = SemanticNormalizer()
    
    # 測試文本
    test_texts = [
        "台積電股價突破5日均線，MACD指標顯示多頭趨勢，營收成長強勁",
        "聯發科跌破20日線，RSI進入超賣區間，外資持續賣超",
        "台股今日開盤走高，成交量放大，投信買超，市場情緒樂觀",
        "半導體產業供應鏈完整，產能利用率高，訂單能見度佳"
    ]
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n📝 測試文本 {i}: {text}")
        analysis = normalizer.get_text_analysis(text)
        
        print(f"✅ 標準化後: {analysis['normalized_text']}")
        print(f"🔍 標準詞彙: {', '.join(analysis['standard_terms'])}")
        print(f"📊 分類統計: {analysis['categories_count']} 個分類")
        
        for category, terms in analysis['categorized_terms'].items():
            print(f"   {category}: {', '.join(terms)}")
    
    # 顯示統計信息
    print("\n📈 詞典統計信息:")
    stats = normalizer.get_statistics()
    for key, value in stats.items():
        if key != "categories":
            print(f"   {key}: {value}")
    
    print(f"   categories: {', '.join(stats['categories'])}")

if __name__ == "__main__":
    test_normalizer()
