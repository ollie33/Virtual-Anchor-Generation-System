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
                "style": "你的評論要深入淺出，結合基本面、技術面和市場情緒進行分析。",
                "format": "請以播報稿的形式撰寫，包含開場白、主要內容、結語等部分。",
                "tone": "語氣要專業、客觀，使用準確的技術術語，但也要讓一般投資者能理解。"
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
        
        # 生成優化後的提示詞 (固定格式版)
        prompt = f"""你是專業財經主播，為{stock_name}撰寫股票分析報告。

【數據】
技術面：{tech_summary}
消息面：{news_summary}

【固定格式要求】
講稿必須嚴格按照以下四段結構，每段之間用空行分隔：

第一段：以「各位觀眾，大家好，我是今日的財經主播阿翊。」開頭，接著描述當前股價表現和基本數據

第二段：技術指標分析，解釋技術信號

第三段：相關新聞分析，支撐技術判斷

第四段：綜合判斷和投資建議，以「以上就是今日關於「{stock_name}」股票的整合性報告。感謝各位觀眾的收聽，祝大家投資順利，更多財經資訊，請鎖定我們的節目。」結尾

【內容要求】
- 技術指標要口語化說明
- 總字數控制在400字內
- 四段之間要有邏輯連接
- 嚴格按照四段結構，每段之間用空行分隔
- 不要額外分段，保持四段格式"""
        
        return prompt.strip()
    
    
    
    def _format_technical_analysis_optimized(self, technical_analysis: Dict[str, Any]) -> str:
        """格式化技術分析信息 (超精簡版)"""
        if not technical_analysis or "error" in technical_analysis:
            return "數據不足"
        
        parts = []
        
        # 股價信息
        if "current_price" in technical_analysis:
            price = technical_analysis['current_price']
            change = technical_analysis.get('price_change', 0)
            pct = technical_analysis.get('price_change_pct', 0)
            
            # 安全處理數字格式化
            try:
                if isinstance(change, (int, float)):
                    change_str = f"{change:+g}"
                else:
                    change_str = str(change)
            except:
                change_str = str(change)
                
            try:
                if isinstance(pct, (int, float)):
                    pct_str = f"{pct:+.1f}"
                else:
                    pct_str = str(pct)
            except:
                pct_str = str(pct)
            
            parts.append(f"{price}({change_str},{pct_str}%)")
        
        # 關鍵指標
        if "indicators" in technical_analysis:
            indicators = technical_analysis["indicators"]
            
            # 只保留最重要的指標
            if "moving_averages" in indicators:
                ma = indicators["moving_averages"]
                parts.append(f"MA{ma['signal']}")
            
            if "macd" in indicators:
                macd = indicators["macd"]
                parts.append(f"MACD{macd['signal']}")
            
            if "rsi" in indicators:
                rsi = indicators["rsi"]
                try:
                    if isinstance(rsi['value'], (int, float)):
                        parts.append(f"RSI{rsi['value']:.0f}({rsi.get('trend', 'N/A')})")
                    else:
                        parts.append(f"RSI{rsi['value']}({rsi.get('trend', 'N/A')})")
                except:
                    parts.append(f"RSI{rsi.get('value', 'N/A')}({rsi.get('trend', 'N/A')})")
            
            if "bollinger_bands" in indicators:
                bb = indicators["bollinger_bands"]
                parts.append(f"布林{bb['signal']}")
            
            if "volume" in indicators:
                volume = indicators["volume"]
                parts.append(f"量{volume['signal']}")
        
        return " ".join(parts) if parts else "數據不足"
    
    
    def _format_news_chunks_optimized(self, retrieved_chunks: List[Dict[str, Any]]) -> str:
        """格式化新聞片段信息 (超精簡版)"""
        if not retrieved_chunks:
            return "無相關資訊"
        
        # 只保留最重要的新聞信息
        formatted = []
        for chunk in retrieved_chunks[:2]:  # 限制最多2條新聞
            text = chunk.get("text", "")
            source = chunk.get("source", "")
            date = chunk.get("date", "")
            
            # 提取關鍵信息
            key_info = self._extract_key_market_info(text)
            
            if key_info:
                # 精簡格式：來源+關鍵信息
                formatted.append(f"{source}: {key_info}")
            elif text:
                # 如果沒有關鍵信息，使用前50個字符
                text = text[:50] + "..." if len(text) > 50 else text
                formatted.append(f"{source}: {text}")
        
        return " | ".join(formatted) if formatted else "無相關資訊"
    
    def _extract_key_market_info(self, text: str) -> str:
        """提取可能影響技術分析的關鍵市場信息"""
        # 關鍵詞列表，這些信息可能影響技術指標
        key_terms = [
            "外資", "投信", "自營商", "買超", "賣超", "成交量", "成交金額",
            "漲停", "跌停", "突破", "跌破", "支撐", "阻力", "趨勢",
            "財報", "營收", "獲利", "EPS", "本益比", "股價", "市值",
            "產業", "競爭", "合作", "訂單", "產能", "擴廠", "投資"
        ]
        
        # 如果文本為空，返回空字符串
        if not text or text.strip() == "":
            return ""
        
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