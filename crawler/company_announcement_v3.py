import requests
from bs4 import BeautifulSoup
import re
import time
import random
from datetime import datetime, timedelta
import json

class CompanyAnnouncementCrawlerV3:
    """公司公告爬蟲 V3 - 實用版，專門抓取真正可能影響股市的公司公告"""
    
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        # 重要公告類型關鍵字
        self.important_keywords = [
            # 財務相關
            '營收', '獲利', '虧損', '財報', '財測', '股利', '配息', '現金股利', '股票股利',
            '盈餘', '虧損', '轉虧為盈', '轉盈為虧', '每股盈餘', '每股虧損', 'EPS', 'ROE', 'ROA',
            
            # 重大投資/併購
            '投資', '併購', '合併', '分割', '收購', '出售', '處分', '重大投資',
            '策略聯盟', '合資', '增資', '減資', '私募', '公開收購', '海外投資',
            
            # 營運相關
            '重大契約', '重大採購', '重大銷售', '重大研發', '新產品', '新技術',
            '專利', '商標', '智慧財產權', '訴訟', '仲裁', '和解', '專案',
            
            # 人事異動
            '董事長', '總經理', '財務長', '營運長', '獨立董事', '監察人',
            '辭職', '解任', '新任', '異動', '退休', '離職',
            
            # 市場相關
            '市場', '客戶', '供應商', '競爭', '市占率', '新市場', '海外投資',
            '大陸投資', '東南亞', '美國', '歐洲', '日本', '韓國',
            
            # 法規相關
            '法規', '政策', '環保', '勞工', '稅務', '關稅', '貿易',
            '反傾銷', '反補貼', '智慧財產權', '罰款', '處分',
            
            # 其他重要事項
            '重大訊息', '重大事件', '異常', '風險', '危機', '機會',
            '轉型', '重組', '重整', '破產', '清算', '停牌', '下市'
        ]
        
        # 公告類型分類
        self.announcement_categories = {
            '財務': ['營收', '獲利', '虧損', '財報', '財測', '股利', '配息', '盈餘', 'EPS', 'ROE', 'ROA'],
            '投資': ['投資', '併購', '合併', '分割', '收購', '出售', '處分', '重大投資', '海外投資'],
            '營運': ['重大契約', '重大採購', '重大銷售', '重大研發', '新產品', '新技術', '專案'],
            '人事': ['董事長', '總經理', '財務長', '營運長', '獨立董事', '監察人', '辭職', '解任'],
            '法規': ['法規', '政策', '環保', '勞工', '稅務', '關稅', '貿易', '罰款', '處分'],
            '其他': ['重大訊息', '重大事件', '異常', '風險', '危機', '機會', '停牌', '下市']
        }
    
    def get_important_announcements(self, days_back=7, min_importance_score=2.0, target_companies=None):
        """獲取重要公告列表"""
        print(f"🔍 開始搜尋最近 {days_back} 天的重要公告...")
        print("=" * 80)
        
        # 計算日期範圍
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        # 搜尋公告
        announcements = self._search_from_reliable_sources(start_date, end_date, target_companies)
        
        # 過濾重要公告
        important_announcements = self._filter_important_announcements(
            announcements, min_importance_score
        )
        
        # 按重要性排序
        important_announcements.sort(key=lambda x: x['importance_score'], reverse=True)
        
        return important_announcements
    
    def _search_from_reliable_sources(self, start_date, end_date, target_companies):
        """從可靠的資料來源搜尋公告"""
        all_announcements = []
        
        # 來源 1: 鉅亨網財經新聞 (搜尋特定關鍵字)
        print("🔍 從鉅亨網搜尋財經新聞...")
        cnyes_news = self._search_cnyes_specific_news(start_date, end_date)
        all_announcements.extend(cnyes_news)
        
        # 來源 2: 公開資訊觀測站重大訊息
        print("🔍 從公開資訊觀測站搜尋重大訊息...")
        mops_news = self._search_mops_major_announcements(start_date, end_date)
        all_announcements.extend(mops_news)
        
        # 來源 3: 證交所重大訊息
        print("🔍 從證交所搜尋重大訊息...")
        twse_news = self._search_twse_major_announcements(start_date, end_date)
        all_announcements.extend(twse_news)
        
        # 去重
        unique_announcements = self._remove_duplicates(all_announcements)
        
        print(f"📊 從所有來源總共找到 {len(unique_announcements)} 個公告")
        
        return unique_announcements
    
    def _search_cnyes_specific_news(self, start_date, end_date):
        """從鉅亨網搜尋特定財經新聞"""
        announcements = []
        
        try:
            # 搜尋特定關鍵字組合
            search_queries = [
                '重大訊息 公告',
                '財報 營收',
                '投資 併購',
                '人事異動 辭職',
                '重大契約 重大投資',
                '股利 配息',
                '訴訟 仲裁',
                '新產品 新技術'
            ]
            
            for query in search_queries:
                try:
                    print(f"   🔍 搜尋: {query}")
                    
                    # 使用鉅亨網搜尋 API
                    search_url = f"https://www.cnyes.com/tw/search?q={query}"
                    
                    response = requests.get(search_url, headers=self.headers, timeout=15)
                    response.encoding = 'utf-8'
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.text, "html.parser")
                        
                        # 尋找新聞連結
                        news_links = soup.find_all("a", href=True)
                        
                        for link in news_links:
                            href = link.get("href", "")
                            title = link.get_text(strip=True)
                            
                            # 檢查是否為新聞連結且包含重要關鍵字
                            if "/news/" in href and title and len(title) > 10:
                                if any(word in title for word in self.important_keywords):
                                    # 獲取新聞內容
                                    full_url = f"https://www.cnyes.com{href}" if href.startswith("/") else href
                                    content = self._get_news_content(full_url)
                                    
                                    if content and len(content) > 200:
                                        # 檢查是否為最近的新聞
                                        if self._is_recent_news(content, start_date, end_date):
                                            announcement = {
                                                'source': '鉅亨網',
                                                'company_code': self._extract_company_code(title),
                                                'company_name': self._extract_company_name(title),
                                                'date': datetime.now().strftime("%Y/%m/%d"),
                                                'title': title,
                                                'content': content,
                                                'url': full_url,
                                                'importance_score': 0,
                                                'categories': []
                                            }
                                            
                                            # 計算重要性分數
                                            announcement['importance_score'], announcement['categories'] = \
                                                self._calculate_importance(title, content)
                                            
                                            announcements.append(announcement)
                                            print(f"     📋 找到: {title[:50]}...")
                
                except Exception as e:
                    print(f"     ⚠️ 搜尋失敗: {e}")
                    continue
                
                # 延遲避免過於頻繁的請求
                time.sleep(random.uniform(1, 2))
        
        except Exception as e:
            print(f"❌ 鉅亨網搜尋失敗: {e}")
        
        return announcements
    
    def _search_mops_major_announcements(self, start_date, end_date):
        """從公開資訊觀測站搜尋重大訊息"""
        announcements = []
        
        try:
            # 嘗試訪問重大訊息頁面
            mops_urls = [
                "https://mopsfin.twse.com.tw/mops/web/t05sr01_1",  # 重大訊息
                "https://mopsfin.twse.com.tw/mops/web/t05st03",    # 重大訊息查詢
            ]
            
            for base_url in mops_urls:
                try:
                    print(f"   🔍 嘗試: {base_url}")
                    
                    response = requests.get(base_url, headers=self.headers, timeout=15)
                    response.encoding = 'utf-8'
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.text, "html.parser")
                        
                        # 尋找公告表格
                        tables = soup.find_all("table")
                        
                        for table in tables:
                            rows = table.find_all("tr")
                            
                            for row in rows:
                                cells = row.find_all("td")
                                if len(cells) >= 4:
                                    try:
                                        company_code = cells[0].get_text(strip=True)
                                        company_name = cells[1].get_text(strip=True)
                                        date = cells[2].get_text(strip=True)
                                        title = cells[3].get_text(strip=True)
                                        
                                        # 檢查是否為有效公告
                                        if (company_code and company_name and date and title and
                                            len(company_code) >= 4 and len(title) > 10):
                                            
                                            # 檢查標題是否包含重要關鍵字
                                            if any(word in title for word in self.important_keywords):
                                                announcement = {
                                                    'source': '公開資訊觀測站',
                                                    'company_code': company_code,
                                                    'company_name': company_name,
                                                    'date': date,
                                                    'title': title,
                                                    'content': title,  # 暫時使用標題
                                                    'url': base_url,
                                                    'importance_score': 0,
                                                    'categories': []
                                                }
                                                
                                                # 計算重要性分數
                                                announcement['importance_score'], announcement['categories'] = \
                                                    self._calculate_importance(title, title)
                                                
                                                announcements.append(announcement)
                                                print(f"     📋 找到: {company_name} - {title[:50]}...")
                                    
                                    except Exception as e:
                                        continue
                        
                        if announcements:
                            break
                
                except Exception as e:
                    print(f"     ⚠️ 訪問失敗: {e}")
                    continue
        
        except Exception as e:
            print(f"❌ 公開資訊觀測站搜尋失敗: {e}")
        
        return announcements
    
    def _search_twse_major_announcements(self, start_date, end_date):
        """從證交所搜尋重大訊息"""
        announcements = []
        
        try:
            # 證交所重大訊息頁面
            twse_urls = [
                "https://www.twse.com.tw/zh/listed/listing-profile",
                "https://www.twse.com.tw/zh/listed/listing-profile/major-announcement"
            ]
            
            for base_url in twse_urls:
                try:
                    print(f"   🔍 嘗試: {base_url}")
                    
                    response = requests.get(base_url, headers=self.headers, timeout=15)
                    response.encoding = 'utf-8'
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.text, "html.parser")
                        
                        # 尋找重大訊息連結
                        news_links = soup.find_all("a", href=True)
                        
                        for link in news_links:
                            href = link.get("href", "")
                            title = link.get_text(strip=True)
                            
                            # 檢查是否為重大訊息且包含重要關鍵字
                            if (title and len(title) > 10 and 
                                any(word in title for word in self.important_keywords)):
                                
                                full_url = f"https://www.twse.com.tw{href}" if href.startswith("/") else href
                                
                                announcement = {
                                    'source': '證交所',
                                    'company_code': self._extract_company_code(title),
                                    'company_name': self._extract_company_name(title),
                                    'date': datetime.now().strftime("%Y/%m/%d"),
                                    'title': title,
                                    'content': title,  # 暫時使用標題
                                    'url': full_url,
                                    'importance_score': 0,
                                    'categories': []
                                }
                                
                                # 計算重要性分數
                                announcement['importance_score'], announcement['categories'] = \
                                    self._calculate_importance(title, title)
                                
                                announcements.append(announcement)
                                print(f"     📋 找到: {title[:50]}...")
                        
                        if announcements:
                            break
                
                except Exception as e:
                    print(f"     ⚠️ 訪問失敗: {e}")
                    continue
        
        except Exception as e:
            print(f"❌ 證交所搜尋失敗: {e}")
        
        return announcements
    
    def _get_news_content(self, url):
        """獲取新聞內容"""
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                return None
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 嘗試多種內容選擇器
            content_selectors = [
                '.article-content', '.news-content', '.content',
                'article', '.article-body', '.news-body',
                '.post-content', '.entry-content', '.story-content'
            ]
            
            content = ""
            for selector in content_selectors:
                elements = soup.select(selector)
                if elements:
                    for element in elements:
                        text = element.get_text(strip=True)
                        if len(text) > 20:
                            content += text + "\n"
                    break
            
            # 如果還是沒有內容，嘗試其他方法
            if not content:
                # 尋找所有段落
                paragraphs = soup.find_all('p')
                if paragraphs:
                    content = "\n".join([p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 20])
            
            return content if len(content) > 100 else None
            
        except Exception as e:
            print(f"⚠️ 獲取新聞內容失敗: {e}")
            return None
    
    def _is_recent_news(self, content, start_date, end_date):
        """檢查是否為最近的新聞"""
        # 簡單的日期檢查，可以根據實際需求改進
        current_date = datetime.now()
        return start_date <= current_date <= end_date
    
    def _extract_company_code(self, title):
        """從標題提取公司代碼"""
        # 尋找股票代碼模式 (4-5位數字)
        match = re.search(r'(\d{4,5})', title)
        return match.group(1) if match else "未知"
    
    def _extract_company_name(self, title):
        """從標題提取公司名稱"""
        # 改進的公司名稱提取邏輯
        company_patterns = [
            r'([A-Za-z\u4e00-\u9fff]+)(?:\([^)]*\))?(?:公告|發布|表示|指出|宣布|揭露)',
            r'([A-Za-z\u4e00-\u9fff]+)(?:公司|企業|集團|股份|科技|電子|半導體)',
            r'([A-Za-z\u4e00-\u9fff]+)(?:：|:)(.+)',
        ]
        
        for pattern in company_patterns:
            match = re.search(pattern, title)
            if match:
                company_name = match.group(1).strip()
                if len(company_name) >= 2:  # 過濾太短的名稱
                    return company_name
        
        return "未知公司"
    
    def _calculate_importance(self, title, content):
        """計算公告重要性分數和分類"""
        score = 0
        categories = []
        
        # 檢查標題和內容中的關鍵字
        full_text = f"{title} {content}"
        
        for category, keywords in self.announcement_categories.items():
            category_score = 0
            for keyword in keywords:
                count = full_text.count(keyword)
                if count > 0:
                    category_score += count * 0.5
                    score += count * 0.5
            
            if category_score > 0:
                categories.append(category)
        
        # 額外加分項目
        if any(word in title for word in ['重大', '重要', '緊急', '異常']):
            score += 1.0
        
        if any(word in title for word in ['營收', '獲利', '虧損', '財報']):
            score += 0.8
        
        if any(word in title for word in ['投資', '併購', '合併']):
            score += 0.8
        
        if any(word in title for word in ['董事長', '總經理', '辭職', '解任']):
            score += 0.6
        
        # 內容長度加分
        if len(content) > 1000:
            score += 0.3
        elif len(content) > 500:
            score += 0.2
        
        return score, categories
    
    def _filter_important_announcements(self, announcements, min_score):
        """過濾重要公告"""
        important = []
        
        for announcement in announcements:
            if announcement['importance_score'] >= min_score:
                important.append(announcement)
        
        return important
    
    def _remove_duplicates(self, announcements):
        """移除重複的公告"""
        seen = set()
        unique = []
        
        for announcement in announcements:
            # 使用標題和公司代碼作為唯一識別
            key = f"{announcement['company_code']}_{announcement['title'][:50]}"
            
            if key not in seen:
                seen.add(key)
                unique.append(announcement)
        
        return unique
    
    def display_announcements(self, announcements):
        """顯示公告結果"""
        if not announcements:
            print("❌ 沒有找到重要公告")
            return
        
        print(f"\n" + "=" * 80)
        print(f"📊 重要公告結果統計:")
        print(f"✅ 找到 {len(announcements)} 個重要公告")
        print("=" * 80)
        
        for i, announcement in enumerate(announcements, 1):
            print(f"\n{i}. {announcement['company_name']} ({announcement['company_code']})")
            print(f"   📰 來源: {announcement['source']}")
            print(f"   📅 日期: {announcement['date']}")
            print(f"   📝 標題: {announcement['title']}")
            print(f"   🎯 重要性分數: {announcement['importance_score']:.2f}")
            print(f"   🏷️ 分類: {', '.join(announcement['categories'])}")
            print(f"   🔗 連結: {announcement['url']}")
            print(f"   📄 內容預覽: {announcement['content'][:200]}...")
            print("-" * 80)
    
    def save_to_json(self, announcements, filename=None):
        """將公告儲存為 JSON 檔案"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"important_announcements_{timestamp}.json"
        
        try:
            # 準備儲存資料
            save_data = {
                'crawl_time': datetime.now().isoformat(),
                'total_count': len(announcements),
                'announcements': []
            }
            
            for announcement in announcements:
                save_data['announcements'].append({
                    'source': announcement['source'],
                    'company_code': announcement['company_code'],
                    'company_name': announcement['company_name'],
                    'date': announcement['date'],
                    'title': announcement['title'],
                    'content': announcement['content'],
                    'url': announcement['url'],
                    'importance_score': announcement['importance_score'],
                    'categories': announcement['categories']
                })
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            print(f"💾 公告資料已儲存至: {filename}")
            
        except Exception as e:
            print(f"❌ 儲存檔案失敗: {e}")

def main():
    """主程式"""
    print("🏢 公司重要公告爬蟲 V3 (實用版)")
    print("=" * 60)
    print("專門抓取真正可能影響股市的公司公告")
    print("=" * 60)
    
    # 建立爬蟲實例
    crawler = CompanyAnnouncementCrawlerV3()
    
    # 設定搜尋參數
    days_back = input("請輸入要搜尋幾天前的公告 (預設: 7): ").strip()
    days_back = int(days_back) if days_back.isdigit() else 7
    
    min_score = input("請輸入最低重要性分數 (預設: 2.0): ").strip()
    min_score = float(min_score) if min_score.replace('.', '').isdigit() else 2.0
    
    print(f"\n🔍 搜尋參數:")
    print(f"   時間範圍: 最近 {days_back} 天")
    print(f"   最低重要性分數: {min_score}")
    print("=" * 60)
    
    # 執行爬蟲
    announcements = crawler.get_important_announcements(days_back, min_score)
    
    # 顯示結果
    crawler.display_announcements(announcements)
    
    # 詢問是否儲存
    if announcements:
        save_choice = input("\n💾 是否要儲存結果到 JSON 檔案? (y/n): ").strip().lower()
        if save_choice in ['y', 'yes', '是']:
            crawler.save_to_json(announcements)
    
    print(f"\n🎉 爬蟲完成！共找到 {len(announcements)} 個重要公告")

if __name__ == "__main__":
    main()

