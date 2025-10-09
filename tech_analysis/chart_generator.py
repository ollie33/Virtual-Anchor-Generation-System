#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
圖表生成模組
生成股票技術分析圖表
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import rcParams
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import os

# 設置英文字體和樣式
rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
rcParams['axes.unicode_minus'] = False

class ChartGenerator:
    """圖表生成器"""
    
    def __init__(self, output_dir: str = "charts"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self._setup_style()
    
    def _setup_style(self):
        """設置圖表樣式"""
        sns.set_palette("husl")
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 8)
        plt.rcParams['figure.dpi'] = 100
    
    def generate_price_chart(self, data: pd.DataFrame, stock_name: str) -> str:
        """生成價格圖表"""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), 
                                       gridspec_kw={'height_ratios': [3, 1]})
        
        # 繪製價格
        ax1.plot(data.index, data['Close'], label='Close Price', linewidth=2)
        
        # 繪製移動平均線
        if 'MA5' in data.columns:
            ax1.plot(data.index, data['MA5'], label='MA5', alpha=0.8)
        if 'MA20' in data.columns:
            ax1.plot(data.index, data['MA20'], label='MA20', alpha=0.8)
        
        ax1.set_title(f'{stock_name} Technical Analysis Chart')
        ax1.set_ylabel('Price')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # 繪製成交量
        ax2.bar(data.index, data['Volume'], alpha=0.7, label='Volume')
        ax2.set_ylabel('Volume')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # 保存到 Unity 專案的 backgrounds 目錄
        unity_bg_path = Path("/Users/olivia/畢業專題code/Virtual-Anchor-Generation-System/ttt/Assets/backgrounds")
        unity_bg_path.mkdir(parents=True, exist_ok=True)
        unity_filepath = unity_bg_path / "1.jpg"
        
        # 同時保存到原始目錄作為備份
        filename = f"{stock_name}_chart_{pd.Timestamp.now().strftime('%Y%m%d')}.png"
        filepath = self.output_dir / filename
        
        # 保存到 Unity 目錄（JPG 格式）
        plt.savefig(unity_filepath, dpi=300, bbox_inches='tight', format='jpg')
        
        # 保存到原始目錄（PNG 格式）
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ 技術圖表已保存到 Unity 專案: {unity_filepath}")
        
        return str(filepath)
    
    def generate_ma_volume_chart(self, data: pd.DataFrame, stock_name: str, file_name: str = None) -> str:
        """生成收盤價+成交量圖表"""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), 
                                       gridspec_kw={'height_ratios': [3, 1]})
        
        # 繪製收盤價
        if 'Close' in data.columns:
            ax1.plot(data.index, data['Close'], label='Close Price', linewidth=2, color='black')
        
        ax1.set_title(f'{stock_name} - Close Price & Volume Analysis', fontsize=16, fontweight='bold')
        ax1.set_ylabel('Price', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.legend(fontsize=10)
        
        # 繪製成交量
        ax2.bar(data.index, data['Volume'], alpha=0.7, label='Volume', color='orange')
        ax2.set_ylabel('Volume', fontsize=12)
        ax2.set_xlabel('Date', fontsize=12)
        ax2.grid(True, alpha=0.3)
        ax2.legend(fontsize=10)
        
        plt.tight_layout()
        
        # 保存圖表
        file_name = file_name if file_name else stock_name
        filename = f"{file_name}_Close_Volume_{pd.Timestamp.now().strftime('%Y%m%d')}.png"
        filepath = self.output_dir / filename
        
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ 收盤價+成交量圖表已保存: {filepath}")
        return str(filepath)
    
    def generate_macd_rsi_chart(self, data: pd.DataFrame, stock_name: str, file_name: str = None) -> str:
        """生成MA+MACD+RSI圖表"""
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(14, 12), 
                                           gridspec_kw={'height_ratios': [2, 1, 1]})
        
        # 設置標題和網格
        ax1.set_title(f'{stock_name} - K-Line & MA & MACD & RSI Technical Analysis', fontsize=16, fontweight='bold')
        ax1.set_ylabel('Price', fontsize=12)
        ax1.grid(True, alpha=0.3)
        
        # 繪製K線圖
        if all(col in data.columns for col in ['Open', 'High', 'Low', 'Close']):
            self._plot_candlestick(ax1, data)
        
        # 繪製移動平均線
        if 'MA5' in data.columns:
            ax1.plot(data.index, data['MA5'], label='MA5', alpha=0.8, color='red', linewidth=1.5)
        if 'MA20' in data.columns:
            ax1.plot(data.index, data['MA20'], label='MA20', alpha=0.8, color='blue', linewidth=1.5)
        if 'MA60' in data.columns:
            ax1.plot(data.index, data['MA60'], label='MA60', alpha=0.8, color='green', linewidth=1.5)
        ax1.legend(fontsize=10)
        
        # 繪製MACD
        if 'MACD' in data.columns and 'MACD_Signal' in data.columns:
            ax2.plot(data.index, data['MACD'], label='MACD', linewidth=1.5, color='blue')
            ax2.plot(data.index, data['MACD_Signal'], label='Signal Line', linewidth=1.5, color='red')
            ax2.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
            
            # 繪製MACD柱狀圖 (台股：紅色=正值，綠色=負值)
            colors = ['red' if x >= 0 else 'green' for x in data['MACD_Histogram']]
            ax2.bar(data.index, data['MACD_Histogram'], alpha=0.6, color=colors, label='MACD Histogram')
        
        ax2.set_ylabel('MACD', fontsize=12)
        ax2.grid(True, alpha=0.3)
        ax2.legend(fontsize=10)
        
        # 繪製RSI
        if 'RSI' in data.columns:
            ax3.plot(data.index, data['RSI'], label='RSI', linewidth=2, color='purple')
            ax3.axhline(y=70, color='red', linestyle='--', alpha=0.7, label='Overbought (70)')
            ax3.axhline(y=30, color='green', linestyle='--', alpha=0.7, label='Oversold (30)')
            ax3.axhline(y=50, color='gray', linestyle='-', alpha=0.5, label='Middle Line (50)')
            ax3.set_ylim(0, 100)
        
        ax3.set_ylabel('RSI', fontsize=12)
        ax3.set_xlabel('Date', fontsize=12)
        ax3.grid(True, alpha=0.3)
        ax3.legend(fontsize=10)
        
        plt.tight_layout()
        
        # 保存圖表
        file_name = file_name if file_name else stock_name
        filename = f"{file_name}_MA_MACD_RSI_{pd.Timestamp.now().strftime('%Y%m%d')}.png"
        filepath = self.output_dir / filename
        
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ K線+MA+MACD+RSI圖表已保存: {filepath}")
        return str(filepath)
    
    def _plot_candlestick(self, ax, data):
        """繪製K線圖"""
        try:
            import matplotlib.dates as mdates
            from matplotlib.patches import Rectangle
            
            # 計算K線寬度（根據數據點數量動態調整）
            num_points = len(data)
            if num_points > 50:
                width = 0.8
            elif num_points > 20:
                width = 0.6
            else:
                width = 0.4
            
            # 使用日期索引而不是數字索引
            x_positions = mdates.date2num(data.index)
            
            for i, (date, row) in enumerate(data.iterrows()):
                open_price = row['Open']
                high_price = row['High']
                low_price = row['Low']
                close_price = row['Close']
                
                # 判斷漲跌 (台股：紅色=上漲，綠色=下跌)
                color = 'red' if close_price >= open_price else 'green'
                
                # 計算K線位置
                x_pos = x_positions[i]
                
                # 繪製影線（上下影線）
                ax.plot([x_pos, x_pos], [low_price, high_price], color='black', linewidth=1)
                
                # 繪製實體
                body_height = abs(close_price - open_price)
                body_bottom = min(open_price, close_price)
                
                if body_height > 0:
                    # 計算實體寬度
                    body_width = width * 0.8  # 實體比影線稍窄
                    rect = Rectangle((x_pos - body_width/2, body_bottom), body_width, body_height, 
                                  facecolor=color, edgecolor='black', linewidth=0.5, alpha=0.8)
                    ax.add_patch(rect)
                else:
                    # 十字線（開盤價=收盤價）
                    ax.plot([x_pos - width/2, x_pos + width/2], [open_price, open_price], 
                           color='black', linewidth=2)
            
            # 設置x軸格式
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(data)//10)))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
            
        except Exception as e:
            print(f"⚠️ K線繪製失敗: {e}")
            # 如果K線繪製失敗，至少繪製收盤價線
            if 'Close' in data.columns:
                ax.plot(data.index, data['Close'], label='Close Price', color='black', linewidth=1)
    
    def generate_dual_charts(self, data: pd.DataFrame, stock_name: str, stock_symbol: str = None) -> Dict[str, str]:
        """生成兩張技術分析圖表"""
        charts = {}
        
        # 使用股票代碼作為圖表標題，但使用股票名稱作為檔案名
        chart_title = stock_symbol if stock_symbol else stock_name
        file_name = stock_name  # 檔案名使用股票名稱
        
        try:
            # 生成第一張圖：MA+成交量
            charts['ma_volume'] = self.generate_ma_volume_chart(data, chart_title, file_name)
        except Exception as e:
            print(f"生成MA+成交量圖表失敗: {e}")
            charts['ma_volume'] = ""
        
        try:
            # 生成第二張圖：MACD+RSI
            charts['macd_rsi'] = self.generate_macd_rsi_chart(data, chart_title, file_name)
        except Exception as e:
            print(f"生成MACD+RSI圖表失敗: {e}")
            charts['macd_rsi'] = ""
        
        return charts

    def generate_all_charts(self, data: pd.DataFrame, stock_name: str) -> Dict[str, str]:
        """生成所有圖表（保持向後兼容）"""
        charts = {}
        
        try:
            charts['price'] = self.generate_price_chart(data, stock_name)
        except Exception as e:
            print(f"生成圖表失敗: {e}")
            charts['price'] = ""
        
        return charts