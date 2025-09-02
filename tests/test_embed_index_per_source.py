#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Per-source crawl + split + embed + FAISS index test
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parents[1]))

from crawler.yahoo_crawler import YahooCrawler
from crawler.moneydj_crawler import MoneyDJCrawler
try:
    from crawler.anue import AnueCrawler
    HAS_ANUE = True
except Exception:
    HAS_ANUE = False

from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")


def split_and_embed(news_list):
    all_chunks = []
    meta = []
    for news in news_list:
        if not news:
            continue
        # news could be dataclass NewsItem or dict
        title = getattr(news, 'title', None) or news.get('title')
        text = getattr(news, 'text', None) or news.get('text')
        url = getattr(news, 'url', None) or news.get('url')
        if text:
            chunks = [c.strip() for c in text.split("\n") if len(c.strip()) > 20]
            for chunk in chunks:
                all_chunks.append(chunk)
                meta.append({"title": title, "chunk": chunk, "url": url})
    if not all_chunks:
        return np.empty((0, 384), dtype=np.float32), meta
    vectors = model.encode(all_chunks)
    return np.array(vectors).astype('float32'), meta


def build_index(vectors):
    if vectors.shape[0] == 0:
        print("No valid text chunks found to create vectors and index.")
        return None
    index = faiss.IndexFlatL2(vectors.shape[1])
    index.add(vectors)
    return index


def run_for_source(name, crawler, stock_name="台積電", limit=5):
    print(f"\n=== {name} ===")
    news = crawler.crawl_news(stock_name, limit=limit)
    print(f"Fetched {len(news)} news")
    vectors, meta = split_and_embed([n.__dict__ if hasattr(n, '__dict__') else n for n in news])
    print(f"Chunks: {vectors.shape[0]}, Dim: {vectors.shape[1] if vectors.size else 0}")
    index = build_index(vectors)
    if index:
        print(f"Index size: {index.ntotal}")
    return vectors, meta, index


def main():
    run_for_source("Yahoo", YahooCrawler(), limit=5)
    run_for_source("MoneyDJ", MoneyDJCrawler(), limit=10)
    if HAS_ANUE:
        run_for_source("Anue", AnueCrawler(), limit=5)


if __name__ == "__main__":
    main()
