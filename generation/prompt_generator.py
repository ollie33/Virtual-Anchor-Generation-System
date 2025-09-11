#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prompt 生成模組
生成智能提示詞用於 GPT 撰稿
"""

from typing import Dict, List, Any, Optional
import json
from datetime import datetime

class PromptGenerator:
    """提示詞生成器"""
    
    def __init__(self):
        """初始化提示詞生成器"""
        self.base_templates = {
            "financial_anchor": {
                "role": "你是一位專業的財經主播，具有豐富的股市分析經驗。",
                "style": "你的播報風格專業、清晰、易懂，適合一般投資大眾收聽。",
                "format": "請以播報稿的形式撰寫，包含開場白、主要內容、結語等部分。",
                "tone": "語氣要專業但親切，避免過於技術性的術語，必要時要解釋專業概念。"
            },
            "technical_analyst": {
                "role": "你是一位資深的技術分析師，專精於股票技術指標分析。",
                "style": "你的分析要客觀、準確，基於數據和技術指標給出專業見解。",
                "format": "請以分析報告的形式撰寫，包含技術面分析、趨勢判斷、風險提示等。",
                "tone": "語氣要專業、客觀，使用準確的技術術語，但也要讓一般投資者能理解。"
            },
            "market_commentator": {
                "role": "你是一位資深的市場評論員，對股市動態有深入觀察。",
                "style": "你的評論要深入淺出，結合基本面、技術面和市場情緒進行分析。",
                "format": "請以市場評論的形式撰寫，包含市場概況、個股分析、投資建議等。",
                "tone": "語氣要生動、有趣，善於用比喻和例子說明複雜概念。"
            }
        }
        
        self.content_templates = {
            "opening": [
                "觀眾朋友大家好，歡迎收看今天的財經播報。",
                "各位投資朋友早安，讓我們一起來看看今天的股市動態。",
                "大家好，我是您的財經主播，今天為您帶來最新的市場分析。"
            ],
            "closing": [
                "以上就是今天的財經播報，感謝您的收看，我們明天再見。",
                "今天的分析就到這裡，投資有風險，入市需謹慎，我們下期再見。",
                "感謝您的關注，記得持續關注我們的財經播報，我們下次見。"
            ]
        }
    
    def generate_anchor_prompt(self, stock_name: str, technical_analysis: Dict[str, Any],
                              retrieved_chunks: List[Dict[str, Any]], 
                              style: str = "financial_anchor") -> str:
        """
        生成財經主播播報稿的提示詞 (優化版 - 減少 token 使用)
        
        Args:
            stock_name: 股票名稱
            technical_analysis: 技術分析結果
            retrieved_chunks: 檢索到的新聞片段
            style: 播報風格
            
        Returns:
            str: 生成的提示詞
        """
        # 獲取基礎模板
        base_template = self.base_templates.get(style, self.base_templates["financial_anchor"])
        
        # 構建精簡的技術分析摘要
        tech_summary = self._format_technical_analysis_optimized(technical_analysis)
        
        # 構建精簡的新聞摘要
        news_summary = self._format_news_chunks_optimized(retrieved_chunks)
        
        # 生成優化後的提示詞 (整合技術分析和新聞)
        prompt = f"""你是一位專業的財經分析師，請為{stock_name}撰寫一份整合性的股票分析報告。

## 技術分析數據：
{tech_summary}

## 相關市場資訊：
{news_summary}

## 分析要求：
1. 以技術分析為主軸，結合相關新聞資訊
2. 分析技術指標與市場消息的關聯性
3. 解釋為什麼會出現這些技術信號
4. 結合新聞分析對股價的影響
5. 給出基於技術面和消息面的綜合判斷
6. 語言要專業但易懂，適合投資者理解
7. 總字數控制在800-1200字
8. 以播報稿格式呈現，包含開場、分析、結論

請將技術分析和新聞資訊有機結合，不要分開敘述，而是讓新聞資訊為技術分析提供支撐和解釋。"""
        
        return prompt.strip()
    
    def generate_technical_prompt(self, stock_name: str, technical_analysis: Dict[str, Any],
                                 retrieved_chunks: List[Dict[str, Any]]) -> str:
        """
        生成技術分析報告的提示詞
        
        Args:
            stock_name: 股票名稱
            technical_analysis: 技術分析結果
            retrieved_chunks: 檢索到的新聞片段
            
        Returns:
            str: 生成的提示詞
        """
        # 構建技術分析摘要
        tech_summary = self._format_technical_analysis(technical_analysis)
        
        # 構建新聞摘要
        news_summary = self._format_news_chunks(retrieved_chunks)
        
        prompt = f"""
你是一位資深的技術分析師，專精於股票技術指標分析。

請根據以下信息，為 {stock_name} 撰寫一份專業的技術分析報告：

## 技術指標數據：
{tech_summary}

## 相關市場信息：
{news_summary}

## 報告要求：
1. 分析各項技術指標的含義
2. 判斷當前趨勢和支撐阻力位
3. 結合市場消息分析技術面
4. 給出具體的買賣建議
5. 提示潛在風險
6. 總字數控制在600-800字
7. 使用專業的技術分析術語

請以技術分析報告的格式撰寫，包含明確的結論和建議。
"""
        
        return prompt.strip()
    
    def generate_market_prompt(self, stock_name: str, technical_analysis: Dict[str, Any],
                              retrieved_chunks: List[Dict[str, Any]]) -> str:
        """
        生成市場評論的提示詞
        
        Args:
            stock_name: 股票名稱
            technical_analysis: 技術分析結果
            retrieved_chunks: 檢索到的新聞片段
            
        Returns:
            str: 生成的提示詞
        """
        # 構建技術分析摘要
        tech_summary = self._format_technical_analysis(technical_analysis)
        
        # 構建新聞摘要
        news_summary = self._format_news_chunks(retrieved_chunks)
        
        prompt = f"""
你是一位資深的市場評論員，對股市動態有深入觀察。

請根據以下信息，為 {stock_name} 撰寫一份生動的市場評論：

## 技術面分析：
{tech_summary}

## 市場動態：
{news_summary}

## 評論要求：
1. 用生動的語言描述市場狀況
2. 結合技術面和消息面進行分析
3. 分析市場情緒和投資者心理
4. 給出實用的投資建議
5. 語言要生動有趣，善用比喻
6. 總字數控制在500-700字
7. 適合一般投資者閱讀

請以市場評論的格式撰寫，要有觀點和見解。
"""
        
        return prompt.strip()
    
    def _format_technical_analysis(self, technical_analysis: Dict[str, Any]) -> str:
        """格式化技術分析信息"""
        if not technical_analysis or "error" in technical_analysis:
            return "技術分析數據不足"
        
        formatted = []
        
        # 基本信息
        if "current_price" in technical_analysis:
            formatted.append(f"當前股價：{technical_analysis['current_price']}")
        
        if "price_change" in technical_analysis:
            change = technical_analysis['price_change']
            pct = technical_analysis.get('price_change_pct', 0)
            formatted.append(f"股價變動：{change} ({pct}%)")
        
        # 技術指標
        if "indicators" in technical_analysis:
            indicators = technical_analysis["indicators"]
            
            # 移動平均線
            if "moving_averages" in indicators:
                ma = indicators["moving_averages"]
                formatted.append(f"移動平均線：MA5={ma['ma5']}, MA20={ma['ma20']}, {ma['signal']}, {ma['trend']}")
            
            # MACD
            if "macd" in indicators:
                macd = indicators["macd"]
                formatted.append(f"MACD指標：{macd['signal']}, {macd['trend']}, MACD線={macd['macd_line']}, 信號線={macd['signal_line']}")
            
            # RSI
            if "rsi" in indicators:
                rsi = indicators["rsi"]
                formatted.append(f"RSI指標：{rsi['value']}, {rsi['signal']}, {rsi['trend']}")
            
            # 布林通道
            if "bollinger_bands" in indicators:
                bb = indicators["bollinger_bands"]
                formatted.append(f"布林通道：{bb['signal']}, {bb['trend']}, 上軌={bb['upper']}, 中軌={bb['middle']}, 下軌={bb['lower']}")
            
            # 成交量
            if "volume" in indicators:
                volume = indicators["volume"]
                formatted.append(f"成交量：{volume['signal']}, {volume['trend']}")
        
        # 綜合分析
        if "summary" in technical_analysis:
            formatted.append(f"綜合分析：{technical_analysis['summary']}")
        
        return "\n".join(formatted) if formatted else "技術分析數據不足"
    
    def _format_technical_analysis_optimized(self, technical_analysis: Dict[str, Any]) -> str:
        """格式化技術分析信息 (優化版 - 減少 token 使用)"""
        if not technical_analysis or "error" in technical_analysis:
            return "數據不足"
        
        formatted = []
        
        # 基本信息 (精簡格式)
        if "current_price" in technical_analysis:
            price = technical_analysis['current_price']
            change = technical_analysis.get('price_change', 0)
            pct = technical_analysis.get('price_change_pct', 0)
            formatted.append(f"股價{price}({change:+g},{pct:+.2f}%)")
        
        # 技術指標 (精簡格式)
        if "indicators" in technical_analysis:
            indicators = technical_analysis["indicators"]
            
            # 移動平均線 (精簡)
            if "moving_averages" in indicators:
                ma = indicators["moving_averages"]
                formatted.append(f"MA5/20: {ma['ma5']}/{ma['ma20']}, {ma['signal']}")
            
            # MACD (精簡)
            if "macd" in indicators:
                macd = indicators["macd"]
                formatted.append(f"MACD: {macd['signal']}({macd['macd_line']:.2f}/{macd['signal_line']:.2f})")
            
            # RSI (精簡)
            if "rsi" in indicators:
                rsi = indicators["rsi"]
                formatted.append(f"RSI: {rsi['value']}, {rsi['trend']}")
            
            # 布林通道 (精簡)
            if "bollinger_bands" in indicators:
                bb = indicators["bollinger_bands"]
                formatted.append(f"布林: {bb['signal']}({bb['upper']:.0f}/{bb['middle']:.0f}/{bb['lower']:.0f})")
            
            # 成交量 (精簡)
            if "volume" in indicators:
                volume = indicators["volume"]
                formatted.append(f"成交量: {volume['signal']}")
        
        # 綜合分析 (精簡)
        if "summary" in technical_analysis:
            summary = technical_analysis['summary']
            # 只保留關鍵信息，去除重複描述
            key_points = []
            if "下降趨勢" in summary:
                key_points.append("下降")
            if "空頭" in summary:
                key_points.append("空頭")
            if "震盪" in summary:
                key_points.append("震盪")
            if key_points:
                formatted.append(f"趨勢: {', '.join(key_points)}")
        
        return "\n".join(formatted) if formatted else "數據不足"
    
    def _format_news_chunks(self, retrieved_chunks: List[Dict[str, Any]]) -> str:
        """格式化新聞片段信息"""
        if not retrieved_chunks:
            return "無相關新聞信息"
        
        formatted = []
        
        for i, chunk in enumerate(retrieved_chunks, 1):
            source = chunk.get('source', '未知來源')
            date = chunk.get('date', '未知日期')
            text = chunk.get('text', '')[:200] + "..." if len(chunk.get('text', '')) > 200 else chunk.get('text', '')
            
            formatted.append(f"{i}. [{source}] {date}\n{text}")
        
        return "\n\n".join(formatted)
    
    def _format_news_chunks_optimized(self, retrieved_chunks: List[Dict[str, Any]]) -> str:
        """格式化新聞片段信息 (優化版 - 專注於技術分析相關性)"""
        if not retrieved_chunks:
            return "無相關市場資訊"
        
        # 只保留最重要的新聞信息，專注於對技術分析的支撐
        formatted = []
        for i, chunk in enumerate(retrieved_chunks[:3]):  # 限制最多3條新聞
            text = chunk.get("text", "")
            source = chunk.get("source", "")
            date = chunk.get("date", "")
            similarity_score = chunk.get("similarity_score", 0)
            
            # 提取關鍵信息，專注於可能影響技術指標的內容
            key_info = self._extract_key_market_info(text)
            
            # 格式：來源+日期+關鍵信息+相關性分數
            if key_info:
                formatted.append(f"{source}({date}): {key_info} [相關性: {similarity_score:.2f}]")
            else:
                # 如果沒有提取到關鍵信息，使用前100個字符
                if len(text) > 100:
                    text = text[:100] + "..."
                formatted.append(f"{source}({date}): {text} [相關性: {similarity_score:.2f}]")
        
        return "\n".join(formatted) if formatted else "無相關市場資訊"
    
    def _extract_key_market_info(self, text: str) -> str:
        """提取可能影響技術分析的關鍵市場信息"""
        # 關鍵詞列表，這些信息可能影響技術指標
        key_terms = [
            "外資", "投信", "自營商", "買超", "賣超", "成交量", "成交金額",
            "漲停", "跌停", "突破", "跌破", "支撐", "阻力", "趨勢",
            "財報", "營收", "獲利", "EPS", "本益比", "股價", "市值",
            "產業", "競爭", "合作", "訂單", "產能", "擴廠", "投資"
        ]
        
        # 尋找包含關鍵詞的句子
        sentences = text.split('。')
        relevant_sentences = []
        
        for sentence in sentences:
            if any(term in sentence for term in key_terms):
                relevant_sentences.append(sentence.strip())
                if len(relevant_sentences) >= 2:  # 最多取2個相關句子
                    break
        
        if relevant_sentences:
            return '。'.join(relevant_sentences) + '。'
        else:
            return ""
    
    def generate_custom_prompt(self, template_type: str, custom_requirements: Dict[str, Any]) -> str:
        """
        生成自定義提示詞
        
        Args:
            template_type: 模板類型
            custom_requirements: 自定義要求
            
        Returns:
            str: 生成的提示詞
        """
        base_template = self.base_templates.get(template_type, self.base_templates["financial_anchor"])
        
        prompt = f"""
{base_template['role']}

{base_template['style']}

{base_template['format']}

{base_template['tone']}

## 自定義要求：
"""
        
        for key, value in custom_requirements.items():
            prompt += f"{key}: {value}\n"
        
        prompt += "\n請根據以上要求撰寫相應內容。"
        
        return prompt.strip()
    
    def get_available_templates(self) -> Dict[str, List[str]]:
        """獲取可用的模板類型"""
        return {
            "base_templates": list(self.base_templates.keys()),
            "content_templates": list(self.content_templates.keys())
        }