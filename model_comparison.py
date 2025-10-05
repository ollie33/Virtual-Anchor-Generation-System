#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GPT 模型比較工具
比較不同 GPT 模型的效果和 token 使用量
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

# 添加模組路徑
sys.path.append(str(Path(__file__).parent))

from main import VirtualAnchorSystem
from generation.gpt_writer import GPTWriter

class ModelComparison:
    """模型比較器"""
    
    def __init__(self):
        self.results = []
    
    def compare_models(self, stock_name: str, stock_symbol: str, 
                      models: List[str] = None) -> Dict[str, Any]:
        """
        比較不同 GPT 模型的效果
        
        Args:
            stock_name: 股票名稱
            stock_symbol: 股票代號
            models: 要比較的模型列表
            
        Returns:
            Dict: 比較結果
        """
        if models is None:
            models = ["gpt-4o", "gpt-4o-mini", "gpt-3.5-turbo"]
        
        print(f"🔍 開始比較 {stock_name} 的不同 GPT 模型...")
        print(f"📋 比較模型: {', '.join(models)}")
        print("=" * 60)
        
        comparison_results = {
            "stock_name": stock_name,
            "stock_symbol": stock_symbol,
            "timestamp": datetime.now().isoformat(),
            "models": {}
        }
        
        for model in models:
            print(f"\n🤖 測試模型: {model}")
            print("-" * 40)
            
            try:
                # 創建使用指定模型的系統
                config = {
                    "gpt_model": model,
                    "output_dir": f"output/model_comparison/{model}",
                    "news_limit": 5  # 減少新聞數量以節省 token
                }
                
                system = VirtualAnchorSystem(config)
                
                # 運行分析流程
                result = system.run_full_pipeline(stock_name, stock_symbol)
                
                # 提取關鍵信息
                model_result = {
                    "status": result.get("status"),
                    "news_count": result.get("news_count", 0),
                    "filtered_news_count": result.get("filtered_news_count", 0),
                    "chunk_count": result.get("chunk_count", 0),
                    "script_info": {}
                }
                
                # 提取講稿信息
                script_result = result.get("script_result", {})
                if script_result.get("success"):
                    model_result["script_info"] = {
                        "success": True,
                        "model": script_result.get("model", model),
                        "tokens_used": script_result.get("tokens_used", 0),
                        "word_count": len(script_result.get("script", "")),
                        "script_preview": script_result.get("script", "")[:200] + "..."
                    }
                else:
                    model_result["script_info"] = {
                        "success": False,
                        "error": script_result.get("error", "未知錯誤")
                    }
                
                comparison_results["models"][model] = model_result
                
                # 顯示結果摘要
                self._print_model_summary(model, model_result)
                
            except Exception as e:
                print(f"❌ 模型 {model} 測試失敗: {e}")
                comparison_results["models"][model] = {
                    "status": "failed",
                    "error": str(e)
                }
        
        # 保存比較結果
        self._save_comparison_results(comparison_results)
        
        # 顯示比較摘要
        self._print_comparison_summary(comparison_results)
        
        return comparison_results
    
    def _print_model_summary(self, model: str, result: Dict[str, Any]):
        """顯示單個模型的結果摘要"""
        print(f"📊 {model} 結果摘要:")
        print(f"   狀態: {result.get('status', 'unknown')}")
        print(f"   新聞數量: {result.get('news_count', 0)}")
        print(f"   文本塊數量: {result.get('chunk_count', 0)}")
        
        script_info = result.get("script_info", {})
        if script_info.get("success"):
            print(f"   講稿生成: 成功")
            print(f"   Token 使用量: {script_info.get('tokens_used', 0)}")
            print(f"   字數: {script_info.get('word_count', 0)}")
        else:
            print(f"   講稿生成: 失敗 - {script_info.get('error', '未知錯誤')}")
    
    def _print_comparison_summary(self, results: Dict[str, Any]):
        """顯示比較摘要"""
        print("\n" + "=" * 60)
        print("📊 模型比較摘要")
        print("=" * 60)
        
        models = results.get("models", {})
        
        # 創建比較表格
        print(f"{'模型':<15} {'狀態':<8} {'Token':<8} {'字數':<6} {'新聞':<6} {'文本塊':<6}")
        print("-" * 60)
        
        for model, result in models.items():
            status = result.get("status", "unknown")
            script_info = result.get("script_info", {})
            
            if script_info.get("success"):
                tokens = script_info.get("tokens_used", 0)
                words = script_info.get("word_count", 0)
            else:
                tokens = "N/A"
                words = "N/A"
            
            news_count = result.get("news_count", 0)
            chunk_count = result.get("chunk_count", 0)
            
            print(f"{model:<15} {status:<8} {tokens:<8} {words:<6} {news_count:<6} {chunk_count:<6}")
        
        # 找出最佳模型
        successful_models = {k: v for k, v in models.items() 
                           if v.get("script_info", {}).get("success", False)}
        
        if successful_models:
            print("\n🏆 最佳模型推薦:")
            
            # 按 token 效率排序（字數/token 比例）
            efficiency_scores = {}
            for model, result in successful_models.items():
                script_info = result.get("script_info", {})
                tokens = script_info.get("tokens_used", 1)
                words = script_info.get("word_count", 0)
                efficiency = words / tokens if tokens > 0 else 0
                efficiency_scores[model] = efficiency
            
            sorted_models = sorted(efficiency_scores.items(), key=lambda x: x[1], reverse=True)
            
            for i, (model, efficiency) in enumerate(sorted_models[:3], 1):
                print(f"   {i}. {model}: {efficiency:.2f} 字/token")
    
    def _save_comparison_results(self, results: Dict[str, Any]):
        """保存比較結果"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"model_comparison_{results['stock_name']}_{timestamp}.json"
        filepath = Path("output") / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 比較結果已保存到: {filepath}")

def main():
    """主函數"""
    print("🔬 GPT 模型比較工具")
    print("=" * 50)
    
    # 檢查 API 金鑰
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ 未檢測到 OpenAI API 金鑰")
        print("💡 請設置環境變數 OPENAI_API_KEY")
        return
    
    # 獲取用戶輸入
    stock_name = input("請輸入股票名稱 (例如: 台積電): ").strip()
    if not stock_name:
        print("❌ 股票名稱不能為空")
        return
    
    stock_symbol = input("請輸入股票代號 (例如: 2330.TW，可選): ").strip()
    if not stock_symbol:
        stock_symbol = None
    
    # 選擇要比較的模型
    print("\n可用的 GPT 模型:")
    print("1. gpt-4o (最新，效果最好，成本最高)")
    print("2. gpt-4o-mini (較新，效果好，成本中等)")
    print("3. gpt-3.5-turbo (較舊，效果一般，成本最低)")
    print("4. 自定義模型列表")
    
    choice = input("請選擇比較方式 (1-4): ").strip()
    
    models = []
    if choice == "1":
        models = ["gpt-4o"]
    elif choice == "2":
        models = ["gpt-4o-mini"]
    elif choice == "3":
        models = ["gpt-3.5-turbo"]
    elif choice == "4":
        custom_models = input("請輸入要比較的模型名稱，用逗號分隔: ").strip()
        models = [m.strip() for m in custom_models.split(",") if m.strip()]
    else:
        models = ["gpt-4o", "gpt-4o-mini", "gpt-3.5-turbo"]
    
    # 開始比較
    comparator = ModelComparison()
    results = comparator.compare_models(stock_name, stock_symbol, models)
    
    print("\n🎉 模型比較完成！")

if __name__ == "__main__":
    main()


