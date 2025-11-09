#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文本分塊模組
將新聞文本分割成適合嵌入的小塊
"""

import re
from typing import List, Dict, Any
from crawler import NewsItem

class TextChunker:
    """文本分塊器"""
    
    #系統主要會用main.py裡面chunk_size和 chunk_overlap的參數設定
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50, use_normalization: bool = False):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.use_normalization = use_normalization
        
    
    def chunk_news(self, news_list: List[NewsItem]) -> List[Dict[str, Any]]:
        """
        將新聞列表分塊
        
        Args:
            news_list: 新聞列表
            
        Returns:
            List[Dict]: 分塊後的文本列表，每個字典包含：
                - chunk_id: 塊ID
                - text: 文本內容
                - metadata: 元數據（標題、URL、日期、來源等）
        """
        print(f"🔍 開始將 {len(news_list)} 篇新聞進行分塊...")
        
        chunks = []
        chunk_id = 0
        
        for i, news in enumerate(news_list):
            print(f"📰 正在處理第 {i+1}/{len(news_list)} 篇新聞...")
            
            # 對每篇新聞進行分塊
            news_chunks = self._chunk_single_news(news, chunk_id)
            chunks.extend(news_chunks)
            
            chunk_id += len(news_chunks)
        
        print(f"🎉 分塊完成！共生成 {len(chunks)} 個文本塊")
        return chunks
    
    def _chunk_single_news(self, news: NewsItem, start_chunk_id: int) -> List[Dict[str, Any]]:
        """對單篇新聞進行分塊"""
        chunks = []
        
        # 組合標題和正文
        full_text = f"{news.title}\n\n{news.text}"
        
        # 按句子分割
        sentences = self._split_into_sentences(full_text)
        
        current_chunk = ""
        chunk_id = start_chunk_id
        
        for sentence in sentences:
            # 如果當前塊加上新句子超過限制，創建新塊
            if len(current_chunk) + len(sentence) > self.chunk_size:
                if current_chunk.strip():
                    chunks.append(self._create_chunk(
                        chunk_id, current_chunk.strip(), news
                    ))
                    chunk_id += 1
                
                # 開始新塊，包含重疊內容
                if chunks and self.chunk_overlap > 0:
                    # 從上一個塊的末尾取重疊部分
                    overlap_text = chunks[-1]["text"][-self.chunk_overlap:]
                    current_chunk = overlap_text + sentence
                else:
                    current_chunk = sentence
            else:
                current_chunk += sentence
        
        # 處理最後一個塊
        if current_chunk.strip():
            chunks.append(self._create_chunk(
                chunk_id, current_chunk.strip(), news
            ))
        
        return chunks
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """將文本分割成句子"""
        # 中文句號、問號、感嘆號
        sentence_endings = r'[。！？；\n]'
        
        # 分割文本
        sentences = re.split(sentence_endings, text)
        
        # 清理空句子和過短的句子
        cleaned_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and len(sentence) > 10:  # 過短的句子可能是噪音
                cleaned_sentences.append(sentence)
        
        return cleaned_sentences
    
    def _create_chunk(self, chunk_id: int, text: str, news: NewsItem) -> Dict[str, Any]:
        """創建文本塊"""
    
        return {
            "chunk_id": chunk_id,
            "text": text,
            "metadata": {
                "title": news.title,
                "url": news.url,
                "date": news.date,
                "source": news.source,
                "original_length": len(news.text),
                "chunk_length": len(text)
            }
        }
    
    def get_chunking_stats(self, original_news_count: int, total_chunks: int) -> Dict[str, Any]:
        """獲取分塊統計信息"""
        return {
            "original_news_count": original_news_count,
            "total_chunks": total_chunks,
            "average_chunks_per_news": round(total_chunks / original_news_count, 2) if original_news_count > 0 else 0,
            "chunk_size": self.chunk_size,
            "chunk_overlap": self.chunk_overlap
        }

class SmartChunker(TextChunker):
    """智能分塊器，根據語義進行分塊"""
    
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50, use_normalization: bool = False):
        super().__init__(chunk_size, chunk_overlap, use_normalization)
        
        # 段落分隔符
        self.paragraph_separators = [
            r'\n\s*\n',  # 空行
            r'<br\s*/?>',  # HTML換行
            r'<p\s*[^>]*>',  # HTML段落開始
            r'</p>',  # HTML段落結束
        ]
    
    def _chunk_single_news(self, news: NewsItem, start_chunk_id: int) -> List[Dict[str, Any]]:
        """智能分塊：優先按段落分割，然後按句子分割"""
        chunks = []
        
        # 組合標題和正文
        full_text = f"{news.title}\n\n{news.text}"
        
        # 首先按段落分割
        paragraphs = self._split_into_paragraphs(full_text)
        
        chunk_id = start_chunk_id
        current_chunk = ""
        
        for paragraph in paragraphs:
            # 如果段落本身就很長，需要進一步分割
            if len(paragraph) > self.chunk_size:
                # 按句子分割長段落
                sentences = self._split_into_sentences(paragraph)
                
                for sentence in sentences:
                    if len(current_chunk) + len(sentence) > self.chunk_size:
                        if current_chunk.strip():
                            chunks.append(self._create_chunk(
                                chunk_id, current_chunk.strip(), news
                            ))
                            chunk_id += 1
                        
                        # 【新增 Overlap 邏輯】
                        if self.chunk_overlap > 0:
                            # 從上一個塊的末尾取重疊部分
                            overlap_text = current_chunk.strip()[-self.chunk_overlap:]
                            current_chunk = overlap_text + " " + sentence
                        else:
                            current_chunk = sentence
                    else:
                        current_chunk += (" " + sentence)  # 句子間加空格
            else:
                # 檢查是否可以添加到當前塊
                if len(current_chunk) + len(paragraph) > self.chunk_size:
                    if current_chunk.strip():
                        chunks.append(self._create_chunk(
                            chunk_id, current_chunk.strip(), news
                        ))
                        chunk_id += 1
                    
                    # 【新增 Overlap 邏輯】
                    if self.chunk_overlap > 0:
                        # 從上一個塊的末尾取重疊部分
                        overlap_text = current_chunk.strip()[-self.chunk_overlap:]
                        current_chunk = overlap_text + "\n\n" + paragraph
                    else:
                        current_chunk = paragraph
                else:
                    current_chunk += ("\n\n" + paragraph)  # 段落間保留換行
                    
        # 處理最後一個塊
        if current_chunk.strip():
            chunks.append(self._create_chunk(
                chunk_id, current_chunk.strip(), news
            ))
        
        return chunks
    
    def _split_into_paragraphs(self, text: str) -> List[str]:
        """將文本分割成段落"""
        # 使用多個分隔符分割
        for separator in self.paragraph_separators:
            if re.search(separator, text):
                paragraphs = re.split(separator, text)
                # 清理空段落
                paragraphs = [p.strip() for p in paragraphs if p.strip()]
                if len(paragraphs) > 1:
                    return paragraphs
        
        # 如果沒有找到段落分隔符，按空行分割
        paragraphs = re.split(r'\n\s*\n', text)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        return paragraphs if paragraphs else [text]