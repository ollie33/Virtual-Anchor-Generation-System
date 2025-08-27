import requests
from bs4 import BeautifulSoup
import urllib.parse
import re
import time
import random

def is_valid_news_url(url):
    """判斷是否為有效的新聞 URL"""
    # 排除這些非新聞頁面
    invalid_patterns = [
        r'search\.yahoo\.com',
        r'login\.yahoo\.com',
        r'preferences\.yahoo\.com',
        r'bid\.yahoo\.com',
        r'dictionary\.yahoo\.com',
        r'images\.search\.yahoo\.com',
        r'video\.search\.yahoo\.com',
        r'\.bcrumb=',
        r'RK=\d+',
        r'RS=[A-Za-z0-9]+',
        r'fr2=',
        r'piv-web',
        r'pref_done=',
        r'\.done=',
        r'pspid=',
        r'activity='
    ]
    
    for pattern in invalid_patterns:
        if re.search(pattern, url):
            return False
    
    # 只接受真正的新聞頁面
    valid_patterns = [
        r'tw\.news\.yahoo\.com',
        r'news\.yahoo\.com'
    ]
    
    for pattern in valid_patterns:
        if re.search(pattern, url):
            return True
    
    return False

def get_news_urls_by_stock_name(stock_name, limit=30):
    """獲取 Yahoo 新聞搜尋結果的 URL 列表"""
    encoded_name = urllib.parse.quote(stock_name)
    search_url = f"https://tw.news.search.yahoo.com/search?p={encoded_name}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        response = requests.get(search_url, headers=headers, timeout=10)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, "html.parser")
        
        # 尋找所有可能的新聞連結
        raw_links = []
        
        # 方法1: 尋找 Yahoo 新聞的跳轉連結
        redirect_links = [a["href"] for a in soup.find_all("a", href=True) if "r.search.yahoo.com" in a["href"]]
        raw_links.extend(redirect_links)
        
        # 方法2: 直接尋找新聞連結
        news_links = [a["href"] for a in soup.find_all("a", href=True) if "tw.news.yahoo.com" in a["href"]]
        raw_links.extend(news_links)
        
        # 去重並解析真實 URL
        news_urls = []
        seen = set()
        
        for raw_url in raw_links:
            try:
                if "r.search.yahoo.com" in raw_url:
                    # 解析跳轉連結
                    match = re.search(r"RU=(https%3a%2f%2ftw\.news\.yahoo\.com[^\&]+)", raw_url)
                    if match:
                        real_url = urllib.parse.unquote(match.group(1))
                        if real_url not in seen and is_valid_news_url(real_url):
                            seen.add(real_url)
                            news_urls.append(real_url)
                elif raw_url.startswith("http") and raw_url not in seen and is_valid_news_url(raw_url):
                    seen.add(raw_url)
                    news_urls.append(raw_url)
            except Exception as e:
                continue
        
        # 如果找到的新聞 URL 太少，嘗試其他方法
        if len(news_urls) < 5:
            print(f"⚠️ 只找到 {len(news_urls)} 個有效新聞連結，嘗試其他搜尋方法...")
            
            # 嘗試直接搜尋 Yahoo 新聞
            direct_search_url = f"https://tw.news.yahoo.com/search?p={encoded_name}"
            try:
                response = requests.get(direct_search_url, headers=headers, timeout=10)
                response.encoding = 'utf-8'
                soup = BeautifulSoup(response.text, "html.parser")
                
                # 尋找新聞連結
                news_links = soup.find_all("a", href=True)
                for link in news_links:
                    href = link.get("href", "")
                    if href.startswith("/") and "news" in href:
                        full_url = f"https://tw.news.yahoo.com{href}"
                        if full_url not in seen and is_valid_news_url(full_url):
                            seen.add(full_url)
                            news_urls.append(full_url)
            except Exception as e:
                print(f"⚠️ 直接搜尋失敗: {e}")
                
        return news_urls[:limit]
        
    except Exception as e:
        print(f"❌ 搜尋新聞時發生錯誤: {e}")
        return []

def extract_article_text(url, stock_name):
    """抓取文章內容並判斷是否包含股票名稱"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, "html.parser")
        
        # 嘗試多種標題選擇器
        title = "無標題"
        title_selectors = [
            'h1',
            'h1.title',
            'h1.article-title',
            'h1.news-title',
            'title',
            '.title h1',
            '.article-title h1'
        ]
        
        for selector in title_selectors:
            title_tag = soup.select_one(selector)
            if title_tag:
                title = title_tag.text.strip()
                break
        
        # 嘗試多種內容選擇器
        content = ""
        content_selectors = [
            'article',
            'article p',
            '.article-content',
            '.article-body',
            '.news-content',
            '.content',
            '#content',
            '.article p, .news p, .content p'
        ]
        
        for selector in content_selectors:
            if 'p' in selector:
                # 如果選擇器包含 p 標籤，直接找所有段落
                paragraphs = soup.select(selector)
                if paragraphs:
                    content = "\n".join(p.text.strip() for p in paragraphs if p.text.strip())
                    break
            else:
                # 否則先找容器，再找段落
                container = soup.select_one(selector)
                if container:
                    paragraphs = container.find_all('p')
                    if paragraphs:
                        content = "\n".join(p.text.strip() for p in paragraphs if p.text.strip())
                        break
        
        # 如果還是沒有內容，嘗試其他方法
        if not content:
            # 尋找所有段落，選擇最長的幾個
            all_paragraphs = soup.find_all('p')
            if all_paragraphs:
                # 按長度排序，取最長的幾個段落
                sorted_paragraphs = sorted(all_paragraphs, key=lambda x: len(x.text), reverse=True)
                content = "\n".join(p.text.strip() for p in sorted_paragraphs[:10] if p.text.strip())
        
        # 內容長度檢查
        if len(content) < 100:
            print(f"⚠️ 內容太短 ({len(content)} 字)，略過")
            return None
        
        # 檢查是否包含股票名稱
        if stock_name not in content:
            print(f"🔎 內容中不包含「{stock_name}」，略過")
            return None
        
        # 計算股票名稱出現次數
        stock_count = content.count(stock_name)
        
        # 計算相關性分數
        relevance_score = calculate_relevance_score(content, stock_name)
        
        print(f"📈 內容中包含「{stock_name}」{stock_count} 次，相關性分數: {relevance_score:.2f}")
        
        return {
            "title": title,
            "text": content,
            "url": url,
            "stock_mentions": stock_count,
            "relevance_score": relevance_score
        }
        
    except Exception as e:
        print(f"❌ 抓取文章時發生錯誤: {url}")
        print(f"錯誤訊息: {e}")
        return None

def calculate_relevance_score(content, stock_name):
    """計算內容相關性分數"""
    score = 0
    
    # 股票名稱出現次數 (權重: 0.4)
    stock_count = content.count(stock_name)
    score += min(stock_count * 0.4, 2.0)  # 最多加 2 分
    
    # 財經關鍵字 (權重: 0.3)
    financial_keywords = [
        '股價', '漲跌', '營收', '獲利', '投資', '財報', '股東', '董事會',
        '營運', '業績', '成長', '市場', '分析', '預期', '展望', '策略',
        '併購', '合作', '研發', '技術', '產品', '服務', '客戶', '競爭'
    ]
    
    keyword_count = sum(1 for keyword in financial_keywords if keyword in content)
    score += min(keyword_count * 0.1, 1.5)  # 最多加 1.5 分
    
    # 內容長度 (權重: 0.2)
    if len(content) > 500:
        score += 0.4
    elif len(content) > 300:
        score += 0.2
    
    # 時間相關性 (權重: 0.1)
    time_keywords = ['今天', '昨日', '本週', '本月', '今年', '最新', '即時']
    if any(keyword in content for keyword in time_keywords):
        score += 0.1
    
    return score

def is_relevant_content(content, stock_name, min_score=1.0):
    """判斷內容是否相關"""
    relevance_score = calculate_relevance_score(content, stock_name)
    return relevance_score >= min_score

def scrape_yahoo_news(stock_name, target_count=5, max_attempts=40):
    """主要的爬蟲函數"""
    print(f"🔍 開始搜尋包含「{stock_name}」的 Yahoo 新聞...")
    print(f"🎯 目標: 抓取 {target_count} 篇相關新聞")
    print(f"🔄 最大嘗試次數: {max_attempts}")
    print("=" * 60)
    
    # 獲取新聞 URL 列表
    urls = get_news_urls_by_stock_name(stock_name, limit=max_attempts)
    
    if not urls:
        print("❌ 無法獲取新聞 URL 列表")
        return []
    
    print(f"📋 找到 {len(urls)} 個有效新聞連結")
    
    news_list = []
    skipped_count = 0
    error_count = 0
    
    for i, url in enumerate(urls):
        if len(news_list) >= target_count:
            print(f"\n✅ 已達到目標數量 ({target_count} 篇)")
            break
            
        print(f"\n🔍 嘗試第 {i+1}/{len(urls)} 篇新聞...")
        print(f"🔗 URL: {url}")
        
        try:
            result = extract_article_text(url, stock_name)
            
            if result:
                # 檢查相關性分數
                if result['relevance_score'] >= 1.0:
                    print(f"✅ 成功抓取相關新聞: {result['title']}")
                    news_list.append(result)
                else:
                    print(f"⚠️ 相關性分數過低 ({result['relevance_score']:.2f})，略過")
                    skipped_count += 1
            else:
                skipped_count += 1
                
        except Exception as e:
            print(f"❌ 處理時發生錯誤: {e}")
            error_count += 1
        
        # 添加延遲避免過於頻繁的請求
        if i < len(urls) - 1:
            delay = random.uniform(1, 3)
            print(f"⏳ 等待 {delay:.1f} 秒...")
            time.sleep(delay)
    
    # 按相關性分數排序
    news_list.sort(key=lambda x: x['relevance_score'], reverse=True)
    
    # 顯示結果統計
    print(f"\n" + "=" * 60)
    print(f"📊 爬蟲結果統計:")
    print(f"✅ 成功抓取: {len(news_list)} / {target_count} 篇相關新聞")
    print(f"⚠️ 略過文章: {skipped_count} 篇")
    print(f"❌ 錯誤處理: {error_count} 篇")
    
    # 顯示成功抓取的新聞
    if news_list:
        print(f"\n📄 成功抓取的新聞:")
        for i, news in enumerate(news_list, 1):
            print(f"{i}. {news['title']}")
            print(f"   📈 提及次數: {news['stock_mentions']} 次")
            print(f"   🎯 相關性分數: {news['relevance_score']:.2f}")
            print(f"   🔗 連結: {news['url']}")
            print(f"   📝 內容預覽: {news['text'][:100]}...")
            print("-" * 50)
    else:
        print("❌ 未找到任何相關新聞")
    
    return news_list

# 主程式執行
if __name__ == "__main__":
    stock_name = input("請輸入股票名稱: ").strip()
    
    if not stock_name:
        print("❌ 請輸入有效的股票名稱")
        exit()
    
    # 執行爬蟲
    news_list = scrape_yahoo_news(stock_name, target_count=5, max_attempts=40)
    
    # 返回結果供其他程式使用
    if news_list:
        print(f"\n🎉 爬蟲完成！共抓取 {len(news_list)} 篇相關新聞")
        print("💡 提示: 這些新聞資料可以直接用於後續的向量化處理")
    else:
        print("\n😞 爬蟲未能抓取到相關新聞，請檢查股票名稱或稍後再試")
