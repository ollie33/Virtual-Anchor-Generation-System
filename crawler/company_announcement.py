import requests
from bs4 import BeautifulSoup
import re
import time
import random
from datetime import datetime, timedelta
import json

class CompanyAnnouncementCrawler:
    """公司公告爬蟲 - 專門抓取可能影響股市的重要公告"""
    
    def __init__(self):
        self.base_url = "https://mopsfin.twse.com.tw"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        # 重要公告類型關鍵字
        self.important_keywords = [
            # 財務相關
            '營收', '獲利', '虧損', '財報', '財測', '股利', '配息', '現金股利', '股票股利',
            '盈餘', '虧損', '轉虧為盈', '轉盈為虧', '每股盈餘', '每股虧損',
            
            # 重大投資/併購
            '投資', '併購', '合併', '分割', '收購', '出售', '處分', '重大投資',
            '策略聯盟', '合資', '增資', '減資', '私募', '公開收購',
            
            # 營運相關
            '重大契約', '重大採購', '重大銷售', '重大研發', '新產品', '新技術',
            '專利', '商標', '智慧財產權', '訴訟', '仲裁', '和解',
            
            # 人事異動
            '董事長', '總經理', '財務長', '營運長', '獨立董事', '監察人',
            '辭職', '解任', '新任', '異動',
            
            # 市場相關
            '市場', '客戶', '供應商', '競爭', '市占率', '新市場', '海外投資',
            '大陸投資', '東南亞', '美國', '歐洲',
            
            # 法規相關
            '法規', '政策', '環保', '勞工', '稅務', '關稅', '貿易',
            '反傾銷', '反補貼', '智慧財產權',
            
            # 其他重要事項
            '重大訊息', '重大事件', '異常', '風險', '危機', '機會',
            '轉型', '重組', '重整', '破產', '清算'
        ]
        
        # 公告類型分類
        self.announcement_categories = {
            '財務': ['營收', '獲利', '虧損', '財報', '財測', '股利', '配息', '盈餘'],
            '投資': ['投資', '併購', '合併', '分割', '收購', '出售', '處分', '重大投資'],
            '營運': ['重大契約', '重大採購', '重大銷售', '重大研發', '新產品', '新技術'],
            '人事': ['董事長', '總經理', '財務長', '營運長', '獨立董事', '監察人'],
            '法規': ['法規', '政策', '環保', '勞工', '稅務', '關稅', '貿易'],
            '其他': ['重大訊息', '重大事件', '異常', '風險', '危機', '機會']
        }
    
    def get_important_announcements(self, days_back=7, min_importance_score=2.0):
        """獲取重要公告列表"""
        print(f"🔍 開始搜尋最近 {days_back} 天的重要公告...")
        print("=" * 80)
        
        # 計算日期範圍
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        # 搜尋公告
        announcements = self._search_announcements(start_date, end_date)
        
        # 過濾重要公告
        important_announcements = self._filter_important_announcements(
            announcements, min_importance_score
        )
        
        # 按重要性排序
        important_announcements.sort(key=lambda x: x['importance_score'], reverse=True)
        
        return important_announcements
    
    def _search_announcements(self, start_date, end_date):
        """搜尋公告"""
        announcements = []
        
        try:
            # 使用公開資訊觀測站的搜尋功能
            search_url = f"{self.base_url}/mops/web/t05st03"
            
            # 搜尋參數
            params = {
                'encodeURIComponent': '1',
                'step': '1',
                'firstin': '1',
                'off': '1',
                'keyword4': '',
                'code1': '',
                'TYPEK2': '',
                'isnew': 'false',
                'co_id': '',
                'year': str(end_date.year),
                'month': str(end_date.month).zfill(2)
            }
            
            response = requests.get(search_url, params=params, headers=self.headers, timeout=15)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                print(f"⚠️ 無法訪問公告搜尋頁面: {response.status_code}")
                return announcements
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 解析公告列表
            announcement_rows = soup.find_all("tr", class_="tbl")
            
            for row in announcement_rows:
                try:
                    cells = row.find_all("td")
                    if len(cells) >= 4:
                        # 提取公告資訊
                        company_code = cells[0].get_text(strip=True)
                        company_name = cells[1].get_text(strip=True)
                        announcement_date = cells[2].get_text(strip=True)
                        title = cells[3].get_text(strip=True)
                        
                        # 檢查日期是否在範圍內
                        if self._is_date_in_range(announcement_date, start_date, end_date):
                            # 獲取詳細內容
                            detail_url = self._get_detail_url(row)
                            if detail_url:
                                content = self._get_announcement_content(detail_url)
                                
                                if content:
                                    announcement = {
                                        'company_code': company_code,
                                        'company_name': company_name,
                                        'date': announcement_date,
                                        'title': title,
                                        'content': content,
                                        'url': detail_url,
                                        'importance_score': 0,
                                        'categories': []
                                    }
                                    
                                    # 計算重要性分數
                                    announcement['importance_score'], announcement['categories'] = \
                                        self._calculate_importance(title, content)
                                    
                                    announcements.append(announcement)
                                    
                                    print(f"📋 找到公告: {company_name} - {title}")
                
                except Exception as e:
                    print(f"⚠️ 解析公告行時發生錯誤: {e}")
                    continue
            
            print(f"📊 總共找到 {len(announcements)} 個公告")
            
        except Exception as e:
            print(f"❌ 搜尋公告時發生錯誤: {e}")
        
        return announcements
    
    def _is_date_in_range(self, date_str, start_date, end_date):
        """檢查日期是否在範圍內"""
        try:
            # 解析日期字串 (格式: YYYY/MM/DD)
            if '/' in date_str:
                parts = date_str.split('/')
                if len(parts) == 3:
                    year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
                    announcement_date = datetime(year, month, day)
                    return start_date <= announcement_date <= end_date
        except:
            pass
        return False
    
    def _get_detail_url(self, row):
        """獲取公告詳細頁面連結"""
        try:
            link = row.find("a", href=True)
            if link:
                href = link.get("href")
                if href.startswith("/"):
                    return self.base_url + href
                elif href.startswith("http"):
                    return href
        except:
            pass
        return None
    
    def _get_announcement_content(self, url):
        """獲取公告詳細內容"""
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                return None
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 尋找公告內容
            content_selectors = [
                '.content', '.announcement-content', '.detail-content',
                'table tr td', '.tbl td'
            ]
            
            content = ""
            for selector in content_selectors:
                elements = soup.select(selector)
                if elements:
                    for element in elements:
                        text = element.get_text(strip=True)
                        if len(text) > 10:  # 過濾太短的內容
                            content += text + "\n"
                    break
            
            # 如果還是沒有內容，嘗試其他方法
            if not content:
                # 尋找所有文字內容
                all_text = soup.get_text()
                if all_text:
                    content = re.sub(r'\s+', ' ', all_text).strip()
            
            return content if len(content) > 50 else None
            
        except Exception as e:
            print(f"⚠️ 獲取公告內容失敗: {e}")
            return None
    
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
    print("🏢 公司重要公告爬蟲")
    print("=" * 60)
    print("專門抓取可能影響股市的重要公告")
    print("=" * 60)
    
    # 建立爬蟲實例
    crawler = CompanyAnnouncementCrawler()
    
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

