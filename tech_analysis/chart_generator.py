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

# 設置中文字體和樣式
rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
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
        ax1.plot(data.index, data['Close'], label='收盤價', linewidth=2)
        
        # 繪製移動平均線
        if 'MA5' in data.columns:
            ax1.plot(data.index, data['MA5'], label='MA5', alpha=0.8)
        if 'MA20' in data.columns:
            ax1.plot(data.index, data['MA20'], label='MA20', alpha=0.8)
        
        ax1.set_title(f'{stock_name} 技術分析圖表')
        ax1.set_ylabel('價格')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # 繪製成交量
        ax2.bar(data.index, data['Volume'], alpha=0.7, label='成交量')
        ax2.set_ylabel('成交量')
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
    
    def generate_all_charts(self, data: pd.DataFrame, stock_name: str) -> Dict[str, str]:
        """生成所有圖表"""
        charts = {}
        
        try:
            charts['price'] = self.generate_price_chart(data, stock_name)
        except Exception as e:
            print(f"生成圖表失敗: {e}")
            charts['price'] = ""
        
        return charts