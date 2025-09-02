import requests
from bs4 import BeautifulSoup
import re
import time
import random
from datetime import datetime, timedelta
import json

class FinancialNewsCrawler:
    """綜合財經新聞爬蟲 - 多來源整合"""
    
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        # 財經新聞來源
        self.news_sources = {
            '鉅亨網': {
                'base_url': 'https://www.cnyes.com/tw/',
                'categories': ['news', 'stock', 'forex', 'crypto', 'realestate'],
                'search_url': 'https://www.cnyes.com/tw/search?q={}'
            },
            'MoneyDJ': {
                'base_url': 'https://www.moneydj.com/',
                'categories': ['news', 'stock', 'fund', 'forex'],
                'search_url': 'https://www.moneydj.com/kmdj/search/list.aspx?_Query_={}&_QueryType_=NW'
            },
            'CMoney': {
                'base_url': 'https://www.cmoney.tw/',
                'categories': ['news', 'stock', 'fund', 'forex'],
                'search_url': 'https://www.cmoney.tw/search?q={}'
            },
            'Yahoo財經': {
                'base_url': 'https://tw.news.yahoo.com/finance/',
                'categories': ['stock', 'forex', 'realestate', 'crypto'],
                'search_url': 'https://tw.news.yahoo.com/search?p={}'
            },
            '經濟日報': {
                'base_url': 'https://money.udn.com/',
                'categories': ['news', 'stock', 'forex', 'realestate'],
                'search_url': 'https://money.udn.com/search/result/1001/{}'
            }
        }
        
        # 財經關鍵字分類
        self.financial_keywords = {
            '股市': ['台股', '美股', '港股', '日股', '歐股', '漲跌', '開盤', '收盤', '成交量', '融資融券'],
            '匯率': ['美元', '台幣', '人民幣', '日圓', '歐元', '匯率', '升值', '貶值', '央行', '外匯'],
            '商品': ['黃金', '原油', '白銀', '銅', '鐵礦', '農產品', '期貨', '現貨', '商品價格'],
            '房地產': ['房價', '房市', '建商', '土地', '都更', '房貸', '租金', '不動產'],
            '總體經濟': ['GDP', 'CPI', '失業率', '利率', '通膨', '經濟成長', '央行政策', '財政政策'],
            '產業': ['半導體', 'AI', '電動車', '綠能', '生技', '金融', '航運', '鋼鐵', '塑化'],
            '國際': ['美中貿易', '地緣政治', '戰爭', '制裁', '關稅', '國際關係', '全球經濟']
        }
    
    def crawl_all_sources(self, keywords=None, max_articles_per_source=10):
        """從所有來源爬取財經新聞"""
        if keywords is None:
            keywords = ['台股', '美股', '匯率', '經濟', '投資']
        
        all_news = []
        
        for source_name, source_info in self.news_sources.items():
            print(f"🔍 正在爬取 {source_name} 的新聞...")
            
            try:
                source_news = self._crawl_single_source(
                    source_name, source_info, keywords, max_articles_per_source
                )
                all_news.extend(source_news)
                print(f"   ✅ {source_name}: 找到 {len(source_news)} 篇新聞")
                
            except Exception as e:
                print(f"   ❌ {source_name}: 爬取失敗 - {e}")
            
            # 延遲避免過於頻繁的請求
            time.sleep(random.uniform(2, 4))
        
        # 去重和排序
        unique_news = self._remove_duplicates(all_news)
        unique_news.sort(key=lambda x: x.get('timestamp', 0), reverse=True)
        
        print(f"\n📊 總共爬取到 {len(unique_news)} 篇財經新聞")
        
        return unique_news
    
    def _crawl_single_source(self, source_name, source_info, keywords, max_articles):
        """爬取單一新聞來源"""
        source_news = []
        
        for keyword in keywords[:3]:  # 限制關鍵字數量
            try:
                print(f"   🔍 搜尋關鍵字: {keyword}")
                
                # 構建搜尋 URL
                search_url = source_info['search_url'].format(keyword)
                
                response = requests.get(search_url, headers=self.headers, timeout=15)
                response.encoding = 'utf-8'
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, "html.parser")
                    
                    # 根據不同來源使用不同的解析策略
                    if source_name == '鉅亨網':
                        articles = self._parse_cnyes(soup, source_name, keyword)
                    elif source_name == 'MoneyDJ':
                        articles = self._parse_moneydj(soup, source_name, keyword)
                    elif source_name == 'CMoney':
                        articles = self._parse_cmoney(soup, source_name, keyword)
                    else:
                        articles = self._parse_generic(soup, source_name, keyword)
                    
                    source_news.extend(articles[:max_articles//len(keywords)])
                
                time.sleep(random.uniform(1, 2))
                
            except Exception as e:
                print(f"     ⚠️ 關鍵字 '{keyword}' 搜尋失敗: {e}")
                continue
        
        return source_news
    
    def _parse_cnyes(self, soup, source_name, keyword):
        """解析鉅亨網頁面"""
        articles = []
        
        # 尋找新聞連結
        news_links = soup.find_all("a", href=True)
        
        for link in news_links:
            href = link.get("href", "")
            title = link.get_text(strip=True)
            
            if "/news/" in href and title and len(title) > 10:
                if any(word in title for word in self._get_relevant_keywords(keyword)):
                    article = {
                        'source': source_name,
                        'title': title,
                        'url': f"https://www.cnyes.com{href}" if href.startswith("/") else href,
                        'keyword': keyword,
                        'timestamp': time.time(),
                        'content_preview': title[:100] + "..." if len(title) > 100 else title
                    }
                    articles.append(article)
        
        return articles
    
    def _parse_moneydj(self, soup, source_name, keyword):
        """解析 MoneyDJ 頁面"""
        articles = []
        
        # 尋找新聞表格
        tables = soup.find_all("table")
        
        for table in tables:
            rows = table.find_all("tr")
            
            for row in rows:
                cells = row.find_all("td")
                if len(cells) >= 2:
                    title_cell = cells[0]
                    link = title_cell.find("a")
                    
                    if link:
                        title = link.get_text(strip=True)
                        href = link.get("href", "")
                        
                        if title and len(title) > 10:
                            if any(word in title for word in self._get_relevant_keywords(keyword)):
                                article = {
                                    'source': source_name,
                                    'title': title,
                                    'url': href if href.startswith("http") else f"https://www.moneydj.com{href}",
                                    'keyword': keyword,
                                    'timestamp': time.time(),
                                    'content_preview': title[:100] + "..." if len(title) > 100 else title
                                }
                                articles.append(article)
        
        return articles
    
    def _parse_cmoney(self, soup, source_name, keyword):
        """解析 CMoney 頁面"""
        articles = []
        
        # 尋找新聞連結
        news_links = soup.find_all("a", href=True)
        
        for link in news_links:
            href = link.get("href", "")
            title = link.get_text(strip=True)
            
            if "/news/" in href and title and len(title) > 10:
                if any(word in title for word in self._get_relevant_keywords(keyword)):
                    article = {
                        'source': source_name,
                        'title': title,
                        'url': href if href.startswith("http") else f"https://www.cmoney.tw{href}",
                        'keyword': keyword,
                        'timestamp': time.time(),
                        'content_preview': title[:100] + "..." if len(title) > 100 else title
                    }
                    articles.append(article)
        
        return articles
    
    def _parse_generic(self, soup, source_name, keyword):
        """通用解析方法"""
        articles = []
        
        # 尋找所有連結
        links = soup.find_all("a", href=True)
        
        for link in links:
            href = link.get("href", "")
            title = link.get_text(strip=True)
            
            if title and len(title) > 10:
                if any(word in title for word in self._get_relevant_keywords(keyword)):
                    article = {
                        'source': source_name,
                        'title': title,
                        'url': href if href.startswith("http") else href,
                        'keyword': keyword,
                        'timestamp': time.time(),
                        'content_preview': title[:100] + "..." if len(title) > 100 else title
                    }
                    articles.append(article)
        
        return articles
    
    def _get_relevant_keywords(self, main_keyword):
        """獲取相關關鍵字"""
        relevant = [main_keyword]
        
        # 根據主要關鍵字找到相關分類
        for category, keywords in self.financial_keywords.items():
            if main_keyword in keywords or any(k in main_keyword for k in keywords):
                relevant.extend(keywords[:5])  # 限制關鍵字數量
                break
        
        return relevant
    
    def _remove_duplicates(self, news_list):
        """移除重複新聞"""
        seen = set()
        unique = []
        
        for news in news_list:
            # 使用標題作為唯一識別
            title_key = news['title'][:50]
            
            if title_key not in seen:
                seen.add(title_key)
                unique.append(news)
        
        return unique
    
    def display_news(self, news_list):
        """顯示新聞結果"""
        if not news_list:
            print("❌ 沒有找到相關新聞")
            return
        
        print(f"\n" + "=" * 80)
        print(f"📰 財經新聞結果統計:")
        print(f"✅ 找到 {len(news_list)} 篇相關新聞")
        print("=" * 80)
        
        # 按來源分組顯示
        source_groups = {}
        for news in news_list:
            source = news['source']
            if source not in source_groups:
                source_groups[source] = []
            source_groups[source].append(news)
        
        for source, articles in source_groups.items():
            print(f"\n📰 {source} ({len(articles)} 篇):")
            print("-" * 60)
            
            for i, article in enumerate(articles, 1):
                print(f"{i}. {article['title']}")
                print(f"   關鍵字: {article['keyword']}")
                print(f"   連結: {article['url']}")
                print(f"   預覽: {article['content_preview']}")
                print()
    
    def save_to_json(self, news_list, filename=None):
        """將新聞儲存為 JSON 檔案"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"financial_news_{timestamp}.json"
        
        try:
            # 準備儲存資料
            save_data = {
                'crawl_time': datetime.now().isoformat(),
                'total_count': len(news_list),
                'news': []
            }
            
            for news in news_list:
                save_data['news'].append({
                    'source': news['source'],
                    'title': news['title'],
                    'url': news['url'],
                    'keyword': news['keyword'],
                    'timestamp': news['timestamp'],
                    'content_preview': news['content_preview']
                })
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            print(f"💾 新聞資料已儲存至: {filename}")
            
        except Exception as e:
            print(f"❌ 儲存檔案失敗: {e}")

def main():
    """主程式"""
    print("📰 綜合財經新聞爬蟲")
    print("=" * 60)
    print("多來源財經新聞整合爬蟲")
    print("=" * 60)
    
    # 建立爬蟲實例
    crawler = FinancialNewsCrawler()
    
    # 設定搜尋參數
    print("\n🔍 可用的財經關鍵字分類:")
    for category, keywords in crawler.financial_keywords.items():
        print(f"   {category}: {', '.join(keywords[:5])}...")
    
    # 自定義關鍵字
    custom_keywords = input("\n請輸入要搜尋的關鍵字 (用逗號分隔，預設: 台股,美股,匯率): ").strip()
    if custom_keywords:
        keywords = [k.strip() for k in custom_keywords.split(',')]
    else:
        keywords = ['台股', '美股', '匯率']
    
    max_articles = input("每個來源最多爬取幾篇新聞 (預設: 10): ").strip()
    max_articles = int(max_articles) if max_articles.isdigit() else 10
    
    print(f"\n🔍 搜尋參數:")
    print(f"   關鍵字: {', '.join(keywords)}")
    print(f"   每來源最大文章數: {max_articles}")
    print("=" * 60)
    
    # 執行爬蟲
    news_list = crawler.crawl_all_sources(keywords, max_articles)
    
    # 顯示結果
    crawler.display_news(news_list)
    
    # 詢問是否儲存
    if news_list:
        save_choice = input("\n💾 是否要儲存結果到 JSON 檔案? (y/n): ").strip().lower()
        if save_choice in ['y', 'yes', '是']:
            crawler.save_to_json(news_list)
    
    print(f"\n🎉 爬蟲完成！共找到 {len(news_list)} 篇財經新聞")

if __name__ == "__main__":
    main()


