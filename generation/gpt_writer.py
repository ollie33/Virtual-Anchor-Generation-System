#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GPT 撰稿模組
與大型語言模型集成，生成財經播報講稿
"""

import json
import time
from typing import Dict, List, Any, Optional
from datetime import datetime
import os

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("❌ OpenAI 未安裝，請安裝 openai 套件")

class GPTWriter:
    """GPT 撰稿器"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        """
        初始化 GPT 撰稿器
        
        Args:
            api_key: OpenAI API 金鑰
            model: 使用的模型名稱
            
        Raises:
            ImportError: 當 OpenAI 套件未安裝時
            ValueError: 當 API 金鑰未提供時
        """
        if not OPENAI_AVAILABLE:
            raise ImportError("OpenAI 套件未安裝，請執行: pip install openai")
        
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError("OpenAI API 金鑰未提供，請設定 OPENAI_API_KEY 環境變數或傳入 api_key 參數")
        
        openai.api_key = self.api_key
        self.client = openai.OpenAI(api_key=self.api_key)
        print(f"✅ OpenAI 客戶端初始化成功，使用模型: {model}")
    
    def generate_script(self, prompt: str, max_tokens: int = 2000, 
                       temperature: float = 0.7) -> Dict[str, Any]:
        """
        生成播報講稿
        
        Args:
            prompt: 提示詞
            max_tokens: 最大生成字數
            temperature: 創造性參數
            
        Returns:
            Dict: 生成結果
            
        Raises:
            Exception: 當 GPT API 調用失敗時
        """
        try:
            print("🔍 正在使用 GPT 生成講稿...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一位專業的財經主播，請根據提示詞生成播報講稿。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=0.9,
                frequency_penalty=0.1,
                presence_penalty=0.1
            )
            
            script = response.choices[0].message.content
            
            result = {
                "success": True,
                "script": script,
                "model": self.model,
                "tokens_used": response.usage.total_tokens,
                "generation_time": datetime.now().isoformat(),
                "prompt": prompt
            }
            
            print(f"✅ GPT 講稿生成成功，使用 {result['tokens_used']} 個 token")
            return result
            
        except Exception as e:
            print(f"❌ GPT 講稿生成失敗: {e}")
            raise Exception(f"GPT 講稿生成失敗: {e}")
    
    
    def generate_script_with_retry(self, prompt: str, max_retries: int = 3, 
                                  **kwargs) -> Dict[str, Any]:
        """
        帶重試機制的講稿生成
        
        Args:
            prompt: 提示詞
            max_retries: 最大重試次數
            **kwargs: 其他參數
            
        Returns:
            Dict: 生成結果
            
        Raises:
            Exception: 當所有重試都失敗時
        """
        last_error = None
        
        for attempt in range(max_retries):
            try:
                result = self.generate_script(prompt, **kwargs)
                return result
                
            except Exception as e:
                last_error = e
                print(f"❌ 第 {attempt + 1} 次嘗試發生錯誤: {e}")
                
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 2
                    print(f"⚠️ 等待 {wait_time} 秒後重試...")
                    time.sleep(wait_time)
        
        print(f"❌ 經過 {max_retries} 次嘗試後仍然失敗")
        raise Exception(f"GPT 講稿生成失敗，已重試 {max_retries} 次。最後錯誤: {last_error}")
    
    def save_script(self, script_result: Dict[str, Any], output_dir: str = "scripts") -> str:
        """
        保存生成的講稿
        
        Args:
            script_result: 講稿生成結果
            output_dir: 輸出目錄
            
        Returns:
            str: 保存的文件路徑
        """
        import os
        from pathlib import Path
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"script_{timestamp}.json"
        filepath = output_path / filename
        
        # 保存結果
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(script_result, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 講稿已保存到: {filepath}")
        return str(filepath)
    
    def get_script_summary(self, script_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        獲取講稿摘要信息
        
        Args:
            script_result: 講稿生成結果
            
        Returns:
            Dict: 摘要信息
        """
        if not script_result.get("success"):
            return {"error": "講稿生成失敗"}
        
        script = script_result.get("script", "")
        
        summary = {
            "word_count": len(script),
            "paragraph_count": script.count('\n\n') + 1,
            "model": script_result.get("model", "unknown"),
            "generation_time": script_result.get("generation_time", ""),
            "tokens_used": script_result.get("tokens_used", 0)
        }
        
        # 分析講稿結構
        if "【" in script and "】" in script:
            summary["has_structure"] = True
            summary["structure_markers"] = [line.strip() for line in script.split('\n') if line.strip().startswith('【')]
        else:
            summary["has_structure"] = False
        
        return summary

class ScriptGenerator:
    """講稿生成器（整合所有功能）"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        """
        初始化講稿生成器
        
        Args:
            api_key: OpenAI API 金鑰
            model: 使用的模型名稱
        """
        from .prompt_generator import PromptGenerator
        
        self.prompt_generator = PromptGenerator()
        self.gpt_writer = GPTWriter(api_key, model)
    
    def generate_financial_script(self, stock_name: str, technical_analysis: Dict[str, Any],
                                 retrieved_chunks: List[Dict[str, Any]], 
                                 style: str = "financial_anchor") -> Dict[str, Any]:
        """
        生成財經播報講稿
        
        Args:
            stock_name: 股票名稱
            technical_analysis: 技術分析結果
            retrieved_chunks: 檢索到的新聞片段
            style: 播報風格
            
        Returns:
            Dict: 生成的講稿
            
        Raises:
            Exception: 當講稿生成失敗時
        """
        try:
            # 生成提示詞
            prompt = self.prompt_generator.generate_anchor_prompt(
                stock_name, technical_analysis, retrieved_chunks, style
            )
            
            # 生成講稿
            script_result = self.gpt_writer.generate_script_with_retry(prompt)
            
            # 添加元數據
            script_result["stock_name"] = stock_name
            script_result["style"] = style
            script_result["technical_analysis"] = technical_analysis
            script_result["retrieved_chunks_count"] = len(retrieved_chunks)
            
            return script_result
            
        except Exception as e:
            print(f"❌ 財經講稿生成失敗: {e}")
            raise Exception(f"財經講稿生成失敗: {e}")
    
    def generate_technical_report(self, stock_name: str, technical_analysis: Dict[str, Any],
                                 retrieved_chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        生成技術分析報告
        
        Args:
            stock_name: 股票名稱
            technical_analysis: 技術分析結果
            retrieved_chunks: 檢索到的新聞片段
            
        Returns:
            Dict: 生成的報告
            
        Raises:
            Exception: 當報告生成失敗時
        """
        try:
            # 生成提示詞
            prompt = self.prompt_generator.generate_technical_prompt(
                stock_name, technical_analysis, retrieved_chunks
            )
            
            # 生成報告
            report_result = self.gpt_writer.generate_script_with_retry(prompt)
            
            # 添加元數據
            report_result["stock_name"] = stock_name
            report_result["report_type"] = "technical_analysis"
            report_result["technical_analysis"] = technical_analysis
            report_result["retrieved_chunks_count"] = len(retrieved_chunks)
            
            return report_result
            
        except Exception as e:
            print(f"❌ 技術分析報告生成失敗: {e}")
            raise Exception(f"技術分析報告生成失敗: {e}")
    
    def generate_market_commentary(self, stock_name: str, technical_analysis: Dict[str, Any],
                                  retrieved_chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        生成市場評論
        
        Args:
            stock_name: 股票名稱
            technical_analysis: 技術分析結果
            retrieved_chunks: 檢索到的新聞片段
            
        Returns:
            Dict: 生成的評論
            
        Raises:
            Exception: 當評論生成失敗時
        """
        try:
            # 生成提示詞
            prompt = self.prompt_generator.generate_market_prompt(
                stock_name, technical_analysis, retrieved_chunks
            )
            
            # 生成評論
            commentary_result = self.gpt_writer.generate_script_with_retry(prompt)
            
            # 添加元數據
            commentary_result["stock_name"] = stock_name
            commentary_result["commentary_type"] = "market_commentary"
            commentary_result["technical_analysis"] = technical_analysis
            commentary_result["retrieved_chunks_count"] = len(retrieved_chunks)
            
            return commentary_result
            
        except Exception as e:
            print(f"❌ 市場評論生成失敗: {e}")
            raise Exception(f"市場評論生成失敗: {e}")