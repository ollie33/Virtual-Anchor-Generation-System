import requests
from bs4 import BeautifulSoup
import re
import time
import random
from datetime import datetime, timedelta
import json

class SocialMediaCrawler:
    """社群媒體和論壇爬蟲 - 抓取投資討論和市場情緒"""
    
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        # 社群媒體和論壇來源
        self.social_sources = {
            'PTT股票版': {
                'base_url': 'https://www.ptt.cc/bbs/Stock/',
                'search_url': 'https://www.ptt.cc/bbs/Stock/search?q={}',
                'type': 'forum'
            },
            'Mobile01投資理財': {
                'base_url': 'https://www.mobile01.com/forumtopic.php?c=16',
                'search_url': 'https://www.mobile01.com/search.php?q={}',
                'type': 'forum'
            },
            '巴哈姆特股市版': {
                'base_url': 'https://forum.gamer.com.tw/B.php?bsn=60076',
                'search_url': 'https://forum.gamer.com.tw/search.php?q={}',
                'type': 'forum'
            },
            'Dcard投資版': {
                'base_url': 'https://www.dcard.tw/f/investment',
                'search_url': 'https://www.dcard.tw/search?query={}',
                'type': 'social'
            },
            'Facebook投資社團': {
                'base_url': 'https://www.facebook.com/groups/',
                'search_url': 'https://www.facebook.com/search/posts/?q={}',
                'type': 'social'
            }
        }
        
        # 投資相關關鍵字
        self.investment_keywords = {
            '股票': ['台積電', '鴻海', '聯發科', '台股', '美股', '港股', '漲停', '跌停', '除權', '除息'],
            '基金': ['基金', 'ETF', '共同基金', '指數基金', '債券基金', '股票基金', '平衡基金'],
            '外匯': ['美元', '台幣', '人民幣', '日圓', '歐元', '匯率', '外匯', '升值', '貶值'],
            '期貨': ['期貨', '選擇權', '權證', '槓桿', '保證金', '結算', '交割'],
            '房地產': ['房價', '房市', '建商', '土地', '都更', '房貸', '租金'],
            '虛擬貨幣': ['比特幣', '以太幣', '加密貨幣', '區塊鏈', 'DeFi', 'NFT'],
            '投資策略': ['價值投資', '成長投資', '技術分析', '基本面分析', '分散投資', '定期定額']
        }
        
        # 情緒關鍵字
        self.sentiment_keywords = {
            '正面': ['看好', '樂觀', '利多', '上漲', '突破', '強勢', '買入', '持有', '推薦', '機會'],
            '負面': ['看壞', '悲觀', '利空', '下跌', '跌破', '弱勢', '賣出', '觀望', '風險', '危機'],
            '中性': ['持平', '盤整', '震盪', '觀望', '等待', '觀察', '分析', '研究']
        }
    
    def crawl_investment_discussions(self, keywords=None, max_posts_per_source=20):
        """爬取投資討論內容"""
        if keywords is None:
            keywords = ['台積電', '台股', '投資', '股票']
        
        all_posts = []
        
        for source_name, source_info in self.social_sources.items():
            print(f"🔍 正在爬取 {source_name} 的討論...")
            
            try:
                source_posts = self._crawl_single_social_source(
                    source_name, source_info, keywords, max_posts_per_source
                )
                all_posts.extend(source_posts)
                print(f"   ✅ {source_name}: 找到 {len(source_posts)} 篇討論")
                
            except Exception as e:
                print(f"   ❌ {source_name}: 爬取失敗 - {e}")
            
            # 延遲避免過於頻繁的請求
            time.sleep(random.uniform(3, 5))
        
        # 去重和排序
        unique_posts = self._remove_duplicates(all_posts)
        unique_posts.sort(key=lambda x: x.get('timestamp', 0), reverse=True)
        
        print(f"\n📊 總共爬取到 {len(unique_posts)} 篇投資討論")
        
        return unique_posts
    
    def _crawl_single_social_source(self, source_name, source_info, keywords, max_posts):
        """爬取單一社群媒體來源"""
        source_posts = []
        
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
                    if source_name == 'PTT股票版':
                        posts = self._parse_ptt(soup, source_name, keyword)
                    elif source_name == 'Mobile01投資理財':
                        posts = self._parse_mobile01(soup, source_name, keyword)
                    elif source_name == '巴哈姆特股市版':
                        posts = self._parse_bahamut(soup, source_name, keyword)
                    else:
                        posts = self._parse_generic_social(soup, source_name, keyword)
                    
                    source_posts.extend(posts[:max_posts//len(keywords)])
                
                time.sleep(random.uniform(2, 3))
                
            except Exception as e:
                print(f"     ⚠️ 關鍵字 '{keyword}' 搜尋失敗: {e}")
                continue
        
        return source_posts
    
    def _parse_ptt(self, soup, source_name, keyword):
        """解析 PTT 股票版"""
        posts = []
        
        # 尋找文章列表
        articles = soup.find_all("div", class_="r-ent")
        
        for article in articles:
            try:
                title_element = article.find("div", class_="title")
                if title_element:
                    link = title_element.find("a")
                    if link:
                        title = link.get_text(strip=True)
                        href = link.get("href", "")
                        
                        if title and len(title) > 5:
                            if any(word in title for word in self._get_relevant_investment_keywords(keyword)):
                                # 獲取發文時間
                                date_element = article.find("div", class_="date")
                                post_date = date_element.get_text(strip=True) if date_element else "未知"
                                
                                # 獲取作者
                                author_element = article.find("div", class_="author")
                                author = author_element.get_text(strip=True) if author_element else "匿名"
                                
                                post = {
                                    'source': source_name,
                                    'title': title,
                                    'author': author,
                                    'date': post_date,
                                    'url': f"https://www.ptt.cc{href}" if href.startswith("/") else href,
                                    'keyword': keyword,
                                    'timestamp': time.time(),
                                    'type': 'forum_post',
                                    'sentiment': self._analyze_sentiment(title)
                                }
                                posts.append(post)
            except Exception as e:
                continue
        
        return posts
    
    def _parse_mobile01(self, soup, source_name, keyword):
        """解析 Mobile01 投資理財版"""
        posts = []
        
        # 尋找討論串
        discussions = soup.find_all("div", class_="forum-item")
        
        for discussion in discussions:
            try:
                title_element = discussion.find("a", class_="forum-item-title")
                if title_element:
                    title = title_element.get_text(strip=True)
                    href = title_element.get("href", "")
                    
                    if title and len(title) > 5:
                        if any(word in title for word in self._get_relevant_investment_keywords(keyword)):
                            # 獲取發文時間
                            time_element = discussion.find("span", class_="time")
                            post_time = time_element.get_text(strip=True) if time_element else "未知"
                            
                            # 獲取作者
                            author_element = discussion.find("a", class_="author")
                            author = author_element.get_text(strip=True) if author_element else "匿名"
                            
                            post = {
                                'source': source_name,
                                'title': title,
                                'author': author,
                                'date': post_time,
                                'url': href if href.startswith("http") else f"https://www.mobile01.com{href}",
                                'keyword': keyword,
                                'timestamp': time.time(),
                                'type': 'forum_post',
                                'sentiment': self._analyze_sentiment(title)
                            }
                            posts.append(post)
            except Exception as e:
                continue
        
        return posts
    
    def _parse_bahamut(self, soup, source_name, keyword):
        """解析巴哈姆特股市版"""
        posts = []
        
        # 尋找討論串
        discussions = soup.find_all("tr", class_="b-list__row")
        
        for discussion in discussions:
            try:
                title_element = discussion.find("a", class_="b-list__main__title")
                if title_element:
                    title = title_element.get_text(strip=True)
                    href = title_element.get("href", "")
                    
                    if title and len(title) > 5:
                        if any(word in title for word in self._get_relevant_investment_keywords(keyword)):
                            # 獲取發文時間
                            time_element = discussion.find("td", class_="b-list__time")
                            post_time = time_element.get_text(strip=True) if time_element else "未知"
                            
                            # 獲取作者
                            author_element = discussion.find("a", class_="b-list__user")
                            author = author_element.get_text(strip=True) if author_element else "匿名"
                            
                            post = {
                                'source': source_name,
                                'title': title,
                                'author': author,
                                'date': post_time,
                                'url': href if href.startswith("http") else f"https://forum.gamer.com.tw{href}",
                                'keyword': keyword,
                                'timestamp': time.time(),
                                'type': 'forum_post',
                                'sentiment': self._analyze_sentiment(title)
                            }
                            posts.append(post)
            except Exception as e:
                continue
        
        return posts
    
    def _parse_generic_social(self, soup, source_name, keyword):
        """通用社群媒體解析方法"""
        posts = []
        
        # 尋找所有連結
        links = soup.find_all("a", href=True)
        
        for link in links:
            title = link.get_text(strip=True)
            href = link.get("href", "")
            
            if title and len(title) > 5:
                if any(word in title for word in self._get_relevant_investment_keywords(keyword)):
                    post = {
                        'source': source_name,
                        'title': title,
                        'author': '未知',
                        'date': '未知',
                        'url': href if href.startswith("http") else href,
                        'keyword': keyword,
                        'timestamp': time.time(),
                        'type': 'social_post',
                        'sentiment': self._analyze_sentiment(title)
                    }
                    posts.append(post)
        
        return posts
    
    def _get_relevant_investment_keywords(self, main_keyword):
        """獲取相關投資關鍵字"""
        relevant = [main_keyword]
        
        # 根據主要關鍵字找到相關分類
        for category, keywords in self.investment_keywords.items():
            if main_keyword in keywords or any(k in main_keyword for k in keywords):
                relevant.extend(keywords[:5])  # 限制關鍵字數量
                break
        
        return relevant
    
    def _analyze_sentiment(self, text):
        """分析文本情緒"""
        positive_count = sum(1 for word in self.sentiment_keywords['正面'] if word in text)
        negative_count = sum(1 for word in self.sentiment_keywords['負面'] if word in text)
        neutral_count = sum(1 for word in self.sentiment_keywords['中性'] if word in text)
        
        if positive_count > negative_count and positive_count > neutral_count:
            return '正面'
        elif negative_count > positive_count and negative_count > neutral_count:
            return '負面'
        else:
            return '中性'
    
    def _remove_duplicates(self, posts_list):
        """移除重複貼文"""
        seen = set()
        unique = []
        
        for post in posts_list:
            # 使用標題和作者作為唯一識別
            post_key = f"{post['title'][:50]}_{post['author']}"
            
            if post_key not in seen:
                seen.add(post_key)
                unique.append(post)
        
        return unique
    
    def display_posts(self, posts_list):
        """顯示討論結果"""
        if not posts_list:
            print("❌ 沒有找到相關討論")
            return
        
        print(f"\n" + "=" * 80)
        print(f"💬 投資討論結果統計:")
        print(f"✅ 找到 {len(posts_list)} 篇相關討論")
        print("=" * 80)
        
        # 按來源分組顯示
        source_groups = {}
        for post in posts_list:
            source = post['source']
            if source not in source_groups:
                source_groups[source] = []
            source_groups[source].append(post)
        
        for source, posts in source_groups.items():
            print(f"\n💬 {source} ({len(posts)} 篇):")
            print("-" * 60)
            
            for i, post in enumerate(posts, 1):
                print(f"{i}. {post['title']}")
                print(f"   作者: {post['author']}")
                print(f"   時間: {post['date']}")
                print(f"   關鍵字: {post['keyword']}")
                print(f"   情緒: {post['sentiment']}")
                print(f"   連結: {post['url']}")
                print()
    
    def save_to_json(self, posts_list, filename=None):
        """將討論儲存為 JSON 檔案"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"investment_discussions_{timestamp}.json"
        
        try:
            # 準備儲存資料
            save_data = {
                'crawl_time': datetime.now().isoformat(),
                'total_count': len(posts_list),
                'posts': []
            }
            
            for post in posts_list:
                save_data['posts'].append({
                    'source': post['source'],
                    'title': post['title'],
                    'author': post['author'],
                    'date': post['date'],
                    'url': post['url'],
                    'keyword': post['keyword'],
                    'timestamp': post['timestamp'],
                    'type': post['type'],
                    'sentiment': post['sentiment']
                })
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            print(f"💾 討論資料已儲存至: {filename}")
            
        except Exception as e:
            print(f"❌ 儲存檔案失敗: {e}")
    
    def get_sentiment_analysis(self, posts_list):
        """獲取情緒分析統計"""
        sentiment_counts = {'正面': 0, '負面': 0, '中性': 0}
        
        for post in posts_list:
            sentiment = post.get('sentiment', '中性')
            sentiment_counts[sentiment] += 1
        
        total = len(posts_list)
        if total > 0:
            print(f"\n📊 情緒分析統計:")
            print(f"   正面: {sentiment_counts['正面']} ({sentiment_counts['正面']/total*100:.1f}%)")
            print(f"   負面: {sentiment_counts['負面']} ({sentiment_counts['負面']/total*100:.1f}%)")
            print(f"   中性: {sentiment_counts['中性']} ({sentiment_counts['中性']/total*100:.1f}%)")
        
        return sentiment_counts

def main():
    """主程式"""
    print("💬 社群媒體投資討論爬蟲")
    print("=" * 60)
    print("抓取投資討論和市場情緒")
    print("=" * 60)
    
    # 建立爬蟲實例
    crawler = SocialMediaCrawler()
    
    # 設定搜尋參數
    print("\n🔍 可用的投資關鍵字分類:")
    for category, keywords in crawler.investment_keywords.items():
        print(f"   {category}: {', '.join(keywords[:5])}...")
    
    # 自定義關鍵字
    custom_keywords = input("\n請輸入要搜尋的關鍵字 (用逗號分隔，預設: 台積電,台股,投資): ").strip()
    if custom_keywords:
        keywords = [k.strip() for k in custom_keywords.split(',')]
    else:
        keywords = ['台積電', '台股', '投資']
    
    max_posts = input("每個來源最多爬取幾篇討論 (預設: 20): ").strip()
    max_posts = int(max_posts) if max_posts.isdigit() else 20
    
    print(f"\n🔍 搜尋參數:")
    print(f"   關鍵字: {', '.join(keywords)}")
    print(f"   每來源最大討論數: {max_posts}")
    print("=" * 60)
    
    # 執行爬蟲
    posts_list = crawler.crawl_investment_discussions(keywords, max_posts)
    
    # 顯示結果
    crawler.display_posts(posts_list)
    
    # 情緒分析
    if posts_list:
        crawler.get_sentiment_analysis(posts_list)
    
    # 詢問是否儲存
    if posts_list:
        save_choice = input("\n💾 是否要儲存結果到 JSON 檔案? (y/n): ").strip().lower()
        if save_choice in ['y', 'yes', '是']:
            crawler.save_to_json(posts_list)
    
    print(f"\n🎉 爬蟲完成！共找到 {len(posts_list)} 篇投資討論")

if __name__ == "__main__":
    main()


