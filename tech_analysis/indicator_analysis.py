#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技術分析模組
計算股票技術指標並生成分析報告
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import yfinance as yf
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import rcParams
import seaborn as sns

# 設置中文字體
rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False

class TechnicalAnalyzer:
    """技術分析器"""
    
    def __init__(self):
        """初始化技術分析器"""
        self.indicators = {}
    
    def get_stock_data(self, stock_symbol: str, days: int = 90) -> pd.DataFrame:
        """
        獲取股票數據
        
        Args:
            stock_symbol: 股票代號
            days: 天數
            
        Returns:
            pd.DataFrame: 股票數據
        """
        try:
            # 嘗試使用 yfinance 獲取數據
            stock = yf.Ticker(stock_symbol)
            data = stock.history(period=f"{days}d")
            
            if data.empty:
                raise ValueError(f"無法獲取 {stock_symbol} 的數據")
            
            # 確保數據按日期排序
            data = data.sort_index()
            
            print(f"✅ 成功獲取 {stock_symbol} 的 {len(data)} 天數據")
            return data
            
        except Exception as e:
            print(f"❌ 獲取股票數據失敗: {e}")
            # 拋出異常，讓上層處理
            raise ValueError(f"無法獲取股票代碼 {stock_symbol} 的數據，請檢查股票代碼是否正確")
    
    def _generate_mock_data(self, days: int) -> pd.DataFrame:
        """生成模擬股票數據用於測試"""
        print("⚠️ 使用模擬數據進行測試")
        
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        
        # 生成模擬價格數據
        np.random.seed(42)
        base_price = 100
        returns = np.random.normal(0.001, 0.02, days)
        prices = [base_price]
        
        for ret in returns[1:]:
            new_price = prices[-1] * (1 + ret)
            prices.append(new_price)
        
        data = pd.DataFrame({
            'Open': prices,
            'High': [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices],
            'Low': [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices],
            'Close': prices,
            'Volume': np.random.randint(1000000, 10000000, days)
        }, index=dates)
        
        return data
    
    def calculate_ma(self, data: pd.DataFrame, periods: List[int] = [5, 10, 20, 60]) -> pd.DataFrame:
        """
        計算移動平均線
        
        Args:
            data: 股票數據
            periods: 移動平均週期列表
            
        Returns:
            pd.DataFrame: 包含移動平均線的數據
        """
        result = data.copy()
        
        for period in periods:
            if period <= len(data):
                ma_name = f'MA{period}'
                result[ma_name] = data['Close'].rolling(window=period).mean()
                print(f"✅ 計算 {ma_name}: {period} 日移動平均")
        
        return result
    
    def calculate_macd(self, data: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
        """
        計算 MACD 指標
        
        Args:
            data: 股票數據
            fast: 快線週期
            slow: 慢線週期
            signal: 信號線週期
            
        Returns:
            pd.DataFrame: 包含 MACD 的數據
        """
        result = data.copy()
        
        # 計算 EMA
        ema_fast = data['Close'].ewm(span=fast).mean()
        ema_slow = data['Close'].ewm(span=slow).mean()
        
        # 計算 MACD 線
        result['MACD'] = ema_fast - ema_slow
        
        # 計算信號線
        result['MACD_Signal'] = result['MACD'].ewm(span=signal).mean()
        
        # 計算 MACD 柱狀圖
        result['MACD_Histogram'] = result['MACD'] - result['MACD_Signal']
        
        print(f"✅ 計算 MACD: 快線{fast}日, 慢線{slow}日, 信號線{signal}日")
        return result
    
    def calculate_rsi(self, data: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """
        計算 RSI 指標
        
        Args:
            data: 股票數據
            period: RSI 週期
            
        Returns:
            pd.DataFrame: 包含 RSI 的數據
        """
        result = data.copy()
        
        # 計算價格變化
        delta = data['Close'].diff()
        
        # 分離上漲和下跌
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        # 計算 RSI
        rs = gain / loss
        result['RSI'] = 100 - (100 / (1 + rs))
        
        print(f"✅ 計算 RSI: {period} 日相對強弱指標")
        return result
    
    def calculate_bollinger_bands(self, data: pd.DataFrame, period: int = 20, std_dev: float = 2) -> pd.DataFrame:
        """
        計算布林通道
        
        Args:
            data: 股票數據
            period: 移動平均週期
            std_dev: 標準差倍數
            
        Returns:
            pd.DataFrame: 包含布林通道的數據
        """
        result = data.copy()
        
        # 計算中軌（移動平均）
        result['BB_Middle'] = data['Close'].rolling(window=period).mean()
        
        # 計算標準差
        rolling_std = data['Close'].rolling(window=period).std()
        
        # 計算上軌和下軌
        result['BB_Upper'] = result['BB_Middle'] + (rolling_std * std_dev)
        result['BB_Lower'] = result['BB_Middle'] - (rolling_std * std_dev)
        
        print(f"✅ 計算布林通道: {period} 日移動平均, {std_dev}倍標準差")
        return result
    
    def calculate_volume_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        計算成交量指標
        
        Args:
            data: 股票數據
            
        Returns:
            pd.DataFrame: 包含成交量指標的數據
        """
        result = data.copy()
        
        # 計算成交量移動平均
        result['Volume_MA5'] = data['Volume'].rolling(window=5).mean()
        result['Volume_MA20'] = data['Volume'].rolling(window=20).mean()
        
        # 計算價量關係
        result['Price_Volume_Ratio'] = data['Close'] / data['Volume']
        
        print("✅ 計算成交量指標")
        return result
    
    def analyze_all_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        計算所有技術指標
        
        Args:
            data: 股票數據
            
        Returns:
            pd.DataFrame: 包含所有技術指標的數據
        """
        print("🔍 開始計算技術指標...")
        
        # 計算各種指標
        result = self.calculate_ma(data)
        result = self.calculate_macd(result)
        result = self.calculate_rsi(result)
        result = self.calculate_bollinger_bands(result)
        result = self.calculate_volume_indicators(result)
        
        print("🎉 所有技術指標計算完成！")
        return result
    
    def generate_technical_analysis(self, data: pd.DataFrame, stock_name: str) -> Dict[str, Any]:
        """
        生成技術分析報告
        
        Args:
            data: 包含技術指標的股票數據
            stock_name: 股票名稱
            
        Returns:
            Dict: 技術分析報告
        """
        if data.empty:
            return {"error": "數據為空"}
        
        # 獲取最新數據
        latest = data.iloc[-1]
        prev = data.iloc[-2] if len(data) > 1 else latest
        
        analysis = {
            "stock_name": stock_name,
            "analysis_date": datetime.now().strftime("%Y-%m-%d"),
            "current_price": round(latest['Close'], 2),
            "price_change": round(latest['Close'] - prev['Close'], 2),
            "price_change_pct": round(((latest['Close'] - prev['Close']) / prev['Close']) * 100, 2),
            "indicators": {}
        }
        
        # 移動平均線分析
        if 'MA5' in data.columns and 'MA20' in data.columns:
            ma5 = latest['MA5']
            ma20 = latest['MA20']
            
            if ma5 > ma20:
                ma_signal = "多頭排列"
                ma_trend = "上升趨勢"
            else:
                ma_signal = "空頭排列"
                ma_trend = "下降趨勢"
            
            analysis["indicators"]["moving_averages"] = {
                "ma5": round(ma5, 2),
                "ma20": round(ma20, 2),
                "signal": ma_signal,
                "trend": ma_trend
            }
        
        # MACD 分析
        if 'MACD' in data.columns and 'MACD_Signal' in data.columns:
            macd = latest['MACD']
            macd_signal = latest['MACD_Signal']
            macd_hist = latest['MACD_Histogram']
            
            if macd > macd_signal:
                macd_signal_text = "黃金交叉"
                macd_trend = "多頭信號"
            else:
                macd_signal_text = "死亡交叉"
                macd_trend = "空頭信號"
            
            analysis["indicators"]["macd"] = {
                "macd_line": round(macd, 4),
                "signal_line": round(macd_signal, 4),
                "histogram": round(macd_hist, 4),
                "signal": macd_signal_text,
                "trend": macd_trend
            }
        
        # RSI 分析
        if 'RSI' in data.columns:
            rsi = latest['RSI']
            
            if rsi > 70:
                rsi_signal = "超買"
                rsi_trend = "可能回調"
            elif rsi < 30:
                rsi_signal = "超賣"
                rsi_trend = "可能反彈"
            else:
                rsi_signal = "正常"
                rsi_trend = "區間震盪"
            
            analysis["indicators"]["rsi"] = {
                "value": round(rsi, 2),
                "signal": rsi_signal,
                "trend": rsi_trend
            }
        
        # 布林通道分析
        if 'BB_Upper' in data.columns and 'BB_Lower' in data.columns:
            current_price = latest['Close']
            bb_upper = latest['BB_Upper']
            bb_lower = latest['BB_Lower']
            bb_middle = latest['BB_Middle']
            
            if current_price > bb_upper:
                bb_signal = "突破上軌"
                bb_trend = "強勢上漲"
            elif current_price < bb_lower:
                bb_signal = "跌破下軌"
                bb_trend = "強勢下跌"
            else:
                bb_signal = "通道內"
                bb_trend = "區間震盪"
            
            analysis["indicators"]["bollinger_bands"] = {
                "upper": round(bb_upper, 2),
                "middle": round(bb_middle, 2),
                "lower": round(bb_lower, 2),
                "signal": bb_signal,
                "trend": bb_trend
            }
        
        # 成交量分析
        if 'Volume_MA5' in data.columns and 'Volume_MA20' in data.columns:
            volume_ma5 = latest['Volume_MA5']
            volume_ma20 = latest['Volume_MA20']
            current_volume = latest['Volume']
            
            if current_volume > volume_ma5:
                volume_signal = "放量"
                volume_trend = "交投活躍"
            else:
                volume_signal = "縮量"
                volume_trend = "交投清淡"
            
            analysis["indicators"]["volume"] = {
                "current_volume": int(current_volume),
                "volume_ma5": int(volume_ma5),
                "volume_ma20": int(volume_ma20),
                "signal": volume_signal,
                "trend": volume_trend
            }
        
        # 綜合分析
        analysis["summary"] = self._generate_summary(analysis["indicators"])
        
        return analysis
    
    def _generate_summary(self, indicators: Dict) -> str:
        """生成綜合分析摘要"""
        summary_parts = []
        
        # 移動平均線分析
        if "moving_averages" in indicators:
            ma = indicators["moving_averages"]
            summary_parts.append(f"移動平均線呈現{ma['trend']}，{ma['signal']}")
        
        # MACD 分析
        if "macd" in indicators:
            macd = indicators["macd"]
            summary_parts.append(f"MACD指標顯示{macd['trend']}，{macd['signal']}")
        
        # RSI 分析
        if "rsi" in indicators:
            rsi = indicators["rsi"]
            summary_parts.append(f"RSI為{rsi['value']}，處於{rsi['signal']}狀態")
        
        # 布林通道分析
        if "bollinger_bands" in indicators:
            bb = indicators["bollinger_bands"]
            summary_parts.append(f"布林通道{bb['signal']}，{bb['trend']}")
        
        # 成交量分析
        if "volume" in indicators:
            volume = indicators["volume"]
            summary_parts.append(f"成交量{volume['signal']}，{volume['trend']}")
        
        if summary_parts:
            return "。".join(summary_parts) + "。"
        else:
            return "技術指標數據不足，無法生成分析摘要。"
    
    def get_technical_signals(self, data: pd.DataFrame) -> List[Dict]:
        """
        獲取技術信號
        
        Args:
            data: 包含技術指標的股票數據
            
        Returns:
            List[Dict]: 技術信號列表
        """
        signals = []
        
        if data.empty or len(data) < 20:
            return signals
        
        # 檢查移動平均線交叉
        if 'MA5' in data.columns and 'MA20' in data.columns:
            for i in range(1, len(data)):
                prev_ma5 = data.iloc[i-1]['MA5']
                prev_ma20 = data.iloc[i-1]['MA20']
                curr_ma5 = data.iloc[i]['MA5']
                curr_ma20 = data.iloc[i]['MA20']
                
                # 黃金交叉
                if prev_ma5 <= prev_ma20 and curr_ma5 > curr_ma20:
                    signals.append({
                        "date": data.index[i].strftime("%Y-%m-%d"),
                        "type": "買入信號",
                        "description": "MA5上穿MA20，黃金交叉",
                        "strength": "強"
                    })
                
                # 死亡交叉
                elif prev_ma5 >= prev_ma20 and curr_ma5 < curr_ma20:
                    signals.append({
                        "date": data.index[i].strftime("%Y-%m-%d"),
                        "type": "賣出信號",
                        "description": "MA5下穿MA20，死亡交叉",
                        "strength": "強"
                    })
        
        # 檢查 MACD 信號
        if 'MACD' in data.columns and 'MACD_Signal' in data.columns:
            for i in range(1, len(data)):
                prev_macd = data.iloc[i-1]['MACD']
                prev_signal = data.iloc[i-1]['MACD_Signal']
                curr_macd = data.iloc[i]['MACD']
                curr_signal = data.iloc[i]['MACD_Signal']
                
                # MACD 上穿信號線
                if prev_macd <= prev_signal and curr_macd > curr_signal:
                    signals.append({
                        "date": data.index[i].strftime("%Y-%m-%d"),
                        "type": "買入信號",
                        "description": "MACD上穿信號線",
                        "strength": "中"
                    })
                
                # MACD 下穿信號線
                elif prev_macd >= prev_signal and curr_macd < curr_signal:
                    signals.append({
                        "date": data.index[i].strftime("%Y-%m-%d"),
                        "type": "賣出信號",
                        "description": "MACD下穿信號線",
                        "strength": "中"
                    })
        
        # 檢查 RSI 信號
        if 'RSI' in data.columns:
            for i in range(1, len(data)):
                prev_rsi = data.iloc[i-1]['RSI']
                curr_rsi = data.iloc[i]['RSI']
                
                # RSI 從超賣區間反彈
                if prev_rsi < 30 and curr_rsi >= 30:
                    signals.append({
                        "date": data.index[i].strftime("%Y-%m-%d"),
                        "type": "買入信號",
                        "description": "RSI從超賣區間反彈",
                        "strength": "中"
                    })
                
                # RSI 從超買區間回落
                elif prev_rsi > 70 and curr_rsi <= 70:
                    signals.append({
                        "date": data.index[i].strftime("%Y-%m-%d"),
                        "type": "賣出信號",
                        "description": "RSI從超買區間回落",
                        "strength": "中"
                    })
        
        return signals